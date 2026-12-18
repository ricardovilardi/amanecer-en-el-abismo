#!/usr/bin/env python3
"""Pre-render the Amanecer en el abismo prototype into a static, crawlable site for Netlify.

Usage: python3 -I build-static.py <prototype_dir> <out_dir>

Every URL the old Squarespace site had for real content gets a real HTML file at the same
path (/relatos/<slug>/, /autor/, /la-opinion-de-mis-abogados/, /contacto/), with the text in
the HTML, plus sitemap.xml, robots.txt, the RSS feed, Netlify _redirects and netlify.toml.
"""
import html, json, re, shutil, sys
from pathlib import Path

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
ORIGIN = 'https://www.amanecerenelabismo.com'
SITE = 'Amanecer en el Abismo'
# Book links (Ricardo, Dec 17): every link points to /libro on our own domain, which _redirects sends to
# Amazon with a 302, so the target can be changed in one place (replaces bit.ly).
AMAZON = 'https://www.amazon.es/dp/B08S47MXLJ'
BOOK = '/libro'
FEED_OLD = 'http://feeds.feedburner.com/AmanecerEnElAbismo'
HERO = 'Una historia de resiliencia narrada en primera persona desde prisión.'
HOME_DESC = ('Amanecer en el Abismo: 71 relatos de Isaac Vidal escritos desde prisión entre 2018 y 2021. '
             'Una historia de resiliencia narrada en primera persona.')
MES = ['ENE', 'FEB', 'MAR', 'ABR', 'MAY', 'JUN', 'JUL', 'AGO', 'SEP', 'OCT', 'NOV', 'DIC']
PAGE_PATH = {'inicio': '/', 'relatos': '/relatos/', 'bio': '/autor/',
             'sentencia': '/la-opinion-de-mis-abogados/', 'contacto': '/contacto/',
             'privacidad': '/privacidad/'}

proto = (SRC / 'index.html').read_text(encoding='utf-8')
CSS = re.search(r'<style>(.*?)</style>', proto, re.S).group(1)
# Fonts are self-hosted (seo/fonts/, from @fontsource, OFL) so visitors' IPs are not sent to Google.
FONTS = Path(__file__).with_name('fonts')
CSS = (FONTS / 'fonts.css').read_text(encoding='utf-8') + CSS
CSS += ('\n.chk{display:flex;gap:10px;align-items:flex-start;font:400 14px/1.45 var(--sans)}'
        '\n.chk input{min-height:0;width:20px;height:20px;margin:1px 0 0;flex:none;accent-color:#000}'
        '\n.chk a,.legal a{color:inherit;text-decoration:underline}'
        '\n.legal{font:13px/1.5 var(--sans);color:var(--mute);border-top:1px solid #e2e2e2;padding-top:16px}'
        '\n.pod{margin:28px 0;border:1px solid #e2e2e2;padding:16px}.pod-play{display:flex;align-items:center;gap:14px;color:#000;text-decoration:none}'
        '.pod-i{flex:none;width:52px;height:52px;border-radius:50%;background:var(--red);position:relative}.pod-i::after{content:"";position:absolute;left:21px;top:16px;border-left:16px solid #000;border-top:10px solid transparent;border-bottom:10px solid transparent}'
        '.pod-play b{display:block;font:500 17px/1.3 var(--sans)}.pod-play small{font:13px/1.4 var(--sans);color:var(--mute)}.pod-play:hover b{text-decoration:underline}'
        '.pod-note{font:12px/1.5 var(--sans);color:var(--mute);margin:12px 0 0}.pod-note a,.ckcfg{color:inherit;text-decoration:underline;font:inherit;background:none;border:0;padding:0;cursor:pointer}'
        '#ckb{position:fixed;left:0;right:0;bottom:0;z-index:40;background:#fff;border-top:2px solid #000;padding:16px 24px;display:flex;flex-wrap:wrap;gap:12px 24px;align-items:center;justify-content:center;font:14px/1.5 var(--sans)}#ckb[hidden]{display:none}'
        '#ckb p{margin:0;max-width:640px}#ckb a{color:inherit;text-decoration:underline}#ckb .ckbtns{display:flex;gap:12px}#ckb .ckopts{display:flex;flex-direction:column;gap:8px;width:100%;max-width:640px}#ckb .ckopts[hidden]{display:none}#ckb label{display:flex;gap:10px;align-items:center;font:15px/1.4 var(--sans)}#ckb input{width:18px;height:18px;min-height:0;padding:0;margin:0;flex:none;accent-color:#000}'
        '#ckb button{min-width:120px;padding:10px 18px;font:500 15px/1 var(--sans);background:#fff;color:#000;border:2px solid #000;border-radius:0;cursor:pointer}#ckb button:hover{background:#000;color:#fff}'
        '@media (max-width:760px){#ckb{justify-content:flex-start;padding-bottom:76px}#ckb .ckbtns{width:100%}#ckb button{flex:1;min-width:0;padding:10px 6px}}'
        '.pod iframe{display:block;width:100%;height:200px;border:0}.pod-yt iframe{height:auto;aspect-ratio:16/9}.cktab{width:100%;border-collapse:collapse;font:13px/1.4 var(--sans);margin:16px 0;display:block;overflow-x:auto}.cktab th,.cktab td{text-align:left;vertical-align:top;border-bottom:1px solid #e2e2e2;padding:8px 10px 8px 0}'
        '\n.legal dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 12px;margin:0}.legal dt{font-weight:500;color:#000}.legal dd{margin:0}'
        # Mobile (Dec 17, Ricardo, v3): round MENU (red, black letters) / CERRAR (white, black letters) button, wording from Figma 26:299 / 26:303, fixed top right 20px
        # from the edges on every page; menu opens full width; subpages drop the cover card;
        # content card 24px from the screen edges, 20px inside.
        '\n@media (max-width:760px){'
        '#fab{top:18px;right:18px;left:auto;width:56px;height:56px;overflow:visible;padding:0;border-radius:0;background:none;z-index:30}'
        '#fab img{display:block;width:60px;height:60px;margin:-2px;max-width:none}#fab .mc,#fab[aria-expanded=true] .mo{display:none}#fab[aria-expanded=true] .mc{display:block}'
        '#nav.open,#nav.open::before,#nav.open .stage,#nav.open .cliff{width:100vw}'
        '.wrap{margin-left:24px;width:calc(100% - 48px)}.hero{padding-left:20px;padding-right:20px}'
        '.col{width:100%}.art{padding:0 20px 24px}.art .pic{width:calc(100% + 40px);margin:0 -20px 20px}.art:not(:has(.pic)){padding-top:20px}'
        'body:not([data-page=inicio]) #nav:not(.open){visibility:hidden}body:not([data-page=inicio]) .hero{padding-top:88px}'
        '.card .pic{width:100%;margin:0}'
        # previous/next chapter cards: two columns, one-line titles
        '.pager{grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:24px}.pager .nx{grid-column:2}.pager a{padding:12px;min-width:0}'
        '.pager b{font-size:18px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}'
        '\n@media (max-width:760px){.legal dl{grid-template-columns:1fr}.legal dd{margin-bottom:6px}}\n')
