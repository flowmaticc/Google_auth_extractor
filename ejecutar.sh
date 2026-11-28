#!/usr/bin/env bash
# Google Auth Extractor - lanzador para Linux y macOS.
# Uso:  ./ejecutar.sh   (o:  bash ejecutar.sh)
# La primera vez crea un entorno propio (.venv) e instala lo necesario.
set -u
cd "$(dirname "$0")" || exit 1

pause_exit() { echo; read -r -p "Pulsa Enter para salir / Press Enter to exit... " _ || true; exit 1; }

# --- Buscar Python 3.9+ ---
PY=""
for c in python3 python; do
    if command -v "$c" >/dev/null 2>&1 && \
       "$c" -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then
        PY="$c"; break
    fi
done
if [ -z "$PY" ]; then
    echo "No se encontró Python 3.9 o superior / Python 3.9+ not found."
    if [ "$(uname)" = "Darwin" ]; then
        echo "  Instálalo desde https://www.python.org/downloads/macos/"
    else
        echo "  Ubuntu/Debian: sudo apt install python3 python3-venv python3-tk"
        echo "  Fedora:        sudo dnf install python3 python3-tkinter"
        echo "  Arch:          sudo pacman -S python tk"
    fi
    pause_exit
fi

# --- Tkinter (la interfaz gráfica) ---
if ! "$PY" -c 'import tkinter; tkinter.Tcl()' 2>/dev/null; then
    echo "Falta Tkinter / Tkinter is missing:"
    if [ "$(uname)" = "Darwin" ]; then
        echo "  Usa el Python de https://www.python.org (ya incluye Tkinter)"
        echo "  o con Homebrew: brew install python-tk"
    else
        echo "  Ubuntu/Debian: sudo apt install python3-tk"
        echo "  Fedora:        sudo dnf install python3-tkinter"
        echo "  Arch:          sudo pacman -S tk"
    fi
    pause_exit
fi

# --- Entorno virtual propio ---
if [ ! -x .venv/bin/python ]; then
    echo "Preparando el entorno por primera vez..."
    if ! "$PY" -m venv .venv; then
        rm -rf .venv
        echo "No se pudo crear el entorno virtual."
        echo "  Ubuntu/Debian: sudo apt install python3-venv"
        pause_exit
    fi
fi

# --- Dependencias (solo si requirements.txt ha cambiado) ---
if ! cmp -s requirements.txt .venv/req.stamp; then
    echo "Instalando dependencias..."
    if ! .venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt; then
        echo "Error instalando dependencias. Revisa tu conexión a Internet."
        pause_exit
    fi
    cp requirements.txt .venv/req.stamp
fi

[ "${1:-}" = "--solo-instalar" ] && exit 0
exec .venv/bin/python Google_auth_extractor.py
