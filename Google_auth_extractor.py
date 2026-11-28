#!/usr/bin/env python3
"""
Google Authenticator → TXT / Aegis / 2FAS / CSV
Idiomas: Español / English
Funciona en Windows, macOS y Linux. 100 % local: no hace ninguna conexión de red.
"""

import base64
import csv
import json
import locale
import os
import sys
import threading
import urllib.parse
import uuid

try:
    import tkinter as tk
    from tkinter import filedialog, messagebox
except ImportError:
    raise SystemExit(
        "Falta Tkinter / Tkinter is missing.\n"
        "  Ubuntu/Debian: sudo apt install python3-tk\n"
        "  Fedora:        sudo dnf install python3-tkinter\n"
        "  macOS (brew):  brew install python-tk")

try:
    import customtkinter as ctk
except ImportError:
    raise SystemExit(
        "Falta customtkinter. Arranca con el lanzador (ejecutar.bat / ejecutar.sh),\n"
        "que instala todo solo, o ejecuta:  python -m pip install -r requirements.txt")


# Las librerías opcionales pueden fallar con algo más que ImportError
# (p. ej. pyzbar sin sus DLL nativas lanza FileNotFoundError/OSError).
try:
    from PIL import Image, ImageGrab, ImageTk
    PIL_OK = True
except Exception:
    PIL_OK = False

try:
    import cv2
    import numpy as np
    CV2_OK = True
except Exception:
    CV2_OK = False

try:
    from pyzbar.pyzbar import decode as zbar_decode
    ZBAR_OK = True
except Exception:
    ZBAR_OK = False

try:
    import mss
    MSS_OK = True
except Exception:
    MSS_OK = False

QR_OK = PIL_OK and (CV2_OK or ZBAR_OK)
IS_WIN = sys.platform.startswith("win")
IS_MAC = sys.platform == "darwin"


# ── Tema ───────────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG      = "#1a1a2e"
SURFACE = "#16213e"
CARD    = "#0f3460"
CARD2   = "#122040"
ACCENT  = "#4f8ef7"
ACCENT2 = "#7c5cbf"
TEXT    = "#e0e0e0"
MUTED   = "#7a7a9a"
SUCCESS = "#2ecc71"
WARN    = "#e67e22"
DANGER  = "#e74c3c"
BORDER  = "#2a2a4a"
MONO    = "Consolas" if IS_WIN else ("Menlo" if IS_MAC else "DejaVu Sans Mono")


# ── Traducciones ───────────────────────────────────────────────────────────────

