"""As 12 ferramentas: perguntas, telas e recursos.

As perguntas vêm de conteudos/ferramentas/ e os resultados, de conteudos/resultados/.
As regras ficam em pecas/regras.js. Os PDFs prontos são feitos por pdfs.py.
"""
import base64
import html
import json
import re
import shutil
import sys
from pathlib import Path

import markdown

AQUI = Path(__file__).resolve().parent
CONTEUDOS = AQUI.parent / "conteudos"
PECAS = AQUI / "pecas"
sys.path.insert(0, str(CONTEUDOS / "resultados"))
import verificar  # noqa: E402

e = html.escape
ENDERECOS = {
    1: "glossario", 2: "autodiagnostico", 3: "troca-de-marca", 4: "cinco-perguntas", 5: "quatro-lentes", 6: "tom-de-voz",
    7: "pontos-de-contato", 8: "contratar-agencia", 9: "revisao-anual", 10: "painel-trimestral", 11: "protecao", 12: "preco",
}
# Nome curto (cabeçalho do PDF), título da página (o trecho entre ** fica em verde) e apresentação.
TELAS = {
    1: ("Glossário", "Glossário para conversar com **fornecedores**", "Os termos que mais causam mal-entendido em reuniões e propostas, cada um com a pergunta que evita surpresa."),
    2: ("Autodiagnóstico", "Sua marca está **à altura** da sua empresa?", "Doze afirmações e poucos minutos. Responda pensando em como as coisas são hoje, e não em como você gostaria que fossem."),
    3: ("Troca de marca", "Tudo que muda em uma **troca de marca**", "Marque o que existe na sua empresa e peça preço antes de aprovar o projeto."),
    4: ("Cinco perguntas", "Cinco perguntas para os seus **melhores clientes**", "O roteiro da conversa e, depois dela, uma leitura do que os clientes disseram."),
    5: ("As quatro lentes", "As quatro lentes da **diferença**", "Liste o que a sua empresa faz de diferente e teste cada candidata. A que resistir é a sua."),
    6: ("Tom de voz", "Guia de tom de voz em **uma página**", "Preencha, imprima e entregue a todos que escrevem em nome da empresa, inclusive fornecedores."),
    7: ("Pontos de contato", "Por onde o cliente **passa**, e o que ele encontra", "Dê duas notas a cada ponto que existe na sua empresa. O resultado mostra por onde começar."),
    8: ("Contratar uma agência", "Roteiro para contratar uma **agência**", "O que definir antes da reunião, o que perguntar nela e o que conferir antes de assinar."),
    9: ("Revisão anual", "Revisão **anual** da marca", "Uma hora e meia por ano, com os sócios, o responsável pela marca e alguém que fala com clientes todos os dias."),
    10: ("Painel trimestral", "Painel **trimestral** da marca", "Quatro números por período bastam para ver se o trabalho de marca está ajudando a vender."),
    11: ("Proteção da marca", "Sua marca está **protegida**?", "Material informativo. Preencha e leve à conversa com um advogado de propriedade intelectual."),
    12: ("Preço", "Minha marca **sustenta** este preço?", "Treze itens para conferir antes de aumentar. Marque só o que já é verdade hoje."),
}


# ------------------------------------------------------------ leitura dos textos

def fonte(n):
    arquivo = next((CONTEUDOS / "ferramentas").glob(f"{n:02d}-*.md"))
    return re.split(r"^---$", arquivo.read_text(encoding="utf-8"), maxsplit=2, flags=re.M)[2]


def limpo(t):
    return re.sub(r"(\*\*|\*)(.+?)\1", r"\2", t).strip()


def tabelas(texto):
    """Cada tabela vira uma lista de linhas, sem o cabeçalho e o traço."""
    saida = []
    for bloco in re.findall(r"(?:^\|.*\|\s*\n?)+", texto, re.M):
        linhas = [[c.strip() for c in x.strip().strip("|").split("|")] for x in bloco.strip().splitlines()]
        saida.append(linhas[:1] + linhas[2:])
    return saida


def listas(texto):
    """Itens '- [ ]' agrupados pelo título em negrito ou pelo '##' anterior."""
    grupos = []
    for linha in texto.splitlines():
        if m := (re.fullmatch(r"\*\*(.+?)\*\*", linha.strip()) or re.match(r"## (?:\d+\. )?(.+)", linha)):
            grupos.append({"nome": m[1].strip(), "itens": []})
        elif grupos and (m := re.match(r"- \[ \] (.+)", linha)):
            grupos[-1]["itens"].append(m[1].strip())
    return [g for g in grupos if g["itens"]]


