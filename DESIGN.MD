# DESIGN.MD — Agência Tweed

Especificação para recriar o site da Agência Tweed e aplicar sua identidade ao projeto **Maior que a marca**. A referência visual é o manual v2.0 da Tweed. As medidas e os comportamentos específicos de cada página seguem a implementação do site, incluindo as otimizações publicadas em 25/12/2026.

## 1. Tema padrão obrigatório

**O tema escuro é o padrão de todas as páginas, do primeiro carregamento ao rodapé.** A regra vale para a home, as páginas institucionais, o blog, os artigos, a página 404 e todas as páginas de Maior que a marca. Use `color-scheme: dark` e fundo `#0B0C13` já no HTML/CSS inicial, antes de carregar fontes, scripts ou imagens. Isso inclui fundos de formulários e controles nativos, estados de carregamento e telas sem JavaScript.

A preferência `prefers-color-scheme` do aparelho não muda o tema do site. O tema claro que consta no manual é uma proposta de marca e não faz parte desta implementação web. As folhas de impressão dos artigos e do blog podem continuar claras, pois se aplicam somente à impressão.

O contraste entre o campo azul quase preto, os títulos brancos e poucos sinais em teal define a hierarquia. Use teal para orientar uma ação, destacar o trecho decisivo de um título, marcar foco ou apresentar um dado. Como referência de composição, reserve cerca de 5% da área para o acento e evite passar de 10%. A Tweed se apresenta como agência boutique full-service, com linguagem clara, direta, confiante, humana e precisa. Sustente afirmações com exemplos, entregas ou dados verificáveis.

## 2. Cores, contraste e luz

| Token no site | Valor | Aplicação |
| --- | --- | --- |
| `--bg` | `#0B0C13` | Azul-Escuro. Campo da página, base dos cards e tinta dos véus. |
| `--bg-raised` | `#11131C` | Noite. Superfície de chips, campos, fotos ainda sem carregar e citações. |
| `--bg-raised-2` | `#171A25` | Noite Alta. Segundo nível tonal e estados que precisam de mais separação. |
| `--text` | `#FFFFFF` | Títulos, rótulos principais e texto de alto contraste. |
| `--text-muted` | `#A7ACB9` | Cinza. Leads, apoio e links sobre campo escuro chapado. |
| `--text-faint` | `#868DA1` | Cinza Fraco. Legendas, datas, numeração em repouso e créditos. |
| `--text-on-tint` | `#D3D7DF` | Prata. Texto sobre card tingido, gradiente, feixes ou fotografia com véu. |
| `--accent` | `#08FFB1` | Teal Tweed. Ação primária, foco, ênfase, números e luz. |
| `--accent-ink` | `#04140D` | Tinta do texto sobre teal no site. O token genérico do manual usa Azul-Escuro para o mesmo papel. |
| Teal Luz | `#5CFFCB` | Hover do botão primário. |
| Teal Neblina | `#99FFDF` | Gradientes e tratamento tonal da cena de partículas. |
| Teal Profundo | `#06E0C3` | Referência da ponta ciano do gradiente. No CSS, preserve a parada em HSL do card. |

Fios neutros em branco a 5,5%, 9% e 28%. Use teal com alfa de 4%, 8%, 14%, 24% e 40% nos tratamentos de luz e borda correspondentes. Sobre um preenchimento teal, use tinta escura. Branco sobre teal fica perto de 1,32:1. Branco, Cinza e Cinza Fraco sobre Azul-Escuro atingem, respectivamente, 19,51:1, 8,59:1 e 5,89:1 no manual. Confira o contraste no fundo final renderizado, sobretudo sobre o ponto mais claro de gradientes e efeitos. Use pelo menos 4,5:1 para texto comum e 3:1 para texto grande, ícones funcionais e contornos essenciais.

O tingimento dos cards tem seis radiais. Os três superiores usam Azul-Escuro nos pontos `88% 40%`, `49% 30%` e `14% 26%`. Os três inferiores usam teal em `0% 64%` com `hsl(161 100% 52% / .34)`, em `41% 94%` com `hsl(161 100% 80% / .24)` e em `100% 99%` com `hsl(172 95% 45% / .38)`. Cada radial vai de zero até transparente a 85%. A luz inferior é `inset 0 -16px 24px -4px rgba(255,255,255,.10)`. Separe superfícies por tom, fio e luz. Reserve a sombra externa suave para o assentamento dos depoimentos.

