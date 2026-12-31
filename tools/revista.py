# QualiCX Brasil - gerador das paginas da revista (executado pelo GitHub Actions).
# Artes das noticias: ilustracoes abstratas geradas aqui (SVG proprio), sem usar imagens dos veiculos.
import json, html, re, pathlib, datetime, hashlib, random
B = pathlib.Path('.')
SITE = 'https://qualicx.com.br/'
REPO = 'https://github.com/QualiCX-Brasil/qualicx-brasil.github.io'
EMAIL_EDITORIAL = 'editorial' + chr(64) + 'qualicx.com.br'
HOJE = datetime.date.today()
E = html.escape

# ---------------- Estilo ----------------
CSS = """
:root{--bg:#07090d;--bg2:#0d1118;--card:#111722;--card2:#161e2c;--line:#222c3b;--fg:#e8edf4;--muted:#93a1b5;--accent:#3b82f6;--accent2:#22d3ee;--warm:#f59e0b;--serif:'Fraunces',Georgia,serif;--sans:'Inter',system-ui,sans-serif}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.65 var(--sans)}
a{color:inherit;text-decoration:none}
p a{color:var(--accent2);text-decoration:underline;text-underline-offset:3px}
img,svg{display:block;max-width:100%}
.wrap{max-width:1180px;margin:0 auto;padding:0 20px}
.narrow{max-width:820px}
.masthead{padding:34px 0 22px;border-bottom:1px solid var(--line);display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap}
.masthead .brand{font:800 clamp(2.4rem,7vw,4rem)/1 var(--serif);letter-spacing:-.02em;margin-top:8px}
.masthead .brand span{color:var(--accent)}
.masthead .tagline{color:var(--muted);font-size:.95rem;max-width:420px;margin:0}
.edition{font:600 .74rem var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.kicker{display:inline-block;font:700 .72rem var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}
h1,h2,h3{font-family:var(--serif);letter-spacing:-.01em;line-height:1.15}
h1{font-size:clamp(2rem,5vw,3.1rem);margin:.3em 0 .4em}
h2.sec{font-size:1.6rem;margin:56px 0 18px;display:flex;align-items:center;gap:14px}
h2.sec:after{content:"";flex:1;height:1px;background:var(--line);order:1}
h2.sec a{font:600 .85rem var(--sans);color:var(--accent2);order:2;white-space:nowrap}
.lead{font-size:1.15rem;color:#c8d1de;max-width:720px}
.meta{color:var(--muted);font-size:.88rem}
.chip{display:inline-block;font:700 .66rem var(--sans);letter-spacing:.1em;text-transform:uppercase;padding:5px 10px;border-radius:999px;background:rgba(0,0,0,.5);backdrop-filter:blur(6px);color:#fff;border:1px solid rgba(255,255,255,.2)}
.featured{display:grid;grid-template-columns:1.5fr 1fr;gap:22px;margin-top:28px}
.feat-main{position:relative;border-radius:18px;overflow:hidden;min-height:440px;display:flex;align-items:flex-end;border:1px solid var(--line);transition:border-color .2s}
.feat-main .art{position:absolute;inset:0}.feat-main .art svg{width:100%;height:100%}
.feat-main .ov{position:relative;padding:28px;background:linear-gradient(180deg,rgba(7,9,13,0) 0%,rgba(7,9,13,.8) 40%,rgba(7,9,13,.96) 100%);width:100%}
.feat-main h3{font-size:clamp(1.5rem,3vw,2.2rem);margin:12px 0 8px}
.feat-side{display:flex;flex-direction:column;gap:12px}
.mini{display:grid;grid-template-columns:118px 1fr;gap:14px;align-items:center;padding:10px;border-radius:14px;background:var(--card);border:1px solid var(--line);transition:border-color .2s}
.mini:hover,.ncard:hover,.feat-main:hover,.arow:hover{border-color:var(--accent)}
.mini .art{border-radius:10px;overflow:hidden;aspect-ratio:4/3}.mini .art svg{width:100%;height:100%}
.mini h4{margin:4px 0;font:600 .95rem/1.35 var(--sans)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:20px}
.ncard{display:flex;flex-direction:column;border-radius:16px;overflow:hidden;background:var(--card);border:1px solid var(--line);transition:border-color .2s,transform .2s}
.ncard:hover{transform:translateY(-3px)}
.ncard .art{position:relative;aspect-ratio:16/9}.ncard .art svg{width:100%;height:100%}
.ncard .art .chip{position:absolute;left:12px;top:12px}
.ncard .body{padding:16px 18px 18px;display:flex;flex-direction:column;gap:8px;flex:1}
.ncard h3{font:600 1.03rem/1.4 var(--sans);margin:0}
.ncard .meta{margin-top:auto}
.src{position:absolute;left:12px;bottom:12px;display:flex;align-items:center;gap:8px;background:rgba(255,255,255,.94);color:#0b1220;font:700 .78rem var(--sans);padding:5px 12px 5px 6px;border-radius:999px;box-shadow:0 2px 10px rgba(0,0,0,.35)}.src img{width:20px;height:20px;border-radius:5px;display:block}.src.tr{left:auto;right:16px;top:16px;bottom:auto}.mini .art{position:relative}.mini .src{left:6px;bottom:6px;padding:4px}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 26px}
.filters button{font:600 .82rem var(--sans);padding:8px 14px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--fg);cursor:pointer}
.filters button.on{background:var(--accent);border-color:var(--accent)}
.band{margin-top:56px;border-radius:22px;overflow:hidden;display:grid;grid-template-columns:1fr 1.1fr;background:var(--card);border:1px solid var(--line)}
.band .art svg{width:100%;height:100%;min-height:280px}
.band .txt{padding:34px;align-self:center}
.band h3{font-size:1.9rem;margin:8px 0 12px}
.btn{display:inline-block;background:var(--accent);color:#fff;padding:12px 20px;border-radius:12px;font-weight:700;margin-top:10px;text-decoration:none!important}
.alist{display:grid;gap:14px}
.arow{display:grid;grid-template-columns:150px 1fr;gap:18px;align-items:center;padding:12px;border-radius:16px;background:var(--card);border:1px solid var(--line);transition:border-color .2s}
.arow .art{border-radius:12px;overflow:hidden;aspect-ratio:4/3}.arow .art svg{width:100%;height:100%}
.arow h3{font-size:1.2rem;margin:4px 0 6px}
.quote{font:500 clamp(1.4rem,3vw,2rem)/1.3 var(--serif);border-left:4px solid var(--accent);padding:6px 0 6px 22px;margin:48px 0}
.quote small{display:block;font:500 .9rem var(--sans);color:var(--muted);margin-top:8px}
.cols3{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px}
.box{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:22px}
.box h3{margin:0 0 8px;font-size:1.2rem}.box p{margin:0}
.steps{counter-reset:s;display:grid;gap:12px;padding:0;list-style:none}
.steps li{counter-increment:s;background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 18px 16px 66px;position:relative}
.steps li:before{content:counter(s,decimal-leading-zero);position:absolute;left:18px;top:13px;font:800 1.3rem var(--serif);color:var(--accent)}
.hero-art{border-radius:20px;overflow:hidden;border:1px solid var(--line);margin:24px 0 10px}.hero-art svg{width:100%;height:auto}
footer{margin-top:80px;border-top:1px solid var(--line);padding:36px 0 50px;color:var(--muted);font-size:.9rem}
footer .brand{font:800 1.5rem var(--serif);color:var(--fg)}footer .brand span{color:var(--accent)}
footer nav{display:flex;gap:16px;flex-wrap:wrap;margin:12px 0}footer nav a{color:var(--fg)}
@media(max-width:860px){.featured,.band{grid-template-columns:1fr!important}.feat-main{min-height:360px}.band .art{order:-1}.band .art svg{min-height:180px}.arow{grid-template-columns:96px 1fr}.mini{grid-template-columns:96px 1fr}.band .txt{padding:24px}}
"""
FONTS = '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 64 64\'%3E%3Crect width=\'64\' height=\'64\' rx=\'14\' fill=\'%2307101d\'/%3E%3Ctext x=\'32\' y=\'44\' font-family=\'Georgia,serif\' font-size=\'38\' font-weight=\'700\' text-anchor=\'middle\' fill=\'%2338bdf8\'%3EQ%3C/text%3E%3C/svg%3E"><link rel="alternate" type="application/rss+xml" title="QualiCX Brasil" href="https://qualicx.com.br/feed.xml"><link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,700;9..144,800&family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">'
(B/'assets').mkdir(exist_ok=True)
(B/'assets'/'qcx.css').write_text(CSS.strip() + '\n')