C = json.loads((SRC / 'content.json').read_text(encoding='utf-8'))
S = sorted(C['stories'], key=lambda s: int(s['n']))
esc = lambda s: html.escape(str(s), True)


# Book banner at the end of each story: Squarespace had [![alt](image)](bit.ly link), which the content
# extractor turned into a link to the Squarespace image plus stray "](...)" text. Rebuild it as a linked
# local image. Images downloaded once into seo/book-banners/ (map.json: Squarespace URL -> file).
BANNERS = Path(__file__).with_name('book-banners')
BANNER_MAP = json.loads((BANNERS / 'map.json').read_text(encoding='utf-8'))
BANNER_RE = re.compile(r'<a href="(https://images\.squarespace-cdn\.com[^"]*)" rel="noopener">!([^<]*)</a>\]\((https?://[^)]+)\)')


def fix_banner(m):
    f = BANNER_MAP.get(m.group(1))
    if not f:
        raise SystemExit('No local copy for book banner ' + m.group(1))
    return '<a href="%s" rel="noopener"><img loading="lazy" src="/img/%s" alt="%s" width="1000" height="525"></a>' % (
        BOOK if 'bit.ly/amanecerenelabismo' in m.group(3) else m.group(3), f, m.group(2))


# iVoox podcast players (32 stories): the export left them as "Contenido incrustado" links.
# Consent-gated (Ricardo, Dec 17: cookie banner): the iVoox iframe loads only after the reader accepts cookies in the banner;
# choice kept in localStorage 'ck-ivoox' and changeable from any .ckcfg button (pod note, /privacidad/#cookies).
IVOOX_RE = re.compile(r'<p><a href="https://www\.ivoox\.com/player_ej_(\d+)_4_1\.html[^"]*"[^>]*>Contenido incrustado</a></p>')
POD = ('<div class="pod" data-ivoox="{0}"><a class="pod-play" href="https://www.ivoox.com/player_ej_{0}_4_1.html?c1=e63c3d" rel="noopener">'
       '<span class="pod-i" aria-hidden="true"></span><span><b>Escucha este relato</b><small>Al pulsar aceptas las cookies de iVoox</small></span></a>'
       '<p class="pod-note">El reproductor de iVoox usa cookies de terceros y solo se carga si lo pulsas o lo aceptas en el aviso de cookies. '
       '<button type="button" class="ckcfg">Configurar cookies</button> · <a href="/privacidad/#cookies">Más información</a></p></div>')