def exigir(certo, n, o_que):
    if not certo:
        sys.exit(f"ERRO: ferramenta {n}: o arquivo de perguntas mudou de formato ({o_que})")


# ------------------------------------------------------------ peças do formulário

def md(t):
    return markdown.markdown(t, extensions=["tables", "sane_lists"])


def se(cond):
    return f' data-se="{e(cond)}"' if cond else ""


def secao(titulo, miolo, ajuda="", cond=""):
    a = f'<p class="ajuda">{e(ajuda)}</p>' if ajuda else ""
    return f'<section class="grupo"{se(cond)}><h2>{e(titulo)}</h2>{a}{miolo}</section>'


def escolha(nome, pergunta, opcoes, ajuda="", cond=""):
    """opcoes: (valor, rótulo) ou (valor, rótulo, exemplo)"""
    itens = ""
    for o in opcoes:
        ex = f"<small>{e(o[2])}</small>" if len(o) > 2 else ""
        itens += f'<div class="cartao"><input type="radio" name="{nome}" id="{nome}-{o[0]}" value="{o[0]}"><label for="{nome}-{o[0]}"><span>{e(o[1])}</span>{ex}</label></div>'
    a = f'<p class="ajuda">{e(ajuda)}</p>' if ajuda else ""
    largo = " largas" if len(opcoes[0]) > 2 else ""
    return f'<fieldset class="grupo escolha" id="c-{nome}"{se(cond)}><legend><h2>{e(pergunta)}</h2></legend>{a}<div class="cartoes{largo}">{itens}</div></fieldset>'


def segmentos(nome, legenda, opcoes, num="", classe=""):
    ops = "".join(f'<input type="radio" name="{nome}" id="{nome}-{v}" value="{v}"><label for="{nome}-{v}">{e(r)}</label>' for v, r in opcoes)
    marca = f'<span class="num">{num}</span>' if num else ""
    return f'<fieldset class="linha {classe}" id="c-{nome}"><legend>{marca}<span>{e(legenda)}</span></legend><div class="opcoes">{ops}</div></fieldset>'


def campo(nome, rotulo, linhas=1, maximo=160, dica="", modo="", classe=""):
    d = f' aria-describedby="d-{nome}"' if dica else ""
    if linhas > 1:
        c = f'<textarea id="{nome}" name="{nome}" rows="{linhas}" maxlength="{maximo}"{d}></textarea>'
    else:
        c = f'<input id="{nome}" name="{nome}" type="text" maxlength="{maximo}" autocomplete="off"{f" inputmode={chr(34)}{modo}{chr(34)}" if modo else ""}{d}>'
    ajuda = f'<small id="d-{nome}">{e(dica)}</small>' if dica else ""
    return f'<div class="campo-f {classe}" id="c-{nome}"><label for="{nome}">{e(rotulo)}</label>{ajuda}{c}</div>'


def marcaveis(grupos, prefixo="i"):
    """Listas de marcar. As lacunas '______' viram campos."""
    s, k = "", 0
    for g in grupos:
        linhas = ""
        for texto in g["itens"]:
            k += 1
            nome = f"{prefixo}{k}"
            lacunas = re.findall(r"(?:(\w+): )?_{6,}", texto)
            rotulo = re.split(r"(?:\w+: )?_{6,}", texto)
            extras = "".join(campo(f"{nome}-{j}", x or rotulo[0].strip(), maximo=60) for j, x in enumerate(lacunas))
            visivel = rotulo[0].strip().rstrip(".") + (f" {rotulo[-1].strip()}" if len(rotulo) > 1 and rotulo[-1].strip() else "")
            linhas += f'<li><input type="checkbox" name="{nome}" id="{nome}"><label for="{nome}">{e(limpo(visivel))}</label>{f"<div class={chr(34)}extras{chr(34)}>{extras}</div>" if extras else ""}</li>'
        s += secao(g["nome"], f'<ul class="marcar">{linhas}</ul>', cond=g.get("se", ""))
    return s