LINKS = [('', 'Início'), ('noticias.html', 'Notícias'), ('artigos.html', 'Artigos'), ('destaques.html', 'Destaques'), ('boas-praticas.html', 'Colaborações'),
         ('frases.html', 'Frases'), ('indicadores.html', 'Indicadores'), ('ferramentas.html', 'Ferramentas'), ('jogo.html', 'Jogo'), ('palestras.html', 'Palestras'), ('publique.html', 'Publique'), ('autor.html', 'Sobre'), ('author.html', 'English')]

def nav(prefix=''):
    home = prefix or './'
    a = ''.join(f'<a href="{prefix + h}" style="color:#c9d3e0;text-decoration:none;white-space:nowrap;padding:6px 10px;border-radius:8px">{t}</a>' for h, t in LINKS[1:])
    return ('<!--qcx-nav--><nav aria-label="Seções da revista" style="position:sticky;top:0;z-index:50;background:rgba(7,9,13,.9);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-bottom:1px solid #222c3b;font:600 14px/1 Inter,system-ui,sans-serif">'
            '<div style="max-width:1180px;margin:0 auto;padding:10px 14px;display:flex;align-items:center;overflow-x:auto;gap:2px;scrollbar-width:none">'
            f'<a href="{home}" style="color:#e8edf4;text-decoration:none;font:800 18px/1 Fraunces,Georgia,serif;padding:6px 14px 6px 6px;white-space:nowrap">QualiCX <span style="color:#3b82f6">Brasil</span></a>{a}</div></nav><!--/qcx-nav-->')

def injeta(p, prefix=''):
    t = p.read_text()
    t = re.sub(r'<!--qcx-nav-->.*?<!--/qcx-nav-->', '', t, flags=re.S)
    t = re.sub(r'(<body[^>]*>)', lambda m: m.group(1) + nav(prefix), t, count=1)
    t = t.replace('https://qualicx-brasil' + '.github.io', 'https://qualicx.com.br')
    for v, n in (('8b5c' + 'f6', '3b82f6'), ('a78b' + 'fa', '7dd3fc'), ('7c3a' + 'ed', '2563eb'), ('6d28' + 'd9', '1d4ed8'), ('c4b5' + 'fd', 'bae6fd')): t = t.replace('#' + v, '#' + n)
    p.write_text(t)