# One YouTube video (desde-una-celda-te-quiero-contar), same consent gate, youtube-nocookie.com.
YT_RE = re.compile(r'<p><a href="https://www\.youtube\.com/embed/([\w-]+)[^"]*"[^>]*>Contenido incrustado</a></p>')
YT = ('<div class="pod pod-yt"><a class="pod-play" href="https://www.youtube-nocookie.com/embed/{0}" rel="noopener">'
      '<span class="pod-i" aria-hidden="true"></span><span><b>Mira el vídeo</b><small>Al pulsar aceptas las cookies de YouTube</small></span></a>'
      '<p class="pod-note">El reproductor de YouTube usa cookies de terceros y solo se carga si lo pulsas o lo aceptas en el aviso de cookies. '
      '<button type="button" class="ckcfg">Configurar cookies</button> · <a href="/privacidad/#cookies">Más información</a></p></div>')


def fix_links(h):
    """Turn the prototype's hash links and relative image paths into real site paths."""
    h = IVOOX_RE.sub(lambda m: POD.format(m.group(1)), h)
    h = YT_RE.sub(lambda m: YT.format(m.group(1)), h)
    h = BANNER_RE.sub(fix_banner, h)
    h = re.sub(r'https?://bit\.ly/amanecerenelabismo', BOOK, h)
    h = re.sub(r'href="#relato-([^"]+)"', r'href="/relatos/\1/"', h)
    h = re.sub(r'href="#(inicio|relatos|bio|sentencia|contacto)"', lambda m: 'href="%s"' % PAGE_PATH[m.group(1)], h)
    return re.sub(r'src="(img|art)/', r'src="/\1/', h)


def text_of(h, n=155):
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()
    if len(t) <= n:
        return t
    return t[:n].rsplit(' ', 1)[0].rstrip(',.;:') + '…'


def iso(s):
    return '%s-%02d-%02d' % (s['y'], int(s['m']), int(s['d']))


def human(s):
    return '%s %s %s' % (int(s['d']), MES[int(s['m']) - 1], s['y'])


def pic(s):
    p = s.get('art') or s.get('img')
    return '/' + p if p else None


def card(s):
    p = pic(s)
    return ('<a class="card" href="/relatos/%s/"><div class="pic">%s</div><div class="meta"><small>Capítulo %s · %s</small>'
            '<b>%s</b></div></a>') % (esc(s['slug']), '<img loading="lazy" src="%s" alt="">' % esc(p) if p else '',
                                      s['n'], human(s), esc(s['t']))


def menu(cur):
    st = cur.startswith('relato-')
    a = lambda k: ' aria-current="page"' if cur == k else ''
    rel_open = cur == 'relatos' or st
    sub = ''.join('<li><a href="/relatos/%s/"%s><small>%s</small>%s</a></li>' % (esc(s['slug']), a('relato-' + s['slug']), s['n'], esc(s['t'])) for s in S)
    return f'''<li><a href="/"{a('inicio')}>Inicio</a></li>
 <li><a href="{BOOK}">El libro <span class="ext" aria-label="(abre Amazon)">↗</span></a></li>
 <li><button id="relb" aria-expanded="{'true' if rel_open else 'false'}" aria-controls="sub"{' aria-current="page"' if rel_open else ''}>Los relatos <span class="chev" aria-hidden="true">⌄</span></button>
  <ul class="sub{' open' if rel_open else ''}" id="sub"><li><a class="all" href="/relatos/"{a('relatos')}>Ver los {len(S)} relatos →</a></li>{sub}</ul></li>
 <li><a href="/autor/"{a('bio')}>Bio</a></li>
 <li><a href="/la-opinion-de-mis-abogados/"{a('sentencia')}>La sentencia</a></li>
 <li><a href="/contacto/"{a('contacto')}>Contacto</a></li>
 <li><a href="/privacidad/"{a('privacidad')}>Aviso legal</a></li>'''


