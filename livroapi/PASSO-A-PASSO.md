# livroapi

Guarda os e-mails de *Maior que a marca* e mostra o painel da Tweed.

## 1. Criar a senha do painel

Abra a pasta `livroapi` no Explorador, digite `cmd` na barra de endereço e aperte Enter. Depois:

    python criar_senha.py

A senha não aparece enquanto você digita. Ela não fica escrita em lugar nenhum: o `config.ini` guarda só um código que serve para conferi-la. Para trocar a senha, rode o comando de novo.

## 2. Testar no seu computador

    python rodar_local.py

- Livro: http://localhost:5055/maior-que-a-marca/
- Painel: http://localhost:5055/livroapi/

O teste usa o banco de verdade. Na primeira vez, ele cria três tabelas que começam com `livro_`. Depois, exclua no painel os e-mails de teste. Para encerrar, aperte Ctrl+C.

Se o livro não abrir, monte o site com `python ../construcao/gerar.py --publicar`.

## 3. Colocar no servidor

1. No painel da KingHost, crie a aplicação **livroapi**, com o framework **Outros**.
2. Envie para `/home/agenciatweed/apps_wsgi/livroapi/`: `app.py`, `criar_senha.py`, `requirements.txt`, `config.ini` e as pastas `templates` e `static`. O `rodar_local.py` não vai.
3. No terminal do servidor (SSH):
   ```
   cd ~/apps_wsgi/livroapi
   python3.9 -m venv venv
   venv/bin/pip install -r requirements.txt
   chmod 600 config.ini
   ```
   Se a aplicação deixar de ler o arquivo depois do `chmod`, use `chmod 640`.
4. Reinicie a aplicação e abra `https://www.agenciatweed.com.br/livroapi/`. Deve aparecer a tela de entrada.

O `config.ini` tem a senha do banco. Nunca envie esse arquivo ao Git nem à pasta pública do site.

## Como funciona

- Um e-mail aparece uma vez só, mesmo que a pessoa preencha o formulário de novo.
- Cada cadastro guarda a data e o texto que a pessoa viu ao deixar o e-mail. Se esse texto mudar no site, crie uma versão nova em `CONSENTIMENTOS`, no `app.py`.
- Limites: 40 cadastros por hora e 10 tentativas de login a cada 15 minutos, por conexão.
- Se o banco sair do ar, a leitura e o PDF continuam funcionando. O e-mail deixado nesse momento se perde.
- O login vale por 8 horas.