# ---------------- Arte generativa ----------------
CATS = [  # nome, regex, cores (fundo1, fundo2, destaque)
    ('Regulação e SAC', r'\b(SAC|decreto|procon|senacon|regras?|lei|consumidor\.gov|regula\w*|anatel|bacen|ans)\b', ('#0b1d3a', '#1e40af', '#f59e0b')),
    ('IA e tecnologia', r'\b(IA|AI|intelig[eê]ncia artificial|chatbots?|bots?|automa\w*|agentes?|plataformas?|digital|voz|dados|cloud|dynamics)\b', ('#042f2e', '#0e7490', '#7dd3fc')),
    ('Contact Center', r'(contact center|call center|central de atendimento|BPO|teleatendimento)', ('#0b1d3a', '#1d4ed8', '#22d3ee')),
    ('Varejo e e-commerce', r'(varejo|e-?commerce|black friday|loja|compra|marketplace)', ('#0c1e33', '#0369a1', '#fbbf24')),
    ('Experiência do cliente', r'.', ('#111827', '#1d4ed8', '#22d3ee')),
]
def categoria(t):
    for nome, rx, cores in CATS:
        if re.search(rx, t, re.I): return nome, cores
    return CATS[-1][0], CATS[-1][2]

def arte(seed, cores, w=640, h=360, rotulo=''):
    hx = hashlib.md5(seed.encode()).hexdigest()
    r = random.Random(hx)
    c1, c2, ac = cores
    uid = 'g' + hx[:8] + str(w)
    ang = r.randint(0, 360)
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Ilustração abstrata{(": " + E(rotulo)) if rotulo else ""}">',
         f'<defs><linearGradient id="{uid}a" gradientTransform="rotate({ang} .5 .5)"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>',
         f'<radialGradient id="{uid}b"><stop offset="0" stop-color="{ac}" stop-opacity=".8"/><stop offset="1" stop-color="{ac}" stop-opacity="0"/></radialGradient>',
         f'<pattern id="{uid}d" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#fff" fill-opacity=".13"/></pattern></defs>',
         f'<rect width="{w}" height="{h}" fill="url(#{uid}a)"/>']
    gx, gy = r.uniform(.2, .9) * w, r.uniform(.1, .6) * h
    p.append(f'<circle cx="{gx:.0f}" cy="{gy:.0f}" r="{r.uniform(.35,.6)*max(w,h):.0f}" fill="url(#{uid}b)" opacity=".5"/>')
    estilo = r.randint(0, 2)
    s = min(w, h) / 360
    if estilo == 0:   # aneis concentricos (sinal, voz)
        cx, cy = r.uniform(.55, .85) * w, r.uniform(.3, .65) * h
        for i in range(r.randint(5, 9)):
            p.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{(22 + i*r.uniform(20,30))*s:.0f}" fill="none" stroke="{ac if i==2 else "#fff"}" stroke-opacity="{.8 if i==2 else max(.06,.34 - i*.035):.2f}" stroke-width="{(2.5 if i==2 else 1.4)*s:.1f}"/>')
    elif estilo == 1:  # ondas (jornada)
        n = r.randint(4, 7)
        for i in range(n):
            y0 = h * (.3 + i * .1); a = r.uniform(16, 42) * s; seg = r.randint(3, 5); step = w / seg
            d = f'M0 {y0:.0f} ' + ' '.join(f'Q {step*k + step/2:.0f} {y0 + (a if k%2==0 else -a):.0f} {step*(k+1):.0f} {y0:.0f}' for k in range(seg))
            p.append(f'<path d="{d}" fill="none" stroke="{ac if i==1 else "#fff"}" stroke-opacity="{.85 if i==1 else .18}" stroke-width="{(3 if i==1 else 1.4)*s:.1f}"/>')
    else:              # barras (dados)
        n = r.randint(9, 14); x0 = w * .4; bw = (w * .55) / n; base = h * .84; hi = r.randint(n-5, n-2)
        for i in range(n):
            bh = h * r.uniform(.12, .55) * (1 + i / n * .5)
            p.append(f'<rect x="{x0 + i*bw:.0f}" y="{base-bh:.0f}" width="{bw*.6:.0f}" height="{bh:.0f}" rx="{3*s:.0f}" fill="{ac if i==hi else "#fff"}" fill-opacity="{.9 if i==hi else .15}"/>')
        p.append(f'<line x1="{x0-10:.0f}" y1="{base:.0f}" x2="{w*.97:.0f}" y2="{base:.0f}" stroke="#fff" stroke-opacity=".3"/>')
    p.append(f'<rect width="{w}" height="{h}" fill="url(#{uid}d)"/>')
    for _ in range(r.randint(3, 6)):
        p.append(f'<circle cx="{r.uniform(0,w):.0f}" cy="{r.uniform(0,h):.0f}" r="{r.uniform(2,5)*s:.1f}" fill="{ac}" fill-opacity=".9"/>')
    p.append('</svg>')
    return ''.join(p)

# ---------------- Estrutura de pagina ----------------
LD_SITE = ''
m = re.search(r'<script type="application/ld\+json">.*?</script>', (B/'index.html').read_text(), re.S)
if m and '"WebSite"' in m.group(0): LD_SITE = m.group(0)