def itens_dados(grupos, prefixo="i"):
    """Os mesmos itens, para o resumo e o PDF."""
    k, saida = 0, []
    for g in grupos:
        its = []
        for texto in g["itens"]:
            k += 1
            its.append({"nome": f"{prefixo}{k}", "texto": limpo(re.sub(r"\s*(?:\w+: )?_{6,}\s*", " ", texto)).rstrip(". ").strip(),
                        "campos": [x for x in re.findall(r"(?:(\w+): )?_{6,}", texto)]})
        saida.append({"nome": g["nome"], "itens": its})
    return saida


def dobra(titulo, miolo, aberta=False):
    return f'<details class="dobra"{" open" if aberta else ""}><summary>{e(titulo)}</summary><div>{miolo}</div></details>'


# ------------------------------------------------------------ cada ferramenta
# Devolvem (formulário, dados para o JavaScript, complemento mostrado junto do resultado)

def f01(t):
    termos = [[limpo(c) for c in x] for x in tabelas(t)[0][1:]]
    exigir(len(termos) == 14 and all(len(x) == 3 for x in termos), 1, "glossário")
    topo = {"identidade": ["Escopo", "Manual da marca", "Logotipo", "Cessão de direitos"], "site": ["Escopo", "SEO", "Landing page"],
            "divulgacao": ["Tráfego pago", "Lead", "Rodada de revisão"], "indefinido": ["Briefing"]}
    nomes = [x[0] for x in termos]
    exigir(all(x in nomes for v in topo.values() for x in v), 1, "termos destacados")
    f = escolha("contratar", "O que você está prestes a contratar?", [("identidade", "Identidade visual"), ("site", "Site"), ("divulgacao", "Redes ou anúncios"), ("indefinido", "Ainda não sei")])
    return f, {"termos": termos, "topo": topo}, ""


def f02(t):
    grupos = []
    for linha in t.split("## Resultado geral")[0].splitlines():
        if linha.startswith("## "):
            grupos.append({"nome": linha[3:].strip(), "itens": []})
        elif grupos and (m := re.match(r"\d+\. (.+)", linha)):
            grupos[-1]["itens"].append(m[1].strip())
    exigir([len(g["itens"]) for g in grupos] == [3] * 4, 2, "quatro dimensões com três afirmações")
    f, k = "", 0
    for g in grupos:
        linhas = ""
        for a in g["itens"]:
            k += 1
            linhas += segmentos(f"q{k}", a, [("0", "Não"), ("1", "Em parte"), ("2", "Sim")], num=k)
        f += secao(g["nome"], linhas)
    barra = '<div class="progresso"><span>Respondidas: <strong id="contagem">0 de 12</strong></span><div class="trilho" aria-hidden="true"><div id="barra"></div></div></div>'
    return barra + f, {"grupos": grupos}, ""


def f03(t):
    grupos = listas(t)
    exigir(len(grupos) == 6 and grupos[3]["nome"] == "Espaço e operação" and len(grupos[3]["itens"]) == 6, 3, "grupos do checklist")
    f = escolha("tamanho", "Qual é o tamanho da mudança?", [
        ("ajuste", "Ajuste", "Arrumar o que existe, sem trocar a marca."), ("renovacao", "Renovação", "A empresa e o nome ficam. A aparência muda."), ("nome", "Nome novo", "Muda o nome e tudo o que o carrega.")])
    f += '<p class="ajuda solta">Agora marque o que existe na sua empresa ou precisa ser feito nesta troca. O PDF traz espaço para quantidade, custo, responsável e data de cada item.</p>'
    return f + marcaveis(grupos), {"grupos": itens_dados(grupos)}, ""


