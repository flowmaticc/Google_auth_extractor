# Google Auth Extractor

> Exporta tus cuentas TOTP de Google Authenticator a TXT, Aegis, 2FAS o CSV.  
> Export your Google Authenticator TOTP accounts to TXT, Aegis, 2FAS or CSV.

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

🌐 **Web:** [flowmaticc.github.io/utilities/google-auth](https://flowmaticc.github.io/utilities/google-auth/)

---

## ¿Por qué existe esta herramienta? / Why does this tool exist?

Google Authenticator exporta las cuentas en un formato propietario (`otpauth-migration://`) que ninguna otra app puede leer directamente. Cada código QR contiene hasta 10 cuentas. Esta herramienta decodifica esos QR y extrae las claves TOTP para que puedas importarlas donde quieras.

Google Authenticator exports accounts in a proprietary format (`otpauth-migration://`) that no other app can read directly. Each QR code holds up to 10 accounts. This tool decodes those QR codes and extracts the TOTP secrets so you can import them anywhere.

---

## Características / Features

| | |
|---|---|
| 🔗 | Pegar URL `otpauth-migration://` directamente / Paste URL directly |
| 🖼️ | Abrir o pegar (Ctrl+V) una imagen del QR / Open or paste a QR image |
| 📷 | Escanear región de pantalla con el ratón (multi-monitor) / Screen region scanner (multi-monitor) |
| ➕ | Acumula cuentas entre escaneos (10 por QR) / Accumulates accounts across scans |
| 🔁 | Deduplicación automática / Auto-deduplication |
| 📋 | Copiar Emisor, Nombre o Clave individualmente / Copy Issuer, Name or Secret individually |
| 🔢 | TOTP y HOTP, SHA1/SHA256/SHA512, 6 u 8 dígitos / TOTP & HOTP, 6 or 8 digits |
| 🌐 | Interfaz en Español e Inglés / Spanish and English UI |
| 💾 | Exportar a 4 formatos / Export to 4 formats: TXT, Aegis, 2FAS, CSV |
| 🔒 | 100% local — ningún dato sale del equipo / No data leaves your device |

---

## Instalación y uso / Install & run

### 1. Descarga / Download

[**Descargar ZIP**](https://github.com/flowmaticc/Google_auth_extractor/archive/refs/heads/main.zip) y descomprímelo, o clona el repositorio:

```bash
git clone https://github.com/flowmaticc/Google_auth_extractor.git
```

### 2. Python

Necesitas **Python 3.9 o superior** / You need **Python 3.9+**:

| Sistema | Cómo instalarlo |
|---|---|
| **Windows** | [python.org](https://www.python.org/downloads/) — marca **"Add Python to PATH"** |
| **macOS** | [python.org](https://www.python.org/downloads/macos/) (ya incluye Tkinter) |
| **Ubuntu / Debian** | `sudo apt install python3 python3-venv python3-tk` |
| **Fedora** | `sudo dnf install python3 python3-tkinter` |
| **Arch** | `sudo pacman -S python tk` |

### 3. Arranca / Run

| Sistema | Qué abrir |
|---|---|
| **Windows** | Doble clic en **`ejecutar.bat`** |
| **macOS** | Doble clic en **`ejecutar.command`** (la primera vez: clic derecho → Abrir) |
| **Linux** | `./ejecutar.sh` (o `bash ejecutar.sh`) |

La primera vez el lanzador crea una carpeta `.venv` dentro del proyecto e instala todo lo necesario (~1 minuto). Las siguientes veces arranca al momento. No toca el Python de tu sistema.

The first time, the launcher creates a `.venv` folder inside the project and installs everything (~1 minute). After that it starts instantly. Your system Python is left untouched.

<details>
<summary>Ejecución manual / Manual run</summary>

```bash
python -m pip install -r requirements.txt
python Google_auth_extractor.py
```
</details>

---

## Guía paso a paso / Step-by-step guide

### Paso 1 — Exportar desde Google Authenticator

1. Abre Google Authenticator en tu móvil
2. Toca el menú (⋮) → **Exportar cuentas / Transfer accounts → Export accounts**
3. Selecciona las cuentas que quieres exportar
4. Aparecerá uno o varios QR — **máximo 10 cuentas por QR**

### Paso 2 — Importar en la app (elige un modo)

#### 🔗 Modo URL
1. Escanea el QR con **Google Lens** o cualquier lector de QR
2. Copia la URL completa que empieza por `otpauth-migration://offline?data=...`
3. Pégala en la pestaña **Pegar URL** y pulsa **Extraer cuentas**

#### 🖼️ Modo imagen
1. Haz una foto o captura del QR
2. En la pestaña **Imagen QR**, pulsa **Seleccionar imagen…** o copia la imagen y pulsa **Pegar imagen**
3. Las cuentas se extraen automáticamente (si la imagen tiene varios QR, se leen todos)

#### 📷 Modo escaneo de pantalla
1. Muestra el QR en pantalla
2. Pestaña **Escanear pantalla** → **Seleccionar región de pantalla**
3. La ventana se oculta: dibuja un rectángulo alrededor del QR con el ratón
4. Al soltar, las cuentas se extraen automáticamente

> 💡 Si tienes **más de 10 cuentas**, repite el proceso con cada QR. Las cuentas se acumulan en el listado y las duplicadas se ignoran automáticamente.

### Paso 3 — Exportar

| Botón | Archivo | Compatible con |
|---|---|---|
| **TXT** | `.txt` | Ente Auth y cualquier app que importe enlaces `otpauth://` |
| **Aegis** | `.json` | Aegis Authenticator (Android) |
| **2FAS** | `.2fas` | 2FAS (Android / iOS) |
| **CSV** | `.csv` | Bitwarden, 1Password y otros |

> ⚠️ Los archivos exportados contienen tus claves **sin cifrar**. Bórralos después de importarlos.

---

## Dependencias / Dependencies

Se instalan solas con el lanzador (`requirements.txt`):

| Paquete | Para qué / Purpose |
|---|---|
| `customtkinter` | Interfaz gráfica / UI |
| `pillow` | Imágenes, portapapeles y captura / Images, clipboard, capture |
| `opencv-python-headless` | Lectura de QR, sin librerías nativas extra / QR decoding, no native libs |
| `mss` | Captura de pantalla multi-monitor / Multi-monitor capture |

`pyzbar` ya no hace falta. Si lo tienes instalado se usa como lector alternativo; si le faltan sus librerías nativas, se ignora sin romper el programa.

---

## Solución de problemas / Troubleshooting

**El lanzador dice que faltan dependencias / Launcher says dependencies are missing**  
Borra la carpeta `.venv` y vuelve a abrir el lanzador.

**macOS: la captura de pantalla sale en negro o falla**  
Ajustes del Sistema → Privacidad y seguridad → **Grabación de pantalla** → activa Terminal.

**Linux con Wayland: no se puede escanear la pantalla**  
Wayland no permite capturar la pantalla a las apps. Haz una captura con la herramienta del sistema y usa **Imagen QR → Pegar imagen** o **Seleccionar imagen…**.

**No detecta el QR**  
Que el QR se vea entero y nítido; si es muy pequeño, amplíalo antes de capturarlo. Como alternativa, usa el modo URL.

**macOS: «no se puede abrir porque es de un desarrollador no identificado»**  
Clic derecho en `ejecutar.command` → **Abrir**. Si dice que no tiene permisos: `chmod +x ejecutar.command ejecutar.sh`.

---

## Seguridad / Security

- El código no hace ninguna conexión de red / No network connections (solo el lanzador, para instalar dependencias desde PyPI la primera vez)
- Las claves TOTP nunca salen de tu equipo / TOTP secrets never leave your device
- Puedes auditar el código fuente completo / Full source code available

---

<img width="649" height="724" alt="screenshot2" src="https://github.com/user-attachments/assets/e63a4706-ab28-47d3-afc5-46f7588e0abd" />

<img width="641" height="716" alt="screenshot3" src="https://github.com/user-attachments/assets/de41a90e-1467-419a-92b6-a1d0875ce1c9" />

<img width="658" height="727" alt="screenshot4_enEN" src="https://github.com/user-attachments/assets/fb567a63-b989-4eeb-9341-5e3c7e7cd18c" />

<img width="652" height="714" alt="screenshot4" src="https://github.com/user-attachments/assets/bb2bddfd-4c36-41a4-885a-894e54b40718" />

<img width="720" height="425" alt="screenshot1" src="https://github.com/user-attachments/assets/3bc9b0b4-905a-4cd7-8941-36421c4a6b75" />

---

## Licencia / License

MIT — úsalo, modifícalo y distribúyelo libremente. / Use it, modify it and distribute it freely.
