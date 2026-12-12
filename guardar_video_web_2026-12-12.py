#!/usr/bin/env python3
"""Vídeo nuevo de Cristina en la web (12/12/2026).

Se ejecuta en la carpeta de la web (~/proyectos-ia/web) con estos 4 archivos
movidos antes a esa misma carpeta:
  demo-cristina-2026-12-12.mp4           (horizontal)
  demo-cristina-vertical-2026-12-12.mp4  (vertical, para móviles)
  portada-2026-12-12.jpg
  portada-vertical-2026-12-12.jpg

Qué hace:
  - Los pone en video/ con los nombres de siempre (demo-cristina.mp4,
    portada.jpg) + los verticales nuevos. La dirección del QR
    (elagenteinteligente.com/video/) NO cambia.
  - En el móvil en vertical, la página del QR y la portada enseñan el vídeo
    vertical; en ordenador, el horizontal.
  - ?v=2 -> ?v=3 para que nadie vea el vídeo viejo guardado en caché.
  - Textos: "36 segundos" -> "un minuto", y la descripción nueva.

Se puede ejecutar dos veces sin romper nada. Si algo no cuadra, para con "PARA: ...".
"""
import hashlib, os, sys

def para(msg):
    print("PARA: " + msg)
    sys.exit(1)

if not (os.path.isfile("index.html") and os.path.isfile("video/index.html")):
    para("ejecútalo dentro de la carpeta de la web (cd ~/proyectos-ia/web)")

# ---------- 1. archivos de vídeo y portadas ----------
MEDIA = [
    # (archivo descargado, destino, inicio del sha256)
    ("demo-cristina-2026-12-12.mp4", "video/demo-cristina.mp4", "cf6bdbbd807627bb"),
    ("demo-cristina-vertical-2026-12-12.mp4", "video/demo-cristina-vertical.mp4", "9b5ad3221da1d2a6"),
    ("portada-2026-12-12.jpg", "video/portada.jpg", None),
    ("portada-vertical-2026-12-12.jpg", "video/portada-vertical.jpg", None),
]

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()

MEDIA_SHA = {
    "portada-2026-12-12.jpg": "cba27d493cdf9208",
    "portada-vertical-2026-12-12.jpg": "02e229b0589656af",
}

plan = []
for src, dst, pref in MEDIA:
    pref = pref or MEDIA_SHA[src]
    dst_ok = os.path.isfile(dst) and sha(dst).startswith(pref)
    if dst_ok:
        print("ya estaba: " + dst)
        continue
    if not os.path.isfile(src):
        para("falta %s en esta carpeta (muévelo desde Descargas)" % src)
    if not sha(src).startswith(pref):
        para("%s no es el archivo que te mandé (descárgalo otra vez)" % src)
    plan.append((src, dst))

# ---------- 2. cambios en las páginas ----------
def cambios(ruta, pares):
    with open(ruta, "rb") as f:
        txt = f.read().decode("utf-8")
    nuevo = txt
    for viejo, bueno in pares:
        if bueno in nuevo:
            continue
        if nuevo.count(viejo) != 1:
            para("%s: no encuentro (o está repetido) este trozo:\n  %s" % (ruta, viejo[:90]))
        nuevo = nuevo.replace(viejo, bueno)
    return txt, nuevo

JS = ('<script>(function(){var v=document.getElementById("vid-cristina");'
      'if(!v||!window.matchMedia||!matchMedia("(max-width:760px) and (orientation:portrait)").matches)return;'
      'v.poster=v.getAttribute("data-poster-v");v.querySelector("source").src=v.getAttribute("data-src-v");'
      'v.className+=" vert";v.load();})();</script>')

