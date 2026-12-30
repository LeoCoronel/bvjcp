"""Vuelve a crear el PDF del proyecto a partir de index.html (logo, plano y montos).
Uso:  python generar_pdf.py   (necesita Microsoft Edge o Google Chrome)"""
import os, re, shutil, subprocess, sys, tempfile, pathlib

aqui = pathlib.Path(__file__).resolve().parent
html = (aqui / "index.html").read_text(encoding="utf-8")
salida = aqui / "proyecto-centro-de-entrenamiento.pdf"

logo = re.search(r'<img class="escudo" src="([^"]+)"', html).group(1)
plano = re.search(r'<svg viewBox="0 0 360 190".*?</svg>', html, re.S).group(0)
config = re.search(r'const CONFIG = \{.*?\n\};', html, re.S).group(0)
rubros = [(n, int(m), d == "true") for n, m, d in re.findall(
    r'nombre: "([^"]+)",\s*monto: (\d+)(?:, donado: (true|false))?', config)]
wsp = re.sub(r"\D", "", re.search(r'whatsapp: "([^"]*)"', config).group(1))
linea_wsp = f'<p>WhatsApp: <a href="https://wa.me/{wsp}">+{wsp}</a></p>' if wsp else ""
usd = lambda n: "USD " + f"{n:,}".replace(",", ".")
filas = "".join(f"<tr><td>{n}</td><td>{'Donado' if d else usd(m)}</td></tr>" for n, m, d in rubros)
meta = sum(m for _, m, d in rubros if not d)

doc = f"""<!DOCTYPE html><html lang="es-AR"><head><meta charset="utf-8">
<title>Centro de entrenamiento - Bomberos Voluntarios de José C. Paz</title><style>
@page{{size:A4;margin:18mm}}
*{{box-sizing:border-box}}
body{{font:11pt/1.5 Arial,sans-serif;color:#1a1a1c;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}}
header{{display:flex;gap:14px;align-items:center;border-bottom:4px solid #d42820;padding-bottom:12px}}
header img{{width:64px;height:64px}}
h1{{font-size:24pt;line-height:1.1;margin:22px 0 8px}}
h2{{font-size:14pt;margin:20px 0 6px;break-after:avoid}}
p{{margin:0 0 8px}}
svg{{display:block;width:100%;max-width:150mm;margin:8px auto;border:1px solid #1f4e79;background:#f4f8fb;break-inside:avoid}}
table{{width:100%;border-collapse:collapse;break-inside:avoid}}
td{{padding:6px 0;border-bottom:1px solid #ccc}} td+td{{text-align:right}}
tr:last-child td{{border-top:2px solid #1a1a1c;border-bottom:0;font-weight:bold}}
ul{{margin:0;padding-left:18px}}
section{{break-inside:avoid}}
</style></head><body>
<header><img src="{logo}" alt=""><div><strong>Bomberos Voluntarios de José C. Paz</strong><br>Cuartel 234, Buenos Aires</div></header>
<h1>Centro de entrenamiento</h1>
<p>Queremos armarlo a partir de un contenedor marítimo, dentro del predio del cuartel central, para distintas actividades.</p>
<p><strong>Proyecto avalado por la jefatura del cuartel.</strong></p>
<section><h2>Hoy entrenamos donde podemos</h2>
<p>Para practicar una búsqueda, movemos las camas del dormitorio del cuartel. Otras veces usamos la casa donde guardamos los materiales. Nos arreglamos con lo que hay, pero el espacio es limitado e incómodo. Queremos un lugar pensado para entrenar.</p></section>
<section><h2>Entre otras cosas, vamos a practicar</h2><ul>
<li>Buscar a una persona en un lugar lleno de humo</li>
<li>Moverse y rescatar en espacios reducidos</li>
<li>Rescatar a un compañero atrapado</li></ul></section>
<section><h2>Plano ilustrativo</h2>{plano}<p>No es el diseño final.</p></section>
<section><h2>Dos etapas</h2>
<p><strong>Etapa 1: búsqueda y rescate</strong>, con humo de entrenamiento y paredes móviles. Es lo que financia esta campaña.</p>
<p><strong>Etapa 2: fuego real.</strong> Más adelante, con su propio diseño, presupuesto y permisos. No entra en esta meta.</p></section>
<section><h2>Presupuesto de la primera etapa</h2>
<table>{filas}<tr><td>Meta total</td><td>{usd(meta)}</td></tr></table>
<p style="margin-top:8px">Si una empresa dona el contenedor, bajamos la meta.</p></section>
<section><h2>Cómo ayudar</h2>
<p>Con plata, con un contenedor, con materiales o con trabajo.</p>
{linea_wsp}
<p>Instagram: <a href="https://www.instagram.com/bomberos.josecpaz/">@bomberos.josecpaz</a></p></section>
</body></html>"""

def navegador():
    for n in ("msedge", "chrome", "chromium"):
        if shutil.which(n):
            return shutil.which(n)
    for base in (os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)")):
        for ruta in (r"Google\Chrome\Application\chrome.exe", r"Microsoft\Edge\Application\msedge.exe"):
            if base and os.path.exists(os.path.join(base, ruta)):
                return os.path.join(base, ruta)
    sys.exit("No encontré Chrome ni Edge.")

with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    fuente = pathlib.Path(tmp) / "proyecto.html"
    fuente.write_text(doc, encoding="utf-8")
    subprocess.run([navegador(), "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={tmp}/perfil", f"--print-to-pdf={salida}", fuente.as_uri()],
                   check=True, timeout=90, capture_output=True)
print("Creado:", salida.name, salida.stat().st_size // 1024, "KB")