def f04(t):
    perguntas = [[limpo(a), limpo(b)] for a, b in re.findall(r"^\d\. \*\*(.+?)\*\*\s*\n\s+\*(.+?)\*$", t, re.M)]
    durante = [limpo(x) for x in re.findall(r"^- (.+)$", t.split("**Durante a conversa**")[1].split("**Depois")[0], re.M)]
    temas = [x[0] for x in tabelas(t)[0][1:]]
    preparo = [[limpo(a).rstrip(":"), limpo(b)] for a, b in re.findall(r"^\*\*((?:Com quem|Como|Como convidar):)\*\* (.+)$", t, re.M)]
    exigir(len(perguntas) == 5 and len(durante) == 4 and len(temas) == 5 and len(preparo) == 3, 4, "roteiro")
    roteiro = "".join(f"<p><strong>{e(a)}:</strong> {e(b)}</p>" for a, b in preparo)
    roteiro += "<ol>" + "".join(f"<li><strong>{e(a)}</strong> {e(b)}</li>" for a, b in perguntas) + "</ol><p><strong>Durante a conversa</strong></p><ul>" + "".join(f"<li>{e(x)}</li>" for x in durante) + "</ul>"
    f = dobra("O roteiro da conversa", roteiro, True)
    f += escolha("conversou", "Você já conversou com os clientes?", [("nao", "Ainda não"), ("sim", "Sim, já conversei")])
    f += escolha("repetiu", "O que mais se repetiu quando explicaram por que escolheram você?", [("pessoa", "Uma pessoa"), ("especialidade", "Uma especialidade"), ("preco", "Preço ou conveniência"), ("disperso", "Cada um disse uma coisa")], cond="conversou=sim")
    linhas = "".join(f'<div class="fila"><h3>{e(x)}</h3><div class="colunas c2">{campo(f"n{i}-r", "O que se repetiu", 3, 400)}{campo(f"n{i}-s", "O que me surpreendeu", 3, 400)}</div></div>' for i, x in enumerate(temas, 1))
    f += secao("Suas anotações", linhas, "Opcional. Use as palavras exatas dos clientes. Se três das cinco pessoas disseram a mesma coisa, comece por ela.", "conversou=sim")
    return f, {"perguntas": perguntas, "durante": durante, "temas": temas, "preparo": preparo}, ""


def f05(t):
    lentes = [[limpo(x[0]), x[1]] for x in tabelas(t)[0][1:]]
    exigir([x[0] for x in lentes] == ["Oferta", "Processo", "Relação", "Percepção"], 5, "lentes")
    testes = [("verdade", "É verdade hoje?"), ("importa", "O cliente se importa?"), ("copiar", "É difícil de copiar?")]
    ajuda = "".join(f"<h3>{e(a)}</h3><ul>" + "".join(f"<li>{e(x)}</li>" for x in re.findall(r"[^?]+\?", b)) + "</ul>" for a, b in lentes)
    f = dobra("Perguntas para achar candidatas em cada lente", f'<div class="colunas c2 lentes">{"".join(f"<div>{x}</div>" for x in re.split(r"(?=<h3>)", ajuda) if x)}</div>', True)
    cs = ""
    for i in range(1, 7):
        notas = "".join(segmentos(f"c{i}-{k}", r, [("0", "Não"), ("1", "Em parte"), ("2", "Sim")]) for k, r in testes)
        cs += (f'<section class="candidata" id="cand{i}"{" hidden" if i > 2 else ""}><h3>Candidata {i}</h3>{campo(f"c{i}-texto", "O que fazemos de diferente", 2, 200)}'
               + segmentos(f"c{i}-lente", "Lente", [(k, x[0]) for k, x in zip(("oferta", "processo", "relacao", "percepcao"), lentes)], classe="quatro") + notas + "</section>")
    f += secao("Suas candidatas", cs + '<button class="btn-liso" type="button" id="mais">Adicionar outra candidata</button>', "Escreva até seis e dê as notas com franqueza. Vale o que parece óbvio. Quem recebe “não” em “é verdade hoje” sai da lista.")
    comp = secao("Agora escreva a sua diferença", campo("frase1", "A nossa diferença é", 2, 240) + campo("frase2", "A prova disso é", 2, 240) + campo("frase3", "Para mantê-la, aceitamos abrir mão de", 2, 240, "Se esta linha ficar vazia, volte às candidatas.")
                 + '<h3>Três lugares onde o cliente deve perceber essa diferença nos próximos trinta dias</h3><div class="colunas c3">' + "".join(campo(f"lugar{i}", f"Lugar {i}", 1, 100) for i in (1, 2, 3)) + "</div>", "Opcional. O que você escrever entra no PDF.")
    return f, {"testes": [r for _, r in testes], "lentes": [x[0] for x in lentes]}, comp


