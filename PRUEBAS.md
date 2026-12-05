# Evidencia de pruebas

## Entorno de pruebas

| Dato | Valor |
|---|---|
| Fecha de ejecución | `[completar]` |
| Sistema operativo | `[completar, ej. Windows 11]` |
| Versión de Python | `[completar, resultado de python --version]` |
| Aplicación | `banco.py` (Tkinter + SQLite) |

Se usaron datos ficticios. Las pruebas se hicieron de dos formas:

- **Automatizadas** (`python -m unittest -v test_banco`): ejecutan las capas de reglas de negocio y acceso a datos con una base temporal. Resultado: **16 pruebas, todas OK**.
- **En la interfaz gráfica**: se repite el mismo flujo en la ventana y se toma una captura de cada paso, guardada en `docs/capturas/`.

## 1. Casos mínimos del examen

Se ejecutan en este orden sobre una cuenta nueva.

| # | Prueba | Resultado esperado | Resultado obtenido (automatizada) | Captura (interfaz) |
|---|---|---|---|---|
| 1 | Abrir una cuenta para `Ana López` | Cuenta `0001`, saldo `$0.00` | Cuenta `0001`, saldo `$0.00` ✔ | `capturas/01_cuenta_nueva.png` |
| 2 | Depositar `$1,000.00` | Saldo `$1,000.00` | Saldo `$1,000.00` ✔ | `capturas/02_deposito.png` |
| 3 | Retirar `$350.00` | Saldo `$650.00` | Saldo `$650.00` ✔ | `capturas/03_retiro.png` |
| 4 | Intentar retirar `$700.00` | Rechazo por *Fondos insuficientes. Saldo disponible: $650.00*; saldo `$650.00` e historial de 2 movimientos sin cambios | Mensaje exacto; saldo `$650.00`; 2 movimientos ✔ | `capturas/04_fondos_insuficientes.png` |
| 5 | Depositar un importe inválido (`abc`) | Rechazo por *Ingresa un número válido (ej. 100.50).*; saldo `$650.00` e historial sin cambios | Mensaje exacto; saldo `$650.00`; 2 movimientos ✔ | `capturas/05_importe_invalido.png` |
| 6 | Reiniciar la aplicación y buscar la cuenta `0001` | Saldo `$650.00`; historial con Depósito `$1,000.00` (saldo `$1,000.00`) y Retiro `$350.00` (saldo `$650.00`) | Saldo e historial idénticos tras abrir una nueva conexión a la misma base ✔ | `capturas/06_persistencia.png` |
| 7 | Retirar exactamente `$650.00` | Saldo `$0.00`; historial de 3 movimientos | Saldo `$0.00`; 3 movimientos ✔ | `capturas/07_saldo_cero.png` |

> **Nota sobre la columna "obtenido":** los resultados de la tabla provienen de la ejecución automatizada de `test_banco.py` (prueba `test_01_flujo_minimo_del_examen`, que imprime esperado y obtenido de cada paso). La última columna es la evidencia visual de la misma prueba en la ventana: sustituye cada nombre por tu captura real. En el paso 6, cierra y vuelve a abrir la aplicación de verdad antes de capturar.

### Cómo repetir el flujo en la interfaz

1. Borra `banco.db` y ejecuta `python banco.py`.
2. Escribe `Ana López` → **Crear cuenta** (captura 1).
3. Importe `1000` → **Depositar** (captura 2).
4. Importe `350` → **Retirar** (captura 3).
5. Importe `700` → **Retirar**; se muestra el error (captura 4).
6. Importe `abc` → **Depositar**; se muestra el error (captura 5).
7. Cierra la aplicación, ábrela de nuevo, busca `0001` (captura 6).
8. Importe `650` → **Retirar** (captura 7).

## 2. Pruebas adicionales automatizadas

| Prueba | Resultado esperado | Resultado |
|---|---|---|
| Números de cuenta consecutivos y únicos | `0001`, `0002`, `0003` | ✔ |
| Titulares inválidos (`""`, `"   "`, `Ana`, `Ab1`, `Ana López 3`, `J`) | Rechazados con `BancoError` | ✔ |
| Titular con acentos, guion y espacios extra (`  María-José   O'Brien `) | Se guarda normalizado como `María-José O'Brien` | ✔ |
| Buscar cuenta inexistente `9999` | *La cuenta '9999' no existe.* | ✔ |
| Buscar `1` | Encuentra la cuenta `0001` | ✔ |
| Depositar/retirar en cuenta inexistente | Rechazado con `BancoError` | ✔ |
| Importes inválidos (`""`, `abc`, `-5`, `0`, `0.00`, `10.123`, `100.500`, `1e2`, `NaN`, `Infinity`, `12,3`, `1 000`, `9999999999`) en depósito y retiro | Todos rechazados; saldo e historial intactos | ✔ |
| Importes válidos (`100`, `100.5`, `1,000.00`, `$1,000.50`, `0.01`) | Aceptados y normalizados a 2 decimales | ✔ |
| Diez depósitos de `$0.10` | Saldo exacto `$1.00` (sin errores de redondeo) | ✔ |
| Retirar `$50.01` con saldo `$50.00` | Rechazado; saldo `$50.00` | ✔ |
| Cada movimiento guarda cuenta, tipo, importe y fecha | Fila con tipo `Depósito`, importe y saldo en centavos, fecha `AAAA-MM-DD HH:MM:SS` | ✔ |
| Falla simulada al registrar el movimiento (trigger que aborta el `INSERT`) | La operación falla y el saldo y el historial **no cambian** (rollback) | ✔ |
| Llave foránea: movimiento de una cuenta inexistente | No se registra; el `INSERT` directo lanza `IntegrityError` | ✔ |
| Historial independiente por cuenta | Cada cuenta ve solo sus movimientos y su saldo | ✔ |
| Base de datos de un esquema anterior | Mensaje claro pidiendo eliminar el archivo | ✔ |

## 3. Salida de la ejecución automatizada

Pega aquí la salida de tu propia ejecución de `python -m unittest -v test_banco` (o una captura). Debe terminar así:

```
Ran 16 tests in 0.2s

OK
```
