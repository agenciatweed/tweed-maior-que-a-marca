/* Regras das 12 ferramentas, como escritas em conteudos/resultados/, e o resumo do que a pessoa preencheu.
   Sem nada de tela: o mesmo arquivo é testado fora do navegador. */
(function (raiz) {
  const soma = (a) => a.reduce((x, y) => x + y, 0);
  const falta = (campo, msg) => ({ falta: { campo, msg } });

  /* "12.500,50" vira 12500.5. Vazio ou texto vira null. */
  function numero(t) {
    let s = String(t == null ? "" : t).replace(/R\$|\s/g, "");
    if (s.includes(",")) s = s.replace(/\./g, "").replace(",", ".");
    else if (/^\d{1,3}(\.\d{3})+$/.test(s)) s = s.replace(/\./g, "");
    return /^\d+(\.\d+)?$/.test(s) ? Number(s) : null;
  }
  const reais = (v) => "R$ " + v.toFixed(2).replace(".", ",").replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  const porcento = (v) => (v * 100).toFixed(1).replace(".", ",").replace(",0", "") + "%";

  const calcular = {
    F01(r) {
      const c = { identidade: "IDENTIDADE", site: "SITE", divulgacao: "DIVULGACAO", indefinido: "INDEFINIDO" }[r.contratar];
      return c ? { codigos: ["F01-" + c] } : falta("contratar", "Escolha o que você está prestes a contratar.");
    },

    F02(r, x) {
      const notas = Array.from({ length: 12 }, (_, i) => r["q" + (i + 1)]);
      const vazias = notas.map((v, i) => (v === "" || v == null ? i + 1 : 0)).filter(Boolean);
      if (vazias.length) return { ...falta("q" + vazias[0], vazias.length === 1 ? `Falta responder a afirmação ${vazias[0]}.` : `Faltam ${vazias.length} respostas. A primeira é a ${vazias[0]}.`), vazias: vazias.map((n) => "q" + n) };
      const n = notas.map(Number), geral = soma(n);
      const dims = x.grupos.map((g, i) => ({ nome: g.nome, pontos: soma(n.slice(i * 3, i * 3 + 3)), max: 6 }));
      const codigos = [geral <= 8 ? "F02-GERAL-A" : geral <= 16 ? "F02-GERAL-B" : "F02-GERAL-C"];
      if (geral < 24) {
        const menor = Math.min(...dims.map((d) => d.pontos)), i = dims.findIndex((d) => d.pontos === menor);
        dims[i].destaque = true;
        codigos.push("F02-DIM-" + ["CLAREZA", "DIFERENCA", "PRESENCA", "SUSTENTACAO"][i]);
      }
      return { codigos, placar: { valor: String(geral), legenda: "de 24 pontos", barras: dims } };
    },

    F03(r, x) {
      const c = { ajuste: "AJUSTE", renovacao: "RENOVACAO", nome: "NOME" }[r.tamanho];
      if (!c) return falta("tamanho", "Escolha o tamanho da mudança.");
      if (!x.grupos.some((g) => g.itens.some((i) => r[i.nome]))) return falta(x.grupos[0].itens[0].nome, "Marque pelo menos um item da lista.");
      const pesada = x.grupos[3].itens.filter((i) => r[i.nome]).length >= 4;
      return { codigos: ["F03-" + c].concat(pesada ? ["F03-APLICACAO"] : []) };
    },

    F04(r) {
      if (!r.conversou) return falta("conversou", "Conte se você já conversou com os clientes.");
      if (r.conversou === "nao") return { codigos: ["F04-ANTES"] };
      const c = { pessoa: "PESSOA", especialidade: "ESPECIALIDADE", preco: "PRECO", disperso: "DISPERSO" }[r.repetiu];
      return c ? { codigos: ["F04-" + c] } : falta("repetiu", "Escolha o que mais se repetiu nas conversas.");
    },

    F05(r) {
      const lista = [];
      for (let i = 1; i <= 6; i++) {
        const v = (k) => r[`c${i}-${k}`] || "", todos = ["texto", "lente", "verdade", "importa", "copiar"];
        if (!todos.some((k) => v(k).trim())) continue;
        const f = todos.find((k) => !v(k).trim());
        if (f) return falta(`c${i}-${f}`, `Falta ${{ texto: "descrever a", lente: "escolher a lente da", verdade: "dar uma nota à", importa: "dar uma nota à", copiar: "dar uma nota à" }[f]} candidata ${i}.`);
        const [a, b, c] = [+v("verdade"), +v("importa"), +v("copiar")];
        lista.push({ i, texto: v("texto").trim(), lente: v("lente"), verdade: a, importa: b, copiar: c, total: a + b + c });
      }
      if (!lista.length) return falta("c1-texto", "Descreva pelo menos uma candidata.");
      const vivas = lista.filter((c) => c.verdade > 0);
      if (!vivas.length) return { codigos: ["F05-VAZIO"], lista };
      const max = Math.max(...vivas.map((c) => c.total)), melhores = vivas.filter((c) => c.total === max);
      const cop = Math.max(...melhores.map((c) => c.copiar)), finais = melhores.filter((c) => c.copiar === cop);
      const v = finais.length === 1 ? finais[0] : finais.find((c) => String(c.i) === String(r.escolhida));
      if (!v) return { empate: finais.map((c) => ({ i: c.i, texto: c.texto })), lista };
      const teste = v.copiar === 0 ? "TATICA" : v.importa === 0 ? "IGNORADA" : v.total >= 5 ? "FORTE" : "CONSTRUCAO";
      const barras = [["Verdade hoje", v.verdade], ["Cliente se importa", v.importa], ["Difícil de copiar", v.copiar]].map(([nome, pontos]) => ({ nome, pontos, max: 2 }));
      if (teste !== "FORTE") barras.find((b) => b.pontos === Math.min(...barras.map((x) => x.pontos))).destaque = true;
      return { codigos: ["F05-" + teste, "F05-LENTE-" + v.lente.toUpperCase()], lista, vencedora: v, desempate: finais.length > 1 ? finais.map((c) => ({ i: c.i, texto: c.texto })) : null,
        placar: { valor: String(v.total), legenda: "de 6 pontos", barras } };
    },

    F06(r) {
      const c = { formal: "FORMAL", proxima: "PROXIMA", direta: "DIRETA", humor: "HUMOR" }[r.tom];
      return c ? { codigos: ["F06-" + c] } : falta("tom", "Escolha o aviso que parece mais com vocês.");
    },

    F07(r, x) {
      const pontos = [];
      for (const [e, g] of x.etapas.entries()) for (const p of g.pontos) {
        const m = r[p.nome + "-m"], q = r[p.nome + "-p"];
        if (!m && !q) continue;
        if (!m || !q) return falta(p.nome + (m ? "-p" : "-m"), `Falta a nota de ${m ? "problema" : "movimento"} em “${p.texto}”.`);
        pontos.push({ etapa: e, texto: p.texto, m: +m, p: +q, total: m * q });
      }
      if (!pontos.length) return falta("p1-m", "Dê as notas de pelo menos um ponto de contato.");
      pontos.sort((a, b) => b.total - a.total); /* a ordenação preserva o caminho do cliente nos empates */
      const altos = pontos.filter((p) => p.total >= 6).length;
      const codigos = ["F07-" + (altos === 0 ? "ORDEM" : altos <= 3 ? "FOCO" : "FRENTES")];
      const etapa = altos ? pontos[0].etapa : -1;
      if (altos) codigos.push("F07-ETAPA-" + ["CONFERIR", "PERGUNTAR", "COMPARAR", "RECEBER", "LEMBRAR"][etapa]);
      const barras = x.etapas.map((g, e) => ({ nome: g.nome, pontos: Math.max(0, ...pontos.filter((p) => p.etapa === e).map((p) => p.total)), max: 9, destaque: e === etapa })).filter((b) => b.pontos);
      return { codigos, pontos, placar: { valor: String(altos), legenda: altos === 1 ? "ponto com total 6 ou 9" : "pontos com total 6 ou 9", nota: "Abaixo, o maior total de cada etapa.", barras } };
    },

    F08(r, x) {
      const c = { primeira: "PRIMEIRA", decepcao: "DECEPCAO", comparando: "COMPARANDO", agencia: "COM-AGENCIA" }[r.momento];
      if (!c) return falta("momento", "Escolha o momento em que você está.");
      const codigos = ["F08-" + c];
      if (r.momento !== "agencia") codigos.push("F08-ASSINATURA-" + (x.assinar.every((i) => r[i.nome]) ? "PRONTO" : "PENDENTE"));
      return { codigos };
    },

    F09(r) {
      if (!r.mesma) return falta("mesma", "Responda se os materiais parecem ser da mesma empresa.");
      if (!r.promessa) return falta("promessa", "Responda se a promessa continua verdadeira.");
      const s = r.mesma === "sim", p = r.promessa === "sim";
      return { codigos: ["F09-" + (s && p ? "MANTER" : p ? "ARRUMAR" : s ? "REVER" : "RECOMECAR")] };
    },

    F10(r) {
      if (!r.comparar) return falta("comparar", "Conte se você tem os números de um período anterior.");
      const nomes = { propostas: "propostas enviadas", vendas: "vendas fechadas", faturamento: "faturamento", descontos: "pedidos de desconto" };
      const periodos = {};
      for (const p of r.comparar === "sim" ? ["a", "b"] : ["b"]) {
        const o = {}, qual = p === "a" ? "período anterior" : "período atual";
        for (const k in nomes) {
          const v = numero(r[`${p}-${k}`]);
          if (v === null) return falta(`${p}-${k}`, `Preencha ${nomes[k]} do ${qual} com um número. Se não houve, escreva 0.`);
          if (k !== "faturamento" && v % 1) return falta(`${p}-${k}`, `Em ${nomes[k]} do ${qual}, use um número inteiro.`);
          o[k] = v;
        }
        if (!o.propostas) return falta(`${p}-propostas`, `Para calcular as taxas, o ${qual} precisa ter pelo menos uma proposta.`);
        o.taxa = o.vendas / o.propostas;
        o.medio = o.vendas ? o.faturamento / o.vendas : null;
        o.desconto = o.descontos / o.propostas;
        periodos[p] = o;
      }
      const { a, b } = periodos;
      const baixo = [a, b].some((o) => o && o.propostas < 10) ? ["F10-VOLUME"] : [];
      if (!a) return { codigos: ["F10-BASE", ...baixo], periodos };
      const sentido = (k, cairEhBom) => {
        if (!a[k] || b[k] === null) return "estável";
        const v = (b[k] - a[k]) / a[k];
        if (Math.abs(v) < 0.1 - 1e-9) return "estável";
        return v > 0 !== cairEhBom ? "melhorou" : "piorou";
      };
      const sinais = { taxa: sentido("taxa", false), medio: sentido("medio", false), desconto: sentido("desconto", true) };
      const n = (s) => Object.values(sinais).filter((x) => x === s).length;
      return { codigos: ["F10-" + (n("melhorou") >= 2 ? "AVANCO" : n("piorou") >= 2 ? "ALERTA" : "ESTAVEL"), ...baixo], periodos, sinais };
    },

    F11(r, x) {
      const c = { nunca: "SEM-PEDIDO", naosei: "SEM-PEDIDO", andamento: "PEDIDO", registrada: "REGISTRADA" }[r.situacao];
      if (!c) return falta("situacao", "Escolha a situação do registro.");
      return { codigos: ["F11-" + c].concat(r[x.contrato] ? [] : ["F11-CRIACAO"]) };
    },

    F12(r, x) {
      const barras = x.grupos.map((g) => ({ nome: g.nome, pontos: g.itens.filter((i) => r[i.nome]).length, max: g.itens.length }));
      const total = soma(barras.map((b) => b.pontos));
      const codigos = ["F12-" + (total >= 11 ? "PRONTA" : total >= 7 ? "QUASE" : "CEDO")];
      if (total < 13) {
        let f = 0;
        barras.forEach((b, i) => { if (b.pontos * barras[f].max < barras[f].pontos * b.max) f = i; });
        barras[f].destaque = true;
        codigos.push("F12-GRUPO-" + ["ENTREGA", "DIFERENCA", "APARENCIA", "PROVA", "CONVICCAO"][f]);
      }
      return { codigos, placar: { valor: String(total), legenda: "de 13 itens", barras } };
    },
  };

  /* ---------- resumo: o que a pessoa preencheu, na tela e no fim do PDF ----------
     { rotulo, titulo, grupos: [{ nome, valor, itens | tabela | perguntas | paragrafos, soPdf }] } */
  const ROTULO = {
    contratar: { identidade: "Identidade visual", site: "Site", divulgacao: "Redes ou anúncios", indefinido: "Ainda não sei" },
    tamanho: { ajuste: "Ajuste", renovacao: "Renovação", nome: "Nome novo" },
    repetiu: { pessoa: "Uma pessoa", especialidade: "Uma especialidade", preco: "Preço ou conveniência", disperso: "Cada um disse uma coisa" },
    lente: { oferta: "Oferta", processo: "Processo", relacao: "Relação", percepcao: "Percepção" },
    tom: { formal: "Formal", proxima: "Próxima", direta: "Direta", humor: "Bem-humorada" },
    momento: { primeira: "Primeira contratação", decepcao: "Já me decepcionei", comparando: "Comparando propostas", agencia: "Já tenho agência" },
    situacao: { nunca: "Nunca pedi", andamento: "Pedido em andamento", registrada: "Registrada", naosei: "Não sei" },
  };
  const t = (v) => String(v || "").trim();
  const textos = (pares) => pares.filter(([, v]) => t(v)).map(([p, v]) => ({ p, texto: t(v) }));
  const marcados = (itens, r) => itens.map((i) => ({ p: i.texto, curto: r[i.nome] ? "Sim" : "Não", detalhe: i.campos.map((c, j) => (t(r[`${i.nome}-${j}`]) ? (c ? c + ": " : "") + t(r[`${i.nome}-${j}`]) : "")).filter(Boolean).join(" · ") }));

  const resumo = {
    F01(r, x) {
      const topo = x.topo[r.contratar], cab = ["Termo", "O que significa", "Pergunte"], larg = [0.22, 0.38, 0.4];
      const acha = (n) => x.termos.find((l) => l[0] === n);
      return { rotulo: "Para levar à reunião", titulo: "O glossário completo", noGlossario: true, grupos: [
        { nome: "Para esta contratação", tabela: { cab, larg, linhas: topo.map(acha) } },
        { nome: "Os outros termos", tabela: { cab, larg, linhas: x.termos.filter((l) => !topo.includes(l[0])) } },
      ] };
    },
    F02(r, x, c) {
      let n = 0;
      return { rotulo: "Suas respostas", titulo: "O que você respondeu", grupos: x.grupos.map((g, i) => ({ nome: g.nome, valor: `${c.placar.barras[i].pontos} de 6`, itens: g.itens.map((p) => ({ p, curto: ["Não", "Em parte", "Sim"][r["q" + ++n]] })) })) };
    },
    F03(r, x) {
      const cab = ["Item", "Qtd.", "Custo", "Responsável", "Data"], larg = [0.42, 0.09, 0.15, 0.2, 0.14];
      const usados = x.grupos.map((g) => ({ nome: g.nome, itens: g.itens.filter((i) => r[i.nome]).map((i) => i.texto) })).filter((g) => g.itens.length);
      return { rotulo: "Seu plano", titulo: "Itens da troca, em ordem de execução", telaTitulo: "Os itens que você marcou", grupos: [{ nome: "Tamanho da mudança", valor: ROTULO.tamanho[r.tamanho], itens: [] },
        ...usados.map((g) => ({ nome: g.nome, itens: g.itens.map((p) => ({ p })), soTela: true })),
        ...usados.map((g) => ({ nome: g.nome, tabela: { cab, larg, linhas: g.itens.map((p) => [p, "", "", "", ""]), alto: 24 }, soPdf: true }))] };
    },
    F04(r, x) {
      const cab = ["", "O que se repetiu", "O que me surpreendeu"], larg = [0.24, 0.38, 0.38];
      const roteiro = [
        { nome: "Antes de ligar", itens: x.preparo.map(([p, texto]) => ({ p, texto })), soPdf: true },
        { nome: "As cinco perguntas", perguntas: x.perguntas.map(([p, ajuda]) => ({ p, ajuda, linhas: 3 })), soPdf: true },
        { nome: "Durante a conversa", itens: x.durante.map((p) => ({ p })), soPdf: true },
        { nome: "Depois das cinco conversas", tabela: { cab, larg, linhas: x.temas.map((p) => [p, "", ""]), alto: 44 }, soPdf: true }];
      if (r.conversou === "nao") return { rotulo: "Para usar nas conversas", titulo: "O roteiro em branco", grupos: roteiro };
      const linhas = x.temas.map((p, i) => [p, t(r[`n${i + 1}-r`]), t(r[`n${i + 1}-s`])]);
      return { rotulo: "Suas anotações", titulo: "O que os clientes disseram", grupos: [{ nome: "O que mais se repetiu", valor: ROTULO.repetiu[r.repetiu], itens: [] },
        { nome: "Anotações das conversas", tabela: { cab, larg, linhas, alto: 36 }, soPdf: !linhas.some((l) => l[1] || l[2]) }] };
    },
    F05(r, x, c) {
      const g = [{ nome: "Suas candidatas", tabela: { cab: ["Candidata", "Lente", "Verdade", "Importa", "Copiar", "Total"], larg: [0.41, 0.15, 0.12, 0.12, 0.1, 0.1],
        linhas: c.lista.map((k) => [k.texto, ROTULO.lente[k.lente], String(k.verdade), String(k.importa), String(k.copiar), k.verdade ? String(k.total) : "Fora"]), forte: c.vencedora ? c.lista.findIndex((k) => k.i === c.vencedora.i) : -1 } }];
      if (c.vencedora) {
        g.push({ nome: "A frase da diferença", perguntas: [["A nossa diferença é", r.frase1], ["A prova disso é", r.frase2], ["Para mantê-la, aceitamos abrir mão de", r.frase3]].map(([p, v]) => ({ p, resposta: t(v), linhas: 2 })), soPdf: true });
        g.push({ nome: "Onde mostrar nos próximos trinta dias", perguntas: [1, 2, 3].map((i) => ({ p: `Lugar ${i}`, resposta: t(r["lugar" + i]), linhas: 1 })), soPdf: true });
      }
      return { rotulo: "Suas respostas", titulo: "O que você testou", grupos: g };
    },
    F06(r, x) {
      const trato = [["Tratamento", r.trato], ["Emojis", r.emojis], ["Humor", r.humor]].filter(([, v]) => v).map(([a, b]) => `${a}: ${b.toLowerCase()}`).join("  ·  ");
      const tres = [1, 2, 3];
      return { rotulo: "Para distribuir à equipe", titulo: "O nosso tom de voz", compacto: true, grupos: [
        { nome: "O aviso que parece conosco", valor: ROTULO.tom[r.tom], itens: trato ? [{ p: trato }] : [] },
        { nome: "Somos, mas não somos", tabela: { cab: ["Somos", "Mas não somos"], larg: [0.5, 0.5], linhas: tres.map((i) => [t(r["s" + i]), t(r["ns" + i])]), alto: 17 } },
        { nome: "Palavras", tabela: { cab: ["Usamos", "Evitamos"], larg: [0.5, 0.5], linhas: tres.map((i) => [t(r["p" + i]), t(r["np" + i])]), alto: 17 } },
        { nome: "A mesma situação, no nosso tom", tabela: { cab: ["Situação", "Como escrevemos"], larg: [0.3, 0.7], linhas: x.situacoes.map((s, i) => [s, t(r["t" + (i + 1)])]), alto: 40 } },
        { nome: "Antes de enviar, pergunte", itens: x.antes.map((p) => ({ p })), soPdf: true },
      ] };
    },
    F07(r, x, c) {
      const g = [{ nome: "Do maior total para o menor", tabela: { cab: ["Ponto de contato", "Etapa", "Movimento", "Problema", "Total"], larg: [0.34, 0.27, 0.14, 0.14, 0.11],
        linhas: c.pontos.map((p) => [p.texto, x.etapas[p.etapa].nome, String(p.m), String(p.p), String(p.total)]) } }];
      if (c.codigos[1]) {
        const tres = c.pontos.filter((p) => p.total >= 6).slice(0, 3).map((p) => [p.texto, "", "", ""]);
        g.push({ nome: tres.length > 1 ? "Os primeiros a arrumar" : "O primeiro a arrumar", tabela: { cab: ["Ponto", "O que mudar", "Responsável", "Data"], larg: [0.27, 0.4, 0.19, 0.14], linhas: tres, alto: 44 }, soPdf: true });
      }
      return { rotulo: "Suas notas", titulo: "Os seus pontos de contato", grupos: g };
    },
    F08(r, x) {
      const linhas = x.criterios.map((k, i) => [k, ..."abc".split("").map((l) => t(r[`k${i + 1}-${l}`]))]);
      const inv = [["criação", r["v-criacao"]], ["aplicação", r["v-aplicacao"]], ["mensal", r["v-mensal"]]].filter(([, v]) => t(v)).map(([a, v]) => `${a}: ${t(v)}`).join(" · ");
      const antes = [["O problema que quero resolver", r.problema], ["Como vou saber que deu certo", r.certo], ["Faixa de investimento (criação, aplicação e mensal)", inv], ["Prazo e motivo dele", r.prazo], ["Quem decide do nosso lado", r.decide]];
      const g = [{ nome: "Momento", valor: ROTULO.momento[r.momento], itens: [] },
        { nome: "Antes de chamar alguém", itens: textos(antes), soTela: true, vazio: true },
        { nome: "Antes de chamar alguém", perguntas: antes.map(([p, v]) => ({ p, resposta: t(v), linhas: 1 })), soPdf: true },
        { nome: "Perguntas para a reunião", perguntas: x.perguntas.map((p, i) => ({ p: `${i + 1}. ${p}`, linhas: 2 })), soPdf: true },
        { nome: "Comparar propostas", tabela: { cab: ["", "Proposta A", "Proposta B", "Proposta C"], larg: [0.28, 0.24, 0.24, 0.24], linhas, alto: 30 }, soPdf: !linhas.some((l) => l.slice(1).some(Boolean)) }];
      if (r.momento !== "agencia") g.push({ nome: "Antes de assinar", valor: `${x.assinar.filter((i) => r[i.nome]).length} de ${x.assinar.length}`, itens: marcados(x.assinar, r) });
      g.push({ nome: "Nos primeiros noventa dias", itens: x.noventa.map((p) => ({ p })), soPdf: true });
      return { rotulo: "O seu roteiro", titulo: "Leve para a reunião", grupos: g };
    },
    F09(r, x) {
      const sn = (v) => (v === "sim" ? "Sim" : "Não");
      const dec = [["Parar", r.parar], ["Corrigir", r.corrigir], ["Continuar", r.continuar]], pri = [1, 2, 3].map((i) => [String(i), t(r["pri" + i]), t(r["resp" + i]), t(r["data" + i])]);
      const notas = textos([[x.longe[0], r.destoa], [x.longe[1], r.conclui], ...x.promessa.map((p, i) => [p, r["pr" + (i + 1)]])]);
      return { rotulo: "A revisão deste ano", titulo: "O que vocês decidiram", grupos: [
        { nome: "Decisões", itens: textos(dec), soTela: true, vazio: true },
        { nome: "Decisões", perguntas: dec.map(([p, v]) => ({ p, resposta: t(v), linhas: 3 })), soPdf: true },
        { nome: "Três prioridades para o ano", tabela: { cab: ["", "Prioridade", "Responsável", "Data"], larg: [0.06, 0.54, 0.22, 0.18], linhas: pri, alto: 32 }, soPdf: !pri.some((l) => l.slice(1).some(Boolean)) },
        { nome: "Data da próxima revisão", valor: t(r.proxima) || "____ / ____ / ______", itens: [], soPdf: !t(r.proxima) },
        { nome: "O que vocês observaram", itens: [{ p: "Os materiais parecem ser da mesma empresa?", curto: sn(r.mesma) }, { p: "A promessa continua verdadeira?", curto: sn(r.promessa) }, ...notas] },
        { nome: "A casa", valor: `${x.casa.filter((i) => r[i.nome]).length} de ${x.casa.length}`, itens: marcados(x.casa, r) },
      ] };
    },
    F10(r, x, c) {
      const { a, b } = c.periodos, f = { inteiro: (v) => String(v).replace(/\B(?=(\d{3})+(?!\d))/g, "."), reais: (v) => (v === null ? "Sem vendas" : reais(v)), porcento };
      const lin = (nome, k, fmt, s) => [nome, ...(a ? [f[fmt](a[k])] : []), f[fmt](b[k]), ...(a ? [s ? s[0].toUpperCase() + s.slice(1) : ""] : [])];
      const s = c.sinais || {}, na = t(r["a-nome"]) || "Período anterior", nb = t(r["b-nome"]) || "Período atual";
      const cab = a ? ["Indicador", na, nb, "Leitura"] : ["Indicador", nb], larg = a ? [0.34, 0.24, 0.24, 0.18] : [0.6, 0.4];
      return { rotulo: "Seu painel", titulo: "Os números do período", grupos: [
        { nome: "Indicadores", tabela: { cab, larg, linhas: [lin("Taxa de fechamento", "taxa", "porcento", s.taxa), lin("Valor médio", "medio", "reais", s.medio), lin("Pedidos de desconto", "desconto", "porcento", s.desconto)] } },
        { nome: "Números informados", tabela: { cab: a ? cab.slice(0, 3) : cab, larg: a ? [0.46, 0.27, 0.27] : larg, linhas: [lin("Propostas enviadas", "propostas", "inteiro"), lin("Vendas fechadas", "vendas", "inteiro"), lin("Faturamento das vendas novas", "faturamento", "reais"), lin("Negociações com pedido de desconto", "descontos", "inteiro")].map((l) => (a ? l.slice(0, 3) : l)) } },
        { nome: "Sinais que não cabem na conta", itens: textos(x.sinais.map((p, i) => [p, r["sinal" + (i + 1)]])), vazio: true, soTela: true },
        { nome: "Sinais que não cabem na conta", perguntas: x.sinais.map((p, i) => ({ p, resposta: t(r["sinal" + (i + 1)]), linhas: 2 })), soPdf: true },
        { nome: "A decisão deste trimestre", itens: textos([["Decisão", r.decisao]]), soTela: true, vazio: true },
        { nome: "A decisão deste trimestre", perguntas: [{ p: "O que vamos mudar, manter ou testar", resposta: t(r.decisao), linhas: 2 }], soPdf: true },
      ] };
    },
    F11(r, x) {
      return { rotulo: "Para a consulta", titulo: "A situação da sua marca", grupos: [{ nome: "Registro no INPI", valor: ROTULO.situacao[r.situacao], itens: [] },
        ...x.grupos.map((g) => ({ nome: g.nome, valor: `${g.itens.filter((i) => r[i.nome]).length} de ${g.itens.length}`, itens: marcados(g.itens, r) })),
        { nome: "Perguntas para o advogado", perguntas: x.advogado.map((p, i) => ({ p: `${i + 1}. ${p}`, linhas: 2 })), soPdf: true }] };
    },
    F12(r, x) {
      const precos = textos([["O preço que quero cobrar", r.quero], ["O preço de hoje", r.hoje]]);
      return { rotulo: "Suas respostas", titulo: "O checklist preenchido", grupos: [...(precos.length ? [{ nome: "Os dois preços", itens: precos }] : []),
        ...x.grupos.map((g) => ({ nome: g.nome, valor: `${g.itens.filter((i) => r[i.nome]).length} de ${g.itens.length}`, itens: marcados(g.itens, r) }))] };
    },
  };

  const tudo = { calcular, resumo, numero };
  if (typeof module !== "undefined" && module.exports) module.exports = tudo;
  else raiz.LIVRO_REGRAS = tudo;
})(this);
