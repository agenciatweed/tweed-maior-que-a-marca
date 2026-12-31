# Como escrever os adendos dos PDFs

Instruções para quem vai escrever o conteúdo adicional dos PDFs do livro online *Maior que a marca*, da Agência Tweed.

## O que são estes arquivos
Cada ferramenta do mini-site mostra um resultado na tela, com texto pronto, e oferece um PDF. O PDF repete o resultado e traz mais conteúdo: **o adendo**. Seu trabalho é escrever os 68 adendos.

Não haverá IA no site. Uma regra simples escolhe os blocos conforme as respostas da pessoa. O mesmo adendo será lido por empresas muito diferentes.

## Antes de começar, leia
1. `../04-posicionamento.md` e `../05-diferenca.md`, para pegar o tom do livro.
2. O capítulo da ferramenta em que você vai trabalhar (campo `capitulo` do arquivo).
3. A ferramenta, em `../ferramentas/`.
4. O arquivo da ferramenta nesta pasta: entradas, regra, montagem e chamada do PDF.

## Onde escrever
Só entre os dois marcadores de cada bloco. O código entre colchetes identifica a resposta:

```
<!-- PDF:F02-GERAL-A -->
(seu texto aqui)
<!-- /PDF:F02-GERAL-A -->
```

**Não altere** códigos, marcadores, regras, textos "Na tela" nem chamadas do PDF. O site depende deles. Se algo parecer errado, anote na sua resposta ao Felipe.

## O que cada adendo precisa ter
- **De 250 a 400 palavras.** Blocos que pedem seis mensagens prontas (F06) podem chegar a 550.
- **Tudo o que está na "Pauta do adendo".** A tela promete mais conteúdo no PDF, e a pauta é essa promessa.
- **Algo novo.** Não repita o texto da tela nem resuma o capítulo.
- **Pelo menos uma coisa para fazer** nesta semana.
- **Texto que funciona sozinho.** Alguns PDFs juntam dois blocos (veja "Montagem"). Não escreva "como vimos acima", não repita entre eles e não suponha qual será o outro.

## Limites
- **Não invente o que não sabe.** O bloco só conhece a condição do campo "Quando". Não mencione setor, tamanho, cidade nem respostas específicas.
- **Não dependa de outra ferramenta.** Pode indicar um capítulo ou uma ferramenta, mas não presumir que a pessoa já passou por lá.
- **Sem estatísticas, pesquisas ou citações** que você não possa comprovar com fonte. Na dúvida, deixe fora.
- **Exemplos inventados** devem ser claramente exemplos: "imagine uma clínica…". Nunca invente cliente ou caso da Tweed.
- **Sem promessa de resultado.**
- **Menção à Tweed: uma por PDF.** Permitida desde 29/12/2026, por decisão do Felipe. Vai no parágrafo final do bloco principal de cada ferramenta, neste formato: `**Onde a Tweed entra.** <uma ou duas frases ligadas ao assunto do bloco>. Para conversar: agenciatweed.com.br.` Os blocos que se somam a outro no mesmo PDF (dimensão, lente, grupo, etapa, aplicação, volume e criação) não levam menção. Só afirme sobre a Tweed o que ela já publica. Sem preço, sem diagnóstico gratuito e sem superlativo. **No F08, nenhuma menção à Tweed.**
- **F11 (proteção da marca):** use só o que está no capítulo 11, encaminhe para a consulta com um advogado e liste ao Felipe as afirmações jurídicas que escreveu, para ele revisar.
- **Se um bloco tocar em assunto jurídico** (F02, F03 e F08), não vá além do capítulo 11.

## Tom
- Fale com "você", o dono da empresa. A Tweed é "nós".
- Português do Brasil, frases claras, palavras comuns.
- **O leitor nunca é o vilão.** Resultado baixo é ponto de partida, e não bronca.
- Precisão no lugar de entusiasmo. Sem superlativos nem frases de efeito vazias.
- Evite construções repetidas do tipo "não é X, é Y" e o uso de travessão.

## Formatação aceita
Parágrafos, negrito, listas, listas numeradas, citação (`>`), tabelas de até três colunas e subtítulos com `#####`. Sem imagens, HTML, emojis ou links externos.

## Ordem sugerida
F02, F05, F08 e F12 primeiro: são as ferramentas de destaque das ondas de lançamento. Depois F07, F03, F01, F04, F06, F09 e F10. F11 por último.

## Conferência
Na pasta `resultados`, rode `python verificar.py`. Ele mostra o que falta, o tamanho de cada adendo e se algum marcador foi quebrado.

## Situação em 29/12/2026

Os 68 adendos estão escritos, e o `verificar.py` não aponta erro. O que o Felipe precisa ler primeiro, as afirmações jurídicas do F11 e os pontos em dúvida estão em `_interno/notas-de-edicao.md`, na seção "Adendos dos PDFs e ajustes finais".
