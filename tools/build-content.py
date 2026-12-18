import re, json, html, hashlib, sys
SRC = sys.argv[1]
OUT = sys.argv[2]
L = open(SRC, encoding='utf-8').read().split('\n')

MESES = {'enero':'ENE','febrero':'FEB','marzo':'MAR','abril':'ABR','mayo':'MAY','junio':'JUN','julio':'JUL',
         'agosto':'AGO','septiembre':'SEP','octubre':'OCT','noviembre':'NOV','diciembre':'DIC'}
MN = {k:i+1 for i,k in enumerate(MESES)}
imgs = {}

def imgname(url):
    url = url.split('?')[0]
    ext = url.rsplit('.',1)[-1].lower()
    ext = 'png' if ext == 'png' else 'jpg'
    n = hashlib.md5(url.encode()).hexdigest()[:12] + '.' + ext
    imgs[n] = url
    return 'img/' + n

def inline(t):
    out = []
    pos = 0
    tok = re.compile(r'!\[([^\]]*)\]\(([^)\s]+)\)|\[([^\]]*)\]\(([^)\s]+)\)')
    for m in tok.finditer(t):
        out.append(fmt(t[pos:m.start()]))
        if m.group(2):
            u = m.group(2)
            if 'squarespace-cdn' in u:
                out.append('<img loading="lazy" src="%s" alt="%s">' % (imgname(u), html.escape(m.group(1) if m.group(1) not in ('Imagen principal',) else '')))
        else:
            u = m.group(4)
            r = re.match(r'https?://(www\.)?amanecerenelabismo\.com/relatos/([^/?#]+)', u)
            p = re.match(r'https?://(www\.)?amanecerenelabismo\.com/(autor|contacto|la-opinion-de-mis-abogados|relatos)/?$', u)
            if r: href = '#relato-' + r.group(2)
            elif p: href = '#' + {'autor':'bio','contacto':'contacto','la-opinion-de-mis-abogados':'sentencia','relatos':'relatos'}[p.group(2)]
            else: href = u
            ext = '' if href.startswith('#') else ' rel="noopener"'
            out.append('<a href="%s"%s>%s</a>' % (html.escape(href, True), ext, inline(m.group(3))))
        pos = m.end()
    out.append(fmt(t[pos:]))
    return ''.join(out)

def fmt(t):
    t = html.escape(t, False).replace('[', '').replace(']', '') if '](' not in t else html.escape(t, False)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])', r'<em>\1</em>', t)
    t = t.replace('**', '')
    return t

def md(lines):
    o = []; i = 0
    while i < len(lines):
        s = lines[i].rstrip()
        if not s.strip(): i += 1; continue
        h = re.match(r'^(#{3,6})\s+(.*)', s)
        if h:
            o.append('<h3>%s</h3>' % inline(h.group(2))); i += 1; continue
        if s.startswith('>'):
            q = []
            while i < len(lines) and lines[i].startswith('>'):
                q.append(lines[i].lstrip('>').strip()); i += 1
            o.append('<blockquote>%s</blockquote>' % ''.join('<p>%s</p>' % inline(x) for x in q if x))
            continue
        if re.match(r'^- ', s):
            q = []
            while i < len(lines) and re.match(r'^- ', lines[i]):
                q.append(lines[i][2:].strip()); i += 1
            o.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % inline(x) for x in q)); continue
        if re.match(r'^\d+\. ', s):
            q = []
            while i < len(lines) and re.match(r'^\d+\. ', lines[i]):
                q.append(re.sub(r'^\d+\. ', '', lines[i]).strip()); i += 1
            o.append('<ol>%s</ol>' % ''.join('<li>%s</li>' % inline(x) for x in q)); continue
        if re.fullmatch(r'\[?!\[[^\]]*\]\([^)]*\)\]?(\([^)]*\))?', s.strip()):
            o.append('<figure>%s</figure>' % inline(s)); i += 1; continue
        o.append('<p>%s</p>' % inline(s.strip())); i += 1
    return ''.join(o)

def section(start_pat, end_pat):
    a = next(i for i, l in enumerate(L) if re.match(start_pat, l))
    b = next(i for i in range(a+1, len(L)) if re.match(end_pat, L[i]))
    return L[a+1:b]

# --- stories
start = next(i for i, l in enumerate(L) if l.strip() == '# Relatos')
heads = [i for i in range(start+1, len(L)) if L[i].startswith('## ')] + [len(L)]
stories = []
for a, b in zip(heads, heads[1:]):
    blk = L[a+1:b]
    url = next(x for x in blk if x.startswith('URL:'))
    slug = re.search(r'/relatos/([^>/]+)', url).group(1)
    fe = next((x for x in blk if x.startswith('Fecha:')), '')
    d = re.search(r'(\d+) de (\w+) de (\d{4})', fe)
    body = [x for x in blk if not re.match(r'^(URL:|Fecha:|Autor:)', x)]
    main = None
    for j, x in enumerate(body):
        m = re.match(r'^!\[Imagen principal\]\(([^)]+)\)', x.strip())
        if m: main = imgname(m.group(1)); body[j] = ''; break
    # drop trailing book promo (it is in nav already)
    txt = '\n'.join(body)
    stories.append(dict(slug=slug, t=L[a][3:].strip(), y=int(d.group(3)), m=MN[d.group(2).lower()], d=int(d.group(1)),
                        img=main, html=md(body)))
# title cleanup known glitch
for s in stories:
    s['t'] = re.sub(r'El l$', '', s['t']).strip()
stories.reverse(); stories.sort(key=lambda s: (s['y'], s['m'], s['d']))
for n, s in enumerate(stories, 1): s['n'] = n

pages = {
 'bio': md(section(r'^## Sobre mí', r'^## ')),
 'sentencia': md(section(r'^## La opinión de mis abogados', r'^## ')),
}
for k in pages:
    pages[k] = re.sub(r'<p>URL: .*?</p>', '', pages[k])
json.dump(dict(stories=stories, pages=pages), open(OUT + '/content.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
json.dump(imgs, open(OUT + '/imgs.json', 'w'), indent=0)
print(len(stories), 'stories', len(imgs), 'images', sum(1 for s in stories if s['img']), 'with main')
print([ (s['n'], s['t'], s['slug']) for s in stories[:7]])
