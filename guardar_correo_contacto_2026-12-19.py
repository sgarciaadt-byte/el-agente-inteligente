#!/usr/bin/env python3
"""19/12/2026: la web pasa a usar contacto@elagenteinteligente.com (Cloudflare Email Routing -> Gmail del negocio).
- Todas las páginas .html: el correo del Gmail del negocio pasa a contacto@elagenteinteligente.com (pie, botones de
  correo, «¿Prefieres el correo?», datos estructurados, aviso legal, privacidad y cookies).
- Aviso legal, privacidad y cookies: «Última actualización: 19 de diciembre de 2026».
Desde la raíz del repo de la web (~/proyectos-ia/web):
    python3 guardar_correo_contacto_2026-12-19.py
Idempotente, conserva los finales de línea y lo comprueba todo antes de escribir. Solo toca ficheros .html.
"""
import re
from pathlib import Path

RAIZ = Path.cwd()
assert (RAIZ / 'index.html').exists() and (RAIZ / 'privacidad.html').exists(), 'Ejecútalo desde la raíz del repo de la web (~/proyectos-ia/web)'

VIEJO = 'elagenteinteligente' + '@gmail.com'
NUEVO = 'contacto@elagenteinteligente.com'
LEGALES = ['aviso-legal.html', 'privacidad.html', 'cookies.html']
FECHA = re.compile(r'(<p class="updated">Última actualización: )[^<]+(</p>)')
FECHA_NUEVA = '19 de diciembre de 2026'

paginas = sorted(p for p in RAIZ.rglob('*.html') if '.git' not in p.parts)
escribir = {}
for p in paginas:
    t = p.read_bytes().decode('utf-8')
    t2 = t.replace(VIEJO, NUEVO)
    rel = p.relative_to(RAIZ).as_posix()
    if rel in LEGALES:
        n = len(FECHA.findall(t2))
        if n != 1:
            raise SystemExit(f'PARA: {rel}: no encuentro una sola línea «Última actualización» ({n}). Pásale esto a Claude.')
        if t2 != t:  # solo si cambia el correo se cambia la fecha (así, la segunda vez no toca nada)
            t2 = FECHA.sub(lambda m: m.group(1) + FECHA_NUEVA + m.group(2), t2)
    if t2 != t:
        escribir[p] = t2

for rel in LEGALES:
    if not (RAIZ / rel).exists():
        raise SystemExit(f'PARA: no existe {rel}. Pásale esto a Claude.')

for p, t in escribir.items():
    p.write_bytes(t.encode('utf-8'))

quedan = [p.relative_to(RAIZ).as_posix() for p in paginas if VIEJO in p.read_bytes().decode('utf-8')]
if quedan:
    raise SystemExit('PARA: aún queda el correo antiguo en: ' + ', '.join(quedan) + '. Pásale esto a Claude.')
if escribir:
    print('Cambios:')
    for p in escribir:
        print(f'  {p.relative_to(RAIZ).as_posix()}: al día')
else:
    print('Nada que cambiar: ya está todo.')
