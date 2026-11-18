#!/usr/bin/env python3
"""18/11/2026 (b): logo de la cabecera más grande en la web.
- Logo: 52 px en ordenador (antes 36 en la portada y 34 en las otras páginas); 44 px en móvil en la portada (40 en móviles
  estrechos, donde además el texto y el botón se ajustan para no desbordar) y 46 px en las otras páginas (en móvil solo el logo).
- Cabecera: 76 px de alto (antes 64) para que el logo respire. En la portada, los saltos a cada apartado bajan lo mismo.
Desde la raíz del repo de la web (después de guardar_logo_web_18_11_2026.py):
    python3 guardar_logo_grande_18_11_2026.py
Idempotente, conserva los finales de línea y lo comprueba todo antes de escribir.
"""
from pathlib import Path

RAIZ = Path.cwd()
if not (RAIZ / 'index.html').exists() or 'logo-c.svg' not in (RAIZ / 'index.html').read_text(encoding='utf-8'):
    raise SystemExit('PARA: ejecútalo desde la raíz del repo de la web, después de guardar_logo_web_18_11_2026.py.')

PORTADA = [
    ('.logo img{width:36px;height:36px}', '.logo img{width:52px;height:52px}'),
    ('.nav{display:flex;align-items:center;justify-content:space-between;height:64px;gap:16px}',
     '.nav{display:flex;align-items:center;justify-content:space-between;height:76px;gap:16px}'),
    ('section[id]{scroll-margin-top:72px}', 'section[id]{scroll-margin-top:84px}'),
    ('@media(max-width:420px){.logo{font-size:11px;letter-spacing:.18em}',
     '@media(max-width:420px){.logo{font-size:11px;letter-spacing:.18em}.logo img{width:44px;height:44px}'),
    # Móviles estrechos (menos de 400 px): que el logo, el texto y «Pide una demo» quepan sin desbordar
    ('.nav nav a.btn{padding:8px 13px;font-size:13px}}\n',
     '.nav nav a.btn{padding:8px 13px;font-size:13px}}\n'
     '@media(max-width:400px){.nav{gap:8px}.logo{font-size:10px;letter-spacing:.08em;gap:8px}.logo img{width:40px;height:40px}.nav nav a.btn{padding:7px 11px;font-size:12px}}\n'
     '@media(max-width:340px){.logo{letter-spacing:.02em}.logo img{width:38px;height:38px}}\n'),
]
OTRAS = [
    ('.logo img{width:34px;height:34px}', '.logo img{width:52px;height:52px}'),
    ('.nav{max-width:1120px;margin:0 auto;padding:0 20px;height:64px;',
     '.nav{max-width:1120px;margin:0 auto;padding:0 20px;height:76px;'),
    ('.logo span{display:none}}', '.logo span{display:none}.logo img{width:46px;height:46px}}'),
]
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
        nv, nn = t2.count(viejo), t2.count(nuevo)
        if nn == 1 and (nv == 0 or nuevo.startswith(viejo)):
            continue  # ya estaba
        if nv != 1:
            raise SystemExit(f'PARA: en {nombre} no encuentro una sola vez «{viejo[:60]}» ({nv}). Pásale esto a Claude.')
        t2 = t2.replace(viejo, nuevo)
    nuevos[p] = (fin, t, t2)

cambios = []
for p, (fin, t, t2) in nuevos.items():
    if t2 != t:
        p.write_bytes(t2.replace('\n', fin).encode('utf-8'))
        cambios.append(f'{p.name}: logo y cabecera más grandes')
    else:
        print(f'  (ya estaba) {p.name}')
print('\n'.join(['Cambios:'] + ['  ' + c for c in cambios]) if cambios else 'Nada que cambiar: ya está todo.')