SCRIPT = '''<script>
{
const $=i=>document.getElementById(i),nav=$('nav'),fab=$('fab'),scrim=$('scrim'),book=$('book'),menu=$('menu');
const mobile=()=>matchMedia('(max-width:760px)').matches,home=document.body.dataset.page==='inicio';
const sub=$('sub'),c=sub.querySelector('[aria-current]');
if(mobile()){sub.classList.remove('open');$('relb').setAttribute('aria-expanded','false')}
else if(c)sub.scrollTop=c.offsetTop-sub.clientHeight/2;
function fitBand(){const b=$('band'),hb=document.querySelector('.hero').getBoundingClientRect().bottom+scrollY;
 b.style.height=(mobile()?(home?494:hb+16):Math.max(400,hb))+'px';
 document.querySelector('.col').style.marginTop=(parseFloat(b.style.height)-hb+(mobile()?56:47))+'px'}
function setOpen(o,kb){if(!mobile())return;
 nav.classList.toggle('open',o);scrim.classList.toggle('on',o);
 fab.setAttribute('aria-expanded',o);fab.setAttribute('aria-label',o?'Cerrar menú':'Abrir menú');book.setAttribute('aria-expanded',o);
 document.body.style.overflow=o?'hidden':'';
 if(o){nav.scrollTop=0;if(kb)setTimeout(()=>menu.querySelector('a')?.focus(),80)}onScroll()}
book.addEventListener('click',e=>{if(!mobile())return;if(!nav.classList.contains('open')){e.preventDefault();setOpen(true,e.detail===0)}else setOpen(false)});
fab.addEventListener('click',e=>setOpen(!nav.classList.contains('open'),e.detail===0));
scrim.addEventListener('click',()=>setOpen(false));
const GA='G-981XEWG64K',CK='ck';
const ck=()=>{try{return JSON.parse(localStorage.getItem(CK))}catch(_){return null}};
let gaOn=false;
function loadGA(){if(gaOn)return;gaOn=true;window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};gtag('js',new Date());gtag('config',GA,{allow_google_signals:false,allow_ad_personalization_signals:false});const s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id='+GA;document.head.append(s)}
function loadPods(){document.querySelectorAll('.pod').forEach(p=>{const a=p.querySelector('.pod-play');if(!a)return;const f=document.createElement('iframe');f.src=a.href;f.title=p.classList.contains('pod-yt')?'Vídeo en YouTube':'Podcast en iVoox';f.allow='autoplay; encrypted-media; picture-in-picture';f.allowFullscreen=true;f.loading='lazy';f.setAttribute('scrolling','no');p.replaceChildren(f)})}
function apply(){const c=ck()||{};if(c.a)loadGA();if(c.e)loadPods();const st=$('ckst');if(st)st.textContent='analítica '+(c.a?'aceptada':c.a===false?'rechazada':'sin elegir')+' · podcasts y vídeos '+(c.e?'aceptados':c.e===false?'rechazados':'sin elegir')}
function save(a,e){const o=ck()||{};try{localStorage.setItem(CK,JSON.stringify({a,e,t:Date.now()}))}catch(_){}
 if(o.a&&!a){window['ga-disable-'+GA]=true;const h=location.hostname;document.cookie.split(';').map(c=>c.split('=')[0].trim()).filter(n=>/^_ga/.test(n)).forEach(n=>['',h,'.'+h.replace(/^www\\./,'')].forEach(d=>{document.cookie=n+'=;Max-Age=0;path=/'+(d?';domain='+d:'')}))}
 if(o.e&&!e&&document.querySelector('.pod iframe'))return location.reload();apply()}
function banner(cfg){let b=$('ckb');if(!b){b=document.createElement('div');b.id='ckb';b.setAttribute('role','dialog');b.setAttribute('aria-label','Preferencias de cookies');
 b.innerHTML='<p>Con tu permiso usamos Google Analytics para saber cuántas personas leen los relatos. Los podcasts (iVoox) y vídeos (YouTube) instalan sus propias cookies. Nada de esto se carga si no lo aceptas. <a href="/privacidad/#cookies">Más información</a></p>'
 +'<div class="ckopts" hidden><label><input type="checkbox" id="cka"> Analítica (Google Analytics)</label><label><input type="checkbox" id="cke"> Podcasts y vídeos (iVoox, YouTube)</label></div>'
 +'<div class="ckbtns"><button type="button" data-ck="no">Rechazar</button><button type="button" data-ck="cfg">Configurar</button><button type="button" data-ck="yes">Aceptar</button></div>';document.body.append(b)}
 const c=ck()||{},o=b.querySelector('.ckopts'),g=b.querySelector('[data-ck=cfg],[data-ck=save]');$('cka').checked=!!c.a;$('cke').checked=!!c.e;o.hidden=!cfg;g.dataset.ck=cfg?'save':'cfg';g.textContent=cfg?'Guardar':'Configurar';
 b.hidden=false;(cfg?$('cka'):b.querySelector('[data-ck]')).focus()}
document.addEventListener('click',e=>{const a=e.target.closest('.pod-play');if(a){e.preventDefault();const c=ck()||{};c.e?loadPods():save(c.a===undefined?null:c.a,true);return}
 const c=e.target.closest('[data-ck]');if(c){const v=c.dataset.ck;if(v==='cfg')return banner(true);$('ckb').hidden=true;
  v==='yes'?save(true,true):v==='no'?save(false,false):save($('cka').checked,$('cke').checked);return}
 if(e.target.closest('.ckcfg'))banner(true)});
apply();{const c=ck();if(!c||c.a==null)banner(false)}
addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){setOpen(false);fab.focus()}});
menu.addEventListener('click',e=>{if(e.target.closest('#relb')){const o=!sub.classList.contains('open');sub.classList.toggle('open',o);$('relb').setAttribute('aria-expanded',o)}});
function onScroll(){fab.classList.toggle('on',mobile())}
addEventListener('scroll',onScroll,{passive:true});
addEventListener('resize',()=>{if(!mobile())setOpen(false);onScroll();fitBand()});
book.setAttribute('aria-controls','nav');fitBand();onScroll();addEventListener('load',fitBand);
}
</script>'''