def f06(t):
    cap = next(CONTEUDOS.glob("06-*.md")).read_text(encoding="utf-8")
    ex = dict(re.findall(r"^> \*\*(Formal|Próxima|Direta|Bem-humorada):\*\* (.+)$", cap, re.M))
    tabs = tabelas(t)
    situacoes = [x[0] for x in tabs[1][1:]]
    antes = re.findall(r"^\d\. (.+)$", t.split("**Antes de enviar, pergunte**")[1], re.M)
    exigir(len(ex) == 4 and len(situacoes) == 5 and len(antes) == 3, 6, "exemplos, situações ou perguntas finais")
    f = escolha("tom", "Qual aviso de atraso parece mais com vocês?", [("formal", "Formal", ex["Formal"]), ("proxima", "Próxima", ex["Próxima"]), ("direta", "Direta", ex["Direta"]), ("humor", "Bem-humorada", ex["Bem-humorada"])], "Esta é a única resposta obrigatória. O resto preenche o guia da equipe.")
    f += secao("Somos, mas não somos", "".join(f'<div class="colunas c2">{campo(f"s{i}", "Somos", 1, 40)}{campo(f"ns{i}", "mas não", 1, 40)}</div>' for i in (1, 2, 3)), "Por exemplo: somos diretos, mas não secos.")
    f += secao("Como tratamos o cliente", segmentos("trato", "Tratamento", [("Você", "Você"), ("Senhor ou senhora", "Senhor(a)"), ("Tu", "Tu"), ("Pelo primeiro nome", "Primeiro nome")], classe="quatro")
               + segmentos("emojis", "Emojis", [("nunca", "Nunca"), ("em redes e mensagens", "Redes e mensagens"), ("livremente", "Livremente")]) + segmentos("humor", "Humor", [("não", "Não"), ("leve", "Leve"), ("faz parte", "Faz parte")]))
    f += secao("Palavras", "".join(f'<div class="colunas c2">{campo(f"p{i}", "Usamos", 1, 40)}{campo(f"np{i}", "Evitamos", 1, 40)}</div>' for i in (1, 2, 3)))
    f += secao("A mesma situação, no nosso tom", "".join(campo(f"t{i}", x, 2, 140) for i, x in enumerate(situacoes, 1)), "Até 140 letras em cada, para o guia caber em uma página.")
    return f, {"situacoes": situacoes, "antes": antes}, ""


def f07(t):
    etapas, k = [], 0
    for x in tabelas(t)[0][1:]:
        if x[0].startswith("**"):
            etapas.append({"nome": limpo(x[0]), "pontos": []})
        else:
            k += 1
            etapas[-1]["pontos"].append({"nome": f"p{k}", "texto": x[0], "ajuda": x[1]})
    exigir([len(g["pontos"]) for g in etapas] == [4, 3, 3, 3, 3], 7, "etapas e pontos")
    notas = [("1", "1"), ("2", "2"), ("3", "3")]
    f = '<dl class="legenda"><div><dt>Movimento</dt><dd>1 = poucos clientes passam por aqui. 3 = quase todos passam.</dd></div><div><dt>Problema</dt><dd>1 = está bom. 3 = está ruim.</dd></div></dl>'
    f += '<p class="ajuda solta">Deixe em branco os pontos que a sua empresa não tem.</p>'
    for g in etapas:
        f += secao(g["nome"], "".join(f'<div class="ponto" id="c-{p["nome"]}"><div><h3>{e(p["texto"])}</h3><p>{e(p["ajuda"])}</p><button type="button" class="limpar" hidden>Limpar notas<span class="so-leitor"> de {e(p["texto"])}</span></button></div>'
                                      + segmentos(p["nome"] + "-m", "Movimento", notas) + segmentos(p["nome"] + "-p", "Problema", notas) + "</div>" for p in g["pontos"]))
    return f, {"etapas": etapas}, ""


