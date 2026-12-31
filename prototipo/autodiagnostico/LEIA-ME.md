# Protótipo do autodiagnóstico

**Substituído em 29/12/2026.** A versão em uso, com os textos definitivos, é feita em `construcao/`. Esta pasta fica como registro.

**Para ver:** abra `autodiagnostico-prototipo.html` com dois cliques. Funciona sem internet.

**Para atualizar** depois de mudar um texto ou adendo em `conteudos/`:

```
pip install weasyprint markdown
python gerar.py
```

No Windows, o WeasyPrint também precisa da biblioteca Pango. Veja a página de instalação dele, se der erro.

| Arquivo | Função |
|---|---|
| `gerar.py` | Cria os PDFs prontos em `blocos/` e a página, a partir dos textos de `conteudos/` |
| `montar-pdf.js` | Junta os PDFs no navegador e acrescenta as respostas. Serve para as outras ferramentas |
| `app.js` | Perguntas, regra do resultado e botão do PDF |
| `pagina.html`, `estilo.css` | Página no tema escuro |

**Ainda é protótipo:**
- os adendos vazios aparecem no PDF como "Texto provisório";
- o e-mail não é enviado nem guardado (função `registrarEmail`, em `app.js`);
- tudo está em um arquivo só, para abrir com facilidade. No site, os PDFs e as bibliotecas (cerca de 1,3 MB antes da compressão) devem ser carregados só quando a pessoa clicar no botão.
