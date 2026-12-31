# Maior que a marca

**Para empresas que cresceram mais do que a própria imagem**

Livro online da [Agência Tweed](https://www.agenciatweed.com.br/), por Felipe Rijo, sobre decisões de marca para donos de empresa. Está publicado em <https://www.agenciatweed.com.br/maior-que-a-marca/>.

## Estrutura

| Caminho | O que é |
|---|---|
| `conteudos/` | Abertura, 12 capítulos, apresentação do autor e política de privacidade, em Markdown |
| `conteudos/ferramentas/` | Uma ferramenta por capítulo, com o mesmo número |
| `conteudos/resultados/` | Regras, textos de tela e adendos dos PDFs de cada ferramenta |
| `construcao/` | Gerador das páginas e dos PDFs, visual, comportamento e testes |
| `livroapi/` | Cadastro de e-mails e painel |
| `prototipo/` | Primeiro protótipo do autodiagnóstico, guardado como referência |
| `DESIGN.MD` | Especificação visual e técnica |

## Refazer as páginas

As páginas não ficam no repositório, porque são geradas a partir dos textos:

```
pip install markdown beautifulsoup4
python construcao/gerar.py             # prévia, em site/
python construcao/gerar.py --publicar  # versão do servidor, em site-publicar/
```

Detalhes em `construcao/LEIA-ME.md`. As senhas do backend ficam em `livroapi/config.ini`, que nunca entra aqui.

© Agência Tweed. Todos os direitos reservados.