## 3. Tipografia

Use Inter em todo o site. A pilha termina em `ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif`. Os números 18pt, 24pt e 28pt identificam os cortes ópticos dos arquivos. A declaração de peso no CSS indica quais pedidos cada face estática atende.

| Face auto-hospedada em `/assets/fonts/` | Peso CSS | Estilo |
| --- | --- | --- |
| `inter-18pt-regular.woff2` | 400 | Normal |
| `inter-24pt-medium.woff2` | 500–600 | Normal |
| `inter-28pt-bold.woff2` | 700–800 | Normal |
| `inter-28pt-bolditalic.woff2` | 700–800 | Itálico |

Declare `font-display: swap` em cada face e `font-synthesis: none` no corpo. Preserve os subconjuntos WOFF2 do guia, com Latin, Latin-1, Latin Extended-A e pontuação editorial. Eles têm cerca de 20–22 KB por face. Os TTF completos são material de origem para peças e geração de variantes.

| Estilo | Tamanho | Peso | Entrelinha | Tracking |
| --- | --- | ---: | ---: | ---: |
| Mega, numeral de capítulo | `clamp(2.75rem, 8.5vw, 8rem)` | 800 | 0,8 | −0,05em |
| Display, H1 do hero e título do clímax | `clamp(2.25rem, 6.2vw, 5rem)` | 800 | 1,02 | −0,045em |
| Headline, título de capítulo e H1 institucional | `clamp(1.875rem, 4.6vw, 3.5rem)` | 800 | 1,06 | −0,035em |
| Declaração de passagem | `clamp(1.75rem, 4.4vw, 3.25rem)` | 800 | 1,10 | −0,035em |
| Número de prova | `clamp(1.875rem, 3.6vw, 2.75rem)` | 800 | 1,10 | −0,04em |
| Citação dos fundadores | `clamp(1.375rem, 2.8vw, 2rem)` | 700 | 1,20 | −0,03em |
| Título de card e etapa | `clamp(1.25rem, 2.2vw, 1.625rem)` | 700 | 1,25 | −0,02em |
| Lead | `clamp(1.0625rem, 1.7vw, 1.375rem)` | 400 | 1,65 | 0 |
| Corpo base | `1.0625rem`, com base de `1rem` na home até 720 px | 400 | 1,65 | 0 |
| Corpo do artigo até 720 px | `1.125rem` | 400 | 1,65 | 0 |
| Texto pequeno de card e rodapé | `.9375rem` | 400 | 1,65 | 0 |
| Botão | `.9375rem`, ou `1.0625rem` no grande | 600 | 1,20 | +0,01em |
| Eyebrow | `.8125rem`, caixa alta | 600 | 1,20–1,40 | +0,16em |
| Legenda | `.8125rem` | 400 | 1,50 | +0,04em |
| Depoimento curto | `clamp(1rem, 1.4vw, 1.25rem)` | 400 | 1,45 | −0,01em |
| Depoimento mais longo | `clamp(.9375rem, 1.05vw, 1rem)` | 400 | 1,60 | −0,01em |

Use algarismos tabulares em provas, valores e medidores. As métricas compactas do hero usam `1.5rem` no desktop e `1.25rem` no celular. Use títulos em caixa de frase e reserve caixa alta aos rótulos. A ênfase de título combina Bold Italic e teal, com um trecho por título. No texto corrido, use negrito na cor do texto. Mantenha um H1 semântico por página. Os números gigantes ao fundo são decorativos, a 5,5% de opacidade, com `aria-hidden="true"`.

## 4. Grade, espaçamento e breakpoints