def pagina(arq, titulo, desc, corpo, tipo='WebPage', ld=None, titulo_tag=None):
    ldj = ld or ('<script type="application/ld+json">' + json.dumps({'@context': 'https://schema.org', '@type': tipo, 'name': titulo, 'url': SITE + arq, 'inLanguage': 'pt-BR',
                 'isPartOf': {'@id': SITE + '#site'}, 'publisher': {'@id': 'https://orcid.org/0009-0000-1747-1392'}}, ensure_ascii=False) + '</script>')
    rodape = ''.join(f'<a href="{h or "./"}">{t}</a>' for h, t in LINKS)
    (B/(arq or 'index.html')).write_text(f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titulo_tag or (titulo + " | QualiCX Brasil"))}</title>
<meta name="description" content="{E(desc)}">
<meta name="author" content="André Luiz Maciel">
<link rel="canonical" href="{SITE}{arq}">
<meta name="theme-color" content="#07090d">
<meta property="og:type" content="website"><meta property="og:site_name" content="QualiCX Brasil"><meta property="og:title" content="{E(titulo)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{SITE}{arq}"><meta property="og:image" content="{SITE}img/og-qualicx.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="{SITE}img/og-qualicx.png">
{ldj}
{FONTS}
<link rel="stylesheet" href="assets/qcx.css">
</head><body>
<main>
{corpo}
</main>
<footer><div class="wrap"><div class="brand">QualiCX <span>Brasil</span></div>
<p>Revista independente de Qualidade, Customer Experience e Contact Center.</p>
<p><a class="btn" href="https://www.linkedin.com/company/qualicx-brasil/" target="_blank" rel="noopener">Siga a QualiCX Brasil no LinkedIn</a></p>
<nav>{rodape}</nav>
<p>Editor: <a href="autor.html">André Luiz Maciel</a> · ORCID <a href="https://orcid.org/0009-0000-1747-1392">0009-0000-1747-1392</a> · Textos sob licença CC BY 4.0, salvo indicação. Manchetes de terceiros pertencem aos respectivos veículos; as ilustrações são artes abstratas geradas pelo QualiCX Brasil.</p></div></footer>
</body></html>
''')

# ---------------- Dados ----------------
N = json.loads((B/'data'/'noticias.json').read_text()) if (B/'data'/'noticias.json').exists() else {'atualizado': '', 'itens': []}
IT = N['itens']
for i in IT:
    i['cat'], i['cores'] = categoria(i['titulo'])
atual = datetime.date.fromisoformat(N['atualizado']).strftime('%d/%m/%Y') if N['atualizado'] else '—'
def dbr(s): return datetime.date.fromisoformat(s).strftime('%d/%m/%Y')
def ext(i): return f'href="{E(i["link"])}" target="_blank" rel="noopener nofollow"'

def logo(i, so_icone=False, cls='src'):
    d = i.get('dominio')
    if not d: return ''
    nome = '' if so_icone else E(i['fonte'])
    return f'<span class="{cls}"><img src="https://www.google.com/s2/favicons?domain={E(d)}&sz=64" alt="" width="20" height="20" loading="lazy">{nome}</span>'
def ncard(i):
    return (f'<a class="ncard" data-cat="{E(i["cat"])}" {ext(i)}><div class="art">{arte(i["titulo"], i["cores"], rotulo=i["cat"])}<span class="chip">{E(i["cat"])}</span>{logo(i)}</div>'
            f'<div class="body"><h3>{E(i["titulo"])}</h3><span class="meta">{E(i["fonte"])} · {dbr(i["data"])}</span></div></a>')

ART = [('artigos/estudo-telecom-2026.html', 'Telecom: o cliente reclama mais de não conseguir sair do que de esperar na linha', 'Estudo nº 5, setorial: telecomunicações. Anatel: reclamações de cancelamento +29% em 2026 e +49,7% no 1º mês do novo Decreto do SAC.', '30/12/2026', '', ('#0b1d3a', '#7c3aed', '#f59e0b')),
       ('artigos/estudo-automotivo-2026.html', 'Setor automotivo: o cliente insiste, a empresa responde, o problema fica', 'Estudo nº 4, setorial: automotivo. Consumidor.gov.br, Fenabrave e Anfavea: só 20,1% das reclamações resolvidas no 3º tri/2026, quase metade da média.', '29/12/2026', '', ('#1a1206', '#b45309', '#3b82f6')),
       ('artigos/estudo-saude-2026.html', 'Plano de saúde: o cliente não reclama do atendimento, reclama de não ser atendido', 'Estudo nº 3, setorial: saúde suplementar. ANS e Consumidor.gov.br: reclamações NIP +19,3% em um ano; só 40,8% resolvidas segundo o beneficiário.', '15/12/2026', '', ('#0b1d3a', '#1d4ed8', '#34d399')),
       ('artigos/estudo-consorcios-2026.html', 'No consórcio, o problema nasce na venda: o que dizem as reclamações e o Banco Central', 'Estudo nº 2, setorial: consórcios. Consumidor.gov.br, Banco Central e ABAC: 25,3% resolvidas, contra 38,2% na média.', '06/12/2026', '', ('#0b1d3a', '#1d4ed8', '#a78bfa')),
       ('artigos/estudo-consumidor-gov-3t-2026.html', 'Responder não é resolver: o que 1,18 milhão de reclamações dizem antes do novo Decreto do SAC', 'Estudo trimestral nº 1: Consumidor.gov.br no 3º trimestre de 2026, cruzado com Banco Central e Anatel. 94,9% respondidas, 38,2% resolvidas.', '29/11/2026', '', ('#0b1d3a', '#1d4ed8', '#22d3ee')),
       ('artigos/decreto-sac-resolver.html', 'O novo Decreto do SAC não é sobre atender rápido. É sobre resolver.', 'O que o Decreto nº 13.135/2026 exige e como a Qualidade transforma velocidade em resolução.', '20/11/2026', '', ('#0b1d3a', '#1d4ed8', '#38bdf8')),
       ('artigos/expertise360-atendimento-protagonista.html', 'Expertise360: o que o atendimento protagonista ensina à área de Qualidade', 'Cobertura da palestra Atendimento Protagonista, de Gisele Paula, no evento da CSH.', '14/11/2026', '', ('#0b1d3a', '#1d4ed8', '#38bdf8')),
       ('artigos/reclame-aqui-armadilha.html', 'O Reclame Aqui é uma armadilha para as empresas?', 'Reputação pública, resolução no primeiro contato e experiência do cliente.', '06/11/2026', '10.5281/zenodo.24025962', ('#0c1e33', '#2563eb', '#f59e0b')),
       ('artigos/nao-so-de-call-center.html', 'Não Só de Call Center Vive a Experiência do Cliente', 'Qualidade estratégica, Voz do Cliente e análise de dados para transformar jornadas em resultados.', '28/04/2026', '10.5281/zenodo.23898804', ('#0b1d3a', '#1d4ed8', '#22d3ee')),
       ('artigos/qualidade-nao-e-controle.html', 'Qualidade não é controle. É alavanca estratégica de resultado', 'Da monitoria à leitura estatística do NPS.', '06/04/2026', '10.5281/zenodo.23891605', ('#0b1d3a', '#1d4ed8', '#22d3ee')),
       ('artigos/nps-com-rigor-estatistico.html', 'NPS com rigor estatístico', 'Como separar ruído de mudança real e descobrir o que move o indicador.', '02/11/2026', '', ('#042f2e', '#0f766e', '#7dd3fc'))]
CAPAS = {'artigos/qualidade-nao-e-controle.html': 'img/capas/qualidade-nao-e-controle.png', 'artigos/nao-so-de-call-center.html': 'img/capas/nao-so-de-call-center.png', 'artigos/expertise360-atendimento-protagonista.html': 'img/eventos/expertise360-andre-gisele.jpg'}
def capa_html(pg):
    f = CAPAS.get(pg)
    return f'<img src="{f}" alt="Capa do artigo" loading="lazy" style="width:100%;height:100%;object-fit:cover">' if f and (B/f).exists() else ''
def arow(a):
    doi = f' · DOI {a[4]}' if a[4] else (' · código aberto' if 'nps' in a[0] else '')
    return (f'<a class="arow" href="{a[0]}"><div class="art">{capa_html(a[0]) or arte(a[0], a[5], 400, 300, "artigo")}</div><div><span class="kicker">Artigo</span>'
            f'<h3>{E(a[1])}</h3><p class="meta" style="margin:0">{E(a[2])}<br>André Luiz Maciel · {a[3]}{doi}</p></div></a>')

PP_CORES = ('#0b1d3a', '#2563eb', '#22d3ee')
PUB_CORES = ('#0b1d3a', '#0e7490', '#f59e0b')

# ---------------- Início ----------------
if IT:
    f0 = IT[0]
    destaque = (f'<section class="featured"><a class="feat-main" {ext(f0)}><div class="art">{arte(f0["titulo"], f0["cores"], 900, 620, f0["cat"])}{logo(f0, cls="src tr")}</div>'
                f'<div class="ov"><span class="chip">{E(f0["cat"])}</span><h3>{E(f0["titulo"])}</h3><span class="meta">{E(f0["fonte"])} · {dbr(f0["data"])}</span></div></a>'
                '<div class="feat-side">' + ''.join(f'<a class="mini" {ext(i)}><div class="art">{arte(i["titulo"], i["cores"], 400, 300, i["cat"])}{logo(i, True)}</div><div><span class="kicker" style="font-size:.62rem">{E(i["cat"])}</span><h4>{E(i["titulo"])}</h4><span class="meta">{E(i["fonte"])}</span></div></a>' for i in IT[1:5]) +
                '</div></section>')
    mais = '<div class="grid">' + ''.join(ncard(i) for i in IT[5:13]) + '</div>'
else:
    destaque, mais = '<p class="meta">A curadoria semanal começa na próxima segunda-feira.</p>', ''
inicio = f'''<div class="wrap">
<header class="masthead"><div><div class="edition">Edição de {atual} · Curadoria semanal</div><h1 class="brand" style="margin-bottom:0">QualiCX <span>Brasil</span></h1></div>
<p class="tagline">Revista de Qualidade, Customer Experience e Contact Center. Notícias, artigos e boas práticas para quem transforma a Voz do Cliente em decisão.</p></header>
{destaque}
<h2 class="sec">Mais notícias da semana <a href="noticias.html">Ver todas →</a></h2>
{mais}
<div class="quote">“Não Só de Call Center Vive a Experiência do Cliente.”<small>André Luiz Maciel, editor</small></div>
<section class="band" style="grid-template-columns:1fr"><div class="txt"><span class="kicker">Jogo · grátis</span><h3>Alô, Atendimento! Você aguentaria esse atendente?</h3><p class="meta" style="font-size:1rem">Escolha o cenário, converse com um atendente cordial ou com um preso no processo quebrado e veja seu placar de CSAT, FCR e esforço do cliente.</p><a class="btn" href="jogo.html">Jogar agora</a></div></section>
<section class="band" style="grid-template-columns:200px 1fr;align-items:center"><div style="padding:28px"><img src="img/andre-luiz-maciel.jpg" alt="Foto de André Luiz Maciel" style="width:150px;height:150px;border-radius:50%;object-fit:cover;border:3px solid var(--line)"></div><div class="txt" style="padding-left:0"><span class="kicker">Editor</span><h3 style="font-size:1.5rem">André Luiz Maciel</h3><p class="meta" style="font-size:1rem">Coordenador de Qualidade, com foco em Customer Experience e análise de dados em Contact Center. Autor de “Qualidade não é controle. É alavanca estratégica de resultado”.</p><a class="btn" href="autor.html">Sobre o editor</a> <a class="btn" href="palestras.html" style="background:transparent;border:1px solid var(--line)">Palestras e eventos</a></div></section>
<h2 class="sec">Artigos <a href="artigos.html">Acervo →</a></h2>
<div class="alist">{"".join(arow(a) for a in ART[:3])}</div>
<section class="band" style="grid-template-columns:1fr 1.1fr"><div style="padding:30px;display:grid;grid-template-columns:repeat(3,1fr);gap:10px;align-content:center;background:linear-gradient(135deg,#0b1d3a,#0c2a4a)"><a href="indicadores.html" style="display:grid;place-items:center;height:64px;border-radius:14px;background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.35);color:#e8edf4;font-weight:800;text-decoration:none">NPS</a><a href="indicadores.html" style="display:grid;place-items:center;height:64px;border-radius:14px;background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.35);color:#e8edf4;font-weight:800;text-decoration:none">CSAT</a><a href="indicadores.html" style="display:grid;place-items:center;height:64px;border-radius:14px;background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.35);color:#e8edf4;font-weight:800;text-decoration:none">CES</a><a href="indicadores.html" style="display:grid;place-items:center;height:64px;border-radius:14px;background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.35);color:#e8edf4;font-weight:800;text-decoration:none">FCR</a><a href="indicadores.html" style="display:grid;place-items:center;height:64px;border-radius:14px;background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.35);color:#e8edf4;font-weight:800;text-decoration:none">TMA</a><a href="indicadores.html" style="display:grid;place-items:center;height:64px;border-radius:14px;background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.35);color:#e8edf4;font-weight:800;text-decoration:none">TME</a><a href="indicadores.html" style="display:grid;place-items:center;height:64px;border-radius:14px;background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.35);color:#e8edf4;font-weight:800;text-decoration:none">NS</a><a href="indicadores.html" style="display:grid;place-items:center;height:64px;border-radius:14px;background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.35);color:#e8edf4;font-weight:800;text-decoration:none">Abandono</a><a href="indicadores.html" style="display:grid;place-items:center;height:64px;border-radius:14px;background:rgba(56,189,248,.12);border:1px solid rgba(56,189,248,.35);color:#e8edf4;font-weight:800;text-decoration:none">Erlang C</a></div><div class="txt"><span class="kicker">Guia prático · Calculadoras</span><h3>Indicadores de CX: calcule e pratique</h3>
<p class="meta" style="font-size:1rem">Fórmulas, exemplos, dicas e armadilhas de NPS (com margem de erro), CSAT, CES, FCR, TMA, nível de serviço, abandono, ocupação e dimensionamento por Erlang C.</p><a class="btn" href="indicadores.html">Abrir as calculadoras</a></div></section>
<section class="band" style="grid-template-columns:1.1fr 1fr"><div class="txt"><span class="kicker">Colabore</span><h3>Publique seu artigo no QualiCX Brasil</h3>
<p class="meta" style="font-size:1rem">Profissionais, pesquisadores e líderes de CX podem enviar textos para avaliação editorial.</p><a class="btn" href="publique.html">Enviar proposta</a></div>
<div class="art">{arte("publique-banda", PUB_CORES, 700, 460, "colabore")}</div></section>
</div>'''
pagina('', 'QualiCX Brasil — Revista de Qualidade, CX e Contact Center',
       'QualiCX Brasil: revista de Qualidade, CX e Contact Center, com notícias semanais, artigos, estudos com dados abertos e ferramentas. Editor: André Luiz Maciel.',
       inicio, ld=LD_SITE or None, titulo_tag='QualiCX Brasil — Revista de Qualidade, CX e Contact Center')

# ---------------- Notícias ----------------
presentes = [c[0] for c in CATS if any(i['cat'] == c[0] for i in IT)]
filtros = '<div class="filters" role="group" aria-label="Filtrar por tema"><button class="on" data-f="">Todas</button>' + ''.join(f'<button data-f="{E(c)}">{E(c)}</button>' for c in presentes) + '</div>'
js = '<script>document.querySelectorAll(".filters button").forEach(b=>b.onclick=()=>{document.querySelectorAll(".filters button").forEach(x=>x.classList.toggle("on",x===b));const f=b.dataset.f;document.querySelectorAll(".ncard").forEach(c=>c.style.display=!f||c.dataset.cat===f?"":"none")})</script>'
pagina('noticias.html', 'Notícias da semana: CX, SAC e Contact Center',
       'Curadoria semanal de manchetes sobre experiência do cliente, SAC e Contact Center no Brasil.',
       f'''<div class="wrap"><header style="padding:36px 0 6px"><span class="kicker">Curadoria semanal · {atual}</span><h1>Notícias da semana</h1>