STRINGS = {
    "es": {
        "title":            "Google Auth Extractor",
        "subtitle":         "Exporta tus cuentas TOTP a cualquier gestor",
        "tab_url":          "Pegar URL",
        "tab_file":         "Imagen QR",
        "tab_scan":         "Escanear pantalla",
        "btn_extract":      "Extraer cuentas →",
        "btn_select_img":   "Seleccionar imagen…",
        "btn_paste_img":    "Pegar imagen",
        "btn_read_qr":      "Leer QR y extraer →",
        "btn_scan_region":  "📷  Seleccionar región de pantalla",
        "btn_clear":        "✕  Borrar todo",
        "lbl_no_file":      "Ningún archivo seleccionado",
        "lbl_accounts":     "Cuentas encontradas",
        "lbl_export":       "Exportar a:",
        "scan_info":
            "1.  Muestra el QR de Google Authenticator en pantalla\n"
            "2.  Pulsa el botón  →  la app se oculta\n"
            "3.  Dibuja un rectángulo alrededor del QR con el ratón\n"
            "4.  Las cuentas se extraen automáticamente",
        "scan_minimizing":  "Ocultando… selecciona el QR en pantalla",
        "scan_processing":  "Procesando QR…",
        "field_issuer":     "Emisor",
        "field_name":       "Nombre",
        "field_secret":     "Clave",
        "field_copy":       "Copiar",
        "field_copied":     "✓ Copiado",
        "no_name":          "Cuenta sin nombre",
        "no_accounts_empty":"No hay cuentas todavía.",
        "warn_no_file":     "Primero selecciona una imagen.",
        "warn_no_accounts": "Primero extrae las cuentas.",
        "warn_deps":
            "Falta el lector de QR. Arranca con el lanzador (ejecutar.bat /\n"
            "ejecutar.sh) o ejecuta:\n  python -m pip install -r requirements.txt",
        "err_no_qr":        "No se detectó ningún QR válido en la imagen.\n"
                            "Asegúrate de que el QR se vea completo y nítido.",
        "err_not_migration":"El QR no es una exportación de Google Authenticator\n"
                            "(debe empezar por otpauth-migration://).",
        "err_bad_url":      "La URL debe empezar con otpauth-migration://",
        "err_no_data":      "No se encontró el parámetro 'data'.",
        "err_bad_data":     "El parámetro 'data' está dañado o incompleto.\n"
                            "Copia la URL completa otra vez.",
        "err_capture":      "No se pudo capturar la pantalla.\n{}\n\n"
                            "En macOS da permiso de «Grabación de pantalla» a la Terminal.\n"
                            "En Linux con Wayland usa una captura y el modo «Imagen QR».",
        "err_clipboard":    "No hay ninguna imagen en el portapapeles.",
        "lbl_clipboard":    "Imagen del portapapeles",
        "msg_no_results":   "No se encontraron cuentas.",
        "msg_exported":     "Guardado en:\n{}",
        "msg_added":        "+{} cuenta{} añadida{}.",
        "msg_dupes":        "({} duplicada{} ignorada{})",
        "selector_hint":    "Dibuja un rectángulo sobre el QR  •  ESC para cancelar",
        "n_accounts":       "{} cuenta{}",
        "err_deps_missing": "Faltan dependencias",
        "dlg_export_title": "Guardar — {}",
        "warn_plain":       "⚠ Los archivos exportados contienen tus claves sin cifrar. "
                            "Bórralos tras importarlos.",
    },
    "en": {
        "title":            "Google Auth Extractor",
        "subtitle":         "Export your TOTP accounts to any authenticator",
        "tab_url":          "Paste URL",
        "tab_file":         "QR Image",
        "tab_scan":         "Scan screen",
        "btn_extract":      "Extract accounts →",
        "btn_select_img":   "Select image…",
        "btn_paste_img":    "Paste image",
        "btn_read_qr":      "Read QR & extract →",
        "btn_scan_region":  "📷  Select screen region",
        "btn_clear":        "✕  Clear all",
        "lbl_no_file":      "No file selected",
        "lbl_accounts":     "Accounts found",
        "lbl_export":       "Export to:",
        "scan_info":
            "1.  Show the Google Authenticator QR on screen\n"
            "2.  Press the button  →  the app hides\n"
            "3.  Draw a rectangle around the QR with the mouse\n"
            "4.  Accounts are extracted automatically",
        "scan_minimizing":  "Hiding… select the QR on screen",
        "scan_processing":  "Processing QR…",
        "field_issuer":     "Issuer",
        "field_name":       "Name",
        "field_secret":     "Secret",
        "field_copy":       "Copy",
        "field_copied":     "✓ Copied",
        "no_name":          "Unnamed account",
        "no_accounts_empty":"No accounts yet.",
        "warn_no_file":     "Please select an image first.",
        "warn_no_accounts": "Please extract accounts first.",
        "warn_deps":
            "The QR reader is missing. Start with the launcher (ejecutar.bat /\n"
            "ejecutar.sh) or run:\n  python -m pip install -r requirements.txt",
        "err_no_qr":        "No valid QR code detected in the image.\n"
                            "Make sure the whole QR is visible and sharp.",
        "err_not_migration":"This QR is not a Google Authenticator export\n"
                            "(it must start with otpauth-migration://).",
        "err_bad_url":      "URL must start with otpauth-migration://",
        "err_no_data":      "'data' parameter not found.",
        "err_bad_data":     "The 'data' parameter is damaged or incomplete.\n"
                            "Copy the full URL again.",
        "err_capture":      "Could not capture the screen.\n{}\n\n"
                            "On macOS allow \"Screen Recording\" for the Terminal.\n"
                            "On Linux with Wayland take a screenshot and use \"QR Image\".",
        "err_clipboard":    "There is no image in the clipboard.",
        "lbl_clipboard":    "Image from clipboard",
        "msg_no_results":   "No accounts found.",
        "msg_exported":     "Saved to:\n{}",
        "msg_added":        "+{} account{} added{}.",
        "msg_dupes":        "({} duplicate{} ignored{})",
        "selector_hint":    "Draw a rectangle over the QR code  •  ESC to cancel",
        "n_accounts":       "{} account{}",
        "err_deps_missing": "Missing dependencies",
        "dlg_export_title": "Save — {}",
        "warn_plain":       "⚠ Exported files contain your secrets unencrypted. "
                            "Delete them after importing.",
    },
}


def _system_lang():
    try:
        code = (locale.getlocale()[0] or os.environ.get("LANG", "") or "").lower()
    except Exception:
        code = ""
    return "es" if code.startswith(("es", "spanish")) else "en"


# idioma activo (mutable, compartido globalmente)
_lang = {"current": _system_lang()}

def t(key):
    return STRINGS[_lang["current"]].get(key, key)


# ── Captura de pantalla ────────────────────────────────────────────────────────

def _virtual_screen(root):
    """Rectángulo lógico (x, y, ancho, alto) de todos los monitores y su captura."""
    if MSS_OK:
        factory = getattr(mss, "MSS", None) or mss.mss  # mss ≥10 renombró la clase
        with factory() as sct:
            mon = sct.monitors[0]  # todos los monitores juntos
            raw = sct.grab(mon)
            img = Image.frombytes("RGB", raw.size, raw.bgra, "raw", "BGRX")
            return (mon["left"], mon["top"], mon["width"], mon["height"]), img
    if IS_WIN:
        import ctypes
        gm = ctypes.windll.user32.GetSystemMetrics
        rect = (gm(76), gm(77), gm(78), gm(79))  # SM_[XY]VIRTUALSCREEN, SM_C[XY]VIRTUALSCREEN
        return rect, ImageGrab.grab(all_screens=True)
    rect = (0, 0, root.winfo_screenwidth(), root.winfo_screenheight())
    return rect, ImageGrab.grab()


