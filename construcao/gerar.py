"""Monta as páginas de Maior que a marca a partir de conteudos/.

pip install markdown beautifulsoup4
python gerar.py              prévia local, em ../site (abre com dois cliques)
python gerar.py --publicar   versão para o servidor, em ../site-publicar
"""
import html
import ast
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import markdown
from bs4 import BeautifulSoup

import ferramentas
from ilustracoes import ilustracao

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
CONTEUDOS = RAIZ / "conteudos"
PUBLICAR = "--publicar" in sys.argv
SAIDA = RAIZ / ("site-publicar" if PUBLICAR else "site")
ORIGEM = "https://www.agenciatweed.com.br/"
BASE = ORIGEM + "maior-que-a-marca/"
API = "/livroapi/cadastro" if PUBLICAR else ""  # a prévia não envia e-mails

# False: as páginas pedem aos buscadores que não as mostrem. Passe para True quando o Felipe liberar (revisão jurídica e leitura final).
LIBERADO_PARA_BUSCA = False

LIVRO = "Maior que a marca"
SUBTITULO = "Para empresas que cresceram mais do que a própria imagem"
PARTES = [
    ("I", "Entender onde a marca está", (1, 2, 3)),
    ("II", "Decidir o que a marca é", (4, 5, 6)),
    ("III", "Colocar a marca na rua", (7, 8, 9)),
    ("IV", "Colher e proteger", (10, 11, 12)),
]
FERRAMENTAS = ferramentas.ENDERECOS  # número do capítulo -> endereço da ferramenta
EQUIPE = ORIGEM + "equipe.html"
EDITORA_LD = {"@type": "Organization", "name": "Agência Tweed", "url": ORIGEM}
AUTOR_LD = {"@type": "Person", "name": "Felipe Rijo", "url": EQUIPE}
# Os avisos de e-mail moram no backend, que grava o texto exato que a pessoa leu.
_app = {a.targets[0].id: a.value for a in ast.parse((RAIZ / "livroapi/app.py").read_text(encoding="utf-8")).body if isinstance(a, ast.Assign) and isinstance(a.targets[0], ast.Name)}
CONSENTIMENTOS, CONTATO = ast.literal_eval(_app["CONSENTIMENTOS"]), ast.literal_eval(_app["CONTATO"])
AVISOS_EM_USO = {"capa": "capa-4", "pdf": "pdf-4", "ja-tem": "pdf-2"}
BLOG = json.loads((AQUI / "blog.json").read_text(encoding="utf-8"))
e = html.escape


def slug(texto, _sep="-"):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def ler(arquivo):
    _, cab, corpo = arquivo.read_text(encoding="utf-8").split("---\n", 2)
    dados = {k: v.strip().strip('"') for k, v in re.findall(r"^(\w+): (.+)$", cab, re.M)}
    corpo = re.sub(r"<!--.*?-->", "", corpo, flags=re.S)
    dados["numero"] = int(arquivo.name[:2])
    dados["arquivo"] = arquivo.name
    dados["retido"] = "NÃO PUBLICAR" in dados.get("status", "")
    m = re.search(r"^ferramenta: (\S+)", cab, re.M)
    if m:
        dados["ferramenta_titulo"] = re.search(r'^titulo: "(.+)"', (CONTEUDOS / m[1]).read_text(encoding="utf-8"), re.M)[1].removeprefix("Checklist: ")
    return dados, corpo


CAPS = {}
for _f in sorted(CONTEUDOS.glob("[01][0-9]-*.md")):
    _d, _c = ler(_f)
    _d["corpo"] = _c
    CAPS[_d["numero"]] = _d
if sorted(CAPS) != list(range(13)):
    sys.exit("ERRO: esperados os arquivos 00 a 12 em conteudos/")


def disponivel(n):
    return not (PUBLICAR and CAPS[n]["retido"])


def url(destino, prof=1):
    """Endereço relativo. prof é a profundidade da página de origem."""
    fim = "" if PUBLICAR else "index.html"
    return "../" * prof + (destino.strip("/") + "/" if destino else "") + fim or "./"