<p class="lead">Toda segunda-feira reunimos as manchetes mais recentes sobre experiência do cliente, SAC, Contact Center e defesa do consumidor.</p>
<p class="meta">Mostramos título, veículo e data; o conteúdo pertence aos veículos de origem e abre na fonte. As ilustrações são artes abstratas do QualiCX Brasil, organizadas por tema.</p></header>
{filtros}
<div class="grid">{"".join(ncard(i) for i in IT) or "<p class='meta'>A primeira curadoria será publicada na próxima atualização.</p>"}</div>
<p class="meta" style="margin-top:30px">Quer sugerir uma fonte para a curadoria? Use a página <a href="publique.html">Publique</a>.</p></div>{js}''', 'CollectionPage')

# ---------------- Artigos ----------------
pagina('artigos.html', 'Artigos', 'Artigos sobre Qualidade, Customer Experience e Contact Center publicados no QualiCX Brasil, com DOI.',
       f'''<div class="wrap narrow"><header style="padding:36px 0 10px"><span class="kicker">Acervo</span><h1>Artigos</h1>
<p class="lead">Textos autorais e colaborações sobre Qualidade, Voz do Cliente, indicadores e gestão de Contact Center. Os artigos com DOI têm registro permanente no Zenodo.</p></header>
<div class="alist">{"".join(arow(a) for a in ART)}</div>
<p class="meta" style="margin-top:28px">Tem um artigo sobre CX ou Contact Center? <a href="publique.html">Envie sua proposta</a>.</p></div>''', 'CollectionPage')

# ---------------- Boas práticas ----------------
pagina('boas-praticas.html', 'Colaborações: Projeto Promotor, iniciativa de qualidade em Contact Center',
       'O Projeto Promotor é uma iniciativa de qualidade em Contact Center desenvolvida em equipe, da qual André Luiz Maciel foi um dos colaboradores.',
       f'''<div class="wrap narrow"><header style="padding:36px 0 0"><span class="kicker">Projetos em que colaborei</span>
