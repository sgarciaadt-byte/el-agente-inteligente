#!/usr/bin/env python3
"""18/11/2026 (c): el logo C ocupa todo el alto de la cabecera (entre la franja oscura y el violeta).
- Logo: 72 px en ordenador (la cabecera mide 76) y 64 px en móvil, en todas las páginas.
- Usa el PNG transparente (el SVG trae un fondo blanco que se veía como un cuadro sobre la cabecera).
- En móvil (menos de 560 px) la portada enseña solo el logo, como las otras páginas: el logo ya lleva el nombre.
- Aviso legal: «el logotipo de Cristina» pasa a «el logotipo de El Agente Inteligente».
Desde la raíz del repo de la web, después de guardar_logo_web_18_11_2026.py y guardar_logo_grande_18_11_2026.py:
    python3 guardar_logo_alto_18_11_2026.py
Idempotente, conserva los finales de línea y lo comprueba todo antes de escribir.
"""
from pathlib import Path

RAIZ = Path.cwd()
idx = RAIZ / 'index.html'
if not idx.exists() or '.logo img{width:' not in idx.read_text(encoding='utf-8') or 'logo-c' not in idx.read_text(encoding='utf-8'):
    raise SystemExit('PARA: ejecútalo desde la raíz del repo de la web, después de los otros dos scripts del logo.')

PIC = ('<picture><source srcset="img/logo-c.svg" type="image/svg+xml">'
       '<img src="img/logo-c-transparente.png" alt="Logotipo de El Agente Inteligente"></picture>')
IMG = '<img src="img/logo-c-transparente.png" alt="Logotipo de El Agente Inteligente">'
COMUNES = [
    (PIC, IMG),
    ('.logo img{width:52px;height:52px}', '.logo img{width:72px;height:72px;object-fit:contain}'),
]
PORTADA = COMUNES + [
    (IMG + 'EL AGENTE INTELIGENTE</a>', IMG + '<span>EL AGENTE INTELIGENTE</span></a>'),
    ('.logo img{width:44px;height:44px}', '.logo img{width:64px;height:64px}'),
    ('.logo img{width:40px;height:40px}', '.logo img{width:64px;height:64px}'),
    ('@media(max-width:340px){.logo{letter-spacing:.02em}.logo img{width:38px;height:38px}}',
     '@media(max-width:340px){.logo img{width:60px;height:60px}}'),
    ('@media(max-width:420px){', '@media(max-width:560px){.logo span{display:none}}\n@media(max-width:420px){'),
]
OTRAS = COMUNES + [
    ('.logo span{display:none}.logo img{width:46px;height:46px}}', '.logo span{display:none}.logo img{width:64px;height:64px}}'),
]
OPCIONAL = {'aviso-legal.html': [('el logotipo de Cristina', 'el logotipo de El Agente Inteligente')]}
PAGINAS = {'index.html': PORTADA, 'aviso-legal.html': OTRAS, 'privacidad.html': OTRAS, 'cookies.html': OTRAS}


def leer(p):
    crudo = p.read_bytes().decode('utf-8')
    return ('\r\n' if '\r\n' in crudo else '\n'), crudo.replace('\r\n', '\n')


nuevos = {}
for nombre, cambios in PAGINAS.items():
    p = RAIZ / nombre
    if not p.exists():
        raise SystemExit(f'PARA: falta {nombre}')
    fin, t = leer(p)
    t2 = t
    for viejo, nuevo in cambios:
        if nuevo in t2 and (viejo not in t2 or nuevo.startswith(viejo) or nuevo.endswith(viejo)):
            continue  # ya estaba
        if t2.count(viejo) != 1:
            raise SystemExit(f'PARA: en {nombre} no encuentro una sola vez «{viejo[:70]}» ({t2.count(viejo)}). Pásale esto a Claude.')
        t2 = t2.replace(viejo, nuevo)
    for viejo, nuevo in OPCIONAL.get(nombre, []):
        if t2.count(viejo) == 1:
            t2 = t2.replace(viejo, nuevo)
    nuevos[p] = (fin, t, t2)

cambios = []
for p, (fin, t, t2) in nuevos.items():
    if t2 != t:
        p.write_bytes(t2.replace('\n', fin).encode('utf-8'))
        cambios.append(f'{p.name}: logo a todo el alto de la cabecera')
    else:
        print(f'  (ya estaba) {p.name}')
print('\n'.join(['Cambios:'] + ['  ' + c for c in cambios]) if cambios else 'Nada que cambiar: ya está todo.')
