"""livroapi: guarda os e-mails de Maior que a marca e mostra o painel da Tweed.

/cadastro   recebe o e-mail da capa e do convite junto do PDF
/           painel com login: lista, busca, planilha e exclusão
"""
import configparser
import csv
import hashlib
import hmac
import io
import ipaddress
import logging
import re
import secrets
import sys
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path

PASTA = Path(__file__).resolve().parent
for pacotes in (PASTA / "venv" / "lib").glob("python3*/site-packages"):
    sys.path.insert(0, str(pacotes))

import pymysql  # noqa: E402
from flask import Flask, Response, abort, jsonify, redirect, render_template, request, session, url_for  # noqa: E402
from werkzeug.security import check_password_hash  # noqa: E402

# Os textos que a pessoa vê ao deixar o e-mail. O gerador das páginas lê estes textos daqui.
# Para mudar um deles, crie uma versão nova e indique-a em AVISOS_EM_USO, no construcao/gerar.py.
CONSENTIMENTOS = {
    "capa-1": "Vamos usar o e-mail para avisar sobre novos capítulos e novidades da Tweed. Você pode sair quando quiser.",
    "capa-2": "Vamos usar o e-mail para enviar novidades do livro e da Tweed. Você pode sair quando quiser.",
    "pdf-1": "Se deixar o e-mail, você aceita receber novidades do livro e da Tweed. O PDF é seu de qualquer forma.",
    "pdf-2": "Você já deixou seu e-mail, então vamos registrar que baixou este PDF. Suas respostas não são enviadas.",
    "capa-3": "O e-mail nos mostra quem está lendo o livro e quais PDFs baixou. Não enviamos novidades. Só escrevemos para você se marcar a caixa.",
    "capa-4": "O e-mail nos mostra quem está lendo o livro e quais PDFs baixou. Só escrevemos para você se marcar a caixa.",
    "pdf-3": "O e-mail nos mostra quem baixou este PDF. Não enviamos novidades. Só escrevemos para você se marcar a caixa. O PDF é seu de qualquer forma.",
    "pdf-4": "O e-mail nos mostra quem baixou este PDF. Só escrevemos para você se marcar a caixa. O PDF é seu de qualquer forma.",
}
CONTATO = "Aceito que a direção da Agência Tweed me escreva pessoalmente sobre o que li ou baixei."
DOMINIOS = {"www.agenciatweed.com.br", "agenciatweed.com.br"}
ORIGENS_ACEITAS = {"https://www.agenciatweed.com.br", "https://agenciatweed.com.br"}
EMAIL = re.compile(r"[a-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}@(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}")
POR_PAGINA = 100

cfg = configparser.RawConfigParser()
cfg.read(PASTA / "config.ini", encoding="utf-8-sig")
SENHA_HASH = cfg.get("painel", "senha_hash", fallback="")
CHAVE = cfg.get("painel", "chave", fallback="") or secrets.token_hex(32)

app = Flask(__name__)
app.secret_key = CHAVE
app.config.update(
    MAX_CONTENT_LENGTH=8 * 1024, SESSION_COOKIE_NAME="livroapi", SESSION_COOKIE_PATH="/livroapi",
    SESSION_COOKIE_SECURE=True, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
)