def f08(t):
    s1 = t.split("## 2.")[0]
    perguntas = re.findall(r"^\d\. (.+)$", t.split("## 2.")[1].split("## 3.")[0], re.M)
    criterios = [x[0] for x in tabelas(t)[0][1:]]
    grupos = listas(t)
    exigir(len(perguntas) == 8 and len(criterios) == 10 and [len(g["itens"]) for g in grupos] == [6, 3] and s1.count("- ") == 5, 8, "roteiro")
    f = escolha("momento", "Em que momento você está?", [("primeira", "Primeira contratação"), ("decepcao", "Já me decepcionei"), ("comparando", "Comparando propostas"), ("agencia", "Já tenho agência")])
    f += secao("Antes de chamar alguém", campo("problema", "O problema que quero resolver", 3, 500) + campo("certo", "Como vou saber que deu certo", 3, 500)
               + f'<div class="colunas c3">{campo("v-criacao", "Investimento em criação", 1, 60)}{campo("v-aplicacao", "Investimento em aplicação", 1, 60)}{campo("v-mensal", "Investimento mensal", 1, 60)}</div>'
               + campo("prazo", "Prazo e motivo dele", 2, 300) + campo("decide", "Quem decide do nosso lado (uma pessoa)", 1, 100), "Tudo aqui é opcional e entra no PDF.")
    f += dobra("Perguntas para a reunião", "<ol>" + "".join(f"<li>{e(x)}</li>" for x in perguntas) + "</ol><p>Preste atenção à quinta. Quem trabalha bem sabe para quem não trabalha.</p>", True)
    linhas = "".join(f'<div class="fila"><h3>{e(x)}</h3><div class="colunas c3">{"".join(campo(f"k{i}-{a}", f"Proposta {a.upper()}", 2, 200) for a in "abc")}</div></div>' for i, x in enumerate(criterios, 1))
    f += dobra("Comparar propostas", '<p class="ajuda">Opcional. Compare o valor total só depois de preencher as outras linhas.</p>' + linhas)
    f += marcaveis([{**grupos[0], "nome": "Antes de assinar", "se": "momento!=agencia"}])
    d = itens_dados(grupos)
    return f, {"perguntas": perguntas, "criterios": criterios, "assinar": d[0]["itens"], "noventa": [x["texto"] for x in d[1]["itens"]]}, ""


def f09(t):
    casa = listas(t)
    longe = re.findall(r"^- (?!\[)(.+)$", t.split("## 1.")[1].split("## 2.")[0], re.M)
    prom = re.findall(r"^- (?!\[)(.+)$", t.split("## 2.")[1].split("## 3.")[0], re.M)
    prep = re.search(r"## Preparação\n(.+)", t)[1].strip()
    exigir(len(casa) == 1 and len(casa[0]["itens"]) == 5 and len(longe) == 3 and len(prom) == 4, 9, "roteiro")
    sn = [("sim", "Sim"), ("nao", "Não")]
    f = f'<p class="ajuda solta">{e(prep)}</p>'
    f += escolha("mesma", "Olhar de longe: os materiais parecem ser da mesma empresa?", sn, "Coloque tudo lado a lado antes de responder.")
    f += secao("O que você viu", campo("destoa", longe[1], 2, 500) + campo("conclui", longe[2], 2, 500), "Opcional.")
    f += escolha("promessa", "Conferir a promessa: ela continua verdadeira?", sn, "Leia a frase de posicionamento em voz alta.")
    f += secao("O que mudou", "".join(campo(f"pr{i}", x, 2, 500) for i, x in enumerate(prom[1:], 1)), "Opcional.")
    f += marcaveis([{**casa[0], "nome": "Conferir a casa"}])
    f += secao("Decidir", '<div class="colunas c3">' + campo("parar", "Parar", 4, 400) + campo("corrigir", "Corrigir", 4, 400) + campo("continuar", "Continuar", 4, 400) + "</div>", "Opcional. O que ficar em branco sai em branco no PDF, para preencher à mão.")
    f += secao("Três prioridades para o ano", "".join(f'<div class="colunas c-pri">{campo(f"pri{i}", f"Prioridade {i}", 1, 160)}{campo(f"resp{i}", "Responsável", 1, 60)}{campo(f"data{i}", "Data", 1, 30)}</div>' for i in (1, 2, 3)) + campo("proxima", "Data da próxima revisão", 1, 30, classe="curto"))
    return f, {"longe": longe[1:], "promessa": prom[1:], "casa": itens_dados(casa)[0]["itens"]}, ""


def f10(t):
    nums = [("propostas", "Propostas enviadas", "numeric"), ("vendas", "Vendas fechadas", "numeric"), ("faturamento", "Faturamento das vendas novas (R$)", "decimal"), ("descontos", "Negociações com pedido de desconto", "numeric")]
    linhas = tabelas(t)[0][1:]
    exigir([x[0] for x in linhas][2:5] == ["Taxa de fechamento", "Valor médio", "Pedidos de desconto"], 10, "indicadores")
    sinais = re.findall(r"^- (.+?): _{6,}$", t, re.M)
    exigir(len(sinais) == 3, 10, "sinais")

    def periodo(p, titulo, ajuda, cond=""):
        return secao(titulo, campo(p + "-nome", "Período", 1, 40, "Por exemplo: janeiro a março de 2026.") + '<div class="colunas c2">' + "".join(campo(f"{p}-{k}", r, 1, 18, modo=m) for k, r, m in nums) + "</div>", ajuda, cond)
    f = escolha("comparar", "Você tem os números de um período anterior?", [("sim", "Sim, quero comparar"), ("nao", "Não, este é o primeiro")], "Quando puder, compare com o mesmo trimestre do ano anterior. Muitos negócios têm épocas fortes e fracas.")
    f += periodo("a", "Período anterior", "", "comparar=sim") + periodo("b", "Período atual", "")
    f += secao("Sinais que não cabem na conta", "".join(campo(f"sinal{i}", x, 2, 400) for i, x in enumerate(sinais, 1)) + campo("decisao", "A decisão deste trimestre", 2, 400), "Opcional.")
    return f, {"sinais": sinais, "como": {x[0]: x[1] for x in linhas}}, ""