P_QR = [
    ('<title>Cristina en 36 segundos · El Agente Inteligente</title>',
     '<title>Cristina en un minuto · El Agente Inteligente</title>'),
    ('content="Vídeo de 36 segundos: Cristina, la recepcionista con inteligencia artificial para peluquerías, da una cita por WhatsApp y la apunta en el calendario del salón.">',
     'content="Vídeo de un minuto: Cristina, la asistente virtual con inteligencia artificial para peluquerías, contesta el teléfono y el WhatsApp, da citas en el calendario del salón y envía los recordatorios.">'),
    ('<meta property="og:title" content="Cristina en 36 segundos">',
     '<meta property="og:title" content="Cristina en un minuto">'),
    ('content="Mira cómo Cristina atiende el WhatsApp de una peluquería y da la cita en su calendario.">',
     'content="Mira cómo Cristina atiende el teléfono y el WhatsApp de una peluquería y da la cita en su calendario.">'),
    ('content="https://elagenteinteligente.com/video/portada.jpg">',
     'content="https://elagenteinteligente.com/video/portada.jpg?v=3">'),
    ('video{display:block;width:100%;height:auto;aspect-ratio:16/9;background:#000}',
     'video{display:block;width:100%;height:auto;aspect-ratio:16/9;background:#000}\n'
     'video.vert{aspect-ratio:9/16;width:auto;max-width:100%;max-height:84svh;margin:0 auto}'),
    ('<video controls playsinline preload="metadata" poster="portada.jpg" aria-label="Vídeo de 36 segundos: Cristina dando una cita por WhatsApp">\n'
     '        <source src="demo-cristina.mp4?v=2" type="video/mp4">\n'
     '        Tu navegador no puede reproducir el vídeo. <a href="demo-cristina.mp4?v=2">Descárgalo aquí</a>.\n'
     '      </video>',
     '<video id="vid-cristina" controls playsinline preload="metadata" poster="portada.jpg?v=3" data-poster-v="portada-vertical.jpg?v=3" data-src-v="demo-cristina-vertical.mp4?v=3" aria-label="Vídeo de un minuto: Cristina atendiendo una llamada y dando una cita por WhatsApp">\n'
     '        <source src="demo-cristina.mp4?v=3" type="video/mp4">\n'
     '        Tu navegador no puede reproducir el vídeo. <a href="demo-cristina.mp4?v=3">Descárgalo aquí</a>.\n'
     '      </video>\n'
     '      ' + JS),
]

P_HOME = [
    ('.marco video{display:block;width:100%;height:auto;aspect-ratio:16/9;border-radius:12px;background:#000}',
     '.marco video{display:block;width:100%;height:auto;aspect-ratio:16/9;border-radius:12px;background:#000}\n'
     '.marco video.vert{aspect-ratio:9/16;width:auto;max-width:100%;max-height:80svh;margin:0 auto}'),
    ('<div class="tag k">Vídeo · 36 segundos</div>',
     '<div class="tag k">Vídeo · 1 minuto</div>'),
    ('<p>Una clienta pide cita por WhatsApp y Cristina se la da en tu calendario. Sin que nadie del salón tenga que soltar lo que está haciendo.</p>',
     '<p>Una clienta llama o escribe por WhatsApp y Cristina le da cita en tu calendario, y luego le manda el recordatorio. Sin que nadie del salón tenga que soltar lo que está haciendo.</p>'),
    ('<video controls playsinline preload="metadata" poster="video/portada.jpg" aria-label="Vídeo de 36 segundos: Cristina dando una cita por WhatsApp">\n'
     '        <source src="video/demo-cristina.mp4?v=2" type="video/mp4">\n'
     '        Tu navegador no puede reproducir el vídeo. <a href="video/demo-cristina.mp4?v=2">Descárgalo aquí</a>.\n'
     '      </video>',
     '<video id="vid-cristina" controls playsinline preload="metadata" poster="video/portada.jpg?v=3" data-poster-v="video/portada-vertical.jpg?v=3" data-src-v="video/demo-cristina-vertical.mp4?v=3" aria-label="Vídeo de un minuto: Cristina atendiendo una llamada y dando una cita por WhatsApp">\n'
     '        <source src="video/demo-cristina.mp4?v=3" type="video/mp4">\n'
     '        Tu navegador no puede reproducir el vídeo. <a href="video/demo-cristina.mp4?v=3">Descárgalo aquí</a>.\n'
     '      </video>\n'
     '      ' + JS),
]

paginas = []
for ruta, pares in (("video/index.html", P_QR), ("index.html", P_HOME)):
    with open(ruta, "rb") as f:
        if b"\r\n" in f.read():
            para("%s tiene saltos de línea de Windows; avísame" % ruta)
    viejo, nuevo = cambios(ruta, pares)
    if "36 segundos" in nuevo:
        para("%s: sigue diciendo '36 segundos' en otro sitio; avísame" % ruta)
    paginas.append((ruta, viejo, nuevo))

# ---------- 3. escribir (solo si todo lo anterior cuadró) ----------
for src, dst in plan:
    os.replace(src, dst)
    print("puesto: " + dst)
for ruta, viejo, nuevo in paginas:
    if viejo == nuevo:
        print("ya estaba: " + ruta)
    else:
        with open(ruta, "wb") as f:
            f.write(nuevo.encode("utf-8"))
        print("cambiado: " + ruta)
print("OK vídeo nuevo en la web (el QR sigue apuntando a /video/)")
