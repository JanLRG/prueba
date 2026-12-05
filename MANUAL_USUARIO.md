# Manual de usuario · Sistema bancario

Este manual explica cómo usar la aplicación paso a paso. Todos los nombres e importes de los ejemplos son ficticios.

## 1. Pantalla principal

La ventana **Sistema bancario** tiene cuatro zonas:

| Zona | Para qué sirve |
|---|---|
| **Abrir cuenta** (arriba a la izquierda) | Crear una cuenta nueva escribiendo el nombre del titular. |
| **Consultar cuenta** (arriba a la derecha) | Buscar una cuenta por su número y ver el nombre del titular. |
| **Saldo disponible e Importe** (centro) | Ver el saldo de la cuenta cargada y registrar depósitos o retiros. |
| **Historial de movimientos** (abajo) | Tabla con fecha y hora, operación, importe y saldo de cada movimiento. |

En la parte inferior hay una **barra de estado**: en verde confirma la última operación y en rojo muestra el motivo de un error.

> Captura sugerida: `docs/capturas/manual_01_pantalla_principal.png`

## 2. Abrir una cuenta

1. En **Abrir cuenta**, escribe el **nombre completo** del titular (nombre y apellido), por ejemplo `Ana López`.
2. Pulsa **Crear cuenta** (o la tecla Enter).
3. Aparece un aviso con el **número de cuenta** asignado (por ejemplo `0001`). La cuenta queda cargada en pantalla con saldo **$0.00**.

Reglas del nombre: al menos dos palabras, solo letras (se aceptan acentos, guiones y apóstrofos) y máximo 80 caracteres.

## 3. Consultar una cuenta

1. En **Consultar cuenta**, escribe el número de cuenta (por ejemplo `0001`; también sirve escribir `1`).
2. Pulsa **Buscar** (o Enter).
3. La pantalla muestra el titular, el saldo y el historial de esa cuenta.

Si el número no existe, aparece el mensaje *La cuenta 'XXXX' no existe.* y la pantalla se limpia para que no se opere por error sobre otra cuenta.

## 4. Depositar dinero

1. Carga una cuenta (al crearla o con **Buscar**).
2. Escribe el importe en el campo **Importe (MXN)**, por ejemplo `1000`.
3. Pulsa **Depositar**.
4. El saldo se actualiza, el movimiento aparece en el historial y la barra de estado indica *Última operación: depósito registrado correctamente.*

## 5. Retirar dinero

1. Con la cuenta cargada, escribe el importe en **Importe (MXN)**.
2. Pulsa **Retirar**.
3. Si hay saldo suficiente, el saldo disminuye y el movimiento se registra. Es posible retirar exactamente todo el saldo; la cuenta queda en **$0.00**.

## 6. Formato de los importes

| Se acepta | Ejemplos |
|---|---|
| Número positivo, con o sin decimales (máximo 2) | `100`, `100.5`, `100.50` |
| Separador de miles y signo de pesos | `1,000.00`, `$1,000.50` |

El importe máximo por operación es **$999,999,999.99**.

## 7. Mensajes de error

Cuando una operación es rechazada, **el saldo y el historial no cambian**.

| Mensaje | Qué significa y qué hacer |
|---|---|
| *Primero busca o abre una cuenta.* | No hay cuenta cargada. Crea o busca una cuenta antes de operar. |
| *La cuenta 'XXXX' no existe.* | El número no está registrado. Revisa el número. |
| *Ingresa un importe.* | El campo de importe está vacío. |
| *Ingresa un número válido (ej. 100.50).* | El importe contiene letras, símbolos u otro formato no válido. |
| *El importe debe ser mayor a cero.* | Escribiste `0` o un número negativo. |
| *El importe no puede tener más de 2 decimales.* | Usa como máximo centavos, por ejemplo `10.25`. |
| *El importe no puede exceder $999,999,999.99.* | Reduce el monto. |
| *Fondos insuficientes. Saldo disponible: $X* | El retiro es mayor al saldo. Retira un monto menor o igual a lo disponible. |
| *Escribe el nombre completo del titular…* | El nombre no cumple las reglas de la sección 2. |
| *El nombre del titular no puede estar vacío.* | Escribe el nombre antes de crear la cuenta. |

## 8. Persistencia: tus datos se conservan

Las cuentas y los movimientos se guardan automáticamente en el archivo `banco.db`, que está en la misma carpeta que `banco.py`. Al cerrar y volver a abrir la aplicación, busca el número de cuenta y verás el mismo saldo e historial.

**Para empezar de cero** (por ejemplo, antes de una demostración): cierra la aplicación y elimina el archivo `banco.db`. Se creará una base nueva y vacía al abrir la aplicación.

## 9. Problemas frecuentes

| Problema | Solución |
|---|---|
| *La base de datos existente usa un esquema anterior.* | Es un `banco.db` de una versión anterior del programa. Elimínalo y vuelve a ejecutar. |
| La ventana no abre y aparece un error de `tkinter`. | Tkinter no está instalado. Consulta la [guía de instalación](GUIA_INSTALACION.md). |