def f11(t):
    grupos = listas(t)
    advogado = re.findall(r"^\d\. (.+)$", t.split("**Perguntas para o advogado**")[1], re.M)
    exigir([len(g["itens"]) for g in grupos] == [6, 3, 5, 1] and len(advogado) == 5 and grupos[2]["itens"][1] == "O contrato transfere os direitos por escrito", 11, "checklist")
    f = escolha("situacao", "Como está o registro no INPI?", [("nunca", "Nunca pedi"), ("andamento", "Pedido em andamento"), ("registrada", "Registrada"), ("naosei", "Não sei")])
    return f + marcaveis(grupos), {"grupos": itens_dados(grupos), "advogado": advogado, "contrato": "i11"}, ""


def f12(t):
    grupos = listas(t)
    exigir([(g["nome"], len(g["itens"])) for g in grupos] == [("Entrega", 3), ("Diferença", 2), ("Aparência", 3), ("Prova", 2), ("Convicção", 3)], 12, "grupos")
    f = secao("Os dois preços", f'<div class="colunas c2">{campo("quero", "O preço que quero cobrar", 1, 40)}{campo("hoje", "O preço de hoje", 1, 40)}</div>', "Opcional. Eles ficam só no seu aparelho e entram no PDF.")
    return f + marcaveis(grupos), {"grupos": itens_dados(grupos)}, ""


FORMULARIOS = {1: f01, 2: f02, 3: f03, 4: f04, 5: f05, 6: f06, 7: f07, 8: f08, 9: f09, 10: f10, 11: f11, 12: f12}
_blocos = None


def blocos():
    global _blocos
    if _blocos is None:
        _blocos, erros = verificar.ler()
        if erros or any(not b["adendo"] for b in _blocos):
            sys.exit("ERRO nos resultados:\n" + "\n".join(erros or ["há adendo vazio"]))
    return _blocos


def montar(n):
    curto, titulo, lead = TELAS[n]
    cod = f"F{n:02d}"
    form, extra, comp = FORMULARIOS[n](fonte(n))
    meus = [b for b in blocos() if b["ferramenta"] == cod]
    dados = {"codigo": cod, "capitulo": n, "nome": limpo(titulo), "arquivo": f"maior-que-a-marca-{ENDERECOS[n]}.pdf", "chamada": meus[0]["chamada"], "x": extra,
             "blocos": {b["codigo"]: {"titulo": b["titulo"], "tela": md(b["tela"]), "texto": limpo(b["tela"])} for b in meus}}
    return {"titulo": limpo(titulo), "h1": re.sub(r"\*\*(.+?)\*\*", r"<em>\1</em>", e(titulo)), "lead": lead, "form": form, "complemento": comp, "dados": dados}