class RegionSelector(tk.Toplevel):
    OVERLAY_ALPHA = 160
    BORDER_COLOR  = "#4f8ef7"
    BORDER_WIDTH  = 2
    CORNER_LEN    = 14
    CORNER_WIDTH  = 4

    def __init__(self, master, on_capture):
        super().__init__(master)
        self._on_capture = on_capture
        self._start      = None
        self._items      = []

        (vx, vy, vw, vh), self._screen = _virtual_screen(master)
        # En pantallas Retina/HiDPI la captura tiene más píxeles que la ventana
        self._sx = self._screen.width  / vw
        self._sy = self._screen.height / vh
        shown = self._screen.convert("RGB")
        if shown.size != (vw, vh):
            shown = shown.resize((vw, vh), Image.LANCZOS)
        self._bg_orig = shown
        overlay       = Image.new("RGBA", (vw, vh), (0, 0, 0, self.OVERLAY_ALPHA))
        self._bg_dark = Image.alpha_composite(shown.convert("RGBA"), overlay).convert("RGB")

        self.overrideredirect(True)
        self.geometry(f"{vw}x{vh}+{vx}+{vy}")  # "+-100" = 100 px a la izquierda del origen
        self.attributes("-topmost", True)
        self.lift()
        self.focus_force()

        self.canvas = tk.Canvas(self, cursor="crosshair", highlightthickness=0, bd=0,
                                width=vw, height=vh)
        self.canvas.pack(fill="both", expand=True)

        self._tk_bg = ImageTk.PhotoImage(self._bg_dark)
        self.canvas.create_image(0, 0, anchor="nw", image=self._tk_bg)

        # Texto de ayuda centrado en el monitor principal
        cx = -vx + master.winfo_screenwidth() // 2
        cy = -vy + 40
        hint = t("selector_hint")
        self.canvas.create_text(cx+1, cy+1, text=hint, fill="#000000",
            font=("Helvetica", 14, "bold"))
        self.canvas.create_text(cx,   cy,   text=hint, fill="#ffffff",
            font=("Helvetica", 14, "bold"))

        self.canvas.bind("<ButtonPress-1>",   self._on_press)
        self.canvas.bind("<B1-Motion>",       self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Escape>", lambda e: self.destroy())
        self.after(50, self.focus_force)

    def _clear_selection(self):
        for item in self._items: self.canvas.delete(item)
        self._items.clear()

    def _draw_selection(self, x0, y0, x1, y1):
        self._clear_selection()
        left, top     = min(x0,x1), min(y0,y1)
        right, bottom = max(x0,x1), max(y0,y1)
        if right-left < 2 or bottom-top < 2: return

        crop   = self._bg_orig.crop((left, top, right, bottom))
        tk_img = ImageTk.PhotoImage(crop)
        self._sel_img = tk_img
        self._items.append(self.canvas.create_image(left, top, anchor="nw", image=tk_img))
        self._items.append(self.canvas.create_rectangle(
            left, top, right, bottom,
            outline=self.BORDER_COLOR, width=self.BORDER_WIDTH, fill=""))

        cl, cw, cc = self.CORNER_LEN, self.CORNER_WIDTH, self.BORDER_COLOR
        corners = [
            [(left,top,left+cl,top),(left,top,left,top+cl)],
            [(right,top,right-cl,top),(right,top,right,top+cl)],
            [(left,bottom,left+cl,bottom),(left,bottom,left,bottom-cl)],
            [(right,bottom,right-cl,bottom),(right,bottom,right,bottom-cl)],
        ]
        for group in corners:
            for x1c,y1c,x2c,y2c in group:
                self._items.append(self.canvas.create_line(
                    x1c,y1c,x2c,y2c, fill=cc, width=cw, capstyle="round"))

        lx = left + 6
        ly = top - 18 if top > 24 else bottom + 6
        label = f" {right-left} × {bottom-top} "
        self._items.append(self.canvas.create_text(lx+1,ly+1,text=label,anchor="nw",
            fill="#000",font=("Helvetica",11,"bold")))
        self._items.append(self.canvas.create_text(lx,ly,text=label,anchor="nw",
            fill=self.BORDER_COLOR,font=("Helvetica",11,"bold")))

    def _on_press(self, e):
        self._start = (e.x, e.y); self._clear_selection()

    def _on_drag(self, e):
        if self._start: self._draw_selection(self._start[0],self._start[1],e.x,e.y)

    def _on_release(self, e):
        if not self._start: return
        x0,y0 = self._start
        left,top     = min(x0,e.x), min(y0,e.y)
        right,bottom = max(x0,e.x), max(y0,e.y)
        self.destroy()
        if right-left < 10 or bottom-top < 10: return
        box = (int(left*self._sx), int(top*self._sy),
               int(right*self._sx), int(bottom*self._sy))
        self._on_capture(self._screen.crop(box))


# ── Protobuf decoder ───────────────────────────────────────────────────────────
# Formato de Google Authenticator (MigrationPayload):
#   OtpParameters: 1 secret, 2 name, 3 issuer, 4 algorithm, 5 digits, 6 type, 7 counter

_ALGOS  = {0: "SHA1", 1: "SHA1", 2: "SHA256", 3: "SHA512", 4: "MD5"}
_DIGITS = {0: 6, 1: 6, 2: 8}
_TYPES  = {0: "totp", 1: "hotp", 2: "totp"}

def _read_varint(data, pos):
    result, shift = 0, 0
    while True:
        if pos >= len(data):
            raise ValueError(t("err_bad_data"))
        b = data[pos]; pos += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80): break
        shift += 7
    return result, pos

