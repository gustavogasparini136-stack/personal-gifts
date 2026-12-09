#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Blog da Personal Gift's — gerador diário + construtor das páginas.

Uso:
  python blog/gerar_post.py --build              reconstrói o HTML a partir de blog/posts/*.md
  python blog/gerar_post.py --novo --build       escreve um post novo com a Claude e reconstrói
  python blog/gerar_post.py --novo --tema "..."  força um tema específico
  python blog/gerar_post.py --listar-temas       mostra o banco de temas e quais já foram usados

Fontes:  blog/posts/*.md   (um arquivo por post, com cabeçalho entre --- ---)
Saída:   lp/blog/index.html, lp/blog/posts/<slug>.html, lp/blog/feed.xml
         e o bloco <!-- BLOG:START --> … <!-- BLOG:END --> dentro de lp/index.html

Credenciais (só para --novo): `ant auth login` ou a variável ANTHROPIC_API_KEY.
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import os
import random
import re
import sys
import unicodedata
from pathlib import Path

for _s in (sys.stdout, sys.stderr):  # acentos corretos no console/log do Windows
    try: _s.reconfigure(encoding="utf-8")
    except Exception: pass

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "blog" / "posts"
LP = ROOT / "lp"
OUT = LP / "blog"
OUT_POSTS = OUT / "posts"

SITE_URL = os.environ.get("SITE_URL", "https://personalgifts.com.br").rstrip("/")
WA = "5511996070227"
MODEL = "claude-opus-5-5"

CATEGORIAS = ["Ideias", "Por que personalizar", "Datas comemorativas", "Dicas de compra", "Tendências"]

# capas disponíveis em lp/img, por categoria (o gerador sorteia uma)
CAPAS = {
    "Ideias": ["n02.jpg", "n15.jpg", "n22.jpg", "n27.jpg", "n29.jpg", "n13.jpg", "n17.jpg"],
    "Por que personalizar": ["n19.jpg", "n18.jpg", "n12.jpg", "n33.jpg", "n01.jpg", "n34.jpg"],
    "Datas comemorativas": ["n30.jpg", "n14.jpg", "n03.jpg", "n08.jpg", "n24.jpg", "n31.jpg"],
    "Dicas de compra": ["n28.jpg", "n32.jpg", "n10.jpg", "n20.jpg", "n09.jpg"],
    "Tendências": ["n21.jpg", "n29.jpg", "n11.jpg", "n05.jpg", "n16.jpg", "n04.jpg"],
}

# banco de temas (id curto -> briefing). O id vai no cabeçalho do post para não repetir.
TEMAS = {
    "kit-fim-de-ano-planejamento": "Como planejar o kit de fim de ano da empresa: prazos, quantidades e o que decidir primeiro",
    "caixa-personalizada-valor": "Por que a caixa personalizada vale tanto quanto o brinde que vai dentro",
    "welcome-kit-onboarding": "O que colocar em um welcome kit de onboarding que o novo colaborador realmente usa",
    "brindes-sustentaveis": "Brindes sustentáveis (bambu, cortiça, algodão, vidro): quando fazem sentido e como comunicar",
    "verba-por-pessoa": "Como definir a verba por pessoa em presentes corporativos sem perder qualidade",
    "kit-cafe": "Kit café como presente corporativo: combinações que funcionam para qualquer perfil",
    "kit-vinho-espumante": "Kit vinho ou espumante: como escolher o rótulo, a taça e a apresentação",
    "presentes-clientes-vip": "Presentes para clientes VIP: como fugir do óbvio e ser lembrado",
    "brindes-eventos-convencoes": "Brindes para convenções e eventos: o que o participante leva para casa (e o que vai para o lixo)",
    "dia-das-maes-empresa": "Dia das Mães na empresa: ideias de presente que respeitam a diversidade do time",
    "dia-dos-pais-empresa": "Dia dos Pais na empresa: ideias de kit que fogem do clichê",
    "festa-junina-corporativa": "Kits de festa junina para empresas: tradição com acabamento premium",
    "pascoa-corporativa": "Páscoa corporativa além do ovo de chocolate",
    "dia-da-mulher": "Dia Internacional da Mulher: como presentear com intenção, não com estereótipo",
    "dia-do-cliente": "Dia do Cliente (15 de setembro): ações de relacionamento com presentes personalizados",
    "aniversario-empresa": "Aniversário da empresa: kits comemorativos que contam a história da marca",
    "premiacao-trofeu": "Troféus e placas personalizadas: como reconhecer resultados com elegância",
    "brinde-tecnologico": "Brindes tecnológicos (carregadores, cabos, caixas de som): o que vale personalizar",
    "cadernos-papelaria": "Cadernos e papelaria personalizada: por que continuam funcionando no mundo digital",
    "garrafa-termica-copo": "Garrafas e copos térmicos personalizados: o brinde que vira hábito",
    "sacolas-ecobags": "Sacolas e ecobags personalizadas: visibilidade de marca que circula pela cidade",
    "necessaire-kit-viagem": "Necessaires e kits de viagem para equipes que vivem em aeroportos",
    "home-office-kit": "Kit para quem trabalha em casa: como presentear um time remoto",
    "kit-gourmet": "Kit gourmet corporativo: curadoria de produtos artesanais com a cara da marca",
    "velas-aromas": "Velas e aromas como presente corporativo: quando e para quem",
    "embalagem-unboxing": "A experiência de abrir o presente: como pensar o unboxing de um kit corporativo",
    "fita-cores-marca": "Fitas, laços e cores da marca: detalhes que transformam uma caixa comum",
    "tag-mensagem-personalizada": "Tags e cartões com mensagem: o toque pessoal que a logística não pode esquecer",
    "quantidade-minima-producao": "Quantidade mínima, prazo e produção em volume: o que muda de 50 para 5.000 kits",
    "logistica-entrega-nacional": "Entrega em todo o Brasil: como organizar o envio de kits para times distribuídos",
    "erros-comuns-brindes": "Sete erros comuns ao comprar brindes corporativos (e como evitar)",
    "brinde-barato-vs-valor": "Brinde barato sai caro: como pensar custo por impacto",
    "presentes-para-parceiros": "Presentes para parceiros e fornecedores: fortalecer relações sem exagerar",
    "endomarketing-kits": "Kits de endomarketing: campanhas internas que o time lembra",
    "lancamento-produto-kit": "Kit de lançamento de produto para imprensa e influenciadores",
    "kit-tematico-cultura": "Kits temáticos que traduzem a cultura da empresa em objetos",
    "cores-tendencias-ano": "Cores e materiais em alta nos presentes corporativos deste ano",
    "personalizacao-tecnicas": "Gravação a laser, serigrafia, bordado, hot stamping: qual técnica para cada item",
    "briefing-perfeito": "Como fazer um briefing de presente corporativo que acelera o orçamento",
    "checklist-fim-de-ano": "Checklist de fim de ano para RH e marketing: do briefing à entrega",
    "presentes-saude-bem-estar": "Presentes de saúde e bem-estar para equipes: do kit spa ao kit esportivo",
    "chocolates-corporativos": "Chocolates personalizados: como escolher, embalar e enviar sem derreter a experiência",
    "kit-boas-festas-remoto": "Boas festas para times remotos: como chegar na casa de cada um com cuidado",
    "presente-aposentadoria": "Presente de aposentadoria e despedida: homenagear com classe",
    "diversidade-presentes": "Presentes corporativos inclusivos: pensando em todos os perfis do time",
    "roi-presentes": "Dá para medir o retorno de um presente corporativo? O que acompanhar",
    "storytelling-kit": "Kits com história: como um presente conta a narrativa da marca",
    "kit-churrasco": "Kit churrasco e tábuas personalizadas: o presente que vira encontro",
    "trofeus-metas": "Celebrar metas batidas: ideias além do bônus",
    "primeiro-pedido-guia": "Primeiro pedido de brindes corporativos: um guia para quem nunca comprou",
}

# temas que ganham prioridade conforme o mês (antecedência para a empresa planejar)
SAZONAL = {
    1: ["primeiro-pedido-guia", "dia-da-mulher", "briefing-perfeito"],
    2: ["dia-da-mulher", "pascoa-corporativa"],
    3: ["pascoa-corporativa", "dia-das-maes-empresa"],
    4: ["dia-das-maes-empresa", "festa-junina-corporativa"],
    5: ["festa-junina-corporativa", "dia-dos-pais-empresa"],
    6: ["dia-dos-pais-empresa", "dia-do-cliente"],
    7: ["dia-do-cliente", "kit-fim-de-ano-planejamento"],
    8: ["kit-fim-de-ano-planejamento", "checklist-fim-de-ano", "dia-do-cliente"],
    9: ["kit-fim-de-ano-planejamento", "checklist-fim-de-ano", "quantidade-minima-producao"],
    10: ["checklist-fim-de-ano", "kit-boas-festas-remoto", "logistica-entrega-nacional"],
    11: ["kit-boas-festas-remoto", "logistica-entrega-nacional", "kit-vinho-espumante"],
    12: ["welcome-kit-onboarding", "primeiro-pedido-guia", "cores-tendencias-ano"],
}

MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto",
         "setembro", "outubro", "novembro", "dezembro"]


# ---------------------------------------------------------------- utilidades
def slugify(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-zA-Z0-9]+", "-", s).strip("-").lower()
    return s[:80]


def data_br(d: dt.date) -> str:
    return f"{d.day} de {MESES[d.month - 1]} de {d.year}"


def tempo_leitura(texto: str) -> int:
    return max(2, round(len(texto.split()) / 200))


def esc(s: str) -> str:
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- markdown mínimo
def inline(s: str) -> str:
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", s)
    s = re.sub(r"\[(.+?)\]\((https?://[^\s)]+|[^\s)]+)\)", r'<a href="\2">\1</a>', s)
    return s


def md_para_html(md: str) -> str:
    out, para, lista, tipo_lista, quote = [], [], [], None, []

    def flush_para():
        if para:
            out.append("<p>" + inline(" ".join(para)) + "</p>")
            para.clear()

    def flush_lista():
        nonlocal tipo_lista
        if lista:
            tag = "ol" if tipo_lista == "ol" else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(i)}</li>" for i in lista) + f"</{tag}>")
            lista.clear()
        tipo_lista = None

    def flush_quote():
        if quote:
            out.append("<blockquote><p>" + inline(" ".join(quote)) + "</p></blockquote>")
            quote.clear()

    for raw in md.splitlines():
        line = raw.rstrip()
        if not line.strip():
            flush_para(); flush_lista(); flush_quote(); continue
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            flush_para(); flush_lista(); flush_quote()
            n = min(len(m.group(1)) + 1, 4)  # '#' vira h2 (h1 é o título da página)
            out.append(f"<h{n}>{inline(m.group(2))}</h{n}>"); continue
        m = re.match(r"^\s*[-*]\s+(.*)", line)
        if m:
            flush_para(); flush_quote()
            if tipo_lista == "ol": flush_lista()
            tipo_lista = "ul"; lista.append(m.group(1)); continue
        m = re.match(r"^\s*\d+[.)]\s+(.*)", line)
        if m:
            flush_para(); flush_quote()
            if tipo_lista == "ul": flush_lista()
            tipo_lista = "ol"; lista.append(m.group(1)); continue
        m = re.match(r"^>\s?(.*)", line)
        if m:
            flush_para(); flush_lista(); quote.append(m.group(1)); continue
        if line.strip() in ("---", "***"):
            flush_para(); flush_lista(); flush_quote(); out.append("<hr>"); continue
        flush_lista(); flush_quote(); para.append(line.strip())
    flush_para(); flush_lista(); flush_quote()
    return "\n".join(out)


# ---------------------------------------------------------------- posts (.md)
def ler_post(p: Path) -> dict | None:
    txt = p.read_text(encoding="utf-8")
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", txt, re.S)
    if not m:
        print(f"[aviso] {p.name}: sem cabeçalho ---, ignorado"); return None
    meta = {}
    for ln in m.group(1).splitlines():
        if ":" in ln:
            k, v = ln.split(":", 1); meta[k.strip().lower()] = v.strip()
    try:
        data = dt.date.fromisoformat(meta.get("data", ""))
    except ValueError:
        print(f"[aviso] {p.name}: data inválida, ignorado"); return None
    titulo = meta.get("titulo", "").strip()
    if not titulo:
        print(f"[aviso] {p.name}: sem título, ignorado"); return None
    cat = meta.get("categoria", "Ideias")
    if cat not in CATEGORIAS: cat = "Ideias"
    corpo = m.group(2).strip()
    return {
        "arquivo": p, "titulo": titulo, "data": data, "categoria": cat,
        "resumo": meta.get("resumo", "").strip(), "tema": meta.get("tema", "").strip(),
        "capa": meta.get("capa", "").strip() or random.choice(CAPAS[cat]),
        "slug": meta.get("slug", "").strip() or slugify(titulo),
        "corpo_md": corpo, "corpo_html": md_para_html(corpo), "min": tempo_leitura(corpo),
    }


def carregar_posts() -> list[dict]:
    posts = [p for p in (ler_post(f) for f in sorted(SRC.glob("*.md"))) if p]
    posts.sort(key=lambda p: (p["data"], p["arquivo"].name), reverse=True)
    return posts


# ---------------------------------------------------------------- templates
HEAD = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{og_image}">
<meta property="og:type" content="{og_type}">
<link rel="alternate" type="application/rss+xml" title="Blog Personal Gift's" href="{site}/blog/feed.xml">
<link rel="icon" href="{rel}/img/logo.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Montserrat:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{css}">
{extra_head}
</head>
<body>
<header class="hdr">
  <div class="wrap nav">
    <a class="logo" href="{rel}/" aria-label="Personal Gift's"><img src="{rel}/img/logo.png" alt="Personal Gift's"></a>
    <nav class="nav-links">
      <a href="{rel}/#solucoes">Soluções</a><a href="{rel}/#kit3d">Monte seu kit</a><a href="{rel}/#portfolio">Portfólio</a><a href="{blog}">Blog</a>
    </nav>
    <a class="btn btn-gold" href="{wa_url}" target="_blank" rel="noopener">Pedir orçamento</a>
  </div>
</header>
"""

FOOT = """
<footer>
  <div class="wrap">
    <img src="{rel}/img/logo.png" alt="Personal Gift's">
    <span>© {ano} Personal Gift's · Presentes corporativos · São Paulo · Entrega em todo o Brasil</span>
  </div>
</footer>
<a class="wa-float" href="{wa_url}" target="_blank" rel="noopener" aria-label="Falar no WhatsApp"><svg viewBox="0 0 24 24" width="26" height="26"><path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5.1-1.3A10 10 0 1 0 12 2zm0 18.2a8.2 8.2 0 0 1-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1 1 12 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8-.2-.1-.4-.1-.6.1l-.8 1c-.1.2-.3.2-.5.1a6.7 6.7 0 0 1-3.3-2.9c-.3-.4.2-.4.7-1.3.1-.2 0-.3 0-.5l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5c-.2 0-.5.1-.7.3-.2.3-.9.9-.9 2.2s.9 2.5 1.1 2.7c.1.2 1.9 2.9 4.6 4 1.7.7 2.3.8 3.1.7.5-.1 1.5-.6 1.7-1.2.2-.6.2-1.1.2-1.2-.1-.1-.3-.2-.5-.3z"/></svg></a>
</body>
</html>
"""


def wa_url(texto: str) -> str:
    from urllib.parse import quote
    return f"https://wa.me/{WA}?text={quote(texto)}"


def card(p: dict, rel_img: str, rel_post: str, destaque: bool = False) -> str:
    cls = "card destaque" if destaque else "card"
    return (f'<a class="{cls}" href="{rel_post}{p["slug"]}.html">'
            f'<div class="card-img"><img src="{rel_img}/img/{p["capa"]}" alt="" loading="lazy"></div>'
            f'<div class="card-in"><div class="meta">{esc(p["categoria"])} · {data_br(p["data"])}</div>'
            f'<h3>{esc(p["titulo"])}</h3><p>{esc(p["resumo"])}</p><span class="more">Ler artigo</span></div></a>')


def render_index(posts: list[dict]) -> str:
    wa = wa_url("Olá! Vim pelo blog da Personal Gift's e gostaria de um orçamento.")
    head = HEAD.format(title="Blog | Personal Gift's — ideias de presentes corporativos personalizados",
                       desc="Ideias, tendências e dicas de compra de presentes corporativos personalizados, publicadas toda manhã pela Personal Gift's.",
                       canonical=f"{SITE_URL}/blog/", og_image=f"{SITE_URL}/img/n31.jpg", og_type="website",
                       site=SITE_URL, rel="..", css="blog.css", blog="./", wa_url=wa, extra_head="")
    cards = "".join(card(p, "..", "posts/", destaque=(i == 0)) for i, p in enumerate(posts))
    body = f"""
<section class="band">
  <div class="wrap">
    <div class="eyebrow">Blog</div>
    <h1>Ideias para presentear <em>com intenção</em>.</h1>
    <p class="lead">Um artigo novo toda manhã sobre kits, brindes, datas comemorativas e como escolher bem. Para quem cuida de pessoas, marca e relacionamento.</p>
  </div>
</section>
<section class="light">
  <div class="wrap">
    <div class="grid">{cards}</div>
    {'' if posts else '<p class="vazio">Os primeiros artigos chegam em breve.</p>'}
  </div>
</section>
<section class="cta-band">
  <div class="wrap">
    <div class="eyebrow">Vamos conversar?</div>
    <h2>Tem um projeto em mente? Peça um <em>orçamento</em>.</h2>
    <a class="btn btn-gold" href="{wa}" target="_blank" rel="noopener">Falar no WhatsApp</a>
  </div>
</section>
"""
    return head + body + FOOT.format(rel="..", ano=dt.date.today().year, wa_url=wa)


def render_post(p: dict, posts: list[dict]) -> str:
    wa = wa_url(f"Olá! Li o artigo \"{p['titulo']}\" no blog da Personal Gift's e gostaria de um orçamento.")
    url = f"{SITE_URL}/blog/posts/{p['slug']}.html"
    ld = json.dumps({
        "@context": "https://schema.org", "@type": "BlogPosting", "headline": p["titulo"],
        "description": p["resumo"], "datePublished": p["data"].isoformat(),
        "image": f"{SITE_URL}/img/{p['capa']}", "mainEntityOfPage": url,
        "author": {"@type": "Organization", "name": "Personal Gift's"},
        "publisher": {"@type": "Organization", "name": "Personal Gift's", "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/img/logo.png"}},
    }, ensure_ascii=False)
    head = HEAD.format(title=f"{p['titulo']} | Blog Personal Gift's", desc=p["resumo"], canonical=url,
                       og_image=f"{SITE_URL}/img/{p['capa']}", og_type="article", site=SITE_URL,
                       rel="../..", css="../blog.css", blog="../", wa_url=wa,
                       extra_head=f'<script type="application/ld+json">{ld}</script>')
    outros = [q for q in posts if q["slug"] != p["slug"]][:3]
    relacionados = "".join(card(q, "../..", "./") for q in outros)
    body = f"""
<article>
<section class="band post-band">
  <div class="wrap narrow">
    <div class="eyebrow"><a href="../">Blog</a> · {esc(p["categoria"])}</div>
    <h1>{esc(p["titulo"])}</h1>
    <p class="lead">{esc(p["resumo"])}</p>
    <div class="meta">{data_br(p["data"])} · {p["min"]} min de leitura</div>
  </div>
</section>
<section class="light">
  <div class="wrap narrow">
    <figure class="capa"><img src="../../img/{p["capa"]}" alt=""></figure>
    <div class="prose">
{p["corpo_html"]}
    </div>
    <div class="post-cta">
      <div>
        <div class="eyebrow">Personal Gift's</div>
        <h2>Quer um kit assim para a sua empresa?</h2>
        <p>Conte o objetivo, a quantidade e a data. A proposta chega alinhada à verba, sem compromisso.</p>
      </div>
      <a class="btn btn-gold" href="{wa}" target="_blank" rel="noopener">Pedir orçamento</a>
    </div>
  </div>
</section>
</article>
{'<section class="light related"><div class="wrap"><div class="eyebrow">Leia também</div><div class="grid">' + relacionados + '</div></div></section>' if outros else ''}
"""
    return head + body + FOOT.format(rel="../..", ano=dt.date.today().year, wa_url=wa)


def render_feed(posts: list[dict]) -> str:
    itens = []
    for p in posts[:30]:
        url = f"{SITE_URL}/blog/posts/{p['slug']}.html"
        pub = dt.datetime.combine(p["data"], dt.time(7, 0)).strftime("%a, %d %b %Y %H:%M:%S -0300")
        itens.append(f"<item><title>{esc(p['titulo'])}</title><link>{url}</link><guid>{url}</guid>"
                     f"<pubDate>{pub}</pubDate><category>{esc(p['categoria'])}</category>"
                     f"<description>{esc(p['resumo'])}</description></item>")
    return ('<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
            f"<title>Blog Personal Gift's</title><link>{SITE_URL}/blog/</link>"
            "<description>Ideias e dicas de presentes corporativos personalizados</description><language>pt-BR</language>"
            + "".join(itens) + "</channel></rss>")


def atualizar_lp(posts: list[dict]) -> None:
    idx = LP / "index.html"
    if not idx.exists():
        print("[aviso] lp/index.html não encontrado; vitrine não atualizada"); return
    s = idx.read_text(encoding="utf-8")
    ini, fim = "<!-- BLOG:START -->", "<!-- BLOG:END -->"
    if ini not in s or fim not in s:
        print("[aviso] marcadores BLOG:START/END não encontrados em lp/index.html"); return
    cards = "\n".join(
        f'      <a class="bc" href="blog/posts/{p["slug"]}.html"><img src="img/{p["capa"]}" alt="" loading="lazy">'
        f'<div class="in"><div class="meta">{esc(p["categoria"])} · {data_br(p["data"])}</div>'
        f'<h3>{esc(p["titulo"])}</h3><p>{esc(p["resumo"])}</p></div></a>'
        for p in posts[:3])
    a, b = s.index(ini) + len(ini), s.index(fim)
    s = s[:a] + "\n" + cards + "\n" + s[b:]
    idx.write_text(s, encoding="utf-8")


def build() -> list[dict]:
    posts = carregar_posts()
    OUT_POSTS.mkdir(parents=True, exist_ok=True)
    for old in OUT_POSTS.glob("*.html"):
        old.unlink()
    for p in posts:
        (OUT_POSTS / f"{p['slug']}.html").write_text(render_post(p, posts), encoding="utf-8")
    (OUT / "index.html").write_text(render_index(posts), encoding="utf-8")
    (OUT / "feed.xml").write_text(render_feed(posts), encoding="utf-8")
    atualizar_lp(posts)
    print(f"[ok] {len(posts)} posts publicados em {OUT.relative_to(ROOT)}")
    return posts


# ---------------------------------------------------------------- geração com a Claude
SYSTEM = """Você escreve o blog da Personal Gift's, empresa de São Paulo especializada em presentes corporativos personalizados (kits, brindes, caixas, datas comemorativas, eventos, onboarding), fundada em 2006, com produção própria, entrega em todo o Brasil e clientes como Unilever, Shell, Ford, MetLife, Roche, Abbott e Danone.

Leitores: profissionais de RH, marketing, compras, comunicação interna e gestores de eventos que precisam decidir presentes para equipes, clientes e parceiros.

Voz: profissional, elegante, direta e útil. Português do Brasil. Frases curtas. Sem exageros, sem clichês de marketing, sem emojis. Fale como quem já produziu milhares de kits e sabe onde as empresas erram. Dê exemplos concretos de itens, combinações e situações. Nunca invente preços, prazos exatos, estatísticas ou nomes de pessoas. Não cite pessoas da empresa. Pode citar a Personal Gift's uma ou duas vezes, com naturalidade, e terminar com um convite discreto para pedir um orçamento.

Formato do artigo: entre 600 e 900 palavras. Use subtítulos (## ), listas quando ajudarem e no máximo uma citação em bloco. Comece com um parágrafo que prenda, sem repetir o título. Termine com um parágrafo curto de fechamento."""

PROMPT = """Escreva o artigo de hoje para o blog.

Tema: {tema}
Categoria sugerida: {categoria}
Mês de publicação: {mes}
Títulos já publicados (não repita assunto nem ângulo): {titulos}

Responda EXATAMENTE neste formato, sem nada antes ou depois:
TITULO: <título com no máximo 70 caracteres, sem ponto final>
RESUMO: <uma frase de até 160 caracteres que resume o artigo>
CATEGORIA: <uma destas: {categorias}>
---
<corpo do artigo em Markdown>"""


def escolher_tema(posts: list[dict]) -> tuple[str, str]:
    usados = {p["tema"] for p in posts if p["tema"]}
    mes = dt.date.today().month
    prioridade = [t for t in SAZONAL.get(mes, []) if t not in usados]
    livres = [t for t in TEMAS if t not in usados]
    if prioridade and random.random() < 0.6:
        tid = random.choice(prioridade)
    elif livres:
        tid = random.choice(livres)
    else:  # todos usados: repete tema com ângulo novo
        tid = random.choice(list(TEMAS))
        return tid, TEMAS[tid] + " (já abordado antes: traga um ângulo totalmente novo)"
    return tid, TEMAS[tid]


def categoria_para(tid: str) -> str:
    if any(k in tid for k in ("maes", "pais", "junina", "pascoa", "mulher", "cliente", "aniversario", "boas-festas", "fim-de-ano")):
        return "Datas comemorativas"
    if any(k in tid for k in ("verba", "erros", "barato", "quantidade", "logistica", "briefing", "checklist", "primeiro-pedido", "roi")):
        return "Dicas de compra"
    if any(k in tid for k in ("caixa", "fita", "tag", "unboxing", "tecnicas", "storytelling")):
        return "Por que personalizar"
    if any(k in tid for k in ("sustent", "tendenc", "cores", "home-office", "diversidade")):
        return "Tendências"
    return "Ideias"


def gerar_post(tema_forcado: str | None) -> Path:
    try:
        import anthropic
    except ImportError:
        sys.exit("Instale o SDK: pip install anthropic")
    posts = carregar_posts()
    if tema_forcado:
        tid, tema = slugify(tema_forcado)[:40], tema_forcado
    else:
        tid, tema = escolher_tema(posts)
    categoria = categoria_para(tid)
    hoje = dt.date.today()
    titulos = "; ".join(p["titulo"] for p in posts[:40]) or "nenhum"
    prompt = PROMPT.format(tema=tema, categoria=categoria, mes=MESES[hoje.month - 1],
                          titulos=titulos, categorias=", ".join(CATEGORIAS))
    client = anthropic.Anthropic()
    print(f"[claude] tema: {tema}")
    try:
        with client.beta.messages.stream(
            model=MODEL, max_tokens=16000,
            betas=["server-side-fallback-2026-07-01"], fallbacks="default",
            output_config={"effort": "high"},
            system=SYSTEM, messages=[{"role": "user", "content": prompt}],
        ) as stream:
            msg = stream.get_final_message()
    except TypeError:  # SDK antigo sem `fallbacks`
        with client.messages.stream(
            model=MODEL, max_tokens=16000, output_config={"effort": "high"},
            system=SYSTEM, messages=[{"role": "user", "content": prompt}],
        ) as stream:
            msg = stream.get_final_message()
    if msg.stop_reason == "refusal":
        sys.exit(f"A Claude recusou este tema ({getattr(msg.stop_details, 'category', '?')}). Rode de novo ou force outro tema com --tema.")
    texto = "".join(b.text for b in msg.content if b.type == "text").strip()
    m = re.match(r"TITULO:\s*(.+?)\s*\nRESUMO:\s*(.+?)\s*\nCATEGORIA:\s*(.+?)\s*\n---\s*\n(.*)$", texto, re.S)
    if not m:
        sys.exit("Resposta fora do formato esperado:\n" + texto[:800])
    titulo, resumo, cat, corpo = m.group(1).strip(), m.group(2).strip(), m.group(3).strip(), m.group(4).strip()
    if cat not in CATEGORIAS: cat = categoria
    slug = slugify(titulo)
    destino = SRC / f"{hoje.isoformat()}-{slug}.md"
    n = 2
    while destino.exists():
        destino = SRC / f"{hoje.isoformat()}-{slug}-{n}.md"; n += 1
    destino.write_text(
        f"---\ntitulo: {titulo}\ndata: {hoje.isoformat()}\ncategoria: {cat}\nresumo: {resumo}\n"
        f"tema: {tid}\ncapa: {random.choice(CAPAS[cat])}\n---\n\n{corpo}\n", encoding="utf-8")
    u = msg.usage
    print(f"[ok] {destino.relative_to(ROOT)}  ({u.input_tokens} tokens entrada, {u.output_tokens} saída)")
    return destino


# ---------------------------------------------------------------- CLI
def main() -> None:
    ap = argparse.ArgumentParser(description="Blog Personal Gift's")
    ap.add_argument("--novo", action="store_true", help="gera um post novo com a Claude")
    ap.add_argument("--tema", help="força o tema do post novo")
    ap.add_argument("--build", action="store_true", help="reconstrói as páginas HTML")
    ap.add_argument("--listar-temas", action="store_true")
    a = ap.parse_args()
    SRC.mkdir(parents=True, exist_ok=True)
    if a.listar_temas:
        usados = {p["tema"] for p in carregar_posts()}
        for tid, t in TEMAS.items():
            print(("[x] " if tid in usados else "[ ] ") + tid + " — " + t)
        return
    if a.novo:
        gerar_post(a.tema)
    if a.build or not a.novo:
        build()


if __name__ == "__main__":
    main()
