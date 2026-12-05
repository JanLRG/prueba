# Sistema bancario de escritorio

Aplicación de escritorio en **Python + Tkinter + SQLite** que permite abrir cuentas, consultar su saldo, depositar, retirar y ver el historial de movimientos. Todos los datos usados en la demostración son ficticios.

Examen práctico final · DEA-F-30H

## Funciones

- **Abrir cuenta:** captura el nombre completo del titular, genera un número único (`0001`, `0002`…) e inicia con saldo `$0.00`.
- **Consultar cuenta:** busca por número de cuenta (acepta `1` como `0001`) y muestra titular, saldo e historial.
- **Depositar y retirar:** importes positivos con máximo 2 decimales. Rechaza importes inválidos, cuentas inexistentes y retiros mayores al saldo.
- **Persistencia:** cuentas y movimientos se guardan en SQLite (`banco.db`) y siguen disponibles al reiniciar.
- **Transacciones:** el saldo y el movimiento se guardan en una sola transacción. Una operación rechazada no cambia el saldo ni el historial.

## Estructura del repositorio

```
.
├── banco.py                  # Aplicación completa (3 clases principales)
├── test_banco.py             # Pruebas automatizadas
├── README.md
├── .gitignore
└── docs/
    ├── MANUAL_USUARIO.md
    ├── GUIA_INSTALACION.md
    ├── PRUEBAS.md            # Casos mínimos: esperado vs. obtenido
    └── capturas/             # Evidencia (imágenes de las pruebas)
```

## Inicio rápido

Requiere **Python 3.9 o superior** con Tkinter (viene incluido en el instalador oficial de Python). No hay dependencias externas.

```bash
git clone <URL-DEL-REPOSITORIO>
cd <carpeta-del-repositorio>
python banco.py
```

En Windows también puedes usar `py banco.py`. La guía completa, desde cero, está en [docs/GUIA_INSTALACION.md](docs/GUIA_INSTALACION.md).

La base de datos **se crea sola** la primera vez que se ejecuta la aplicación (`DatabaseManager.init_db`), junto a `banco.py`. No hay que correr ningún script aparte.

## Cómo colaboran las clases

El diseño separa tres responsabilidades. Cada capa solo conoce a la de abajo:

```
BancoGUI  ──►  BancoService  ──►  DatabaseManager  ──►  SQLite (banco.db)
(interfaz)     (reglas)           (acceso a datos)
```

| Clase | Responsabilidad |
|---|---|
| `BancoGUI` | Dibuja la ventana, lee lo que escribe el usuario y muestra resultados y mensajes. No contiene reglas bancarias ni SQL. |
| `BancoService` | Valida titular, importe y número de cuenta; decide si una operación procede (por ejemplo, fondos suficientes) y convierte los datos para la interfaz. |
| `DatabaseManager` | Crea las tablas y ejecuta las consultas parametrizadas. Cada operación se ejecuta en una transacción con `COMMIT` o `ROLLBACK`. |
| `BancoError` | Excepción de errores esperados; su mensaje se muestra directamente al usuario. |

**Ejemplo: un retiro de $350.00**

1. El usuario escribe `350` y pulsa **Retirar**; `BancoGUI` llama a `BancoService.retirar(cuenta, "350")`.
2. `BancoService` verifica que la cuenta exista y valida el importe (`validar_importe`).
3. `BancoService` llama a `DatabaseManager.aplicar_movimiento(...)`, que en **una sola transacción** descuenta el saldo (solo si `saldo - importe >= 0`) y registra el movimiento.
4. Si no alcanza el saldo, no se escribe nada y `BancoService` lanza `BancoError("Fondos insuficientes...")`, que `BancoGUI` muestra en pantalla.
5. Si todo sale bien, `BancoGUI` vuelve a consultar la cuenta y actualiza saldo e historial.

## Base de datos

Los importes se guardan como **centavos enteros** (`INTEGER`) para evitar errores de redondeo; en el programa se manejan como `Decimal`.

```sql
CREATE TABLE cuentas (
    numero_cuenta  TEXT PRIMARY KEY,
    titular        TEXT NOT NULL CHECK (length(trim(titular)) > 0),
    saldo_centavos INTEGER NOT NULL DEFAULT 0 CHECK (saldo_centavos >= 0)
);

CREATE TABLE movimientos (
    id                        INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_cuenta             TEXT NOT NULL,
    tipo                      TEXT NOT NULL CHECK (tipo IN ('Depósito', 'Retiro')),
    importe_centavos          INTEGER NOT NULL CHECK (importe_centavos > 0),
    saldo_resultante_centavos INTEGER NOT NULL CHECK (saldo_resultante_centavos >= 0),
    fecha_hora                TEXT NOT NULL,
    FOREIGN KEY (numero_cuenta) REFERENCES cuentas (numero_cuenta)
);
```

Relación: una cuenta tiene muchos movimientos (1:N). Las llaves foráneas se activan en cada conexión con `PRAGMA foreign_keys = ON`.

## Pruebas

```bash
python -m unittest -v test_banco
```

Las pruebas usan una base temporal, por lo que no tocan tu `banco.db`. Los resultados esperados y obtenidos de los casos mínimos del examen están en [docs/PRUEBAS.md](docs/PRUEBAS.md).

## Documentación

- [Manual de usuario](docs/MANUAL_USUARIO.md)
- [Guía de instalación y ejecución desde cero](docs/GUIA_INSTALACION.md)
- [Evidencia de pruebas](docs/PRUEBAS.md)
