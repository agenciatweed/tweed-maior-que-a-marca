"""Gera os PDFs prontos e a página do protótipo do autodiagnóstico.

pip install weasyprint markdown
python gerar.py

Lê os textos de conteudos/, sem repeti-los aqui. Rode de novo sempre que um adendo mudar.
"""
import base64
import html
import json
import re
import sys
from pathlib import Path

import markdown
from weasyprint import HTML

AQUI = Path(__file__).resolve().parent
CONTEUDOS = AQUI.parents[1] / "conteudos"
sys.path.insert(0, str(CONTEUDOS / "resultados"))
import verificar  # noqa: E402

FERRAMENTA = "F02"
ARQUIVO_FERRAMENTA = CONTEUDOS / "ferramentas" / "02-autodiagnostico-de-marca.md"

PROVISORIO = """
Este trecho ocupa o lugar do adendo e serve só para testar o tamanho e o desenho da página. O texto definitivo entra aqui quando estiver escrito no arquivo desta resposta.

O adendo terá entre 250 e 400 palavras. Vai explicar o que costuma estar por trás do resultado, mostrar o efeito disso no dia a dia da empresa e indicar por onde começar. Este parágrafo tem o tamanho aproximado de um parágrafo real, com frases curtas e palavras comuns, para que a mancha de texto na página seja parecida com a definitiva.

##### Um subtítulo do adendo

Depois do subtítulo vem outro parágrafo. Aqui podem aparecer trechos em **negrito**, quando uma ideia precisar de destaque, e listas como esta:

- Um primeiro item, com uma frase inteira para testar a quebra de linha dentro da lista.
- Um segundo item, mais curto.
- Um terceiro item, com acentos: ação, coerência, três, avô, à altura.

> Uma citação ou um exemplo inventado aparece assim, em um bloco separado do texto.

##### O que fazer nesta semana

1. Um passo simples, que cabe em um dia comum.
2. Outro passo, que depende de uma conversa com a equipe.
3. Um terceiro, para conferir se algo mudou.

| Situação | O que observar |
|---|---|
| Antes de começar | Como as coisas estão hoje |
| Depois de um mês | O que ficou mais fácil |
"""

CSS = """
@font-face{font-family:Inter;src:url(fontes/inter-18pt-regular.woff2);font-weight:400}
@font-face{font-family:Inter;src:url(fontes/inter-24pt-medium.woff2);font-weight:600}
@font-face{font-family:Inter;src:url(fontes/inter-28pt-bold.woff2);font-weight:700 800}
@font-face{font-family:Inter;src:url(fontes/inter-28pt-bolditalic.woff2);font-weight:700 800;font-style:italic}
@page{size:A4;margin:32mm 22mm 24mm;background:#fff;
 @top-left{content:element(logo);vertical-align:bottom;padding-bottom:9mm}
 @top-right{content:"Maior que a marca · __FERRAMENTA__";font:400 8pt Inter;color:#5f6578;vertical-align:bottom;padding-bottom:10mm}
 @bottom-left{width:100%;content:"agenciatweed.com.br";font:400 8pt Inter;color:#5f6578;border-top:.5pt solid #e7e7e8;padding-top:4mm;vertical-align:top}}
html{font:400 10.5pt/1.52 Inter;color:#4a4f60}
body{margin:0}
.logo{position:running(logo)}.logo img{height:9mm;display:block}
.eyebrow{font-weight:600;font-size:8pt;letter-spacing:.16em;text-transform:uppercase;color:#00704d;margin:0 0 3mm}
h1{font-weight:800;font-size:26pt;line-height:1.08;letter-spacing:-.035em;color:#0b0c13;margin:0 0 5mm;max-width:150mm}
.adendo{margin-top:7mm}
p{margin:0 0 2.8mm;orphans:3;widows:3}
strong{color:#0b0c13;font-weight:700}
h5{font-weight:700;font-size:14pt;line-height:1.25;letter-spacing:-.02em;color:#0b0c13;margin:4.8mm 0 2mm;break-after:avoid}
ul,ol{margin:0 0 3.5mm;padding-left:6mm}li{margin:0 0 1.4mm}li::marker{color:#00704d;font-weight:700}
blockquote{margin:3.5mm 0;padding:3.5mm 6mm;background:#f4f5f8;border-radius:3mm;break-inside:avoid}blockquote p:last-child{margin:0}
table{width:100%;border-collapse:collapse;margin:4mm 0;font-size:9.5pt;break-inside:avoid}
th{background:#eceef3;color:#0b0c13;text-align:left;font-weight:700}th,td{padding:1.9mm 3mm;border-bottom:.5pt solid #dcdee4;vertical-align:top}
"""


def md(texto):
    return markdown.markdown(texto, extensions=["tables", "sane_lists"])