def page(path, cur, title, desc, h1, kick, view, og_img=None, jsonld=None, og_type='website', robots=None):
    url = ORIGIN + path
    full_title = title if title == SITE else '%s — %s' % (title, SITE)
    meta = [f'<title>{esc(full_title)}</title>',
            f'<meta name="description" content="{esc(desc)}">',
            f'<link rel="canonical" href="{url}">',
            f'<link rel="alternate" type="application/rss+xml" title="{SITE}" href="{ORIGIN}/relatos/feed.xml">',
            f'<meta property="og:site_name" content="{SITE}">',
            f'<meta property="og:locale" content="es_ES">',
            f'<meta property="og:type" content="{og_type}">',
            f'<meta property="og:url" content="{url}">',
            f'<meta property="og:title" content="{esc(title)}">',
            f'<meta property="og:description" content="{esc(desc)}">',
            '<meta name="twitter:card" content="%s">' % ('summary_large_image' if og_img else 'summary')]
    if og_img:
        meta.append(f'<meta property="og:image" content="{ORIGIN}{esc(og_img)}">')
    if robots:
        meta.append(f'<meta name="robots" content="{robots}">')
    if jsonld:
        meta.append('<script type="application/ld+json">%s</script>' % json.dumps(jsonld, ensure_ascii=False).replace('</', '<\\/'))
    head = '\n'.join(meta)
    return f'''<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{head}
<link rel="preload" href="/fonts/inter-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/instrument-serif-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style>
</head>
<body data-page="{cur}">
<div class="band" id="band" aria-hidden="true"></div>
<div id="scrim" aria-hidden="true"></div>
<button id="fab" aria-label="Abrir menú" aria-expanded="false" aria-controls="nav"><img class="mo" src="/art/btn-menu-56.svg" width="60" height="60" alt=""><img class="mc" src="/art/btn-close-56.svg" width="60" height="60" alt=""></button>
<nav id="nav" aria-label="Principal">
 <div class="stage">
  <img class="cliff" src="/art/nav.svg" alt="" width="360" height="1384">
  <a class="book" id="book" href="/" aria-label="Amanecer en el abismo, de Isaac Vidal: inicio">
   <img class="bd" src="/art/dot.svg" alt="">
   <img class="bc" src="/art/book-cliff.svg" alt="">
   <img class="bs" src="/art/static.webp" alt="">
   <img class="bn" src="/art/book-name.svg" alt="">
  </a>
  <ul class="menu" id="menu">{menu(cur)}</ul>
 </div>
</nav>
<main>
 <div class="wrap">
  <header class="hero"><p class="k" id="kick"{'' if kick else ' hidden'}>{esc(kick or '')}</p><h1 id="ttl">{esc(h1)}</h1></header>
  <div class="col" id="view">{view}</div>
 </div>
</main>
{SCRIPT}
</body>
</html>
'''


def write(path, content):
    f = OUT / path.lstrip('/') / 'index.html' if path.endswith('/') else OUT / path.lstrip('/')
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(content, encoding='utf-8')


if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)
for d in ('art', 'img'):
    shutil.copytree(SRC / d, OUT / d)
for f in BANNERS.glob('*.webp'):
    shutil.copy(f, OUT / 'img' / f.name)
for f in ('btn-menu-56.svg', 'btn-close-56.svg'):
    shutil.copy(Path(__file__).with_name(f), OUT / 'art' / f)
shutil.copytree(FONTS, OUT / 'fonts', ignore=shutil.ignore_patterns('fonts.css'))

PERSON = {'@type': 'Person', 'name': 'Isaac Vidal', 'url': ORIGIN + '/autor/'}

# Home
write('/', page('/', 'inicio', SITE, HOME_DESC, HERO, None,
                '<div class="grid">%s</div><div class="more"><a class="btn" href="/relatos/">Ver los %d relatos</a></div>' % (''.join(card(s) for s in S[:6]), len(S)),
                og_img=pic(S[0]),
                jsonld={'@context': 'https://schema.org', '@type': 'WebSite', 'name': SITE, 'url': ORIGIN + '/', 'inLanguage': 'es', 'author': PERSON}))