- Contêiner `.wrap` de até **1600 px**, centralizado, com `box-sizing: border-box` e gutter `clamp(1.25rem, 5vw, 4rem)`. Sobram 1472 px úteis no contêiner máximo. Títulos e corpo do site institucional seguem a grade existente, inclusive onde `--maxw-prose: none`.
- Seção normal em `clamp(4.25rem, 9.8vh, 7rem)`. Seção alta em `clamp(5.5rem, 14vh, 9.75rem)`. Até 720 px, passam a `clamp(2.15rem, 5vh, 3.5rem)` e `clamp(2.75rem, 7vh, 4.9rem)`. O ritmo do clímax é próprio.
- Vão padrão de grade no manual `clamp(1rem, 2vw, 1.5rem)`. Cabeça de seção `clamp(2.5rem, 6vw, 4.5rem)`. Card padrão `clamp(1.5rem, 2.5vw, 2rem)`. Depoimento `clamp(1.5rem, 2.4vw, 2.25rem)`.
- A esteira de serviços, o trilho de depoimentos e o campo de feixes ocupam a viewport. O conteúdo que identifica e explica cada bloco continua alinhado à grade.
- Navbar fixa a `1rem` do topo e das laterais, compensada por `scroll-padding-top: 6.5rem`. Ordem de camadas da home em `0` fundo, `10` conteúdo, `20` trilha, `30` navegação e `50` sobreposições.

| Largura | Comportamento |
| --- | --- |
| A partir de 1181 px | Trilha lateral na home. Cinco pilares. Fundadores em duas colunas, `1.15fr / 1fr`, com foto e texto na mesma altura. |
| Até 1180 px | Três pilares por linha, grade de quatro passa a dois. Fundadores em uma coluna e foto com até 640 px. |
| Até 960 px | Grades de três em uma coluna. Capas de artigo continuam à direita até 721 px, com coluna de no mínimo 180 px e referência de 26%. |
| Até 900 px | Navbar preserva logo, **Blog** e CTA. Links secundários recolhem. |
| Até 760 px | Pilares caem para duas colunas. Equipe e Serviços usam uma coluna em suas grades. |
| Até 720 px | Seções mais compactas. Hero com `7.75rem 3.5rem` de padding vertical. Estatísticas de seção, passos, blog, arquivo, abertura do artigo e relacionados empilham. Arte móvel da faixa de marcas. A esteira ganha segunda linha quando animada. |
| Até 480 px | Pilares e grade de quatro em uma coluna. Logo da navbar com 72 px, espaços e CTA compactos. |
| Até 420 px | Botões e invólucros de ações empilhadas ocupam a largura disponível. |

## 5. Componentes e interação

| Componente | Regra para recriar |
| --- | --- |
| Navbar e rodapé | Vidro da navbar em `rgba(11,12,19,.72)` com blur 14 px e saturação 140%, borda com raio 14 px. Ao rolar, fio teal a 24%. Logo teal de 104 × 33 px na navbar e 132 × 41 px no rodapé. No menu, Blog vem depois de A agência e antes do CTA. Links de navegação têm alvo mínimo de 44 px. O rodapé reúne assinatura, links por assunto, contatos e mascote. |
| Botão primário | Pílula de raio 999 px, altura mínima de 48 px e padding horizontal de 28 px. Variante grande de 56 px e 36 px. Fundo teal, texto escuro, rótulo curto de ação. Hover Teal Luz com anel `0 0 0 6px rgba(8,255,177,.14)`. |
| Botão ghost | Vidro `rgba(11,12,19,.55)`, blur 16 px, saturação 140%, borda branca a 28%, texto branco. No hover, fio e texto teal. Fio luminoso de 1 px na base, com 70% da largura. |
| Halo e foco | Em `.btn-wrap`, use `isolation: isolate` e aplique o halo radial ao pseudo-elemento do invólucro, com blur de 11 px. Hover e `:focus-within` acendem o halo. Movimento usual de −2 px e escala 1,02 em 300 ms. Foco visível com anel de 2 px e afastamento de 3 px. Raio de foco base 4 px, 12 px no trilho. A cor de hover da navbar só se aplica a links `:not(.btn)`. |
| Card tingido | Raio 18 px, radiais da seção 2, texto secundário Prata. Borda de luz de 1 px com `conic-gradient`, `@property --anel` e `mask-composite: exclude`. Ciclo linear de 8 s. Alternativa sem máscara com contorno teal a 22%. A caixa de ícone mede 44 px, raio 10 px, com fundo teal a 8%. |
| Chips e trilha | Pílula em Noite, borda branca a 9%, padding `.5rem 1rem`, texto Cinza. A esteira avança por 38 s e pausa no hover. A trilha lateral da home usa pontos de 9 px, realça o capítulo ativo e tem rótulos que não interceptam eventos do ponteiro. |
| Depoimentos | Trilho horizontal com `scroll-snap-align: start` e `scroll-padding-inline` igual ao gutter. Cards de `min(86vw,560px)`, raio 24 px, borda teal a 20%, inclinação alternada de ±0,5° e sombra `0 24px 48px -28px rgba(0,0,0,.9)`. Controles acima e à direita. O próximo avanço alinha o primeiro card cortado à esquerda. Use a arte oficial `5stars.png` com texto alternativo adequado. |
| Logo, ícones e imagens de marca | Logo oficial em SVG, proporção 3,20:1. Preserve contraste, proporção e área livre. O manual propõe área de 1× a altura da letra “e”, ou 2× em capas. Ícones de interface com `viewBox="0 0 24 24"`, contorno em `currentColor`, traço usual 1,75 e pontas arredondadas. Os quatro ícones de qualificação usam as artes do guia, a 44 px, com máscara em `alpha`. |