def ajustar(sopa, prof=1):
    """Links entre arquivos, tabelas e avisos."""
    for a in sopa.find_all("a"):
        alvo = a.get("href", "")
        if m := re.fullmatch(r"(\d\d)-[\w-]+\.md", alvo):
            n = int(m[1])
            if disponivel(n):
                a["href"] = url(CAPS[n]["slug"], prof)
            else:
                a.unwrap()
        elif m := re.fullmatch(r"ferramentas/(\d\d)-[\w-]+\.md", alvo):
            n = int(m[1])
            if n in FERRAMENTAS:
                a["href"] = url("ferramentas/" + FERRAMENTAS[n], prof)
            else:
                a.unwrap()
        elif alvo.endswith(".md"):
            sys.exit(f"ERRO: link sem destino: {alvo}")
    for t in sopa.find_all("table"):
        titulos = [th.get_text(" ", strip=True) for th in t.find_all("th")]
        for th in t.find_all("th"):
            th["scope"] = "col"
        for tr in t.tbody.find_all("tr"):
            for td, titulo in zip(tr.find_all("td"), titulos):
                td["data-rotulo"] = titulo
        t.wrap(sopa.new_tag("div", attrs={"class": "tabela"}))
    for b in sopa.find_all("blockquote"):
        if "Nota do Felipe" in b.get_text():
            b["class"] = "nota-autor"
    return sopa


def md(texto):
    return BeautifulSoup(markdown.markdown(texto, extensions=["tables", "sane_lists"]), "html.parser")


LOGO = re.sub(r"<\?xml.*?\?>|<!--.*?-->|<metadata.*?</metadata>| xmlns:c2pa=\"[^\"]*\"", "", (AQUI / "marca/logo_tweed_teal.svg").read_text(encoding="utf-8"), flags=re.S).strip()


def pagina(caminho, titulo, descricao, corpo, classe, prof=1, dados=None, topo=True, retida=False, estilos=(), scripts=()):
    canonica = BASE + (caminho + "/" if caminho else "")
    r = "../" * prof
    robos = "index,follow" if PUBLICAR and LIBERADO_PARA_BUSCA else "noindex"
    ld = f'<script type="application/ld+json">{json.dumps(dados, ensure_ascii=False)}</script>' if dados else ""
    cab = f"""<header class="topo"><div class="wrap">
<a class="titulo" href="{url('', prof)}"><span>Maior</span> que a marca</a>
<nav aria-label="Livro"><a href="{url('abertura', prof)}#indice">Índice</a></nav>
</div>{'<div class="lido" aria-hidden="true"><i></i></div>' if classe == 'capitulo' else ''}</header>""" if topo else ""
    mais_css = "".join(f'<link rel="stylesheet" href="{r}recursos/{s}">\n' for s in estilos)
    mais_js = "".join(f'<script src="{r}recursos/{s}" defer></script>\n' for s in scripts)
    aviso = '<p class="retida">Em revisão jurídica. Esta página só existe na prévia local.</p>' if retida else ""
    t = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#0b0c13">
