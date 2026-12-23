#!/usr/bin/env python3
"""23/12/2026: repaso de la web contra el contrato v1.1.
- precios: bloque «Los 5 primeros salones» (fundadores, sin cifras) y el fichaje con PIN pasa a «Próximamente».
- preguntas-frecuentes: «¿Qué pasa con los datos de mis clientas?» ya no dice «servidores en Europa» (Airtable,
  Twilio y Anthropic están en EE. UU.); cambiado en la página y en los datos estructurados (FAQPage).
- aviso-legal, privacidad y que-hace-cristina: sin «recepcionista»; en las dos legales, «Última actualización: 23 de diciembre de 2026».
Desde la raíz del repo de la web (~/proyectos-ia/web):
    python3 guardar_precios_textos_2026-12-23.py
Idempotente, conserva los finales de línea y lo comprueba todo antes de escribir. Solo toca ficheros .html.
"""
import re
from pathlib import Path

RAIZ = Path.cwd()
assert (RAIZ / 'index.html').exists() and (RAIZ / 'privacidad.html').exists(), 'Ejecútalo desde la raíz del repo de la web (~/proyectos-ia/web)'

FECHA = re.compile(r'(<p class="updated">Última actualización: )[^<]+(</p>)')
FECHA_NUEVA = '23 de diciembre de 2026'

FAQ_A = 'Se guardan en servidores en Europa, con conexión cifrada, y solo se usan para gestionar las citas.'
FAQ_B = ('El sistema funciona en un servidor en Alemania, con conexión cifrada, y los datos solo se usan para gestionar las citas. '
         'Algunos proveedores, como la base de datos, están en EE. UU., con las garantías que exige la ley europea.')

PRIMER_MES = '<div class="caja"><h3>El primer mes es gratis</h3>'
FUNDA = ('<div class="caja"><h3>Los 5 primeros salones</h3><p>Los cinco primeros salones que empiecen con Cristina tienen '
         'un precio especial durante el primer año y una placa de salón fundador. Te lo cuento en la visita.</p></div>\n')

# (fichero, viejo, nuevo, veces que tiene que salir lo viejo, ¿legal?)
CAMBIOS = [
    ('precios/index.html',
     '<div class="caja"><h3>Extras, si los quieres</h3><p>Fichaje del equipo con PIN, en cualquier plan.</p></div>',
     '<div class="caja"><h3>Próximamente</h3><p>Fichaje del equipo con PIN, en cualquier plan.</p></div>', 1, False),
    ('preguntas-frecuentes/index.html', FAQ_A, FAQ_B, 2, False),
    ('aviso-legal.html',
     'servicio de recepcionista virtual con inteligencia artificial para peluquerías',
     'servicio de asistente virtual con inteligencia artificial para peluquerías', 1, True),
    ('privacidad.html',
     'cuando presta su servicio de recepcionista virtual (por WhatsApp',
     'cuando presta su servicio de asistente virtual con inteligencia artificial (por WhatsApp', 1, True),
    ('que-hace-cristina/index.html',
     'Lo que haría una buena recepcionista, sin aprender nada nuevo:',
     'Lo mismo que haría una persona en la recepción, sin aprender nada nuevo:', 1, False),
]

textos = {}
fines = {}
for rel in sorted({c[0] for c in CAMBIOS}):
    p = RAIZ / rel
    if not p.exists():
        raise SystemExit(f'PARA: no existe {rel}. Pásale esto a Claude.')
    crudo = p.read_bytes().decode('utf-8')
    fines[rel] = '\r\n' if '\r\n' in crudo else '\n'
    textos[rel] = crudo.replace('\r\n', '\n')

nuevos = dict(textos)
for rel, a, b, veces, legal in CAMBIOS:
    t = nuevos[rel]
    if b in t and a not in t:
        continue
    if t.count(a) != veces:
        raise SystemExit(f'PARA: {rel}: «{a[:50]}…» sale {t.count(a)} veces (esperaba {veces}). Pásale esto a Claude.')
    t = t.replace(a, b)
    if legal:
        if len(FECHA.findall(t)) != 1:
            raise SystemExit(f'PARA: {rel}: no encuentro una sola línea «Última actualización». Pásale esto a Claude.')
        t = FECHA.sub(lambda m: m.group(1) + FECHA_NUEVA + m.group(2), t)
    nuevos[rel] = t

t = nuevos['precios/index.html']
if FUNDA not in t:
    if t.count(PRIMER_MES) != 1:
        raise SystemExit('PARA: precios/index.html: no encuentro una sola caja «El primer mes es gratis». Pásale esto a Claude.')
    i = t.index(PRIMER_MES)
    j = t.index('</div>', i) + len('</div>\n')
    nuevos['precios/index.html'] = t[:j] + FUNDA + t[j:]

for rel in nuevos:
    if 'recepcionista' in nuevos[rel].lower():
        raise SystemExit(f'PARA: {rel}: sigue diciendo «recepcionista». Pásale esto a Claude.')

escribir = [rel for rel in nuevos if nuevos[rel] != textos[rel]]
for rel in escribir:
    (RAIZ / rel).write_bytes(nuevos[rel].replace('\n', fines[rel]).encode('utf-8'))
print('\n'.join(['Cambios:'] + [f'  {r}: al día' for r in escribir]) if escribir else 'Nada que cambiar: ya está todo.')