Use o mascote em opacidade cheia, sem recorte, de 56 a 84 px, em posição secundária. Reuse a arte aprovada de marcas atendidas, sem reorganizar os logos. Use `<picture>` para as duas composições, com `marcas-atendidas.png` de 1456 × 500 e `marcas-mobile.png` de 770 × 809 a partir da condição `(max-width: 720px)`. Carregue essas artes abaixo da dobra com lazy loading e conserve as dimensões de cada fonte.

## 6. Como montar cada página

### Home — `/`

| Ordem | Âncora | Composição |
| --- | --- | --- |
| Abertura | `#topo` | Eyebrow, H1, lead, dois CTAs e três provas compactas. No desktop, `min-height: 100svh`. No celular, altura natural e sem pista animada de rolagem. Fita de vidro decorativa, véu escuro e gradientes de fallback. |
| 01 · Diagnóstico | `#diagnostico` | Cabeça de capítulo, três cards de sintomas e declaração de passagem fora dos cards. |
| 02 · Convicção | `#conviccao` | Posicionamento, dois blocos argumentativos e declaração de fechamento. |
| 03 · Método | `#metodo` | Lista das seis etapas com numeral, título, descrição e fio superior. Ao fim, ghost “Nosso método, explicado” à esquerda e ação primária “Aplicar o método na minha marca” à direita, com dimensões iguais. Empilhe até 720 px. |
| 04 · Serviços | `#servicos` | Cinco pilares, esteira de chips e ghost “Entenda tudo o que fazemos” centralizado abaixo, apontando para `/servicos.html`. Spline decorativo somente nessa seção. |
| 05 · Prova | `#prova` | Números reais, cards e mosaico responsivo de marcas. |
| 06 · Depoimentos | `#depoimentos` | Cabeça na grade, controles à direita, trilho full-bleed. |
| 07 · A agência | `#agencia` | Foto oficial dos fundadores à esquerda e citação, texto e ghost “Conheça nossa equipe” à direita. O botão aponta para `/equipe.html`. A foto usa anel luminoso, raio de 16 px e proporção de origem 1000/644. Até 1180 px, preserve a imagem inteira. A partir de 1181 px, o CSS atual usa recorte central para acompanhar a altura do texto. |
| 08 · Adequação | `#filtro` | Quatro cards com os ícones oficiais na ordem `lowest-price`, `overload`, `handoff`, `formula`. |
| Fechamento | `#contato` | Título Display, lead e ações sobre o campo escuro com feixes. Preserve a camada de leitura. |

### Institucionais

