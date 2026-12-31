"""Faz os PDFs prontos: um por resposta padrão e uma página-base por ferramenta.

python pdfs.py           refaz só o que mudou
python pdfs.py --tudo    refaz todos

Usa o WeasyPrint. No Windows, roda sozinho dentro do Ubuntu (WSL), onde ele foi instalado em ~/.maior-que-a-marca/pdf.
"""
import hashlib
import html
import json
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import markdown

import ferramentas

AQUI = Path(__file__).resolve().parent
PASTA = AQUI / "blocos-pdf"
REGISTRO = PASTA / "feitos.json"
CONTATO = "https://www.agenciatweed.com.br/#contato"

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
strong{color:#0b0c13;font-weight:700}em{font-style:normal;color:#0b0c13}
h5{font-weight:700;font-size:14pt;line-height:1.25;letter-spacing:-.02em;color:#0b0c13;margin:4.8mm 0 2mm;break-after:avoid}
ul,ol{margin:0 0 3.5mm;padding-left:6mm}li{margin:0 0 1.4mm;padding-left:1mm}.gruda{break-after:avoid}li::marker{color:#00704d;font-weight:700}
blockquote{margin:3.5mm 0;padding:3.5mm 6mm;background:#f4f5f8;border-radius:3mm;break-inside:avoid}blockquote p:last-child{margin:0}
table{width:100%;border-collapse:collapse;margin:4mm 0;font-size:9.5pt;break-inside:avoid}
th{background:#eceef3;color:#0b0c13;text-align:left;font-weight:700}th,td{padding:1.9mm 3mm;border-bottom:.5pt solid #dcdee4;vertical-align:top}
.tweed{margin:6mm 0 0;padding:4mm 6mm;background:#08ffb1;color:#0b0c13;border-radius:3mm;break-inside:avoid}.tweed a{color:#0b0c13;font-weight:700}
"""

APERTOS = (
    "html{line-height:1.45}p{margin-bottom:2.3mm}h5{margin:4mm 0 1.6mm}li{margin-bottom:1mm}.adendo{margin-top:5mm}.tweed{margin-top:4.5mm}",
    "html{line-height:1.4}h1{font-size:24pt;margin-bottom:3mm}p{margin-bottom:2mm}h5{font-size:13pt;margin:3.4mm 0 1.3mm}ul,ol{margin-bottom:2.4mm}li{margin-bottom:.7mm}th,td{padding:1.4mm 3mm}table,blockquote{margin:2.6mm 0}.adendo{margin-top:4mm}.tweed{margin-top:3.5mm;padding:3mm 5mm}",
)


def rotulo(codigo):
    if re.search(r"-(DIM|ETAPA|GRUPO)-", codigo):
        return "Por onde começar"
    if "-LENTE-" in codigo:
        return "A sua lente"
    if re.search(r"-(APLICACAO|VOLUME|CRIACAO)$|-ASSINATURA-", codigo):
        return "Leve em conta"
    return "Entenda o resultado"


def corpo(b):
    t = markdown.markdown(b["adendo"], extensions=["tables", "sane_lists"])
    t = re.sub(r"<p>(<strong>Onde a Tweed entra\.</strong>.*?)</p>", lambda m: '<p class="tweed">' + re.sub(r"(?:www\.)?agenciatweed\.com\.br", f'<a href="{CONTATO}">agenciatweed.com.br</a>', m[1]) + "</p>", t, flags=re.S)
    t = re.sub(r"<p>(<strong>[^<]*</strong>)</p>(?=\s*<blockquote>)", r'<p class="gruda">\1</p>', t)
    return f'<p class="eyebrow">{rotulo(b["codigo"])}</p><h1>{html.escape(b["titulo"])}</h1><div class="adendo">{t}</div>'


def pecas():
    """nome do arquivo -> página em HTML"""
    saida = {}
    nomes = {f"F{n:02d}": x[0] for n, x in ferramentas.TELAS.items()}

    def doc(miolo, cod, titulo):
        return (f'<html lang="pt-BR"><head><title>{html.escape(titulo)}</title><style>{CSS.replace("__FERRAMENTA__", nomes[cod])}</style></head><body>'
                f'<div class="logo"><img src="marca/logo_tweed_azul_escuro.svg" alt="Tweed"></div>{miolo}</body></html>')
    for b in ferramentas.blocos():
        saida[b["codigo"]] = doc(corpo(b), b["ferramenta"], b["titulo"])
    for cod in nomes:
        saida[cod + "-folha"] = doc("<p>&nbsp;</p>", cod, "Base")
    return saida


def marca(t):
    return hashlib.sha256(t.encode()).hexdigest()[:16]


def feitos():
    return json.loads(REGISTRO.read_text(encoding="utf-8")) if REGISTRO.exists() else {}


def conferir():
    """O site só é montado com PDFs iguais aos textos atuais."""
    f = feitos()
    velhos = [k for k, t in pecas().items() if f.get(k) != marca(t) or not (PASTA / f"{k}.pdf").exists()]
    if velhos:
        sys.exit(f"ERRO: {len(velhos)} PDFs desatualizados. Rode antes: python pdfs.py\n" + ", ".join(velhos[:8]))


def fazer(item):
    from weasyprint import HTML
    doc = HTML(string=item[1], base_url=str(AQUI) + "/").render()
    if len(doc.pages) > 1:  # se faltam poucas linhas, aperta o espaçamento para caber em uma página
        for aperto in APERTOS:
            menor = HTML(string=item[1].replace("</style>", aperto + "</style>"), base_url=str(AQUI) + "/").render()
            if len(menor.pages) == 1:
                doc = menor
                break
    doc.write_pdf(PASTA / f"{item[0]}.pdf")
    return item[0]


def main():
    try:
        import weasyprint  # noqa: F401
    except (ImportError, OSError):
        if sys.platform != "win32":
            sys.exit("ERRO: falta o WeasyPrint. pip install weasyprint markdown")
        aqui = subprocess.run(["wsl.exe", "-d", "Ubuntu", "-e", "wslpath", "-a", AQUI.as_posix()], capture_output=True, text=True).stdout.strip()
        return subprocess.run(["wsl.exe", "-d", "Ubuntu", "-e", "sh", "-c", 'cd "$1" && PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$HOME/.maior-que-a-marca/pdf" python3 pdfs.py $2', "sh", aqui, "--tudo" if "--tudo" in sys.argv else ""]).returncode
    PASTA.mkdir(exist_ok=True)
    todas, f = pecas(), {} if "--tudo" in sys.argv else feitos()
    fila = [(k, t) for k, t in todas.items() if f.get(k) != marca(t) or not (PASTA / f"{k}.pdf").exists()]
    with ProcessPoolExecutor(max_workers=4) as ex:
        list(ex.map(fazer, fila, chunksize=4))
    for p in PASTA.glob("F*.pdf"):
        if p.stem not in todas:
            p.unlink()
    REGISTRO.write_text(json.dumps({k: marca(t) for k, t in todas.items()}, indent=1), encoding="utf-8")
    print(f"{len(fila)} PDFs refeitos, {len(todas) - len(fila)} já estavam em dia")
    return 0


if __name__ == "__main__":
    sys.exit(main())