<title>{e(titulo)}</title>
<meta name="description" content="{e(descricao)}">
<meta name="robots" content="{robos}">
<link rel="icon" href="{r}recursos/logo_tweed_teal.svg" type="image/svg+xml">
<link rel="canonical" href="{canonica}">
<meta property="og:type" content="{'book' if not caminho else 'article'}"><meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{e(titulo)}"><meta property="og:description" content="{e(descricao)}"><meta property="og:url" content="{canonica}">
<style>html{{background:#0b0c13;color-scheme:dark}}</style>
<link rel="preload" href="{r}recursos/inter-28pt-bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{r}recursos/inter-18pt-regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}recursos/livro.css">
{mais_css}{ld}</head>
<body class="{classe}" data-api="{API}">
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
{cab}{aviso}
<main id="conteudo">
{corpo}
</main>
<footer class="rodape"><div class="wrap"><a class="logo" href="{ORIGEM}" aria-label="Agência Tweed">{LOGO}</a><div><p>© 2026 Agência Tweed. Todos os direitos reservados.</p><p><a href="{url('privacidade', prof)}">Política de privacidade</a></p></div></div></footer>
<script src="{r}recursos/livro.js" defer></script>
{mais_js}</body>
</html>
"""
    destino = SAIDA / caminho / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(t, encoding="utf-8", newline="\n")


def modal_autor():
    """Apresentação do autor, de conteudos/autor.md. A foto só é baixada quando o modal abre."""
    _, _, texto = (CONTEUDOS / "autor.md").read_text(encoding="utf-8").split("---\n", 2)
    sopa = md(re.sub(r"^# .+$", "", texto, count=1, flags=re.M))
    return f"""<dialog id="modal-autor" class="modal" aria-labelledby="t-autor">
<div class="modal-dentro">
<img data-src="recursos/felipe-rijo.webp" width="720" height="900" alt="Retrato de Felipe Rijo">
<div class="modal-texto"><p class="eyebrow">Sobre o autor</p><h2 id="t-autor">Felipe Rijo</h2>{sopa}</div>
<button class="fechar" type="button" aria-label="Fechar"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"/></svg></button>
</div>
</dialog>"""


def capa():
    corpo = f"""<section class="capa">
<div class="wrap">
<div class="capa-topo"><a class="logo" href="{ORIGEM}" aria-label="Agência Tweed">{LOGO}</a><p>Um livro online da Tweed</p></div>
<h1 aria-label="{LIVRO}"><span class="maior" aria-hidden="true">Maior</span> <span class="resto" aria-hidden="true">que a <span class="moldura"><em>marca</em></span></span></h1>
<p class="autor">por <a id="autor" href="{EQUIPE}">Felipe Rijo</a></p>
<div class="capa-base">
<div class="convite">
<p class="sub">{SUBTITULO}.</p>
<p>O trabalho melhorou, a equipe aumentou e os clientes indicam. Mas quem ainda não conhece você só vê o que está à mostra. Este livro ajuda donos de empresa a decidir o que fazer com a própria marca, sem precisar virar especialista no assunto.</p>
<p class="conta">12 capítulos. Uma ferramenta prática em cada um.</p>
</div>
<form class="entrada" id="entrada" data-destino="{url('abertura', 0)}" data-aviso="{AVISOS_EM_USO['capa']}" novalidate>
<label for="email">Deixe seu e-mail e comece a ler</label>
<div class="campo"><input id="email" name="email" type="email" autocomplete="email" inputmode="email" required placeholder="voce@empresa.com.br" aria-describedby="erro uso">
<button class="btn" type="submit">Continuar</button></div>
<p class="isca" aria-hidden="true"><input name="site" tabindex="-1" autocomplete="off"></p>
<p id="erro" role="alert"></p>
<div class="aceite"><input type="checkbox" id="contato" name="contato"><label for="contato">{CONTATO}</label></div>
<p id="uso"><span>{CONSENTIMENTOS[AVISOS_EM_USO['capa']]}</span> <a href="{url('privacidade', 0)}">Política de privacidade</a></p>
<p class="volta">Já deixou o seu? <a href="{url('abertura', 0)}">Vá para o índice</a></p>
</form>
</div>
</div>
</section>
{modal_autor()}"""
    pagina("", f"{LIVRO}: decisões de marca para donos de empresa", "Livro online da Agência Tweed para empresas que cresceram mais do que a própria imagem. 12 capítulos e ferramentas práticas para decidir o que fazer com a marca.",
           corpo, "home", prof=0, topo=False,
           dados={"@context": "https://schema.org", "@type": "Book", "@id": BASE + "#livro", "name": LIVRO, "alternativeHeadline": SUBTITULO, "inLanguage": "pt-BR", "bookFormat": "https://schema.org/EBook", "url": BASE,
                  "author": AUTOR_LD, "publisher": EDITORA_LD})


def abertura():
    c = CAPS[0]
    texto, como = re.split(r"^## Como ler\s*$", c["corpo"], flags=re.M)
    texto = re.sub(r"^# .+$", "", texto, count=1, flags=re.M)
    sopa = ajustar(md(texto))
    como = ajustar(md(como.replace("\n\nBoa leitura.", "")))
    tabela = como.find("div", class_="tabela").extract()
    atalhos = ""
    for tr in tabela.tbody.find_all("tr"):
        frase, alvo = tr.find_all("td")
        n = int(re.search(r"\d+", alvo.get_text())[0])
        nome = f"<span>{e(frase.get_text(strip=True))}</span>"
        atalhos += f'<li><a href="{url(CAPS[n]["slug"])}">{nome}<b>Capítulo {n}</b></a></li>' if disponivel(n) else f"<li><p>{nome}<b>Em breve</b></p></li>"
    indice = ""
    for rom, nome, nums in PARTES:
        linhas = ""
        for n in nums:
            k = CAPS[n]
            miolo = f'{ilustracao(n, "i")}<span class="n">{n}</span><span class="t"><strong>{e(k["titulo"])}</strong><small>{e(k["pergunta"])}</small></span>'
            linhas += f'<li><a href="{url(k["slug"])}">{miolo}</a></li>' if disponivel(n) else f'<li class="breve"><p>{miolo}<b>Em breve</b></p></li>'
        indice += f'<section class="parte"><header><p>Parte {rom}</p><h3>{e(nome)}</h3></header><ol>{linhas}</ol></section>'
    corpo = f"""<section class="abre wrap">
<div><p class="eyebrow">Abertura</p><h1>Sua empresa cresceu. <em>Sua marca acompanhou?</em></h1>
<p class="acoes"><a class="btn" href="#indice">Ver o índice</a><a class="liso" href="{url(CAPS[1]['slug'])}">Começar pelo capítulo 1</a></p></div>
{ilustracao(0)}
</section>
<div class="wrap texto abertura-texto">{sopa}</div>
<section class="atalhos wrap" aria-labelledby="t-atalhos"><h2 id="t-atalhos">Comece pelo que incomoda</h2><div class="intro">{como}</div><ul>{atalhos}</ul></section>
<section class="indice wrap" id="indice" aria-labelledby="t-indice"><h2 id="t-indice">Índice</h2>{indice}</section>"""
    pagina("abertura", f"{c['titulo']} | {LIVRO}", c["descricao_google"], corpo, "abertura",
           dados={"@context": "https://schema.org", "@type": "ItemList", "name": f"Capítulos de {LIVRO}",
                  "itemListElement": [{"@type": "ListItem", "position": n, "name": CAPS[n]["titulo"], "url": BASE + CAPS[n]["slug"] + "/"} for n in range(1, 13) if disponivel(n)]})


def capitulo(n):
    c = CAPS[n]
    rom, parte = next((r, p) for r, p, ns in PARTES if n in ns)
    corpo = re.sub(r"^# .+$", "", c["corpo"], count=1, flags=re.M)
    corpo, q = re.subn(r"^\*\*" + re.escape(c["pergunta"]) + r"\*\*\s*$", "", corpo, count=1, flags=re.M)
    m = re.search(r"^> \*\*Resposta curta:\*\* (.+)$", corpo, re.M)
    if not (q and m):
        sys.exit(f"ERRO: {c['arquivo']} sem pergunta ou resposta curta no formato esperado")
    resposta = md(m[1][0].upper() + m[1][1:])
    corpo = corpo.replace(m[0], "", 1)
    corpo = re.sub(r"^\*\*(Para levar|Próximo capítulo):\*\* .+$", "", corpo, flags=re.M)
    sopa = ajustar(md(corpo))
    for h in sopa.find_all("hr"):
        h.decompose()
    vistos, itens = set(), []
    for h in sopa.find_all(["h2", "h3"]):
        i = slug(h.get_text())
        while i in vistos:
            i += "-2"
        vistos.add(i)
        h["id"] = i
        if h.name == "h2":
            itens.append((i, h.get_text()))
    seg = sopa.find("h2", string=re.compile("segunda-feira"))
    if not seg:
        sys.exit(f"ERRO: {c['arquivo']} sem a seção da segunda-feira")
    caixa = sopa.new_tag("section", attrs={"class": "segunda", "aria-labelledby": seg["id"]})
    irmaos = []
    for s in seg.next_siblings:
        if getattr(s, "name", None) == "h2":
            break
        irmaos.append(s)
    seg.insert_before(caixa)
    caixa.append(seg.extract())
    for s in irmaos:
        caixa.append(s.extract())

    if n in FERRAMENTAS:
        acao = f'<a class="btn" href="{url("ferramentas/" + FERRAMENTAS[n])}">Abrir a ferramenta</a><p>As suas respostas não são armazenadas pela Tweed. Elas ficam só no seu aparelho.</p>'
    else:
        acao = '<p class="breve">Em preparação</p>'
    ferramenta = f'<aside class="ferramenta" aria-label="Ferramenta do capítulo"><div><p class="eyebrow">Ferramenta do capítulo</p><h2>{e(c["ferramenta_titulo"])}</h2></div><div class="abrir">{acao}</div></aside>'
    caixa_ref = caixa
    caixa_ref.insert_after(BeautifulSoup(ferramenta, "html.parser"))

    lista = "".join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in itens)
    ligados = [int(x) for x in re.findall(r"\d+", c.get("links", ""))]
    lig = "".join(f'<li><a href="{url(CAPS[k]["slug"])}"><span class="n">{k}</span>{e(CAPS[k]["titulo"])}</a></li>' for k in ligados if disponivel(k))
    posts = [s.strip() for s in c.get("blog_relacionado", "").strip("[]").split(",") if s.strip()]
    if falta := [s for s in posts if s not in BLOG]:
        sys.exit(f"ERRO: artigo sem título em blog.json: {falta}")
    blog = "".join(f'<li><a href="{ORIGEM}{s}/">{e(BLOG[s])}</a></li>' for s in posts)
    prox = next((k for k in range(n + 1, 13) if disponivel(k)), None)
    ant = next((k for k in range(n - 1, 0, -1) if disponivel(k)), None)
    volta = f'<a class="liso" href="{url(CAPS[ant]["slug"])}">Capítulo anterior</a>' if ant else f'<a class="liso" href="{url("abertura")}">Abertura</a>'
    if prox:
        segue = f'<a class="proximo" href="{url(CAPS[prox]["slug"])}"><span><small>Próximo capítulo</small><strong>{e(CAPS[prox]["titulo"])}</strong></span>{ilustracao(prox, "p")}</a>'
    else:
        segue = f'<a class="proximo" href="{url("abertura")}#indice"><span><small>Fim do livro</small><strong>Voltar ao índice e escolher por onde começar</strong></span>{ilustracao(0, "p")}</a>'
    minutos = max(1, round(len(sopa.get_text().split()) / 200))
    pag = f"""<article>
<header class="abre wrap"><div><p class="eyebrow">Parte {rom} · Capítulo {n}</p><h1>{e(c['titulo'])}</h1><p class="pergunta">{e(c['pergunta'])}</p><p class="tempo">{minutos} min de leitura</p></div>{ilustracao(n)}</header>
<div class="resposta"><div class="wrap"><p class="eyebrow">Resposta curta</p>{resposta}</div></div>
<div class="wrap miolo">
<nav class="secoes" aria-label="Seções do capítulo"><details open><summary>Neste capítulo</summary><ol>{lista}</ol></details></nav>
<div class="texto">{sopa}</div>
</div>
</article>
<section class="siga wrap" aria-label="Continue a leitura"><div class="ligacoes"><div><h2>Capítulos ligados a este</h2><ul class="caps">{lig}</ul></div><div><h2>No blog da Tweed</h2><ul>{blog}</ul></div></div>{segue}<p class="volta">{volta}<a class="liso" href="{url('abertura')}#indice">Índice</a></p></section>"""
    u = BASE + c["slug"] + "/"
    pagina(c["slug"], f"{c['titulo']} | {LIVRO}", c["descricao_google"], pag, "capitulo", retida=c["retido"],
           dados={"@context": "https://schema.org", "@graph": [
               {"@type": "Chapter", "@id": u + "#capitulo", "name": c["titulo"], "description": c["descricao_google"], "position": n, "inLanguage": "pt-BR", "url": u,
                "isPartOf": {"@type": "Book", "@id": BASE + "#livro", "name": LIVRO}, "author": AUTOR_LD, "publisher": EDITORA_LD},
               {"@type": "BreadcrumbList", "itemListElement": [
                   {"@type": "ListItem", "position": 1, "name": LIVRO, "item": BASE},
                   {"@type": "ListItem", "position": 2, "name": "Índice", "item": BASE + "abertura/"},
                   {"@type": "ListItem", "position": 3, "name": c["titulo"], "item": u}]}]})


def ferramenta(n):
    c, f = CAPS[n], ferramentas.montar(n)
    leia = f"Capítulo {n}: {c['titulo']}"
    f["dados"]["proxima"] = f"Capítulo {n} de {LIVRO}: {c['titulo']}"
    f["dados"]["proximaUrl"] = BASE + c["slug"] + "/"
    corpo = ferramentas.pagina_html(n, f, url(c["slug"], 2), leia, {
        **{k: CONSENTIMENTOS[AVISOS_EM_USO[k]] for k in ("pdf", "ja-tem")}, "versao-pdf": AVISOS_EM_USO["pdf"], "versao-ja-tem": AVISOS_EM_USO["ja-tem"],
        "contato": CONTATO, "privacidade": url("privacidade", 2)})
    caminho = "ferramentas/" + FERRAMENTAS[n]
    u = BASE + caminho + "/"
    pagina(caminho, f"{f['titulo']} | {LIVRO}", f["lead"], corpo, "pagina-ferramenta", prof=2,
           estilos=("ferramentas/ferramentas.css",), scripts=("ferramentas/regras.js", "ferramentas/ferramentas.js"),
           dados={"@context": "https://schema.org", "@type": "WebPage", "@id": u, "url": u, "name": f["titulo"], "description": f["lead"], "inLanguage": "pt-BR",
                  "isPartOf": {"@type": "Book", "@id": BASE + "#livro", "name": LIVRO}, "author": AUTOR_LD, "publisher": EDITORA_LD})


def privacidade():
    """conteudos/politica-de-privacidade.md"""
    texto = (CONTEUDOS / "politica-de-privacidade.md").read_text(encoding="utf-8").split("---\n", 2)[2]
    if "[" in re.sub(r"\[[^\]]+\]\([^)]+\)", "", texto):
        sys.exit("ERRO: a política de privacidade ainda tem trechos entre colchetes para preencher")
    pagina("privacidade", f"Política de privacidade | {LIVRO}", "Quais dados o livro Maior que a marca guarda, para que servem e como pedir a exclusão.",
           f'<div class="wrap texto politica">{ajustar(md(texto))}</div>', "pagina-texto")


def main():
    rec = SAIDA / "recursos"
    rec.mkdir(parents=True, exist_ok=True)
    for f in (AQUI / "fontes").glob("*.woff2"):
        shutil.copyfile(f, rec / f.name)
    for f in ("felipe-rijo.webp", "logo_tweed_teal.svg"):
        shutil.copyfile(AQUI / "marca" / f, rec / f)
    for f in ("livro.css", "livro.js"):
        shutil.copyfile(AQUI / f, rec / f)
    capa()
    abertura()
    privacidade()
    feitos = [n for n in range(1, 13) if disponivel(n)]
    for n in feitos:
        capitulo(n)
    for n in feitos:
        ferramenta(n)
    ferramentas.copiar_recursos(rec)
    if PUBLICAR:  # regras do servidor só para a pasta do livro
        (SAIDA / ".htaccess").write_bytes((AQUI / "htaccess.txt").read_bytes().replace(b"\r\n", b"\n"))
    print(f"{SAIDA.name}: capa, abertura, {len(feitos)} capítulos e {len(feitos)} ferramentas")
    if faltam := [n for n in range(1, 13) if n not in feitos]:
        print("Fora da publicação (status NÃO PUBLICAR):", faltam)


if __name__ == "__main__":
    main()