- **Equipe · `/equipe.html`**. Introdução com o padrão do diagnóstico, eyebrow, H1 Headline e passagem final do título em teal itálico. Topo do bloco em `clamp(9rem,16vh,12rem)`. Uma ficha por pessoa, com retrato à esquerda e nome, cargo, bio e habilidades à direita. Card com padding de 20 px, raio de 18 px, proporção de colunas `.8fr / 1.6fr` e mínimo de 240 px na primeira coluna. Retrato 4:5, `object-fit: cover`, raio 12 px. Nome em `clamp(1.875rem,3vw,3rem)`, peso 800, entrelinha 1,08. Cargo de 13 px, em teal e caixa alta. Bio de 17 px em Prata. Habilidades com nome, valor legível e `<meter min="0" max="100">` de 8 px, preenchimento teal e trilho Azul-Escuro. Até 760 px, empilhe e limite o retrato a 420 px. Perfis sociais de membros permanecem em `sameAs` no JSON-LD.
- **Método · `/metodo.html`**. Abertura e fechamento fora dos cards. Seis cards grandes com numeral tabular à esquerda e conteúdo à direita, coluna do numeral em `clamp(70px,9vw,130px)`. Título, promessa, atividades e entregáveis com divisor. Empilhe até 720 px. Feche com o convite de contato.
- **Serviços · `/servicos.html`**. Introdução editorial e índice por âncoras com alvo de 44 px. Grupos temáticos com cards em duas colunas e vãos de 24 px. Card de IA pode ocupar a linha toda e ter subgrade interna. Até 760 px, use uma coluna também nos detalhes. FAQ em `details/summary` com sinal +/−, teclado e conteúdo no HTML. Fechamento com divisor e CTAs.
- **404 · `/404.html`**. Reaproveite a abertura editorial, a imagem de vidro teal com moldura simples e as rotas de retorno. O servidor mantém o status 404 ao servir essa página para um endereço inexistente.

### Blog, séries e artigos

- **Índice · `/blog/`**. Breadcrumb, H1, lead e seis seções renderizadas em HTML. Cada série tem descrição, três artigos recentes e link para o arquivo. Use duas colunas no desktop e uma até 720 px. Arquivos listam todos os artigos da série do mais novo para o mais antigo.
- **Séries**. Preserve `/blog-pequeno-mas-estrategico/`, `/blog-marcas-com-alma/`, `/blog-marcas-que-ficam/`, `/blog-branding-na-marra/`, `/blog-marcas-em-acao/` e `/blog-marcas-em-movimento/`. Use a lista oficial de [séries e descrições](../docs/secoes-blog.json).
- **Linha de listagem**. Uma âncora semântica envolve miniatura e título. Miniatura com `object-fit: cover`, raio de 8 px e `alt=""` porque o título na mesma âncora já descreve o destino. No desktop o índice usa 88 × 66 px e o arquivo 112 × 84 px. Entre 721 e 960 px, use 72 × 60 e 88 × 72 px respectivamente. Até 720 px, ambos usam 80 × 64 px.
- **Artigo · `/<slug>/`**. Barra de progresso, retorno ao blog, editoria, título, resumo, dados de autoria, data e capa. Abertura em duas colunas acima de 720 px. No desktop a capa ocupa 28%, com mínimo de 220 px. Até 720 px, empilhe e limite a foto a 430 px de altura com `object-fit: contain`. Retenha foco, imagem original no fallback e anel da moldura de 16 px.
- **Leitura**. Corpo em Prata, subtítulos brancos, links sublinhados em teal com afastamento de 4 px, listas com marcador teal e citações sobre Noite. Índice de seções em `details`, com duas colunas no desktop e uma no celular. Recomendações em “Continue a leitura”, separadas do corpo e em duas colunas no desktop. Fontes e notas aparecem apenas quando preenchidas. Mantenha o CTA final e o rodapé compartilhado.

## 7. Desempenho que deve sobreviver à recriação

### Primeira dobra, fontes e JavaScript