def pdf(corpo, destino, ferramenta, titulo):
    doc = (
        f'<html lang="pt-BR"><head><title>{html.escape(titulo)}</title>'
        f"<style>{CSS.replace('__FERRAMENTA__', ferramenta)}</style></head><body>"
        f'<div class="logo"><img src="marca/logo_tweed_azul_escuro.svg" alt="Tweed"></div>{corpo}</body></html>'
    )
    HTML(string=doc, base_url=str(AQUI)).write_pdf(destino)


def b64(caminho):
    return base64.b64encode(Path(caminho).read_bytes()).decode()


def ler_perguntas():
    grupos, atual = [], None
    for linha in ARQUIVO_FERRAMENTA.read_text(encoding="utf-8").split("\n---\n\n## Resultado")[0].splitlines():
        if linha.startswith("## "):
            atual = {"nome": linha[3:].strip(), "itens": []}
            grupos.append(atual)
        elif atual and (m := re.match(r"\d+\. (.+)", linha)):
            atual["itens"].append(m[1].strip())
    if [len(g["itens"]) for g in grupos] != [3, 3, 3, 3]:
        sys.exit("ERRO: esperadas quatro dimensões com três afirmações cada")
    return grupos


def main():
    blocos, erros = verificar.ler()
    if erros:
        sys.exit("ERRO nos resultados:\n" + "\n".join(erros))
    blocos = [b for b in blocos if b["ferramenta"] == FERRAMENTA]
    nome = "Autodiagnóstico"
    pasta = AQUI / "blocos"
    pasta.mkdir(exist_ok=True)

    provisorios = 0
    for b in blocos:
        adendo = b["adendo"]
        aviso = ""
        if not adendo:
            adendo, aviso = PROVISORIO, '<p class="eyebrow">Texto provisório</p>'
            provisorios += 1
        sobre = "Entenda o resultado" if "-GERAL-" in b["codigo"] else "Por onde começar"
        corpo = (
            f'<p class="eyebrow">{sobre}</p><h1>{html.escape(b["titulo"])}</h1>'
            f'<div class="adendo">{aviso}{md(adendo)}</div>'
        )
        pdf(corpo, pasta / f'{b["codigo"]}.pdf', nome, b["titulo"])
    pdf("<p>&nbsp;</p>", pasta / "base.pdf", nome, "Base")

    dados = {
        "grupos": ler_perguntas(),
        "blocos": {b["codigo"]: {"titulo": b["titulo"], "tela": md(b["tela"]), "texto": re.sub(r"\*\*(.+?)\*\*", r"\1", b["tela"])} for b in blocos},
        "chamada": blocos[0]["chamada"],
    }
    arquivos = {p.stem: b64(p) for p in sorted(pasta.glob("*.pdf"))}
    fontes = {k: b64(AQUI / "fontes" / f"{v}-pdf.ttf") for k, v in
              {"regular": "inter-18pt-regular", "media": "inter-24pt-medium", "negrito": "inter-28pt-bold"}.items()}

    css = (AQUI / "estilo.css").read_text(encoding="utf-8")
    css = re.sub(r"url\((fontes/[^)]+)\)", lambda m: f"url(data:font/woff2;base64,{b64(AQUI / m[1])})", css)
    pagina = (AQUI / "pagina.html").read_text(encoding="utf-8")
    seguro = lambda s: s.replace("</script", "<\\/script")  # noqa: E731
    trocas = {
        "/*CSS*/": css,
        "<!--LOGO-->": re.sub(r"<\?xml.*?\?>|<!--.*?-->", "", (AQUI / "marca/logo_tweed_teal.svg").read_text(encoding="utf-8"), flags=re.S).strip(),
        "/*DADOS*/": seguro(
            f"window.LIVRO={json.dumps(dados, ensure_ascii=False)};"
            f"window.LIVRO_PDFS={json.dumps(arquivos)};window.LIVRO_FONTES={json.dumps(fontes)};"
        ),
        "/*VENDOR*/": seguro((AQUI / "vendor/pdf-lib.min.js").read_text(encoding="utf-8") + "\n;" + (AQUI / "vendor/fontkit.umd.min.js").read_text(encoding="utf-8")),
        "/*MONTAR*/": seguro((AQUI / "montar-pdf.js").read_text(encoding="utf-8")),
        "/*APP*/": seguro((AQUI / "app.js").read_text(encoding="utf-8")),
    }
    for marca, valor in trocas.items():
        if pagina.count(marca) != 1:
            sys.exit(f"ERRO: marca {marca} ausente ou repetida em pagina.html")
        pagina = pagina.replace(marca, valor)
    destino = AQUI / "autodiagnostico-prototipo.html"
    destino.write_text(pagina, encoding="utf-8", newline="\n")
    print(f"{len(blocos)} blocos gerados, {provisorios} com adendo provisório")
    print(f"{destino.name}: {destino.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
