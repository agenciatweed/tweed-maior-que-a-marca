# Construção do mini-site

As páginas são montadas a partir dos arquivos de `conteudos/`. Para mudar um texto, edite o `.md` e rode o gerador de novo. Não edite os arquivos de `site/`, porque eles são refeitos a cada vez.

    pip install markdown beautifulsoup4
    python gerar.py

- `python gerar.py` monta a prévia em `site/`. Abra `site/index.html` com dois cliques.
- `python gerar.py --publicar` monta a versão do servidor em `site-publicar/`, sem os capítulos marcados como NÃO PUBLICAR.
- `livro.css` e `livro.js`: visual e comportamento, seguindo o `DESIGN.MD`.
- `ilustracoes.py`: uma ilustração por capítulo. A moldura é a marca e a forma de luz é a empresa.
- `blog.json`: títulos dos artigos do blog citados nos capítulos.
- A prévia em `site/` não envia e-mails. A versão de `site-publicar/` envia para `/livroapi/cadastro`. Para testar com o banco, use `livroapi/rodar_local.py`.

## Ferramentas

As 12 são montadas junto com as páginas. As perguntas e os textos vêm de `conteudos/ferramentas/` e `conteudos/resultados/`.

- `python pdfs.py`: faz os PDFs prontos. Rode sempre que mudar um adendo ou um título, **antes** do `gerar.py`. No Windows, ele usa sozinho o Ubuntu (WSL).
- `ferramentas.py`: formulários, títulos e endereços.
- `pecas/`: regras, tela, visual e montagem do PDF no navegador.
- `node testes/regras.test.js`: confere as regras. Rode depois do `gerar.py`.