1. Entregue texto, links, navegação e estrutura em HTML estático, com CSS inicial suficiente para pintar o fundo e a primeira dobra. O hero fica legível mesmo sem canvas. Aplique o véu atual sobre os radiais de fallback, com Azul-Escuro a 100%, 82%, 35% e 0% nas posições 0%, 30%, 52% e 72% de `linear-gradient(100deg, …)`.
2. Preserve as quatro faces locais e use preload com `as="font" type="font/woff2" crossorigin` para Bold 28pt e Regular 18pt onde são usadas na primeira dobra, como na home, no blog e nas páginas institucionais. O peso médio e o itálico carregam quando usados. A home usa ainda três subconjuntos WOFF2 embutidos, com a família interna `Tweed Abertura` e `unicode-range`, apenas em `#nav` e `.hero__content`. Preserve as métricas, a licença SIL OFL e o fallback para Inter completa. Ao mudar o texto da abertura, regenere os subconjuntos para incluir os novos caracteres. Hospede a Inter localmente em produção.
3. Inicialize os canvas da home só quando entram na viewport, após a pintura do texto. O código atual aguarda dois quadros de `requestAnimationFrame` e tenta uma janela ociosa com `requestIdleCallback` e timeout de 1000 ms, com fallback simples. Evite inicializar novamente um efeito que já tem contexto.
4. Na fita WebGL, mantenha o limite interno de aproximadamente **240.000 pixels**, DPR até 1 no celular e 1,5 no desktop, sujeito ao orçamento menor. Desenhe com intervalo de pelo menos 32 ms. Os feixes usam canvas 2D a meia resolução. Pare os loops quando a cena sai da viewport ou a aba fica oculta. Use `IntersectionObserver`, `visibilitychange` e cancelamento de `requestAnimationFrame`.
5. A cena Spline de partículas do capítulo 04 entra apenas quando visível. Remova o iframe quando sair de cena ou a aba ficar oculta. Preserve o isolamento, a composição com `screen`, o tom `#99FFDF`, 16% de opacidade, `pointer-events:none` e o conteúdo acima do efeito.
6. Preserve `prefers-reduced-motion`. Desative a rolagem suave, o parallax e os loops. Nos canvas use quadro fixo ou fallback CSS. Na esteira mostre a lista completa e estática, com as cópias fora do fluxo acessível. Preserve a resposta de cor, contraste e foco. Evite promover camadas com `will-change` permanente ou deixar efeitos dependentes de leitura e entrega do texto.

### Imagens responsivas e originais

| Uso | Regra de entrega |
| --- | --- |
| Índice e arquivos do blog | WebP com até **224 px** de largura, qualidade **82**, no `src` das linhas. `loading="lazy" decoding="async"`. Assim a mesma miniatura serve a largura de 112 px em tela 2×. |
| Capa de artigo | `<picture>` com `<source type="image/webp" srcset="… 480w, … 768w, … 1152w">`, qualidade **86** e candidatos limitados ao original. O `sizes` acompanha a grade conforme a tabela abaixo. Preserve `<img>` original, dimensões, texto alternativo, `fetchpriority="high"` e `decoding="async"`. |
| Retratos da Equipe | WebP de **360, 640, 840 e 960 px**, qualidade **86**, com `sizes` baseado no card. Primeiro retrato eager e com prioridade alta. Demais retratos lazy. Preserve a imagem original como fallback, inclusive o retrato aprovado mais recente. |
| Páginas institucionais e 404 | Use o WebP do mascote com 168 px, com transparência. A ilustração da 404 usa os candidatos responsivos do artigo. Preserve conteúdo, recorte e enquadramento. |

| `sizes` da capa do artigo | Largura declarada |
| --- | --- |
| Até 720 px | `calc(100vw - 2 * clamp(20px, 5vw, 64px))` |
| De 721 a 960 px | `max(180px, calc((100vw - 2 * clamp(20px, 5vw, 64px)) * .26))` |
| Acima de 960 px | `max(220px, calc((min(100vw, 1600px) - 2 * clamp(20px, 5vw, 64px)) * .28))` |

No `sizes` da Equipe, até 760 px use a largura da viewport menos dois gutters e 42 px de bordas e padding do card, limitada a 420 px. Acima desse ponto, use um terço da largura útil do card após descontar o vão, com mínimo de 240 px. A fonte em `srcset` muda a resolução e o CSS mantém o enquadramento.

Declare `width` e `height` da imagem para reservar espaço, inclusive nas artes alternativas com outra proporção. Use `loading="lazy"` para imagens fora da primeira dobra e deixe a imagem que pode determinar o LCP iniciar cedo. Preserve os originais em Open Graph, Twitter e JSON-LD. Gere variantes com LANCZOS, sem ampliar a origem, respeitando orientação EXIF, transparência e perfil de cor. O WebP otimizado é derivado da arte aprovada.

### Cache, compressão e geração

