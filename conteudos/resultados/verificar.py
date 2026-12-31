"""Confere as respostas padrão e os adendos dos PDFs.

python verificar.py          mostra a situação
python verificar.py --json   também gera resultados.json para o site
"""
import json
import re
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
TOTAL_ESPERADO = 68
MINIMO, MAXIMO = 250, 400
MAXIMO_F06 = 550

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def ler():
    blocos, erros = [], []
    for arquivo in sorted(PASTA.glob("[0-9][0-9]-*.md")):
        texto = arquivo.read_text(encoding="utf-8")
        cta = dict(re.findall(r"^- \*\*(Título|Texto|Botão):\*\* (.+)$", texto, re.M))
        if len(cta) != 3:
            erros.append(f"{arquivo.name}: chamada do PDF incompleta")
        nao_publicar = "NÃO PUBLICAR" in texto.split("---")[1]
        for parte in re.split(r"^### (?=\[F\d\d-)", texto, flags=re.M)[1:]:
            codigo, titulo = re.match(r"\[([^\]]+)\] (.+)", parte).groups()
            quando = re.search(r"^- \*\*Quando:\*\* (.+)$", parte, re.M)
            tela = re.search(r"\*\*Na tela\*\*\s+(.+?)\s+\*\*Adendo do PDF\*\*", parte, re.S)
            adendo = re.search(
                rf"<!-- PDF:{re.escape(codigo)} -->(.*?)<!-- /PDF:{re.escape(codigo)} -->", parte, re.S
            )
            if not (quando and tela and adendo):
                erros.append(f"{arquivo.name}: bloco {codigo} com estrutura quebrada")
                continue
            blocos.append({
                "codigo": codigo,
                "ferramenta": codigo[:3],
                "titulo": titulo.strip(),
                "quando": quando[1].strip(),
                "tela": tela[1].strip(),
                "adendo": adendo[1].strip(),
                "chamada": {"titulo": cta.get("Título"), "texto": cta.get("Texto"), "botao": cta.get("Botão")},
                "publicar": not nao_publicar,
            })
    codigos = [b["codigo"] for b in blocos]
    erros += [f"código repetido: {c}" for c in sorted(set(codigos)) if codigos.count(c) > 1]
    if len(blocos) != TOTAL_ESPERADO:
        erros.append(f"esperados {TOTAL_ESPERADO} blocos, encontrados {len(blocos)}")
    return blocos, erros


def main():
    blocos, erros = ler()
    prontos = 0
    for b in blocos:
        n = len(b["adendo"].split())
        limite = MAXIMO_F06 if b["ferramenta"] == "F06" else MAXIMO
        if n == 0:
            situacao = "a escrever"
        else:
            prontos += 1
            situacao = f"{n} palavras" + (" (curto)" if n < MINIMO else " (longo)" if n > limite else "")
        print(f"{b['codigo']:<26} {situacao}")
    print(f"\nAdendos escritos: {prontos} de {TOTAL_ESPERADO}")
    for e in erros:
        print("ERRO:", e)
    if "--json" in sys.argv and not erros:
        destino = PASTA / "resultados.json"
        destino.write_text(json.dumps(blocos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print("Gerado:", destino.name)
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
