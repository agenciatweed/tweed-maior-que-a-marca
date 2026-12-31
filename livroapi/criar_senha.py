"""Cria ou troca a senha do painel. Uso: python criar_senha.py

A senha não fica escrita em lugar nenhum: o config.ini guarda só um código que serve para conferi-la.
"""
import re
import secrets
import sys
from getpass import getpass
from pathlib import Path

PASTA = Path(__file__).resolve().parent
for pacotes in (PASTA / "venv" / "lib").glob("python3*/site-packages"):
    sys.path.insert(0, str(pacotes))
from werkzeug.security import generate_password_hash  # noqa: E402

arquivo = PASTA / "config.ini"
if not arquivo.exists():
    sys.exit("Não encontrei o config.ini nesta pasta.")
print("A senha não aparece na tela enquanto você digita. Isso é normal.")
senha = getpass("Nova senha do painel (12 caracteres ou mais): ")
if len(senha) < 12:
    sys.exit("A senha precisa ter 12 caracteres ou mais. Nada foi alterado.")
if senha != getpass("Repita a senha: "):
    sys.exit("As duas não são iguais. Nada foi alterado.")
texto = arquivo.read_text(encoding="utf-8-sig")
texto = re.sub(r"(?ms)^\[painel\].*?(?=^\[|\Z)", "", texto).rstrip()
codigo = generate_password_hash(senha, method="pbkdf2:sha256:600000", salt_length=16)
arquivo.write_text(f"{texto}\n\n[painel]\nsenha_hash = {codigo}\nchave = {secrets.token_hex(32)}\n", encoding="utf-8")
print("Senha criada. Se o aplicativo estiver aberto, feche e abra de novo.")