- Derive os nomes WebP do SHA-256 do original combinado com a versão da receita, a largura e a qualidade. A implementação usa `webp-v1` e nomes hexadecimal de 64 caracteres nas pastas `/assets/artigos-otimizados/` e `/assets/imagens-institucionais/`. Reuse variantes existentes. Se mudar a receita ou a imagem, use um novo nome.
- Sirva somente os arquivos versionados dessas pastas como `image/webp` e com `Cache-Control: public, max-age=31536000, immutable`. Preserve o cache de 604800 segundos para as quatro fontes locais e o SVG teal do logo. Evite cache imutável em HTML, CSS ou originais de nome fixo.
- Ative gzip com `Vary: Accept-Encoding` para home, páginas institucionais, 404, índices do blog, artigos e CSS conhecidos. A regra do Apache fica em [`tools/site_routes.py`](../tools/site_routes.py). Use a lista fixa de rotas legadas e, para artigos novos, o marcador `assets/artigos-editoriais/rotas/<slug>.txt` junto de `/<slug>/index.html`. A publicação de um artigo comum não acrescenta uma regra individual ao `.htaccess`.
- Gere os arquivos do blog com [`tools/generate_articles.py`](../tools/generate_articles.py), [`tools/blog_pages.py`](../tools/blog_pages.py), [`tools/blog_images.py`](../tools/blog_images.py) e os CSS fonte. A [rotina de publicação](../tools/publicar_editorial.py) inclui os WebP referenciados no plano e os envia antes dos HTML novos. Preserve os HTML antigos ao publicar um post, salvo o ajuste editorial aprovado. Valide hashes, faça backup dos destinos existentes, use upload temporário com renomeação e confira FTP e HTTPS. Em hospedagem compartilhada, use a lista explícita dos arquivos desta publicação.

### Acessibilidade, SEO e tracking

- Mantenha `lang="pt-BR"`, link “Pular para o conteúdo”, landmarks, ordem coerente de títulos, foco visível, navegação por teclado e semântica nativa para listas, botões, `meter` e `details`. Imagens que comunicam conteúdo têm alt natural em português. Arte decorativa fica fora da árvore acessível.
- Use `https://www.agenciatweed.com.br/` como origem canônica. Preserve os slugs históricos e a convenção `/<slug>/index.html`. Entregue title, description, canonical, Open Graph e sitemap coerentes. Redirecione aliases somente ao equivalente real e mantenha 404 real para rotas ausentes. Preserve a política pública de rastreamento em `robots.txt`.
- No JSON-LD, preserve IDs estáveis da organização e do site. Home publica Organization/ProfessionalService, WebSite e WebPage. Equipe publica Person e seus `sameAs`, mantendo as biografias coerentes. Método usa WebPage, Service e lista de etapas. Serviços usa Product/Service, OfferCatalog e FAQPage com as perguntas visíveis. Índices usam CollectionPage, ItemList e BreadcrumbList. Artigos usam Article ou BlogPosting, autoria, datas, imagem original e perguntas estruturadas quando preenchidas.
- Google Tag Manager e Meta Pixel são copiados da home pelo [`tools/site_tracking.py`](../tools/site_tracking.py). Mantenha os blocos do `head`, os fallbacks `noscript` do `body`, a configuração dos eventos e uma única inicialização de cada integração. Preserve as conversões ao otimizar carregamento ou trocar o visual de uma ação.

## 8. Aplicação em Maior que a marca

O mini-site é um livro online dentro do site da Tweed. Use o mesmo tema escuro, paleta, tipografia, navegação acessível e política de desempenho. Estruture cada capítulo com abertura, resposta curta, índice de seções, texto com ilustrações e links, orientação prática, ferramenta e acesso ao próximo capítulo. Para essa leitura contínua, adote uma largura confortável própria para o corpo dos capítulos. Essa medida é uma adaptação do livro, enquanto a grade institucional segue os valores da seção 4.

Concentre efeitos nas aberturas, capas de parte, diagramas e transições. O texto completo deve estar presente no HTML que chega primeiro, legível em tela pequena e sem efeitos. Quando usar um componente interativo, carregue seu código apenas na página que o utiliza e garanta acesso ao conteúdo com movimento reduzido. Use as ferramentas e a estrutura de captação como definidos no [plano editorial local](estrutura_conteudo_branding_tweed.md).

## 9. Verificação antes de publicar

