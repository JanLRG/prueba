# Guía de instalación y ejecución desde cero

Esta guía parte de una computadora sin nada instalado. La aplicación solo usa la biblioteca estándar de Python, así que **no hay que instalar paquetes con `pip`**.

## 1. Requisitos

| Requisito | Detalle |
|---|---|
| Python | Versión **3.9 o superior** |
| Tkinter | Incluido en el instalador oficial de Python para Windows y macOS; en Linux se instala aparte |
| SQLite | Incluido en Python (módulo `sqlite3`) |
| Git | Solo para clonar el repositorio (también puedes descargar el ZIP) |

## 2. Instalar Python y Tkinter

### Windows

1. Descarga Python desde <https://www.python.org/downloads/>.
2. Ejecuta el instalador y **marca la casilla "Add python.exe to PATH"** antes de continuar.
3. Deja las opciones por defecto (incluyen *tcl/tk and IDLE*, que es Tkinter).
4. Abre una terminal nueva (PowerShell o CMD) y verifica:

```powershell
python --version
```

Si `python` no se reconoce, prueba con `py --version`.

### macOS

1. Descarga el instalador oficial de <https://www.python.org/downloads/> (incluye Tkinter), o con Homebrew:

```bash
brew install python python-tk
```

2. Verifica con `python3 --version`.

### Linux (Debian / Ubuntu)

```bash
sudo apt update
sudo apt install python3 python3-tk git
python3 --version
```

## 3. Comprobar que Tkinter funciona

```bash
python -m tkinter
```

(en macOS y Linux: `python3 -m tkinter`). Debe abrirse una ventanita de prueba. Si aparece `No module named tkinter`, revisa el paso 2.

## 4. Obtener el código

Con Git:

```bash
git clone <URL-DEL-REPOSITORIO>
cd <carpeta-del-repositorio>
```

Sin Git: en la página del repositorio elige **Code → Download ZIP**, descomprime la carpeta y abre una terminal dentro de ella.

La carpeta debe contener `banco.py`, `test_banco.py` y `README.md`.

## 5. Ejecutar la aplicación

```bash
python banco.py
```

(Windows: `py banco.py`; macOS y Linux: `python3 banco.py`).

Se abre la ventana **Sistema bancario**. La primera vez se crea automáticamente el archivo `banco.db` junto a `banco.py` con las tablas `cuentas` y `movimientos`; no hace falta ningún paso adicional para inicializar la base de datos.

## 6. Ejecutar las pruebas automatizadas

```bash
python -m unittest -v test_banco
```

Debe terminar con `OK`. Las pruebas usan bases de datos temporales y no modifican `banco.db`.

## 7. Reiniciar los datos

Cierra la aplicación y borra `banco.db`:

```bash
# Windows (PowerShell)
Remove-Item banco.db

# macOS / Linux
rm banco.db
```

## 8. Solución de problemas

| Síntoma | Causa y solución |
|---|---|
| `python` no se reconoce como comando | No se marcó *Add to PATH*. Reinstala marcándolo o usa `py`. |
| `ModuleNotFoundError: No module named 'tkinter'` | Falta Tkinter. En Linux: `sudo apt install python3-tk`. En macOS con Homebrew: `brew install python-tk`. |
| `La base de datos existente usa un esquema anterior` | Hay un `banco.db` viejo. Bórralo (paso 7) y vuelve a ejecutar. |
| Los botones se ven sin color en macOS | Es una limitación visual de Tkinter en macOS; la aplicación funciona igual. |

## 9. Para quien publica el repositorio (referencia)

```bash
git init
git add banco.py test_banco.py README.md .gitignore docs
git commit -m "Sistema bancario: versión final"
git branch -M main
git remote add origin <URL-DEL-REPOSITORIO>
git push -u origin main
```

El archivo `.gitignore` evita subir `banco.db`, para que quien clone el proyecto empiece con una base limpia. Verifica que el repositorio sea accesible para quien evalúa (público o con acceso concedido) y adjunta el enlace en la asignación de Teams.
