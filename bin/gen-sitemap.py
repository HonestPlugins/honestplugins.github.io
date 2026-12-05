# Port fiel de bin/gen-sitemap.php: en este equipo no hay PHP instalado.
# Mismo orden, misma agrupacion de hreflang, misma prioridad, y lastmod =
# fecha de ejecucion en todas las URLs, igual que el original.
import io, os, re, datetime

BARRA = chr(92)
base = 'https://honestplugins.github.io'
idiomas = ('es', 'sw')
paths = []
for raiz, _, ficheros in os.walk('.'):
    rel_dir = os.path.relpath(raiz, '.').replace(BARRA, '/')
    if rel_dir == '.':
        rel_dir = ''
    if rel_dir.startswith(('bin', '.git', '.github')):
        continue
    for f in ficheros:
        if not f.lower().endswith('.html'):
            continue
        rel = (rel_dir + '/' + f) if rel_dir else f
        if re.match(r'^google[0-9a-f]+[.]html$', rel):
            continue
        paths.append(rel)
paths.sort()

por_fichero = {}
for p in paths:
    t = p.split('/')
    idioma = t.pop(0) if t[0] in idiomas else 'en'
    por_fichero.setdefault('/'.join(t), {})[idioma] = p

hoy = datetime.date.today().isoformat()
x = ['<?xml version="1.0" encoding="UTF-8"?>',
     '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
     '        xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for p in paths:
    t = p.split('/')
    if t[0] in idiomas:
        t.pop(0)
    fichero = '/'.join(t)
    prio = '1.0' if p == 'index.html' else ('0.9' if fichero == 'index.html' else '0.8')
    x.append('  <url>')
    x.append('    <loc>%s/%s</loc>' % (base, p))
    for idioma, ruta in por_fichero[fichero].items():
        x.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s/%s"/>' % (idioma, base, ruta))
    if 'en' in por_fichero[fichero]:
        x.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s/%s"/>' % (base, por_fichero[fichero]['en']))
    x.append('    <lastmod>%s</lastmod>' % hoy)
    x.append('    <priority>%s</priority>' % prio)
    x.append('  </url>')
x.append('</urlset>')
io.open('sitemap.xml', 'w', encoding='utf-8', newline='\n').write('\n'.join(x) + '\n')
print('sitemap.xml con %d URLs, lastmod %s' % (len(paths), hoy))