<h1>Projeto Promotor</h1>
<p class="lead">O Projeto Promotor é uma iniciativa de qualidade em Contact Center construída em equipe, da qual fui um dos colaboradores. Trabalhar nele ajudou a amadurecer o olhar crítico que defendo nesta revista: ir além da nota, investigar a causa e sustentar cada conclusão com dados.</p></header>
<div class="hero-art">{arte("boas-praticas-hero", PP_CORES, 1200, 460, "Projeto Promotor")}</div>
<div class="quote">“Qualidade não é controle. É alavanca estratégica de resultado.”<small>André Luiz Maciel</small></div>
<h2 class="sec">O que o projeto reúne</h2>
<div class="cols3">
<div class="box"><h3>Começa pela governança</h3><p class="meta">Metas de Qualidade ligadas a objetivos do negócio, papéis definidos e acompanhamento executivo com cadência D-1.</p></div>
<div class="box"><h3>Une números e escuta</h3><p class="meta">NPS, CSAT, FCR, rechamada e TMA lidos junto com a jornada e a voz do cliente, em busca da causa raiz.</p></div>
<div class="box"><h3>Alerta para prevenir</h3><p class="meta">Desvios críticos geram acionamento imediato e plano de ação com dono, prazo e evidência, sem caráter punitivo.</p></div>
<div class="box"><h3>Mede o efeito</h3><p class="meta">Toda ação é avaliada pelo antes e depois, e a camada estatística (NEXUS) verifica se a variação é real ou ruído.</p></div>
</div>
<h2 class="sec">As cinco fases do projeto</h2>
<ol class="steps">
<li><b>Zona qualitativa.</b> Monitorias com mapeamento de jornada, leitura comportamental e análise multicanal.</li>
<li><b>Alertas de qualidade.</b> Acionamento preventivo para desvios críticos e riscos operacionais.</li>
<li><b>Calibrações.</b> Alinhamento técnico entre avaliadores, líderes e operação.</li>
<li><b>Controle de ações.</b> Responsável, prazo, evidência e medição de impacto.</li>
<li><b>Ação estruturante de dados.</b> Consolidação, limpeza e correlação dos dados para a decisão.</li>
</ol>
<p><a class="btn" href="https://projetopromotor-nexus.base44.app/">Visitar o site do Projeto Promotor</a></p>
<p class="meta">Registro: DOI <a href="https://doi.org/10.5281/zenodo.23966325">10.5281/zenodo.23966325</a>. O projeto foi desenvolvido em equipe; os autores constam no registro. Esta página apresenta o projeto e a minha participação nele, e não constitui recomendação comercial. Resultados de aplicação só são divulgados com autorização e evidência.</p>
<h2 class="sec">Indique uma prática</h2>
<p>Conhece outra prática de Qualidade ou CX que merece destaque? <a href="publique.html">Envie para a redação</a>.</p></div>''', 'Article')

# ---------------- Publique ----------------
FORM = REPO + '/issues/new?template=submissao-artigo.yml'
canal_email = (f'<p>Prefere e-mail? Escreva para <a href="mailto:{EMAIL_EDITORIAL}">{EMAIL_EDITORIAL}</a> com o assunto “Submissão de artigo”.</p>' if EMAIL_EDITORIAL else '')
pagina('publique.html', 'Publique seu artigo no QualiCX Brasil',
       'Envie seu artigo sobre Customer Experience, Qualidade, SAC ou Contact Center para avaliação editorial do QualiCX Brasil.',
       f'''<div class="wrap narrow"><header style="padding:36px 0 0"><span class="kicker">Colabore</span><h1>Publique seu artigo</h1>