TABELAS = (
    """CREATE TABLE IF NOT EXISTS livro_pessoas (
        id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
        email VARCHAR(190) CHARACTER SET ascii NOT NULL,
        criado_em DATETIME NOT NULL,
        contato_em DATETIME NULL,
        UNIQUE KEY uma_vez (email)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS livro_eventos (
        id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
        pessoa_id INT UNSIGNED NOT NULL,
        origem VARCHAR(10) CHARACTER SET ascii NOT NULL,
        capitulo TINYINT UNSIGNED NOT NULL,
        consentimento VARCHAR(500) NOT NULL,
        criado_em DATETIME NOT NULL,
        UNIQUE KEY uma_vez (pessoa_id, origem, capitulo),
        KEY por_capitulo (origem, capitulo)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS livro_tentativas (
        id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
        chave CHAR(64) CHARACTER SET ascii NOT NULL,
        criado_em DATETIME NOT NULL,
        KEY por_chave (chave, criado_em),
        KEY por_data (criado_em)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
)
_tabelas_prontas = False


def agora():
    """Sempre em UTC no banco. O painel converte para o horário de Brasília."""
    return datetime.utcnow().replace(microsecond=0)


def conectar():
    global _tabelas_prontas
    m = cfg["mysql"]
    con = pymysql.connect(
        host=m["host"], port=m.getint("porta", 3306), user=m["usuario"], password=m["senha"], database=m["banco"],
        charset="utf8mb4", connect_timeout=8, read_timeout=15, write_timeout=15, cursorclass=pymysql.cursors.DictCursor,
    )
    if not _tabelas_prontas:
        with con.cursor() as cur:
            cur.execute("SHOW TABLES LIKE 'livro\\_%'")
            if len(cur.fetchall()) < len(TABELAS):
                for t in TABELAS:
                    cur.execute(t)
            cur.execute("SHOW COLUMNS FROM livro_pessoas LIKE 'contato_em'")
            if not cur.fetchall():  # tabela criada antes da caixa de contato
                cur.execute("ALTER TABLE livro_pessoas ADD COLUMN contato_em DATETIME NULL")
        _tabelas_prontas = True
    return closing(con)


def endereco():
    """IP do visitante. Só confia no cabeçalho quando a conexão vem de um proxy interno."""
    ip = request.remote_addr or ""
    try:
        interno = ipaddress.ip_address(ip).is_private
    except ValueError:
        interno = False
    if interno and request.headers.get("X-Forwarded-For"):
        ip = request.headers["X-Forwarded-For"].split(",")[-1].strip()
    return ip


def passou_do_limite(cur, tipo, maximo, minutos):
    """Conta a tentativa. Guarda um código no lugar do IP e apaga tudo depois de um dia."""
    chave = hmac.new(CHAVE.encode(), f"{tipo}|{endereco()}".encode(), hashlib.sha256).hexdigest()
    cur.execute("DELETE FROM livro_tentativas WHERE criado_em < %s", (agora() - timedelta(days=1),))
    cur.execute("INSERT INTO livro_tentativas (chave, criado_em) VALUES (%s, %s)", (chave, agora()))
    cur.execute("SELECT COUNT(*) AS n FROM livro_tentativas WHERE chave = %s AND criado_em > %s",
                (chave, agora() - timedelta(minutes=minutos)))
    return cur.fetchone()["n"] > maximo


# ---------------------------------------------------------------- cadastro

@app.before_request
def so_endereco_seguro():
    """Quem abre o painel por http:// vai para o https://. Só GET: um redirecionamento perderia o e-mail de um POST."""
    if request.method in ("GET", "HEAD") and not request.is_secure and request.host.split(":")[0] in DOMINIOS:
        return redirect("https://www.agenciatweed.com.br/livroapi" + request.full_path.rstrip("?"), 301)


@app.post("/cadastro")
def cadastro():
    if request.headers.get("Origin") not in ORIGENS_ACEITAS:
        return jsonify(ok=False), 403
    d = request.get_json(silent=True)
    if not isinstance(d, dict):
        return jsonify(ok=False), 400
    if d.get("site"):  # campo escondido, que só um robô preenche
        return jsonify(ok=True)
    email = str(d.get("email", "")).strip().lower()
    origem, capitulo, versao = d.get("origem"), d.get("capitulo", 0), d.get("consentimento")
    contato = d.get("contato") is True  # a caixa opcional, sempre desmarcada de início
    certo = (
        len(email) <= 190 and EMAIL.fullmatch(email) and ".." not in email
        and isinstance(versao, str) and versao in CONSENTIMENTOS and versao.split("-")[0] == origem
        and type(capitulo) is int and (capitulo == 0 if origem == "capa" else 1 <= capitulo <= 12)
    )
    if not certo:
        return jsonify(ok=False), 400
    try:
        with conectar() as con:
            with con.cursor() as cur:
                excesso = passou_do_limite(cur, "cadastro", 40, 60)
                con.commit()
                if excesso:
                    return jsonify(ok=False), 429
                if versao != "pdf-2" or contato:  # o pdf-2 só anota o download de quem está na lista; quem foi excluído não volta
                    cur.execute("INSERT INTO livro_pessoas (email, criado_em) VALUES (%s, %s) "
                                "ON DUPLICATE KEY UPDATE id = id", (email, agora()))
                cur.execute("SELECT id FROM livro_pessoas WHERE email = %s", (email,))
                achada = cur.fetchone()
                if not achada:
                    return jsonify(ok=True)
                pessoa = achada["id"]
                cur.execute("INSERT INTO livro_eventos (pessoa_id, origem, capitulo, consentimento, criado_em) "
                            "VALUES (%s, %s, %s, %s, %s) ON DUPLICATE KEY UPDATE id = id",
                            (pessoa, origem, capitulo, CONSENTIMENTOS[versao], agora()))
                if contato:
                    cur.execute("UPDATE livro_pessoas SET contato_em = %s WHERE id = %s AND contato_em IS NULL", (agora(), pessoa))
                    cur.execute("UPDATE livro_eventos SET consentimento = %s WHERE pessoa_id = %s AND origem = %s AND capitulo = %s",
                                (f"{CONSENTIMENTOS[versao]} [x] {CONTATO}", pessoa, origem, capitulo))
            con.commit()
    except (pymysql.MySQLError, KeyError):
        logging.exception("livroapi: cadastro não gravado")
        return jsonify(ok=False), 503
    return jsonify(ok=True)


# ---------------------------------------------------------------- painel

def exigir_login():
    if not session.get("dentro"):
        abort(redirect(url_for("entrar")))


def conferir_formulario():
    recebido, certo = request.form.get("csrf", ""), session.get("csrf", "")
    if not certo or not hmac.compare_digest(recebido.encode(), certo.encode()):
        abort(400)


@app.route("/entrar", methods=["GET", "POST"])
def entrar():
    if session.get("dentro"):
        return redirect(url_for("painel"))
    if not SENHA_HASH:
        return render_template("entrar.html", erro="Falta criar a senha do painel. Veja o PASSO-A-PASSO."), 503
    if request.method == "GET":
        session.setdefault("csrf", secrets.token_hex(16))
        return render_template("entrar.html")
    recebido = request.form.get("csrf", "")
    if not session.get("csrf") or not hmac.compare_digest(recebido.encode(), session["csrf"].encode()):
        session["csrf"] = secrets.token_hex(16)
        return render_template("entrar.html", erro="A página ficou aberta por muito tempo. Tente de novo."), 400
    with conectar() as con:
        with con.cursor() as cur:
            excesso = passou_do_limite(cur, "login", 10, 15)
        con.commit()
    if excesso:
        return render_template("entrar.html", erro="Muitas tentativas. Espere 15 minutos."), 429
    if not check_password_hash(SENHA_HASH, request.form.get("senha", "")):
        return render_template("entrar.html", erro="Senha incorreta."), 401
    session.clear()
    session.permanent = True
    session["dentro"] = True
    session["csrf"] = secrets.token_hex(16)
    return redirect(url_for("painel"))


@app.post("/sair")
def sair():
    exigir_login()
    conferir_formulario()
    session.clear()
    return redirect(url_for("entrar"))


def filtros():
    busca = request.values.get("busca", "").strip().lower()[:190]
    cap = request.values.get("capitulo", "")
    cap = int(cap) if re.fullmatch(r"[1-9]|1[0-2]", cap) else 0
    onde, valores = [], []
    if busca:
        onde.append("p.email LIKE %s")
        valores.append("%" + re.sub(r"([\\%_])", r"\\\1", busca).encode("ascii", "ignore").decode() + "%")
    if cap:
        onde.append("p.id IN (SELECT pessoa_id FROM livro_eventos WHERE origem = 'pdf' AND capitulo = %s)")
        valores.append(cap)
    return busca, cap, (" WHERE " + " AND ".join(onde) if onde else ""), valores


LISTA = """SELECT p.id, p.email, p.criado_em, p.contato_em, MAX(e.origem = 'capa') AS capa,
    GROUP_CONCAT(IF(e.origem = 'pdf', e.capitulo, NULL) ORDER BY e.capitulo SEPARATOR ', ') AS capitulos,
    GROUP_CONCAT(DISTINCT e.consentimento SEPARATOR ' | ') AS consentimento
    FROM livro_pessoas p LEFT JOIN livro_eventos e ON e.pessoa_id = p.id"""


@app.get("/")
def painel():
    exigir_login()
    busca, cap, onde, valores = filtros()
    pagina = max(1, request.args.get("pagina", 1, type=int))
    with conectar() as con, con.cursor() as cur:
        cur.execute("SELECT COUNT(*) AS total, COALESCE(SUM(criado_em > %s), 0) AS semana, COUNT(contato_em) AS contato FROM livro_pessoas", (agora() - timedelta(days=7),))
        numeros = cur.fetchone()
        cur.execute("SELECT capitulo, COUNT(*) AS n FROM livro_eventos WHERE origem = 'pdf' GROUP BY capitulo ORDER BY capitulo")
        downloads = cur.fetchall()
        cur.execute("SELECT COUNT(*) AS n FROM livro_pessoas p" + onde, valores)
        achados = cur.fetchone()["n"]
        paginas = max(1, -(-achados // POR_PAGINA))
        pagina = min(pagina, paginas)
        cur.execute(LISTA + onde + " GROUP BY p.id, p.email, p.criado_em, p.contato_em ORDER BY p.id DESC LIMIT %s OFFSET %s",
                    valores + [POR_PAGINA, (pagina - 1) * POR_PAGINA])
        pessoas = cur.fetchall()
    return render_template("painel.html", numeros=numeros, downloads=downloads, pessoas=pessoas, achados=achados,
                           busca=busca, cap=cap, pagina=pagina, paginas=paginas, aviso=session.pop("aviso", ""))


@app.get("/planilha")
def planilha():
    exigir_login()
    _, _, onde, valores = filtros()
    with conectar() as con, con.cursor() as cur:
        cur.execute(LISTA + onde + " GROUP BY p.id, p.email, p.criado_em, p.contato_em ORDER BY p.id DESC", valores)
        linhas = cur.fetchall()
    s = io.StringIO()
    w = csv.writer(s, delimiter=";")
    w.writerow(["E-mail", "Cadastro", "Aceita contato", "Veio pela capa", "Capítulos baixados", "Consentimento"])
    for x in linhas:
        # O apóstrofo impede o Excel de tratar o texto como fórmula.
        email = "'" + x["email"] if x["email"][0] in "=+-@" else x["email"]
        w.writerow([email, brasilia(x["criado_em"]), "sim" if x["contato_em"] else "não", "sim" if x["capa"] else "não", x["capitulos"] or "", x["consentimento"] or ""])
    nome = f"maior-que-a-marca-emails-{brasilia(agora(), '%Y-%m-%d')}.csv"
    return Response("\ufeff" + s.getvalue(), mimetype="text/csv", headers={"Content-Disposition": f'attachment; filename="{nome}"'})


@app.post("/excluir/<int:pessoa>")
def excluir(pessoa):
    exigir_login()
    conferir_formulario()
    with conectar() as con:
        with con.cursor() as cur:
            cur.execute("DELETE FROM livro_eventos WHERE pessoa_id = %s", (pessoa,))
            cur.execute("DELETE FROM livro_pessoas WHERE id = %s", (pessoa,))
            session["aviso"] = "E-mail excluído." if cur.rowcount else "Esse e-mail já tinha sido excluído."
        con.commit()
    busca, cap, _, _ = filtros()
    return redirect(url_for("painel", busca=busca or None, capitulo=cap or None))


@app.template_filter("brasilia")
def brasilia(d, formato="%d/%m/%Y %H:%M"):
    return (d - timedelta(hours=3)).strftime(formato)


@app.errorhandler(pymysql.MySQLError)
def sem_banco(erro):
    logging.exception("livroapi: falha no MySQL")
    codigo = erro.args[0] if erro.args else "?"
    return render_template("entrar.html", erro=f"O banco de dados não respondeu (erro {codigo}).", sem_formulario=True), 503


@app.after_request
def cabecalhos(r):
    if request.endpoint != "static":
        r.headers["Cache-Control"] = "no-store"
    r.headers["X-Robots-Tag"] = "noindex, nofollow"
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["Referrer-Policy"] = "same-origin"
    r.headers["Content-Security-Policy"] = "default-src 'none'; style-src 'self'; font-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
    return r