1. Compare o topo, o menu, o recorte das imagens, a passagem entre capítulos e o rodapé em 320, 390, 720, 960 e 1440 px. Confira teclado, movimento reduzido, fontes em cache frio e ausência de transbordamento.
2. Inspecione a primeira dobra no painel de rede. Confirme quais WOFF2 e qual candidato WebP foram baixados, o tamanho transferido, gzip e seus cabeçalhos e o cache de um ano somente nas variantes versionadas. Teste também com a aba oculta, WebGL indisponível e JavaScript desligado.
3. Valide os links, o status HTTP, canonicals, sitemap e JSON-LD. Para o acervo, o projeto tem `python tools/validate_articles.py` e `python tools/validate_blog.py`. Compare também os blocos de GTM e Meta, e confira o disparo dos mesmos eventos nos fluxos de contato.
4. Rode PageSpeed Insights no celular nas mesmas URLs antes e depois. Compare nota, LCP, TBT, CLS e carga de imagens em condições equivalentes. A tabela registra a medição de laboratório de 25/12/2026 após a publicação, para referência histórica.

| Amostra | Nota antes → depois | LCP antes → depois |
| --- | ---: | ---: |
| [Índice do blog][psi-blog] | 76 → 82 | 4,0 s → 3,5 s |
| [Marcas em Movimento][psi-serie] | 92 → 97 | 1,4 s → 0,9 s |
| [Lançamento de produto][psi-artigo] | 54 → 94 | 12,9 s → 1,5 s |
| [Efeito isca][psi-acervo] | 93 → 98 | 2,5 s → 1,3 s |

## Referências

- [Repositório oficial da marca, versão consultada][marca] e [Manual de Identidade Visual v2.0][manual].
- [Tokens CSS][tokens], [paleta e contraste][cores], [tipografia e arquivos][tipografia], [logotipos][logos], [componentes e imagens aprovadas][componentes] e [tom de voz][voz].
- [DESIGN.md institucional](../DESIGN.md), [home e CSS em produção](../site/parallax/index.html), [CSS de artigos](../tools/article-layout.css), [CSS do blog](../tools/blog-layout.css), [Equipe](../site/parallax/assets/equipe.css), [Método](../site/parallax/assets/metodo.css) e [Serviços](../site/parallax/assets/servicos.css).
- [Registro da publicação das otimizações](../docs/PUBLICACAO.md#desempenho-do-blog-e-das-páginas-institucionais--25122026).

[marca]: https://github.com/agenciatweed/brand-guidelines-tweed/tree/5c538a6e7ec50e784298a8e1d07b927264380cc4
[manual]: https://github.com/agenciatweed/brand-guidelines-tweed/blob/5c538a6e7ec50e784298a8e1d07b927264380cc4/manual/Manual_de_Identidade_Visual_Tweed_v2.0.pdf
[tokens]: https://github.com/agenciatweed/brand-guidelines-tweed/blob/5c538a6e7ec50e784298a8e1d07b927264380cc4/tokens/tweed-tokens.css
[cores]: https://github.com/agenciatweed/brand-guidelines-tweed/blob/5c538a6e7ec50e784298a8e1d07b927264380cc4/cores/paleta-principal.md
[tipografia]: https://github.com/agenciatweed/brand-guidelines-tweed/tree/5c538a6e7ec50e784298a8e1d07b927264380cc4/tipografia
[logos]: https://github.com/agenciatweed/brand-guidelines-tweed/tree/5c538a6e7ec50e784298a8e1d07b927264380cc4/logos
[componentes]: https://github.com/agenciatweed/brand-guidelines-tweed/tree/5c538a6e7ec50e784298a8e1d07b927264380cc4/componentes
[voz]: https://github.com/agenciatweed/brand-guidelines-tweed/blob/5c538a6e7ec50e784298a8e1d07b927264380cc4/tom-de-voz/tom-de-voz.md
[psi-blog]: https://pagespeed.web.dev/analysis/https-www-agenciatweed-com-br-blog/kv8i2sxj5ayn89k8bypew2?form_factor=mobile
[psi-serie]: https://pagespeed.web.dev/analysis/https-www-agenciatweed-com-br-blog-marcas-em-movimento/b9e5jkrj10mexi54lclthh?form_factor=mobile
[psi-artigo]: https://pagespeed.web.dev/analysis/https-www-agenciatweed-com-br-lancamento-produto-lugar-linha/5lh9jn7xryicc14q9wawcq?form_factor=mobile
[psi-acervo]: https://pagespeed.web.dev/analysis/https-www-agenciatweed-com-br-efeito-isca/au726j08kwpsgd133uznjb?form_factor=mobile
