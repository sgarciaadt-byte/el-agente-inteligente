#!/usr/bin/env python3
"""Página del QR (/video/): «asistente» en vez de «recepcionista» y botones a las páginas nuevas (12/12/2026).
La dirección /video/ y el vídeo no cambian. Se ejecuta en ~/proyectos-ia/web. Idempotente.
"""
from pathlib import Path

RUTA = Path('video/index.html')
PARES = [('    <div class="k">Recepcionista virtual para salones</div>\n', '    <div class="k">Asistente virtual con inteligencia artificial para salones</div>\n'), ('    <h1>Te presento a <em>Cristina</em>, la recepcionista que nunca se va a casa.</h1>\n', '    <h1>Te presento a <em>Cristina</em>, la asistente que nunca se va a casa.</h1>\n'), ('      <a class="btn btn-p" href="mailto:elagenteinteligente@gmail.com?subject=Quiero%20ver%20a%20Cristina&amp;body=Hola%2C%20he%20visto%20el%20v%C3%ADdeo%20y%20me%20gustar%C3%ADa%20ver%20una%20demo%20de%20Cristina.%0A%0ANombre%20del%20sal%C3%B3n%3A%20%0APoblaci%C3%B3n%3A%20%0ACu%C3%A1ndo%20me%20va%20bien%3A%20">Quiero verla en mi salón</a>\n', '      <a class="btn btn-p" href="/pide-una-visita/">Quiero verla en mi salón</a>\n'), ('      <a class="btn btn-l" href="/#que-hace">Todo lo que hace</a>\n', '      <a class="btn btn-l" href="/que-hace-cristina/">Todo lo que hace</a>\n')]
if not RUTA.is_file():
    raise SystemExit('PARA: ejecútalo dentro de la carpeta de la web (cd ~/proyectos-ia/web)')
t = RUTA.read_bytes().decode('utf-8')
if '\r\n' in t:
    raise SystemExit('PARA: video/index.html tiene saltos de línea de Windows; avísame')
n = t
for a, b in PARES:
    if b in n:
        continue
    if n.count(a) != 1:
        raise SystemExit('PARA: video/index.html: no encuentro este trozo: ' + a.strip()[:80])
    n = n.replace(a, b)
if n == t:
    print('Nada que cambiar: ya está todo.')
else:
    RUTA.write_bytes(n.encode('utf-8'))
    print('Cambios:\n  video/index.html')