def pagina_html(n, f, capitulo_url, leia, avisos):
    """avisos: pdf, ja-tem e contato (textos do backend), versao-pdf, versao-ja-tem e privacidade (endereço)."""
    ch = f["dados"]["chamada"]
    dados = json.dumps(f["dados"], ensure_ascii=False).replace("</", "<\\/")
    glossario = '<section class="wrap glossario" id="glossario" aria-labelledby="t-gl"><h2 id="t-gl">O glossário</h2><div id="tabela-gl"></div></section>' if n == 1 else ""
    if n == 1:
        linhas = "".join(f'<tr><td data-rotulo="Termo"><strong>{e(a)}</strong></td><td data-rotulo="O que significa">{e(b)}</td><td data-rotulo="Pergunte">{e(c)}</td></tr>' for a, b, c in f["dados"]["x"]["termos"])
        glossario = glossario.replace('<div id="tabela-gl"></div>', f'<div id="tabela-gl"><div class="tabela"><table><thead><tr><th scope="col">Termo</th><th scope="col">O que significa</th><th scope="col">Pergunte</th></tr></thead><tbody>{linhas}</tbody></table></div></div>')
    return f"""<section class="abre-f wrap"><p class="eyebrow">Ferramenta do capítulo {n}</p><h1>{f['h1']}</h1><p class="lead">{e(f['lead'])}</p></section>
<noscript><p class="wrap">Esta ferramenta precisa do JavaScript ligado no navegador.</p></noscript>
<form id="perguntas" class="wrap" novalidate autocomplete="off">
{f['form']}
<div class="enviar"><button class="btn" type="submit">Ver meu resultado</button><p id="aviso" role="alert"></p></div>
<p class="nota">As respostas ficam só no seu aparelho.</p>
</form>
<section id="resultado" class="wrap" aria-labelledby="titulo-resultado" hidden>
<p class="eyebrow" id="titulo-resultado" tabindex="-1">Seu resultado</p>
<div id="empate" hidden></div>
<div id="saida">
<div class="grade" id="grade"><div class="placar" id="placar"><p class="total"><strong id="pontos"></strong> <span id="pontos-legenda"></span></p><ul id="dimensoes"></ul></div><div id="blocos"></div></div>
<form id="complemento" autocomplete="off">{f['complemento']}</form>
<form id="pdf" class="chamada" data-aviso="{avisos['versao-pdf']}" data-aviso-ja-tem="{avisos['versao-ja-tem']}" novalidate>
<div><h2>{e(ch['titulo'])}</h2><p>{e(ch['texto'])}</p></div>
<div class="acao">
<div id="pede-email"><label for="email">Seu e-mail <span>(opcional)</span></label>
<input id="email" type="email" autocomplete="email" inputmode="email" placeholder="voce@empresa.com.br" aria-describedby="email-nota">
<p id="email-nota" class="nota">{e(avisos['pdf'])}</p></div>
<p id="ja-tem-email" class="nota" hidden>{e(avisos['ja-tem'])}</p>
<div class="aceite" id="pede-contato"><input type="checkbox" id="contato"><label for="contato">{e(avisos['contato'])}</label></div>
<button class="btn" id="baixar" type="submit">{e(ch['botao'])}</button>
<p id="estado" role="status"></p>
<p class="nota privacidade"><a href="{avisos['privacidade']}">Política de privacidade</a></p>
</div>
</form>
<section id="resumo" aria-labelledby="t-resumo"><h2 id="t-resumo">O que você preencheu</h2><div id="resumo-dentro"></div></section>
</div>
</section>
{glossario}
<section class="wrap leia"><a class="proximo" href="{capitulo_url}"><span><small>Leia o capítulo desta ferramenta</small><strong>{e(leia)}</strong></span></a></section>
<script>window.LIVRO={dados};</script>"""


def copiar_recursos(rec):
    """Os arquivos pesados ficam separados: o navegador só os busca no clique do PDF."""
    import pdfs
    pdfs.conferir()
    destino = rec / "ferramentas"
    shutil.rmtree(destino, ignore_errors=True)
    (destino / "pdf").mkdir(parents=True)
    for f in ("ferramentas.css", "regras.js", "ferramentas.js"):
        shutil.copyfile(PECAS / f, destino / f)
    b64 = lambda p: base64.b64encode(p.read_bytes()).decode()  # noqa: E731
    fontes = {k: b64(PECAS / "fontes" / f"{v}-pdf.ttf") for k, v in {"regular": "inter-18pt-regular", "media": "inter-24pt-medium", "negrito": "inter-28pt-bold"}.items()}
    motor = "\n;".join((PECAS / x).read_text(encoding="utf-8") for x in ("vendor/pdf-lib.min.js", "vendor/fontkit.umd.min.js", "montar-pdf.js"))
    (destino / "motor-pdf.js").write_text(motor + f"\n;window.LIVRO_FONTES={json.dumps(fontes)};", encoding="utf-8", newline="\n")
    for p in pdfs.PASTA.glob("*.pdf"):
        (destino / "pdf" / f"{p.stem}.js").write_text(f'(window.LIVRO_PDFS=window.LIVRO_PDFS||{{}})["{p.stem}"]="{b64(p)}";', encoding="utf-8", newline="\n")
