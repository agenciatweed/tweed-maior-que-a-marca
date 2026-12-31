# Especificação da tela de resultado e do PDF

## Princípios
- **Ferramentas autônomas.** Cada uma funciona sozinha e não depende do que foi preenchido em outra. Sem login e sem controle de sessão.
- **Sem IA no site.** As regras de cada arquivo escolhem os blocos prontos.
- **Privacidade.** O que a pessoa escreve nas ferramentas fica no aparelho dela.

## Tela de resultado (tema escuro do site)
1. Título do resultado
2. Texto "Na tela" de cada bloco, na ordem da "Montagem"
3. **Chamada do PDF**, em destaque, com título, texto e botão do arquivo da ferramenta. Precisa ficar claro que o PDF traz **mais conteúdo** do que a tela
4. O que a pessoa preencheu
5. Link para o capítulo indicado

**Convite de e-mail:** junto do botão, com campo opcional. O download funciona com o campo vazio e também se o envio do e-mail falhar. Quem já deixou o e-mail não vê o campo de novo: no lugar dele, um aviso curto diz que o download será registrado (decisão do Felipe, 29/12/2026). Uma caixa opcional, sempre desmarcada, aceita o contato pessoal da direção da agência. Não existem e-mails de novidades.

O PDF não pode ser apresentado como "versão para imprimir". Ele é a continuação do resultado.

## PDF (tema claro do manual v2.0)

### Conteúdo, nesta ordem
1. Cabeçalho com o logotipo, o nome da ferramenta e a data
2. Título do resultado e texto da tela
3. **Adendo** de cada bloco, na ordem da "Montagem"
4. O que a pessoa preencheu
5. Próxima leitura: o capítulo da ferramenta
6. Rodapé com agenciatweed.com.br, número da página e mascote opcional

### Visual
A4 retrato. Fonte da verdade: [tokens do manual](https://github.com/agenciatweed/brand-guidelines-tweed/blob/main/tokens/tweed-tokens.css), tema `[data-theme="claro"]`.

| Elemento | Valor |
|---|---|
| Fundo da página | Branco `#FFFFFF` |
| Blocos e citações | Névoa `#F4F5F8` |
| Tabelas e faixas | Gelo `#ECEEF3` |
| Títulos e texto principal | Azul-Escuro `#0B0C13` |
| Texto secundário | Grafite `#4A4F60` |
| Legendas e rodapé | Grafite Fraco `#5F6578` |
| Eyebrow, links, números e ênfase | Teal Tinta `#00704D` |
| Um bloco de destaque por página, no máximo | Teal Tweed `#08FFB1` como superfície, com texto Azul-Escuro |
| Logotipo | Versão Azul-Escuro |

Nunca usar Teal Tweed em texto, linha fina ou ícone sobre fundo claro.

| Estilo (Inter) | Tamanho em A4 | Peso |
|---|---|---|
| Título do resultado (H2) | 24–28 pt | 800 |
| Subtítulo (H3) | 14–16 pt | 700 |
| Abertura (lead) | 12–13 pt | 400 |
| Corpo | 10,5–11 pt | 400 |
| Eyebrow | 8 pt, caixa alta, +0,16 em | 600 |

Texto selecionável, fontes incorporadas e nome de arquivo claro, como `maior-que-a-marca-autodiagnostico.pdf`.

## Como gerar

**Proposta: PDFs prontos, montados no navegador.** Não exige nada do servidor.

1. **Antes de publicar,** cada um dos 68 blocos vira um PDF pronto, com o WeasyPrint que a Tweed já usa. O resultado visual fica sob controle.
2. **No site,** eles são arquivos comuns, hospedados na KingHost como qualquer imagem.
3. **Ao clicar no botão,** o navegador junta os blocos daquele resultado, acrescenta uma página com o que a pessoa preencheu e baixa um arquivo só. Uma biblioteca JavaScript como a `pdf-lib` faz isso.

Consequências: funciona em hospedagem estática, não tem custo por PDF e as respostas não saem do aparelho.
Ponto a validar no protótipo: textos longos e acentos na página de respostas, e o download no celular.

**Alternativa: gerar em uma função na Vercel.** Reservar para o caso de o protótipo não atender. Funciona, mas acrescenta um segundo serviço para manter, envia as respostas a um servidor e pede verificação de plano e limites.