# Story index
years = sorted({s['y'] for s in S})
write('/relatos/', page('/relatos/', 'relatos', 'Los relatos',
                        'Los %d relatos de Amanecer en el Abismo, escritos por Isaac Vidal desde prisión entre 2018 y 2021, en orden de publicación.' % len(S),
                        'Los relatos', '%d capítulos · 2018–2021' % len(S),
                        ''.join('<h2 class="year">%s</h2><div class="grid">%s</div>' % (y, ''.join(card(s) for s in S if s['y'] == y)) for y in years)))

# Stories
for i, s in enumerate(S):
    p, n, img = (S[i - 1] if i else None), (S[i + 1] if i + 1 < len(S) else None), pic(s)
    body = fix_links(s['html'])
    pager = ''
    if p: pager += '<a href="/relatos/%s/" title="%s"><small>← Capítulo %s</small><b>%s</b></a>' % (esc(p['slug']), esc(p['t']), p['n'], esc(p['t']))
    if n: pager += '<a class="nx" href="/relatos/%s/" title="%s"><small>Capítulo %s →</small><b>%s</b></a>' % (esc(n['slug']), esc(n['t']), n['n'], esc(n['t']))
    view = '<article class="art">%s<div class="body">%s</div></article><nav class="pager" aria-label="Capítulos">%s</nav>' % (
        '<div class="pic"><img src="%s" alt=""></div>' % esc(img) if img else '', body, pager)
    path = '/relatos/%s/' % s['slug']
    ld = {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': s['t'], 'datePublished': iso(s),
          'author': PERSON, 'inLanguage': 'es', 'mainEntityOfPage': ORIGIN + path,
          'isPartOf': {'@type': 'Blog', 'name': SITE, 'url': ORIGIN + '/relatos/'}}
    if img: ld['image'] = ORIGIN + img
    write(path, page(path, 'relato-' + s['slug'], s['t'], text_of(s['html']), s['t'], 'Capítulo %s · %s' % (s['n'], human(s)),
                     view, og_img=img, jsonld=ld, og_type='article'))

# Bio and sentencia (same paths as the old site)
write('/autor/', page('/autor/', 'bio', 'Isaac Vidal', text_of(C['pages']['bio']), 'Isaac Vidal', 'Bio',
                      '<article class="art body">%s</article>' % fix_links(C['pages']['bio']),
                      jsonld={'@context': 'https://schema.org', '@type': 'ProfilePage', 'mainEntity': PERSON}))
write('/la-opinion-de-mis-abogados/', page('/la-opinion-de-mis-abogados/', 'sentencia', 'La opinión de mis abogados',
                                          text_of(C['pages']['sentencia']), 'La opinión de mis abogados', 'La sentencia',
                                          '<article class="art body">%s</article>' % fix_links(C['pages']['sentencia'])))

# Contact form, handled by Netlify Forms (detected at deploy from this static HTML)
FORM = '''<article class="art"><form name="contacto" method="POST" action="/contacto/gracias/" data-netlify="true" netlify-honeypot="empresa">
  <input type="hidden" name="form-name" value="contacto"><p hidden><label>No rellenar<input name="empresa"></label></p>
  <div class="two"><label for="fn">Nombre<input id="fn" name="nombre" autocomplete="given-name" required></label><label for="ln">Apellidos<input id="ln" name="apellidos" autocomplete="family-name" required></label></div>
  <label for="em">Email<input id="em" name="email" type="email" autocomplete="email" required></label>
  <label for="ms">Mensaje<textarea id="ms" name="mensaje" required></textarea></label>
  <div><button class="btn" type="submit">Enviar mensaje</button></div>
  <p class="legal">Usaremos tus datos solo para responder a tu mensaje. Más información en la <a href="/privacidad/">política de privacidad</a>.</p></form></article>'''
write('/contacto/', page('/contacto/', 'contacto', 'Contacto', 'Escribe a Isaac Vidal, autor de Amanecer en el Abismo, a través de este formulario.',
                         'Puedes contactarme a través de este formulario', 'Contacto', FORM))
write('/contacto/gracias/', page('/contacto/gracias/', 'contacto', 'Mensaje enviado', 'Gracias por tu mensaje.', 'Gracias por tu mensaje',
                                 'Contacto', '<article class="art body"><p>Tu mensaje ha llegado. <a href="/relatos/">Volver a los relatos</a>.</p></article>',
                                 robots='noindex'))

# Newsletter removed (client decision, Dec 18: no newsletter is sent). /suscribete/ 301s to /relatos/ in _redirects.

