"""Abre o livro e o painel no seu computador, com os mesmos endereços do servidor.

Uso: python rodar_local.py
Atenção: usa o banco de verdade. Exclua no painel os e-mails de teste.
"""
from pathlib import Path

from flask import Flask, redirect, send_from_directory
from werkzeug.middleware.dispatcher import DispatcherMiddleware
from werkzeug.serving import run_simple

import app as livroapi

PORTA = 5055
SITE = Path(__file__).resolve().parent.parent / "site-publicar"
livroapi.app.config["SESSION_COOKIE_SECURE"] = False
livroapi.ORIGENS_ACEITAS.update({f"http://localhost:{PORTA}", f"http://127.0.0.1:{PORTA}"})
frente = Flask("frente", static_folder=None)


@frente.get("/")
def inicio():
    return redirect("/maior-que-a-marca/")


@frente.get("/maior-que-a-marca/")
@frente.get("/maior-que-a-marca/<path:caminho>")
def livro(caminho=""):
    if caminho == "" or caminho.endswith("/"):
        caminho += "index.html"
    return send_from_directory(SITE, caminho)


if __name__ == "__main__":
    if not (SITE / "index.html").exists():
        print("Falta montar o site: rode  python ../construcao/gerar.py --publicar")
    print(f"\n  Livro:   http://localhost:{PORTA}/maior-que-a-marca/\n  Painel:  http://localhost:{PORTA}/livroapi/\n\n  Para encerrar, aperte Ctrl+C.\n")
    run_simple("127.0.0.1", PORTA, DispatcherMiddleware(frente, {"/livroapi": livroapi.app}), threaded=True)
