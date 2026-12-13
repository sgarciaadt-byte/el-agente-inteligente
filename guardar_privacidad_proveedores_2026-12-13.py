#!/usr/bin/env python3
"""Política de privacidad de la web: Cloudflare y Telegram en la lista de proveedores (13/12/2026, revisado con la abogada).
- Lista «Con quién se comparten»: Cloudflare ahora también protege y conecta el sistema (desde el 12/12 el tráfico pasa
  por Cloudflare), y Telegram (avisos internos).
- Formulario «Pide que te visite»: nombra a sus proveedores (Cloudflare, Telegram y Hetzner).
- Fecha: 13 de diciembre de 2026.
Se ejecuta en ~/proyectos-ia/web. Idempotente. Sin transferencias internacionales nuevas (la abogada dice que no hace falta).
"""
from pathlib import Path

RUTA = Path('privacidad.html')
PARES = [
    ('Hetzner (servidor en la Unión Europea donde funciona el sistema) y Cloudflare (alojamiento de las webs de los negocios con reserva online).</li>',
     'Hetzner (servidor en la Unión Europea donde funciona el sistema), Cloudflare (seguridad y red del sistema, y alojamiento de las webs de los negocios con reserva online) y Telegram (avisos internos sobre el funcionamiento del servicio).</li>'),
    ('El mensaje lo guardamos mientras dure la conversación y, si llegas a ser cliente, mientras dure el contrato.</p>',
     'El mensaje lo guardamos mientras dure la conversación y, si llegas a ser cliente, mientras dure el contrato. '
     'Proveedores que intervienen en el formulario: Cloudflare (protección contra robots y red de la web), Telegram (recepción del aviso) '
     'y Hetzner (servidor en la Unión Europea donde se procesa el envío).</p>'),
    ('Última actualización: 12 de diciembre de 2026', 'Última actualización: 13 de diciembre de 2026'),
]
if not RUTA.is_file():
    raise SystemExit('PARA: ejecútalo dentro de la carpeta de la web (cd ~/proyectos-ia/web)')
t = RUTA.read_bytes().decode('utf-8')
if '\r\n' in t:
    raise SystemExit('PARA: privacidad.html tiene saltos de línea de Windows; avísame')
n = t
for a, b in PARES:
    if b in n:
        continue
    if n.count(a) != 1:
        raise SystemExit('PARA: privacidad.html: no encuentro este trozo: ' + a[:80])
    n = n.replace(a, b)
if n == t:
    print('Nada que cambiar: ya está todo.')
else:
    RUTA.write_bytes(n.encode('utf-8'))
    print('Cambios:\n  privacidad.html')