def _iter_fields(data):
    pos = 0
    while pos < len(data):
        tag, pos = _read_varint(data, pos)
        field, wire = tag >> 3, tag & 0x7
        if wire == 0:
            val, pos = _read_varint(data, pos)
        elif wire == 2:
            length, pos = _read_varint(data, pos)
            if pos + length > len(data):
                raise ValueError(t("err_bad_data"))
            val = data[pos:pos+length]; pos += length
        elif wire == 1:
            val = data[pos:pos+8]; pos += 8
        elif wire == 5:
            val = data[pos:pos+4]; pos += 4
        else:
            raise ValueError(t("err_bad_data"))
        yield field, val

def _parse_otp_parameters(data):
    fields = dict(_iter_fields(data))
    if not isinstance(fields.get(1), bytes) or not fields[1]:
        return None
    dec = lambda f: fields[f].decode("utf-8", errors="replace") if isinstance(fields.get(f), bytes) else ""
    return {
        "secret":  base64.b32encode(fields[1]).decode().rstrip("="),
        "name":    dec(2),
        "issuer":  dec(3),
        "algo":    _ALGOS.get(fields.get(4, 0), "SHA1"),
        "digits":  _DIGITS.get(fields.get(5, 0), 6),
        "type":    _TYPES.get(fields.get(6, 0), "totp"),
        "counter": fields.get(7, 0) if isinstance(fields.get(7, 0), int) else 0,
    }

def _parse_protobuf(data):
    accounts = []
    for field, val in _iter_fields(data):
        if field == 1 and isinstance(val, bytes):
            acc = _parse_otp_parameters(val)
            if acc: accounts.append(acc)
    return accounts

def decode_migration_url(url):
    url = "".join(url.split())  # quita saltos de línea y espacios pegados
    if not url.lower().startswith("otpauth-migration://"):
        raise ValueError(t("err_bad_url"))
    query = urllib.parse.urlparse(url).query
    # parse_qs convierte '+' en espacio; '+' es válido en base64 si no viene codificado
    params = urllib.parse.parse_qs(query.replace("+", "%2B"))
    if "data" not in params or not params["data"][0]:
        raise ValueError(t("err_no_data"))
    b64 = params["data"][0].replace("-", "+").replace("_", "/")
    try:
        decoded = base64.b64decode(b64 + "=" * ((4 - len(b64) % 4) % 4), validate=True)
    except Exception:
        raise ValueError(t("err_bad_data"))
    return _parse_protobuf(decoded)


# ── Lectura de QR ──────────────────────────────────────────────────────────────

def _cv2_variants(img):
    """Distintas versiones de la imagen para que OpenCV encuentre el QR."""
    gray = np.array(img.convert("L"))
    yield gray
    h, w = gray.shape
    if max(h, w) < 1200:  # QR pequeños: ampliar ayuda mucho
        yield cv2.resize(gray, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    _, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    yield bw
    yield 255 - gray  # QR en modo oscuro (claro sobre fondo negro)

def _qr_decode_cv2(img):
    found = []
    detectors = [cv2.QRCodeDetector()]
    if hasattr(cv2, "QRCodeDetectorAruco"):
        detectors.append(cv2.QRCodeDetectorAruco())
    for arr in _cv2_variants(img):
        for det in detectors:
            try:
                ok, texts, _, _ = det.detectAndDecodeMulti(arr)
                if ok:
                    found += [s for s in texts if s]
            except Exception:
                pass
            if not found:
                try:
                    s, _, _ = det.detectAndDecode(arr)
                    if s: found.append(s)
                except Exception:
                    pass
            if found:
                return found
    return found

def _qr_decode_zbar(img):
    try:
        return [c.data.decode("utf-8", "replace") for c in zbar_decode(img.convert("RGB"))]
    except Exception:
        return []

def decode_from_pil(img):
    if not QR_OK:
        raise RuntimeError(t("warn_deps"))
    texts = (_qr_decode_cv2(img) if CV2_OK else []) or (_qr_decode_zbar(img) if ZBAR_OK else [])
    if not texts:
        raise ValueError(t("err_no_qr"))
    urls = [s for s in dict.fromkeys(texts) if s.strip().lower().startswith("otpauth-migration://")]
    if not urls:
        raise ValueError(t("err_not_migration"))
    accounts = []
    for u in urls:
        accounts += decode_migration_url(u)
    return accounts

def decode_qr_file(path):
    if not PIL_OK: raise RuntimeError(t("warn_deps"))
    with Image.open(path) as img:
        img.load()
        return decode_from_pil(img)

def decode_qr_any(source):
    return decode_qr_file(source) if isinstance(source, str) else decode_from_pil(source)


# ── Exportadores ───────────────────────────────────────────────────────────────

def _otpauth_uri(a):
    label = urllib.parse.quote(a["name"] or a["issuer"] or "account")
    q = {"secret": a["secret"]}
    if a["issuer"]: q["issuer"] = a["issuer"]
    if a["algo"] != "SHA1": q["algorithm"] = a["algo"]
    if a["digits"] != 6: q["digits"] = a["digits"]
    if a["type"] == "hotp": q["counter"] = a["counter"]
    else: q["period"] = 30
    return f"otpauth://{a['type']}/{label}?{urllib.parse.urlencode(q, quote_via=urllib.parse.quote)}"

def export_txt(accounts, path):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(_otpauth_uri(a) for a in accounts) + "\n")

def export_aegis(accounts, path):
    entries = []
    for a in accounts:
        info = {"secret": a["secret"], "algo": a["algo"], "digits": a["digits"]}
        if a["type"] == "hotp": info["counter"] = a["counter"]
        else: info["period"] = 30
        entries.append({"type": a["type"], "uuid": str(uuid.uuid4()), "name": a["name"],
                        "issuer": a["issuer"], "note": "", "favorite": False,
                        "icon": None, "info": info})
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"version": 1, "header": {"slots": None, "params": None},
                   "db": {"version": 2, "entries": entries}},
                  f, ensure_ascii=False, indent=2)

