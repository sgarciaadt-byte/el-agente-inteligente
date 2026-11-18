#!/usr/bin/env python3
"""18/11/2026: logo circular C (marca solicitada en la OEPM, M4416839) en la web elagenteinteligente.com.
- Copia los archivos de ~/proyectos-ia/marca/logo_C/ al repo de la web:
    favicon.ico                                  -> favicon.ico (raíz, sustituye al anterior)
    favicon_180.png                              -> img/logo-c-180.png   (apple-touch-icon)
    favicon_512.png                              -> img/logo-c-512.png   (icono PNG)
    ElAgenteInteligente_logo_C_circular.svg      -> img/logo-c.svg       (cabecera)
    …_transparente.png                           -> img/logo-c-transparente.png (cabecera, por si el navegador no muestra el SVG)
    …_fondo_oscuro.png                           -> img/logo-c-fondo-oscuro.png (para fondos oscuros; hoy sin uso)
- En todas las páginas .html de la raíz: la cabecera usa el logo C (SVG, con el PNG de reserva), el favicon pasa a
  favicon.ico?v=c (para que los navegadores no sigan con el viejo) y el PNG de 512, y el apple-touch-icon al de 180.
- No borra los archivos viejos de img/ ni toca og:image. Sin ®: la marca aún no está concedida.
Desde la raíz del repo de la web (donde están index.html e img/):
    python3 guardar_logo_web_18_11_2026.py
    python3 guardar_logo_web_18_11_2026.py /otra/carpeta/logo_C     (si los logos están en otro sitio)
Idempotente, conserva los finales de línea y lo comprueba todo antes de escribir.
"""
import sys
from pathlib import Path

RAIZ = Path.cwd()
ORIGEN = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else Path.home() / 'proyectos-ia' / 'marca' / 'logo_C'

if not (RAIZ / 'index.html').exists() or 'EL AGENTE INTELIGENTE' not in (RAIZ / 'index.html').read_text(encoding='utf-8'):
    raise SystemExit('PARA: ejecútalo desde la raíz del repo de la web (la carpeta con index.html e img/).')
if not ORIGEN.is_dir():
    raise SystemExit(f'PARA: no encuentro la carpeta de los logos: {ORIGEN}')


def uno_que_acabe(fin):
    l = sorted(p for p in ORIGEN.iterdir() if p.is_file() and p.name.endswith(fin))
    if len(l) != 1:
        raise SystemExit(f'PARA: en {ORIGEN} busco un solo archivo que acabe en «{fin}» y hay {len(l)}: {[p.name for p in l]}')
    return l[0]


COPIAS = [
    (ORIGEN / 'favicon.ico', 'favicon.ico'),
    (ORIGEN / 'favicon_180.png', 'img/logo-c-180.png'),
    (ORIGEN / 'favicon_512.png', 'img/logo-c-512.png'),
    (ORIGEN / 'ElAgenteInteligente_logo_C_circular.svg', 'img/logo-c.svg'),
    (uno_que_acabe('_transparente.png'), 'img/logo-c-transparente.png'),
    (uno_que_acabe('_fondo_oscuro.png'), 'img/logo-c-fondo-oscuro.png'),
]
for src, _ in COPIAS:
    if not src.is_file():
        raise SystemExit(f'PARA: falta {src}')
    if src.stat().st_size == 0:
        raise SystemExit(f'PARA: {src} está vacío')
svg = (ORIGEN / 'ElAgenteInteligente_logo_C_circular.svg').read_bytes()[:2000].lower()
if b'<svg' not in svg:
    raise SystemExit('PARA: ElAgenteInteligente_logo_C_circular.svg no parece un SVG')
for src, dst in COPIAS:
    if src.suffix == '.png' and src.read_bytes()[:8] != b'\x89PNG\r\n\x1a\n':
        raise SystemExit(f'PARA: {src.name} no parece un PNG')
    if src.suffix == '.ico' and src.read_bytes()[:4] != b'\x00\x00\x01\x00':
        raise SystemExit(f'PARA: {src.name} no parece un .ico')

CAB_NUEVA = ('<picture><source srcset="img/logo-c.svg" type="image/svg+xml">'
             '<img src="img/logo-c-transparente.png" alt="Logotipo de El Agente Inteligente"></picture>')
CAMBIOS_HTML = [
    # (viejo, nuevo, ¿obligatorio en páginas con cabecera?)
    ('<img src="img/icono-512.png" alt="Logotipo de Cristina">', CAB_NUEVA, 'logo'),
    ('<link rel="icon" href="favicon.ico" sizes="any">', '<link rel="icon" href="favicon.ico?v=c" sizes="any">', 'head'),
    ('<link rel="icon" type="image/png" sizes="32x32" href="img/favicon-32.png">',
     '<link rel="icon" type="image/png" sizes="512x512" href="img/logo-c-512.png">', 'head'),
    ('<link rel="apple-touch-icon" href="img/apple-touch-icon.png">',
     '<link rel="apple-touch-icon" sizes="180x180" href="img/logo-c-180.png">', 'head'),
]


def leer(p):
    crudo = p.read_bytes().decode('utf-8')
    return ('\r\n' if '\r\n' in crudo else '\n'), crudo.replace('\r\n', '\n')


# ---------- comprobar todo antes de escribir ----------
paginas = {}
for p in sorted(RAIZ.glob('*.html')):
    fin, t = leer(p)
    t2 = t
    for viejo, nuevo, donde in CAMBIOS_HTML:
        n_viejo, n_nuevo = t2.count(viejo), t2.count(nuevo)
        if n_viejo and n_nuevo:
            raise SystemExit(f'PARA: {p.name} tiene a la vez lo viejo y lo nuevo de «{viejo[:40]}». Pásale esto a Claude.')
        if n_viejo:
            t2 = t2.replace(viejo, nuevo)
        elif not n_nuevo and ((donde == 'logo' and 'class="logo"' in t) or (donde == 'head' and '<head>' in t)):
            raise SystemExit(f'PARA: en {p.name} no encuentro «{viejo[:60]}». Pásale esto a Claude.')
    if '®' in t2 and '®' not in t:
        raise SystemExit('PARA: aparece ® y no debe (la marca aún no está concedida).')
    paginas[p] = (fin, t, t2)
if not any('logo-c.svg' in t2 for _, _, t2 in paginas.values()):
    raise SystemExit('PARA: ninguna página quedaría con el logo nuevo. Pásale esto a Claude.')

# ---------- escribir ----------
cambios = []
(RAIZ / 'img').mkdir(exist_ok=True)
for src, dst in COPIAS:
    d = RAIZ / dst
    datos = src.read_bytes()
    if d.exists() and d.read_bytes() == datos:
        print(f'  (ya estaba) {dst}')
    else:
        d.write_bytes(datos)
        cambios.append(f'{dst}: copiado de {src.name}')
for p, (fin, t, t2) in paginas.items():
    if t2 != t:
        p.write_bytes(t2.replace('\n', fin).encode('utf-8'))
        cambios.append(f'{p.name}: logo, favicon y apple-touch-icon al día')
    else:
        print(f'  (ya estaba) {p.name}')
print('\n'.join(['Cambios:'] + ['  ' + c for c in cambios]) if cambios else 'Nada que cambiar: ya está todo.')