<p class="lead">O QualiCX Brasil recebe artigos de profissionais, pesquisadores e líderes de Customer Experience, Qualidade, SAC e Contact Center. Toda proposta passa por avaliação editorial antes da publicação.</p></header>
<div class="hero-art">{arte("publique-hero", PUB_CORES, 1200, 400, "colabore")}</div>
<div class="cols3">
<div class="box"><h3>O que publicamos</h3><p class="meta">Artigos técnicos, estudos de caso e análises com dados sobre CX, Qualidade, Voz do Cliente, indicadores, tecnologia e gestão de operações. Inéditos ou com republicação autorizada, de 800 a 2.500 palavras, em português.</p></div>
<div class="box"><h3>Critérios editoriais</h3><p class="meta">Números com fonte, contexto e limitações. Opinião, experiência, hipótese e resultado medido claramente separados. Sem publicidade disfarçada nem plágio.</p></div>
<div class="box"><h3>Direitos</h3><p class="meta">O autor mantém os direitos do texto; a publicação no site segue a licença CC BY 4.0, salvo combinação diferente. Sem dados de clientes ou empresas sem autorização.</p></div>
</div>
<h2 class="sec">Como enviar</h2>
<ol class="steps">
<li>Prepare título, resumo de até 200 palavras e o texto completo num link (Google Docs, PDF ou similar).</li>
<li>Preencha o formulário de submissão.</li>
<li>A redação responde em até 15 dias úteis.</li>
</ol>
<p><a class="btn" href="{FORM}" target="_blank" rel="noopener">Enviar proposta de artigo</a></p>
<p class="meta">O formulário usa o GitHub (é preciso uma conta gratuita) e a proposta fica visível publicamente; não inclua dados pessoais sensíveis nem informações confidenciais.</p>
{canal_email}</div>''')

# ---------------- Feed RSS e página 404 ----------------
import email.utils as _eu
def _rfc(d):
    dd = datetime.datetime.strptime(d, '%d/%m/%Y').replace(hour=12, tzinfo=datetime.timezone.utc)
    return _eu.format_datetime(dd)
itens = ''.join(f'<item><title>{E(a[1])}</title><link>{SITE}{a[0]}</link><guid>{SITE}{a[0]}</guid><pubDate>{_rfc(a[3])}</pubDate><description>{E(a[2])}</description></item>' for a in ART)
(B/'feed.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>QualiCX Brasil</title><link>' + SITE + '</link><description>Revista de Qualidade, Customer Experience e Contact Center</description><language>pt-BR</language>' + itens + '</channel></rss>')
pagina('404.html', 'Página não encontrada', 'A página procurada não existe no QualiCX Brasil.', '<div class="wrap narrow"><header style="padding:60px 0 0"><span class="kicker">Erro 404</span><h1>Página não encontrada</h1><p class="lead">O endereço pode ter mudado. Veja as <a href="noticias.html">notícias da semana</a>, os <a href="artigos.html">artigos</a> ou volte ao <a href="./">início</a>.</p></header></div>')

# ---------------- Capas de compartilhamento dos artigos ----------------
for _pg, _img in CAPAS.items():
    _p = B/_pg
    if _p.exists() and (B/_img).exists():
        _t = _p.read_text()
        _t = re.sub(r'<meta property="og:image" content="[^"]*">', lambda m: f'<meta property="og:image" content="{SITE}{_img}">', _t)
        if 'og:image' not in _t:
            _t = _t.replace('</head>', f'<meta property="og:image" content="{SITE}{_img}"><meta property="og:type" content="article">\n</head>', 1)
        if 'twitter:card' not in _t:
            _t = _t.replace('</head>', '<meta name="twitter:card" content="summary_large_image">\n</head>', 1)
        _p.write_text(_t)

# ---------------- Navegação nas demais páginas ----------------
for p in list(B.glob('*.html')):
    if not p.name.startswith('google'): injeta(p)
for p in B.glob('artigos/*.html'): injeta(p, '../')

# ---------------- Dominio proprio ----------------
(B/'CNAME').write_text('qualicx.com.br\n')
rb = B/'robots.txt'
if rb.exists(): rb.write_text(rb.read_text().replace('https://qualicx-brasil' + '.github.io', 'https://qualicx.com.br'))

# ---------------- Sitemap ----------------
urls = [''] + [p.name for p in sorted(B.glob('*.html')) if not p.name.startswith('google') and p.name not in ('index.html', 'projeto-promotor.html', '404.html')] + [f'artigos/{p.name}' for p in sorted(B.glob('artigos/*.html'))]
(B/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{SITE}{u}</loc><lastmod>{HOJE}</lastmod></url>\n' for u in urls) + '</urlset>\n')
print('ok', len(urls), 'urls', len(IT), 'noticias')