def export_2fas(accounts, path):
    services = []
    for i, a in enumerate(accounts):
        otp = {"label": a["name"], "account": a["name"], "issuer": a["issuer"],
               "digits": a["digits"], "algorithm": a["algo"],
               "tokenType": a["type"].upper(), "source": "Link"}
        if a["type"] == "hotp": otp["counter"] = a["counter"]
        else: otp["period"] = 30
        services.append({"secret": a["secret"], "name": a["issuer"] or a["name"],
                         "updatedAt": 0, "otp": otp, "order": {"position": i},
                         "icon": {"selected": "Label",
                                  "label": {"text": (a["issuer"] or a["name"] or "?")[:2].upper(),
                                            "backgroundColor": "Default"}}})
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"services": services, "groups": [], "updatedAt": 0, "schemaVersion": 4,
                   "appVersionCode": 5000000, "appVersionName": "5.0.0"},
                  f, ensure_ascii=False, indent=2)

def export_csv(accounts, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["issuer","name","secret","type","algorithm",
                                          "digits","period","counter","totp_uri"])
        w.writeheader()
        for a in accounts:
            w.writerow({"issuer": a["issuer"], "name": a["name"], "secret": a["secret"],
                        "type": a["type"].upper(), "algorithm": a["algo"],
                        "digits": a["digits"],
                        "period": 30 if a["type"] == "totp" else "",
                        "counter": a["counter"] if a["type"] == "hotp" else "",
                        "totp_uri": _otpauth_uri(a)})

EXPORTERS = [
    {"label":"TXT",   "ext":".txt",  "fn":export_txt,   "color":ACCENT,  "default":"ente_auth_import.txt", "ft":[("TXT","*.txt")]},
    {"label":"Aegis", "ext":".json", "fn":export_aegis, "color":SUCCESS, "default":"aegis_import.json",    "ft":[("JSON","*.json")]},
    {"label":"2FAS",  "ext":".2fas", "fn":export_2fas,  "color":WARN,    "default":"2fas_import.2fas",     "ft":[("2FAS","*.2fas"),("JSON","*.json")]},
    {"label":"CSV",   "ext":".csv",  "fn":export_csv,   "color":ACCENT2, "default":"totp_import.csv",      "ft":[("CSV","*.csv")]},
]


# ── Tarjeta de cuenta ──────────────────────────────────────────────────────────

class AccountCard(ctk.CTkFrame):
    def __init__(self, master, account: dict, index: int, **kw):
        super().__init__(master, fg_color=CARD2, corner_radius=10,
                         border_width=1, border_color=BORDER, **kw)
        self._account = account
        self._build(index)

    def _build(self, index):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=14, pady=(10,6))
        ctk.CTkLabel(header, text=f" {index} ",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=CARD, corner_radius=5,
            text_color=MUTED, width=26, height=20).pack(side="left", padx=(0,8))
        title = self._account["name"] or self._account["issuer"] or t("no_name")
        ctk.CTkLabel(header, text=title,
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=TEXT, anchor="w").pack(side="left", fill="x", expand=True)
        a = self._account
        if a["type"] != "totp" or a["digits"] != 6 or a["algo"] != "SHA1":
            ctk.CTkLabel(header, text=f"{a['type'].upper()} · {a['digits']} · {a['algo']}",
                font=ctk.CTkFont(size=10), text_color=WARN).pack(side="right")

        tk.Frame(self, bg=BORDER, height=1).pack(fill="x", padx=14, pady=(0,8))

        fields = [
            (t("field_issuer"), "issuer", "#5b8dee", False),
            (t("field_name"),   "name",   "#7c5cbf", False),
            (t("field_secret"), "secret", "#2ecc71", True),
        ]
        for label, key, color, mono in fields:
            self._field_row(label, self._account.get(key,"") or "—", color, mono)

        ctk.CTkFrame(self, fg_color="transparent", height=6).pack()

    def _field_row(self, label, value, color, mono):
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=2)
        ctk.CTkLabel(row, text=label,
            font=ctk.CTkFont(size=11), text_color=MUTED,
            width=52, anchor="w").pack(side="left")
        display = value if len(value) <= 38 else value[:35]+"…"
        ctk.CTkLabel(row, text=display,
            font=ctk.CTkFont(family=MONO if mono else None, size=12),
            text_color=TEXT, anchor="w").pack(side="left", fill="x", expand=True)
        btn = ctk.CTkButton(row, text=t("field_copy"),
            width=62, height=24, corner_radius=6,
            fg_color=CARD, hover_color=color,
            text_color=MUTED, border_width=1, border_color=BORDER,
            font=ctk.CTkFont(size=11))
        btn.configure(command=lambda v=value, b=btn, c=color: self._copy(v, b, c))
        btn.pack(side="right")

    def _copy(self, value, btn, color):
        self.clipboard_clear(); self.clipboard_append(value); self.update()
        btn.configure(text=t("field_copied"), fg_color=color, text_color="#fff")
        self.after(1200, lambda: btn.winfo_exists() and btn.configure(
            text=t("field_copy"), fg_color=CARD, text_color=MUTED))


