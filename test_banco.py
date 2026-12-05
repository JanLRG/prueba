"""
Pruebas automatizadas del sistema bancario (capas de datos y reglas de negocio).

Ejecución:
    python -m unittest -v test_banco

Cada prueba usa una base de datos temporal, por lo que NO modifica tu banco.db.
La prueba test_01_flujo_minimo_del_examen reproduce, en orden, los casos
mínimos del examen e imprime el resultado esperado y el obtenido de cada paso.
"""
import os
import shutil
import sqlite3
import tempfile
import unittest
from decimal import Decimal

from banco import BancoError, BancoService, DatabaseManager


def dinero(texto):
    return Decimal(texto)


class PruebasBanco(unittest.TestCase):

    def setUp(self):
        self.carpeta = tempfile.mkdtemp()
        self.ruta_bd = os.path.join(self.carpeta, "prueba.db")
        self.servicio = self.nuevo_servicio()

    def tearDown(self):
        shutil.rmtree(self.carpeta, ignore_errors=True)

    def nuevo_servicio(self):
        return BancoService(DatabaseManager(self.ruta_bd))

    def saldo(self, servicio, numero):
        return servicio.buscar_cuenta(numero)["saldo"]

    def paso(self, descripcion, esperado, obtenido):
        estado = "OK " if esperado == obtenido else "FALLA"
        print(f"   [{estado}] {descripcion}\n          esperado: {esperado} | obtenido: {obtenido}")
        self.assertEqual(esperado, obtenido, descripcion)

    # ------------------------------------------------------------------
    # Flujo mínimo del examen (en orden)
    # ------------------------------------------------------------------
    def test_01_flujo_minimo_del_examen(self):
        print("\n=== FLUJO MÍNIMO DEL EXAMEN ===")
        s = self.servicio

        numero = s.abrir_cuenta("Ana López")
        self.paso("1. Abrir cuenta: número asignado", "0001", numero)
        self.paso("1. Abrir cuenta: titular", "Ana López", s.buscar_cuenta(numero)["titular"])
        self.paso("1. Abrir cuenta: saldo inicial", dinero("0.00"), self.saldo(s, numero))

        s.depositar(numero, "1000.00")
        self.paso("2. Depositar $1,000.00: saldo", dinero("1000.00"), self.saldo(s, numero))

        s.retirar(numero, "350.00")
        self.paso("3. Retirar $350.00: saldo", dinero("650.00"), self.saldo(s, numero))

        with self.assertRaises(BancoError) as ctx:
            s.retirar(numero, "700.00")
        self.paso(
            "4. Retirar $700.00: mensaje",
            "Fondos insuficientes. Saldo disponible: $650.00",
            str(ctx.exception),
        )
        self.paso("4. Retirar $700.00: saldo conservado", dinero("650.00"), self.saldo(s, numero))
        self.paso("4. Retirar $700.00: movimientos conservados", 2, len(s.obtener_movimientos(numero)))

        with self.assertRaises(BancoError) as ctx:
            s.depositar(numero, "abc")
        self.paso(
            "5. Depositar importe inválido 'abc': mensaje",
            "Ingresa un número válido (ej. 100.50).",
            str(ctx.exception),
        )
        self.paso("5. Importe inválido: saldo conservado", dinero("650.00"), self.saldo(s, numero))
        self.paso("5. Importe inválido: movimientos conservados", 2, len(s.obtener_movimientos(numero)))

        reiniciado = self.nuevo_servicio()
        self.paso("6. Reinicio: saldo persistido", dinero("650.00"), self.saldo(reiniciado, numero))
        movimientos = reiniciado.obtener_movimientos(numero)
        self.paso(
            "6. Reinicio: historial persistido",
            [("Depósito", dinero("1000.00"), dinero("1000.00")),
             ("Retiro", dinero("350.00"), dinero("650.00"))],
            [(m["tipo"], m["importe"], m["saldo"]) for m in movimientos],
        )

        reiniciado.retirar(numero, "650.00")
        self.paso("7. Retirar exactamente $650.00: saldo", dinero("0.00"), self.saldo(reiniciado, numero))
        self.paso("7. Historial final: movimientos", 3, len(reiniciado.obtener_movimientos(numero)))

    # ------------------------------------------------------------------
    # Apertura y búsqueda de cuentas
    # ------------------------------------------------------------------
    def test_numeros_de_cuenta_unicos_y_consecutivos(self):
        s = self.servicio
        numeros = [s.abrir_cuenta(n) for n in ("Ana López", "Luis Pérez", "María Gómez")]
        self.assertEqual(numeros, ["0001", "0002", "0003"])

    def test_titular_invalido_es_rechazado(self):
        for texto in ("", "   ", "Ana", "Ab1", "Ana López 3", "J"):
            with self.subTest(titular=texto):
                with self.assertRaises(BancoError):
                    self.servicio.abrir_cuenta(texto)

    def test_titular_valido_con_acentos_y_guion(self):
        numero = self.servicio.abrir_cuenta("  María-José   O'Brien ")
        self.assertEqual(self.servicio.buscar_cuenta(numero)["titular"], "María-José O'Brien")

    def test_buscar_cuenta_inexistente(self):
        with self.assertRaises(BancoError) as ctx:
            self.servicio.buscar_cuenta("9999")
        self.assertEqual(str(ctx.exception), "La cuenta '9999' no existe.")

    def test_buscar_cuenta_acepta_numero_corto(self):
        self.servicio.abrir_cuenta("Ana López")
        self.assertEqual(self.servicio.buscar_cuenta("1")["numero_cuenta"], "0001")

    def test_operar_en_cuenta_inexistente(self):
        for operacion in (self.servicio.depositar, self.servicio.retirar):
            with self.subTest(operacion=operacion.__name__):
                with self.assertRaises(BancoError):
                    operacion("9999", "100")

    # ------------------------------------------------------------------
    # Validación de importes
    # ------------------------------------------------------------------
    def test_importes_invalidos_conservan_saldo_e_historial(self):
        s = self.servicio
        numero = s.abrir_cuenta("Ana López")
        s.depositar(numero, "100.00")
        invalidos = ["", "abc", "-5", "0", "0.00", "10.123", "100.500", "1e2", "NaN",
                     "Infinity", "12,3", "1 000", "9999999999"]
        for texto in invalidos:
            for operacion in (s.depositar, s.retirar):
                with self.subTest(importe=texto, operacion=operacion.__name__):
                    with self.assertRaises(BancoError):
                        operacion(numero, texto)
        self.assertEqual(self.saldo(s, numero), dinero("100.00"))
        self.assertEqual(len(s.obtener_movimientos(numero)), 1)

    def test_importes_validos(self):
        casos = {"100": "100.00", "100.5": "100.50", "100.50": "100.50",
                 "1,000.00": "1000.00", "$1,000.50": "1000.50", "0.01": "0.01"}
        for texto, esperado in casos.items():
            with self.subTest(importe=texto):
                self.assertEqual(BancoService.validar_importe(texto), dinero(esperado))

    def test_sin_errores_de_redondeo(self):
        s = self.servicio
        numero = s.abrir_cuenta("Ana López")
        for _ in range(10):
            s.depositar(numero, "0.10")
        self.assertEqual(self.saldo(s, numero), dinero("1.00"))

    def test_retiro_mayor_al_saldo_en_un_centavo(self):
        s = self.servicio
        numero = s.abrir_cuenta("Ana López")
        s.depositar(numero, "50.00")
        with self.assertRaises(BancoError):
            s.retirar(numero, "50.01")
        self.assertEqual(self.saldo(s, numero), dinero("50.00"))

    # ------------------------------------------------------------------
    # Persistencia y transacciones
    # ------------------------------------------------------------------
    def test_cada_movimiento_guarda_cuenta_tipo_importe_y_fecha(self):
        s = self.servicio
        numero = s.abrir_cuenta("Ana López")
        s.depositar(numero, "200.00")
        filas = self.servicio.db.obtener_historial(numero)
        self.assertEqual(len(filas), 1)
        fecha, tipo, importe, saldo = filas[0]
        self.assertEqual((tipo, importe, saldo), ("Depósito", 20000, 20000))
        self.assertRegex(fecha, r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$")

    def test_transaccion_atomica_si_falla_el_registro_del_movimiento(self):
        s = self.servicio
        numero = s.abrir_cuenta("Ana López")
        s.depositar(numero, "100.00")

        conexion = sqlite3.connect(self.ruta_bd)
        conexion.execute(
            "CREATE TRIGGER falla_simulada BEFORE INSERT ON movimientos "
            "BEGIN SELECT RAISE(ABORT, 'falla simulada'); END"
        )
        conexion.commit()
        conexion.close()

        with self.assertRaises(BancoError):
            s.depositar(numero, "50.00")
        self.assertEqual(self.saldo(s, numero), dinero("100.00"))
        self.assertEqual(len(s.obtener_movimientos(numero)), 1)

    def test_llave_foranea_impide_movimientos_huerfanos(self):
        resultado = self.servicio.db.aplicar_movimiento("9999", "Depósito", 100, "2026-01-01 10:00:00")
        self.assertIsNone(resultado)
        self.assertEqual(self.servicio.db.obtener_historial("9999"), [])
        conexion = sqlite3.connect(self.ruta_bd)
        conexion.execute("PRAGMA foreign_keys = ON;")
        with self.assertRaises(sqlite3.IntegrityError):
            conexion.execute(
                "INSERT INTO movimientos (numero_cuenta, tipo, importe_centavos, "
                "saldo_resultante_centavos, fecha_hora) VALUES ('9999', 'Depósito', 100, 100, 'x')"
            )
        conexion.close()

    def test_historial_por_cuenta_es_independiente(self):
        s = self.servicio
        a = s.abrir_cuenta("Ana López")
        b = s.abrir_cuenta("Luis Pérez")
        s.depositar(a, "100.00")
        s.depositar(b, "300.00")
        s.retirar(b, "50.00")
        self.assertEqual(len(s.obtener_movimientos(a)), 1)
        self.assertEqual(len(s.obtener_movimientos(b)), 2)
        self.assertEqual(self.saldo(s, a), dinero("100.00"))
        self.assertEqual(self.saldo(s, b), dinero("250.00"))

    def test_esquema_anterior_muestra_mensaje_claro(self):
        ruta_vieja = os.path.join(self.carpeta, "vieja.db")
        conexion = sqlite3.connect(ruta_vieja)
        conexion.execute("CREATE TABLE cuentas (numero_cuenta TEXT, titular TEXT, saldo REAL)")
        conexion.commit()
        conexion.close()
        with self.assertRaises(BancoError) as ctx:
            DatabaseManager(ruta_vieja)
        self.assertIn("esquema anterior", str(ctx.exception))


if __name__ == "__main__":
    unittest.main(verbosity=2)