# Legal notice + privacy policy (client decisions Dec 18: titular Isaac Vidal Sánchez, personal non-commercial blog,
# no NIF/address, contact form only, book sold on Amazon, no newsletter).
CONTACT_EMAIL = 'isaac@amanecerenelabismo.com'
PRIV = f'''<article class="art body">
<p><i>Última actualización: 18 de diciembre de 2026.</i></p>
<h2>1. Titular y responsable del tratamiento</h2>
<p>Esta web es el blog personal de Isaac Vidal Sánchez, sin actividad comercial. Para cualquier consulta o para ejercer tus derechos puedes escribir a <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
<h2>2. Qué datos tratamos y para qué</h2>
<p><b>Formulario de contacto.</b> Nombre, apellidos, email y el mensaje que envías, con el único fin de responder a tu consulta. Base legal: tu consentimiento al enviar el formulario (art. 6.1.a del RGPD). Conservamos estos datos solo el tiempo necesario para responderte y atender la conversación que se derive, y después los borramos.</p>
<p><b>Analítica.</b> Si lo aceptas en el aviso de cookies, Google Analytics recoge datos estadísticos de uso, de forma anonimizada: Google Analytics 4 no registra ni almacena direcciones IP, y tenemos desactivadas las señales de Google y la personalización de anuncios. Base legal: tu consentimiento (art. 6.1.a del RGPD). Ver la sección de cookies.</p>
<p><b>Compra del libro.</b> El libro se compra directamente en Amazon. Esta web no recoge ningún dato de compra ni de pago; ese tratamiento lo hace Amazon conforme a su propia política de privacidad.</p>
<p>No enviamos newsletter, no tomamos decisiones automatizadas ni elaboramos perfiles con tus datos.</p>
<h2>3. A quién se comunican</h2>
<p>No vendemos ni cedemos tus datos. Los tratan, por nuestra cuenta, los proveedores necesarios para que la web funcione:</p>
<ul><li>Netlify, Inc. (Estados Unidos), que aloja esta web y recibe el formulario de contacto.</li>
<li>Google Ireland Ltd., para la analítica, solo si la aceptas.</li></ul>
<p>Cuando un proveedor está fuera del Espacio Económico Europeo, la transferencia se ampara en el Marco de Privacidad de Datos UE-EE. UU. o en las cláusulas contractuales tipo aprobadas por la Comisión Europea.</p>
<h2>4. Tus derechos</h2>
<p>Puedes ejercer tus derechos de acceso, rectificación, supresión, oposición, limitación del tratamiento y portabilidad, y retirar tu consentimiento en cualquier momento, escribiendo a <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
<p>Si crees que no hemos tratado bien tus datos, puedes reclamar ante la Agencia Española de Protección de Datos (<a href="https://www.aepd.es" rel="noopener">www.aepd.es</a>).</p>
<h2 id="cookies">5. Cookies</h2>
<p>Las tipografías se sirven desde este mismo servidor, sin conexiones a terceros. Esta web no usa cookies de publicidad. Solo usa las cookies de terceros de la tabla, y únicamente si las aceptas en el aviso de cookies, que ofrece aceptar, rechazar o configurar por categoría con la misma facilidad.</p>
<table class="cktab"><thead><tr><th>Categoría</th><th>Proveedor</th><th>Cookies</th><th>Finalidad</th><th>Duración</th></tr></thead><tbody>
<tr><td>Analítica</td><td>Google Analytics 4 (Google Ireland Ltd.)</td><td>_ga, _ga_981XEWG64K</td><td>Contar visitas y saber qué relatos se leen, de forma estadística</td><td>2 años</td></tr>
<tr><td>Podcasts</td><td>iVoox (Ivoox Global Podcasting, S.L.)</td><td>Las que defina iVoox en su reproductor</td><td>Reproducir el podcast de algunos relatos</td><td>Según la política de iVoox</td></tr>
<tr><td>Vídeos</td><td>YouTube (Google Ireland Ltd.), modo de privacidad mejorada</td><td>Las que defina YouTube al reproducir</td><td>Reproducir el vídeo de un relato</td><td>Según la política de Google</td></tr>
</tbody></table>
<p>Google puede tratar datos en Estados Unidos; la transferencia se ampara en el Marco de Privacidad de Datos UE-EE. UU., en el que Google está certificado. Más información en la política de privacidad de Google y en la de iVoox.</p>
<p>Si no aceptas, no se carga Google Analytics ni se establece ninguna conexión con iVoox ni con YouTube. También puedes cargar un podcast o un vídeo concreto pulsando sobre él, lo que equivale a aceptar solo esa categoría.</p>
<p>Tu elección se guarda solo en tu navegador (almacenamiento local, clave «ck»), sin cookies. Estado actual: <b id="ckst">sin elegir</b>. <button type="button" class="ckcfg">Cambiar preferencias de cookies</button></p>
<p>Si retiras el consentimiento de analítica, borramos las cookies _ga de este sitio. Las cookies que iVoox o YouTube ya hubieran instalado puedes borrarlas desde la configuración de tu navegador.</p>
</article>'''
write('/privacidad/', page('/privacidad/', 'privacidad', 'Política de privacidad',
                           'Aviso legal, privacidad y cookies de Amanecer en el Abismo, el blog de Isaac Vidal Sánchez.',
                           'Aviso legal y política de privacidad', 'Aviso legal', PRIV))