class AccountsPanel(ctk.CTkScrollableFrame):
    def __init__(self, master, **kw):
        super().__init__(master, fg_color=BG, **kw)
        self._cards = []

    def clear(self):
        for c in self._cards: c.destroy()
        self._cards.clear()

    def set_accounts(self, accounts):
        self.clear()
        if not accounts:
            lbl = ctk.CTkLabel(self, text=t("no_accounts_empty"),
                text_color=MUTED, font=ctk.CTkFont(size=12))
            lbl.pack(pady=20)
            self._cards.append(lbl)
            return
        for i, acc in enumerate(accounts, 1):
            card = AccountCard(self, acc, i)
            card.pack(fill="x", pady=(0,8), padx=2)
            self._cards.append(card)


# ── App ────────────────────────────────────────────────────────────────────────

class App(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=BG)
        self.title("Google Auth Extractor")
        self.resizable(True, True)
        self.minsize(560, 560)
        self._accounts   = []
        self._qr_source  = None   # ruta (str) o imagen PIL del portapapeles
        self._active_tab = "url"
        self._body_frame = None
        self._build()
        self._center(680, 720)

    def _center(self, w, h):
        self.update_idletasks()
        x = max(0, (self.winfo_screenwidth()  - w) // 2)
        y = max(0, (self.winfo_screenheight() - h) // 2)
        self.geometry(f"{w}x{h}+{x}+{y}")

    def _darken(self, hex_color, f=0.72):
        c = hex_color.lstrip("#")
        r,g,b = int(c[0:2],16),int(c[2:4],16),int(c[4:6],16)
        return "#{:02x}{:02x}{:02x}".format(int(r*f),int(g*f),int(b*f))

    def _lang_label(self):
        return "🌐  EN" if _lang["current"] == "es" else "🌐  ES"

    # ── Cambio de idioma ──────────────────────────────────────────────────────
    def _toggle_lang(self):
        _lang["current"] = "en" if _lang["current"] == "es" else "es"
        self._hdr_subtitle.configure(text=t("subtitle"))
        self._lang_btn.configure(text=self._lang_label())
        url_text = self.txt_url.get("1.0", "end").strip()
        if self._body_frame:
            self._body_frame.destroy()
        self._build_body(self._active_tab)
        self.txt_url.delete("1.0", "end"); self.txt_url.insert("1.0", url_text)
        self._show_source()
        self.accounts_panel.set_accounts(self._accounts)
        self._refresh_count()

    # ── Layout ────────────────────────────────────────────────────────────────
    def _build(self):
        hdr = ctk.CTkFrame(self, fg_color=SURFACE, corner_radius=0)
        hdr.pack(fill="x")
        ctk.CTkLabel(hdr, text=t("title"),
            font=ctk.CTkFont(size=17, weight="bold"), text_color=TEXT
        ).pack(side="left", padx=18, pady=13)
        self._hdr_subtitle = ctk.CTkLabel(hdr, text=t("subtitle"),
            font=ctk.CTkFont(size=11), text_color=MUTED)
        self._hdr_subtitle.pack(side="left")
        self._lang_btn = ctk.CTkButton(hdr,
            text=self._lang_label(),
            width=68, height=26, corner_radius=7,
            fg_color=CARD, text_color=MUTED,
            border_width=1, border_color=BORDER,
            hover_color=BORDER, font=ctk.CTkFont(size=11),
            command=self._toggle_lang)
        self._lang_btn.pack(side="right", padx=14)
        self._build_body("url")

    def _build_body(self, active_tab="url"):
        self._body_frame = ctk.CTkFrame(self, fg_color=BG)
        self._body_frame.pack(fill="both", expand=True, padx=14, pady=10)
        body = self._body_frame

        # ── Input card ────────────────────────────────────────────────────────
        ic = ctk.CTkFrame(body, fg_color=SURFACE, corner_radius=12)
        ic.pack(fill="x", pady=(0,8))

        tabs = ctk.CTkFrame(ic, fg_color="transparent")
        tabs.pack(fill="x", padx=14, pady=(12,8))

        def tab_btn(key, width):
            b = ctk.CTkButton(tabs, text=t("tab_" + key),
                width=width, height=28, corner_radius=7,
                fg_color=CARD, text_color=MUTED, hover_color=BORDER,
                font=ctk.CTkFont(size=12),
                command=lambda: self._switch(key))
            b.pack(side="left", padx=(0,6))
            return b
        self._btn_url  = tab_btn("url", 100)
        self._btn_file = tab_btn("file", 100)
        self._btn_scan = tab_btn("scan", 140)

        # ── Panel URL ─────────────────────────────────────────────────────────
        self._p_url = ctk.CTkFrame(ic, fg_color="transparent")

        self.txt_url = ctk.CTkTextbox(self._p_url, height=65,
            fg_color=CARD, text_color=TEXT,
            font=ctk.CTkFont(family=MONO, size=11),
            border_width=1, border_color=BORDER, corner_radius=8)
        self.txt_url.pack(fill="x", pady=(0,8))
        self.txt_url.insert("1.0", "otpauth-migration://offline?data=")

        ctk.CTkButton(self._p_url, text=t("btn_extract"),
            height=32, corner_radius=8, width=170,
            fg_color=ACCENT, hover_color=self._darken(ACCENT),
            text_color="#fff", font=ctk.CTkFont(size=12, weight="bold"),
            command=self._process_url).pack(anchor="w")

        # ── Panel archivo QR ──────────────────────────────────────────────────
        self._p_file = ctk.CTkFrame(ic, fg_color="transparent")

        if not QR_OK:
            ctk.CTkLabel(self._p_file, text="⚠  " + t("warn_deps"), justify="left",
                text_color=WARN, font=ctk.CTkFont(size=11)).pack(anchor="w", pady=(0,4))

        self.lbl_file = ctk.CTkLabel(self._p_file,
            text=t("lbl_no_file"), text_color=MUTED, font=ctk.CTkFont(size=11))
        self.lbl_file.pack(anchor="w", pady=(0,6))

        fr = ctk.CTkFrame(self._p_file, fg_color="transparent")
        fr.pack(anchor="w", pady=(0,12))
        ctk.CTkButton(fr, text=t("btn_select_img"),
            width=150, height=32, corner_radius=8,
            fg_color=CARD, text_color=TEXT,
            border_width=1, border_color=BORDER, hover_color=BORDER,
            command=self._pick_image).pack(side="left", padx=(0,8))
        ctk.CTkButton(fr, text=t("btn_paste_img"),
            width=110, height=32, corner_radius=8,
            fg_color=CARD, text_color=TEXT,
            border_width=1, border_color=BORDER, hover_color=BORDER,
            command=self._paste_image).pack(side="left", padx=(0,8))
        ctk.CTkButton(fr, text=t("btn_read_qr"),
            width=165, height=32, corner_radius=8,
            fg_color=ACCENT, hover_color=self._darken(ACCENT),
            text_color="#fff", font=ctk.CTkFont(size=12, weight="bold"),
            command=self._process_qr_file).pack(side="left")

        # ── Panel escanear pantalla ────────────────────────────────────────────
        self._p_scan = ctk.CTkFrame(ic, fg_color="transparent")

        if not QR_OK:
            ctk.CTkLabel(self._p_scan, text="⚠  " + t("warn_deps"), justify="left",
                text_color=DANGER, font=ctk.CTkFont(size=11)).pack(anchor="w", pady=(0,6))

        info_box = ctk.CTkFrame(self._p_scan, fg_color=CARD, corner_radius=8)
        info_box.pack(fill="x", pady=(0,8))
        ctk.CTkLabel(info_box, text=t("scan_info"),
            text_color=MUTED, font=ctk.CTkFont(size=11),
            justify="left").pack(padx=12, pady=10)

        ctk.CTkButton(self._p_scan, text=t("btn_scan_region"),
            height=36, corner_radius=8, width=250,
            fg_color=ACCENT2, hover_color=self._darken(ACCENT2),
            text_color="#fff", font=ctk.CTkFont(size=13, weight="bold"),
            command=self._start_region_scan).pack(anchor="w", pady=(0,12))

        # Estado común a las tres pestañas
        self.lbl_status = ctk.CTkLabel(ic, text="", justify="left",
            text_color=MUTED, font=ctk.CTkFont(size=11))

        # ── Panel de cuentas ──────────────────────────────────────────────────
        res_hdr = ctk.CTkFrame(body, fg_color="transparent")
        res_hdr.pack(fill="x", pady=(0,6))
        ctk.CTkLabel(res_hdr, text=t("lbl_accounts"),
            font=ctk.CTkFont(size=13, weight="bold"), text_color=TEXT).pack(side="left")
        self.lbl_count = ctk.CTkLabel(res_hdr, text="",
            font=ctk.CTkFont(size=11), text_color=MUTED)
        self.lbl_count.pack(side="left", padx=8)
        ctk.CTkButton(res_hdr, text=t("btn_clear"),
            width=105, height=24, corner_radius=6,
            fg_color="transparent", hover_color=DANGER,
            text_color=MUTED, border_width=1, border_color=BORDER,
            font=ctk.CTkFont(size=11),
            command=self._clear_accounts).pack(side="right")

        self.accounts_panel = AccountsPanel(body, height=240)
        self.accounts_panel.pack(fill="both", expand=True, pady=(0,8))

        # ── Exportar ──────────────────────────────────────────────────────────
        ec = ctk.CTkFrame(body, fg_color=SURFACE, corner_radius=12)
        ec.pack(fill="x")
        el = ctk.CTkFrame(ec, fg_color="transparent")
        el.pack(fill="x", padx=14, pady=(10,4))
        ctk.CTkLabel(el, text=t("lbl_export"),
            font=ctk.CTkFont(size=12, weight="bold"), text_color=TEXT
        ).pack(side="left", padx=(0,10))
        for cfg in EXPORTERS:
            ctk.CTkButton(el,
                text=f"↓  {cfg['label']}",
                width=105, height=30, corner_radius=8,
                fg_color=cfg["color"], hover_color=self._darken(cfg["color"]),
                text_color="#fff", font=ctk.CTkFont(size=11, weight="bold"),
                command=lambda c=cfg: self._export(c)
            ).pack(side="left", padx=(0,6))
        ctk.CTkLabel(ec, text=t("warn_plain"), text_color=MUTED,
            font=ctk.CTkFont(size=10), wraplength=600, justify="left"
        ).pack(anchor="w", padx=14, pady=(0,8))

        self._switch(active_tab)

    # ── Tabs ──────────────────────────────────────────────────────────────────
    def _switch(self, tab):
        self._active_tab = tab
        for p in (self._p_url, self._p_file, self._p_scan, self.lbl_status):
            p.pack_forget()
        for btn, key in [(self._btn_url,"url"),(self._btn_file,"file"),(self._btn_scan,"scan")]:
            active = key == tab
            btn.configure(
                fg_color=ACCENT if active else CARD,
                text_color="#fff" if active else (MUTED if QR_OK or key == "url" else DANGER),
                font=ctk.CTkFont(size=12, weight="bold" if active else "normal"))
        panel = {"url":self._p_url, "file":self._p_file, "scan":self._p_scan}[tab]
        panel.pack(fill="x", padx=14, pady=(0,4))
        self.lbl_status.pack(anchor="w", padx=14, pady=(0,10))

    def _status(self, text, color=MUTED):
        self.lbl_status.configure(text=text, text_color=color)

    # ── Escaneo de pantalla ────────────────────────────────────────────────────
    def _start_region_scan(self):
        if not QR_OK:
            messagebox.showerror(t("err_deps_missing"), t("warn_deps")); return
        self._status(t("scan_minimizing"))
        self.withdraw()
        self.after(450, self._launch_selector)  # deja que la ventana desaparezca

    def _launch_selector(self):
        captured = []
        try:
            sel = RegionSelector(self, captured.append)
            sel.wait_window()
        except Exception as e:
            self.deiconify()
            self._status("")
            messagebox.showerror("Error", t("err_capture").format(e)); return
        self.deiconify(); self.lift(); self.focus_force()
        if captured:
            self._status(t("scan_processing"))
            self._run(decode_from_pil, captured[0])
        else:
            self._status("")

    # ── Acciones ──────────────────────────────────────────────────────────────
    def _show_source(self):
        src = self._qr_source
        if src is None:
            self.lbl_file.configure(text=t("lbl_no_file"), text_color=MUTED)
        elif isinstance(src, str):
            self.lbl_file.configure(text=src if len(src)<60 else "…"+src[-57:], text_color=TEXT)
        else:
            self.lbl_file.configure(text=f"{t('lbl_clipboard')} ({src.width}×{src.height})",
                                    text_color=TEXT)

    def _pick_image(self):
        path = filedialog.askopenfilename(
            title=t("btn_select_img"),
            filetypes=[("Images","*.png *.jpg *.jpeg *.bmp *.webp *.gif"),("All","*.*")])
        if path:
            self._qr_source = path
            self._show_source()
            self._process_qr_file()

    def _paste_image(self):
        if not PIL_OK:
            messagebox.showerror(t("err_deps_missing"), t("warn_deps")); return
        try:
            clip = ImageGrab.grabclipboard()
        except Exception:
            clip = None
        if isinstance(clip, list):  # se copió un archivo en el explorador
            clip = next((p for p in clip if os.path.isfile(p)), None)
        if clip is None:
            messagebox.showwarning("", t("err_clipboard")); return
        self._qr_source = clip
        self._show_source()
        self._process_qr_file()

    def _process_url(self):
        self._run(decode_migration_url, self.txt_url.get("1.0","end"))

    def _process_qr_file(self):
        if self._qr_source is None:
            messagebox.showwarning("", t("warn_no_file")); return
        if not QR_OK:
            messagebox.showerror(t("err_deps_missing"), t("warn_deps")); return
        self._status(t("scan_processing"))
        self._run(decode_qr_any, self._qr_source)

    def _run(self, fn, arg):
        def task():
            try:
                res = fn(arg)
                self.after(0, self._show_results, res)
            except Exception as e:
                msg = str(e)
                self.after(0, lambda: (self._status("✗ " + msg.split("\n")[0], DANGER),
                                       messagebox.showerror("Error", msg)))
        threading.Thread(target=task, daemon=True).start()

    def _show_results(self, accounts):
        if not accounts:
            self._status("")
            messagebox.showinfo("", t("msg_no_results")); return
        existing = {(a["secret"], a["name"], a["issuer"]) for a in self._accounts}
        new_accs = []
        for a in accounts:
            key = (a["secret"], a["name"], a["issuer"])
            if key not in existing:
                existing.add(key); new_accs.append(a)
        dupes = len(accounts) - len(new_accs)
        self._accounts.extend(new_accs)
        self.accounts_panel.set_accounts(self._accounts)
        self._refresh_count()
        n   = len(new_accs)
        s   = "s" if n != 1 else ""
        msg = t("msg_added").format(n, s, s)
        if dupes:
            ds = "s" if dupes != 1 else ""
            msg += "  " + t("msg_dupes").format(dupes, ds, ds)
        self._status(msg, SUCCESS)

    def _clear_accounts(self):
        if not self._accounts: return
        self._accounts.clear()
        self.accounts_panel.set_accounts([])
        self._refresh_count()
        self._status("")

    def _refresh_count(self):
        n = len(self._accounts)
        s = "s" if n != 1 else ""
        self.lbl_count.configure(
            text=t("n_accounts").format(n, s) if n else "",
            text_color=SUCCESS if n else MUTED)

    def _export(self, cfg):
        if not self._accounts:
            messagebox.showwarning("", t("warn_no_accounts")); return
        path = filedialog.asksaveasfilename(
            title=t("dlg_export_title").format(cfg["label"]),
            defaultextension=cfg["ext"], filetypes=cfg["ft"],
            initialfile=cfg["default"])
        if not path: return
        try:
            cfg["fn"](self._accounts, path)
            messagebox.showinfo("", t("msg_exported").format(path))
        except Exception as e:
            messagebox.showerror("Error", str(e))


if __name__ == "__main__":
    App().mainloop()
