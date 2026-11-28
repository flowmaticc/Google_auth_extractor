@echo off
rem Google Auth Extractor - lanzador para Windows (doble clic).
rem La primera vez crea un entorno propio (.venv) e instala lo necesario.
setlocal
cd /d "%~dp0"
set "VPY=%~dp0.venv\Scripts\python.exe"

if exist "%VPY%" goto deps

rem --- Buscar Python 3 (evitando el acceso directo falso de Microsoft Store) ---
set "PY="
py -3 -c "import sys" >nul 2>nul && set "PY=py -3"
if not defined PY python -c "import sys; sys.exit(sys.version_info < (3, 9))" >nul 2>nul && set "PY=python"
if not defined PY (
    echo.
    echo  No se encontro Python 3.9 o superior.
    echo  Instalalo desde https://www.python.org/downloads/
    echo  y marca la casilla "Add Python to PATH". Luego vuelve a abrir este archivo.
    echo.
    start "" "https://www.python.org/downloads/"
    pause
    exit /b 1
)

echo Preparando el entorno por primera vez (solo tarda la primera vez)...
%PY% -m venv "%~dp0.venv"
if errorlevel 1 (
    echo No se pudo crear el entorno virtual.
    pause
    exit /b 1
)

:deps
rem --- Instalar/actualizar dependencias solo si requirements.txt ha cambiado ---
fc /b "requirements.txt" ".venv\req.stamp" >nul 2>nul
if not errorlevel 1 goto check
echo Instalando dependencias...
"%VPY%" -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 (
    echo.
    echo Error instalando dependencias. Revisa tu conexion a Internet y vuelve a intentarlo.
    pause
    exit /b 1
)
copy /y "requirements.txt" ".venv\req.stamp" >nul

:check
"%VPY%" -c "import customtkinter, cv2, PIL, tkinter" >nul 2>nul
if errorlevel 1 (
    del ".venv\req.stamp" >nul 2>nul
    echo Faltan dependencias; vuelve a abrir este archivo para reinstalarlas.
    pause
    exit /b 1
)
if /i "%~1"=="--solo-instalar" exit /b 0

start "" "%~dp0.venv\Scripts\pythonw.exe" "%~dp0Google_auth_extractor.py"
exit /b 0