# 404 (Netlify serves /404.html with a 404 status)
(OUT / '404.html').write_text(page('/404.html', 'inicio', 'Página no encontrada', 'Esta página no existe.', 'Esta página no existe', None,
                                   '<article class="art body"><p>Puede que el enlace sea antiguo. <a href="/relatos/">Ver los %d relatos</a>.</p></article>' % len(S),
                                   robots='noindex'), encoding='utf-8')

# sitemap.xml: only indexable URLs
urls = [('/', None), ('/relatos/', iso(S[-1]))] + [('/relatos/%s/' % s['slug'], iso(s)) for s in S] + \
       [('/autor/', None), ('/la-opinion-de-mis-abogados/', None), ('/contacto/', None),
        ('/privacidad/', None)]
(OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % '\n'.join(
    '  <url><loc>%s%s</loc>%s</url>' % (ORIGIN, u, '<lastmod>%s</lastmod>' % m if m else '') for u, m in urls), encoding='utf-8')
(OUT / 'robots.txt').write_text('User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % ORIGIN, encoding='utf-8')

# RSS feed: point FeedBurner's source here after launch
def rfc822(s):
    import datetime, email.utils
    return email.utils.format_datetime(datetime.datetime(int(s['y']), int(s['m']), int(s['d']), 9, 0, tzinfo=datetime.timezone.utc))
items = ''.join('''
<item><title>%s</title><link>%s/relatos/%s/</link><guid isPermaLink="true">%s/relatos/%s/</guid><pubDate>%s</pubDate><dc:creator>Isaac Vidal</dc:creator><description>%s</description><content:encoded><![CDATA[%s]]></content:encoded></item>''' % (
    esc(s['t']), ORIGIN, s['slug'], ORIGIN, s['slug'], rfc822(s), esc(text_of(s['html'])),
    re.sub(r'(href|src)="/', r'\1="%s/' % ORIGIN, fix_links(s['html'])).replace(']]>', ']]]]><![CDATA[>')) for s in reversed(S))
(OUT / 'relatos').mkdir(exist_ok=True)
(OUT / 'relatos' / 'feed.xml').write_text('''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:content="http://purl.org/rss/1.0/modules/content/" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:atom="http://www.w3.org/2005/Atom">
<channel><title>%s</title><link>%s/</link><description>%s</description><language>es</language>
<atom:link href="%s/relatos/feed.xml" rel="self" type="application/rss+xml"/>%s
</channel></rss>
''' % (SITE, ORIGIN, esc(HOME_DESC), ORIGIN, items), encoding='utf-8')

# Netlify: _redirects from the URL map, plus netlify.toml
import csv
red = ['# Generated from seo/redirect-map.csv. Old Squarespace URLs with no page on the new site.',
       '# Apex to www is handled by Netlify when www is the primary domain.']
red.append('/libro  %s  302!' % AMAZON)
red.append('/suscribete/*  /relatos/  301!')  # newsletter page removed Dec 18  # temporary on purpose: the book link can be repointed
for row in csv.DictReader(open(Path(__file__).with_name('redirect-map.csv'), encoding='utf-8')):
    if row['action'] != '301':
        continue
    old = row['old_url'].replace(ORIGIN, '')
    red.append('%s  %s  301!' % (old, row['new_path']))
    dec = __import__('urllib.parse').parse.unquote(old)
    if dec != old and '#' not in dec:
        red.append('%s  %s  301!' % (dec, row['new_path']))
# Jung archetype gallery pages on Squarespace (/heroe/<id>, /cuidador/<id>, ...) all fold into the story.
for arq in ['cuidador','heroe','bufn','explorador','mago','rebelde','amante','sabio','creativo','ciudadano','soberano','inocente']:
    red.append('/%s/*  /relatos/los-arquetipos-de-jung-y-la-resiliencia/  301!' % arq)
red.append('/relatos/tag/*  /relatos/  301!')
red.append('/relatos/category/*  /relatos/  301!')
(OUT / '_redirects').write_text('\n'.join(red) + '\n', encoding='utf-8')
(OUT / 'netlify.toml').write_text('''# Site is pre-built: publish this folder as is.
[build]
  publish = "."

[[headers]]
  for = "/img/*"
  [headers.values]
    Cache-Control = "public, max-age=31536000, immutable"

[[headers]]
  for = "/fonts/*"
  [headers.values]
    Cache-Control = "public, max-age=31536000, immutable"

[[headers]]
  for = "/art/*"
  [headers.values]
    Cache-Control = "public, max-age=604800"

[[headers]]
  for = "/relatos/feed.xml"
  [headers.values]
    Content-Type = "application/rss+xml; charset=utf-8"
''', encoding='utf-8')

print('pages:', len(list(OUT.rglob('index.html'))), 'sitemap urls:', len(urls), 'redirect lines:', len(red) - 2)
