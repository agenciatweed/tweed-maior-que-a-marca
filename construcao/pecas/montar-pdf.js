/* Junta os PDFs prontos e acrescenta a primeira página e o que a pessoa preencheu.
   Serve a todas as ferramentas. Só é baixado no clique do botão. */
(function () {
  const MM = 72 / 25.4, ESQ = 22 * MM, TOPO = 841.89 - 33 * MM, BASE = 28 * MM, LARG = 595.28 - 2 * ESQ;
  const bytes = (b64) => Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  const tem = new Map();

  /* Troca o que a fonte não tem (emojis, por exemplo) para o PDF nunca falhar. */
  function limpar(texto, fonte) {
    if (!tem.has(fonte)) tem.set(fonte, new Set(fonte.getCharacterSet()));
    const s = tem.get(fonte);
    return Array.from(String(texto).normalize("NFC").replace(/[\t\u00a0\u202f]/g, " ").replace(/\r\n?/g, "\n"))
      .map((c) => (c === "\n" || s.has(c.codePointAt(0)) ? c : "")).join("");
  }

  function quebrar(texto, fonte, corpo, largura) {
    const linhas = [];
    for (const paragrafo of limpar(texto, fonte).split("\n")) {
      let linha = "";
      for (let palavra of paragrafo.split(/ +/)) {
        while (fonte.widthOfTextAtSize(palavra, corpo) > largura) {
          let n = palavra.length;
          while (n > 1 && fonte.widthOfTextAtSize(palavra.slice(0, n), corpo) > largura) n--;
          if (linha) { linhas.push(linha); linha = ""; }
          linhas.push(palavra.slice(0, n));
          palavra = palavra.slice(n);
        }
        const teste = linha ? linha + " " + palavra : palavra;
        if (fonte.widthOfTextAtSize(teste, corpo) > largura) { linhas.push(linha); linha = palavra; }
        else linha = teste;
      }
      linhas.push(linha);
    }
    return linhas;
  }

  async function montar({ titulo, codigo, blocos, placar, textos, resumo, proxima, proximaUrl, data }) {
    const { PDFDocument, PDFName, PDFString, rgb, setCharacterSpacing } = PDFLib;
    const cor = (h) => rgb(...[1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255));
    const AZUL = cor("#0b0c13"), GRAFITE = cor("#4a4f60"), FRACO = cor("#5f6578"), TINTA = cor("#00704d"),
      GELO = cor("#e3e6ed"), FIO = cor("#dcdee4"), CAB = cor("#eceef3"), LINHA = cor("#9aa0b0");

    const doc = await PDFDocument.create();
    doc.registerFontkit(window.fontkit);
    tem.clear();
    const [regular, media, negrito] = await Promise.all(["regular", "media", "negrito"].map((f) => doc.embedFont(bytes(window.LIVRO_FONTES[f]))));
    const abrir = (nome) => PDFDocument.load(bytes(window.LIVRO_PDFS[nome]));
    const base = await abrir(codigo + "-folha");
    let pagina, y;
    const nova = async () => {
      [pagina] = await doc.copyPages(base, [0]);
      doc.addPage(pagina);
      y = TOPO;
    };
    const caber = async (altura) => { if (y - altura < BASE) { await nova(); return true; } return false; };
    const escrever = (texto, x, yy, size, font, color, espaco) => {
      if (espaco) pagina.pushOperators(setCharacterSpacing(espaco));
      pagina.drawText(limpar(texto, font), { x, y: yy, size, font, color });
      if (espaco) pagina.pushOperators(setCharacterSpacing(0));
    };
    const rotulo = (texto, x, yy) => escrever(texto.toLocaleUpperCase("pt-BR"), x, yy, 8, media, TINTA, 1.28);
    const fio = (x1, x2, yy, c = FIO) => pagina.drawLine({ start: { x: x1, y: yy }, end: { x: x2, y: yy }, thickness: 0.5, color: c });

    /* ---- primeira página: a mesma composição da tela, em tema claro ---- */
    await nova();
    const primeira = pagina, col = placar ? 48 * MM : 0, x2 = ESQ + (placar ? col + 13 * MM : 0), larg2 = LARG - (x2 - ESQ);
    rotulo("Seu resultado", ESQ, y - 8);
    const alto = y - 24;
    let yb = alto;
    if (placar) {
      escrever(placar.valor, ESQ - 4, alto - 62, 86, negrito, AZUL, -4);
      yb = alto - 84;
      for (const l of quebrar(placar.legenda, regular, 11, col)) { escrever(l, ESQ, yb, 11, regular, FRACO); yb -= 15; }
      if (placar.nota) { yb -= 6; for (const l of quebrar(placar.nota, regular, 9, col)) { escrever(l, ESQ, yb, 9, regular, FRACO); yb -= 13; } }
      yb -= 22;
      const pilula = (x, yy, w, h, c) => {
        const r = h / 2;
        pagina.drawSvgPath(`M${r},0 H${w - r} A${r},${r} 0 0 1 ${w - r},${h} H${r} A${r},${r} 0 0 1 ${r},0 Z`, { x, y: yy, color: c });
      };
      for (const b of placar.barras) {
        const f = b.destaque ? negrito : regular, c = b.destaque ? AZUL : GRAFITE, v = `${b.pontos} de ${b.max}`;
        escrever(b.nome, ESQ, yb, 10, f, c);
        const w = f.widthOfTextAtSize(v, 10);
        if (f.widthOfTextAtSize(b.nome, 10) + w + 6 > col) yb -= 13;
        escrever(v, ESQ + col - w, yb, 10, f, c);
        pilula(ESQ, yb - 7, col, 6, GELO);
        if (b.pontos) pilula(ESQ, yb - 7, Math.max(6, (col * b.pontos) / b.max), 6, b.destaque ? TINTA : FRACO);
        yb -= 34;
      }
    }
    let yt = alto;
    textos.forEach((t, i) => {
      const tam = i ? 15 : placar ? 28 : 34, entre = i ? 19 : placar ? 30.5 : 37, corpo = i || placar ? 11 : 12.5, passo = corpo * 1.6;
      if (i) { yt -= 14; fio(x2, x2 + larg2, yt); yt -= 12; }
      for (const l of quebrar(t.titulo, negrito, tam, larg2 + (i ? 0 : 12))) { yt -= entre; escrever(l, x2, yt + (i ? 3 : 7), tam, negrito, AZUL, i ? -0.3 : -1); }
      yt -= 8;
      for (const l of quebrar(t.texto, regular, corpo, larg2)) { yt -= passo; escrever(l, x2, yt + 4, corpo, regular, GRAFITE); }
      yt -= 8;
    });
    const fimPrimeira = Math.min(yb, yt);

    /* ---- adendos ---- */
    const partes = [];
    for (const [i, nome] of blocos.entries()) {
      const origem = await abrir(nome);
      partes.push([textos[i].titulo, doc.getPageCount() + 1]);
      (await doc.copyPages(origem, origem.getPageIndices())).forEach((p) => doc.addPage(p));
    }

    /* ---- o que a pessoa preencheu ---- */
    await nova();
    partes.push([resumo.titulo, doc.getPageCount()]);
    const mini = resumo.compacto, T = mini ? 9 : 10, P = mini ? 12.5 : 14.5;
    rotulo(resumo.rotulo, ESQ, y - 8);
    y -= mini ? 12 : 14;
    for (const l of quebrar(resumo.titulo, negrito, 26, LARG)) { y -= 28; escrever(l, ESQ, y + 4, 26, negrito, AZUL, -0.9); }
    y -= mini ? 2 : 14;

    const linhasPara = async (n) => {
      for (let i = 0; i < n; i++) { await caber(24); y -= 22; fio(ESQ, ESQ + LARG, y, LINHA); }
    };
    const alturaInicial = ({ larg, linhas, alto: m = 0 }) => (linhas.length ? Math.max(m, Math.max(...linhas[0].map((c, i) => quebrar(String(c).replace(/\s*\n\s*/g, " "), i ? regular : negrito, 9.5, larg[i] * LARG - 12).length)) * 13 + 9) : 20);
    async function tabela({ cab, larg, linhas, alto: minimo = 0, forte = -1 }) {
      const L = larg.map((v) => v * LARG), xs = L.map((_, i) => ESQ + L.slice(0, i).reduce((a, b) => a + b, 0)), pad = 6, tc = mini ? 9 : 9.5, pc = mini ? 11.5 : 13;
      const cabeca = () => {
        pagina.drawRectangle({ x: ESQ, y: y - 20, width: LARG, height: 20, color: CAB });
        cab.forEach((c, i) => escrever(quebrar(c, negrito, 8.5, L[i] - pad)[0], xs[i] + pad, y - 13.5, 8.5, negrito, AZUL));
        y -= 20;
      };
      const cel = (l, n) => l.map((c, i) => quebrar(String(c).replace(/\s*\n\s*/g, " "), i === 0 || n === forte ? negrito : regular, tc, L[i] - pad * 2));
      const altura = (cs) => Math.max(minimo, Math.max(...cs.map((c) => c.length)) * pc + 9);
      if (linhas.length) await caber(20 + altura(cel(linhas[0], 0)));
      cabeca();
      for (const [n, l] of linhas.entries()) {
        const cs = cel(l, n), h = altura(cs);
        if (await caber(h)) cabeca();
        cs.forEach((c, i) => c.forEach((s, j) => escrever(s, xs[i] + pad, y - 13 - j * pc, tc, i === 0 || n === forte ? negrito : regular, i === 0 || n === forte ? AZUL : GRAFITE)));
        y -= h;
        fio(ESQ, ESQ + LARG, y);
      }
      y -= 4;
    }

    for (const g of resumo.grupos.filter((g) => !g.soTela)) {
      await caber(g.tabela ? 58 + alturaInicial(g.tabela) : g.perguntas ? 125 : mini ? 40 : 64); /* o título nunca fica longe do que vem depois */
      y -= mini ? 18 : 26;
      escrever(g.nome, ESQ, y, 13, negrito, AZUL);
      if (g.valor) escrever(g.valor, ESQ + LARG - negrito.widthOfTextAtSize(limpar(g.valor, negrito), 11), y, 11, negrito, TINTA);
      y -= 8;
      if (g.tabela) await tabela(g.tabela);
      for (const item of g.itens || []) {
        const perg = quebrar(item.p, item.texto ? negrito : regular, T, LARG - (item.curto ? 70 : 0));
        await caber(perg.length * P + 8 + (item.texto ? 18 : 0));
        fio(ESQ, ESQ + LARG, y);
        y -= mini ? 13 : 15;
        if (item.curto) escrever(item.curto, ESQ + LARG - negrito.widthOfTextAtSize(item.curto, 10), y, 10, negrito, item.curto === "Não" ? FRACO : AZUL);
        for (const l of perg) { escrever(l, ESQ, y, T, item.texto ? negrito : regular, item.texto ? AZUL : GRAFITE); y -= P; }
        for (const l of item.detalhe ? quebrar(item.detalhe, regular, 10, LARG) : []) { await caber(16); escrever(l, ESQ, y, 10, regular, AZUL); y -= P; }
        for (const l of item.texto ? quebrar(item.texto, regular, 10.5, LARG) : []) { await caber(16); escrever(l, ESQ, y, 10.5, regular, GRAFITE); y -= 16; }
        y += 5;
      }
      for (const q of g.perguntas || []) {
        const perg = quebrar(q.p, negrito, 10.5, LARG), aj = q.ajuda ? quebrar(q.ajuda, regular, 9.5, LARG) : [];
        await caber(perg.length * 15 + aj.length * 13 + (q.resposta ? 24 : q.linhas * 22) + 8);
        y -= 12;
        for (const l of perg) { escrever(l, ESQ, y, 10.5, negrito, AZUL); y -= 15; }
        for (const l of aj) { escrever(l, ESQ, y, 9.5, regular, FRACO); y -= 13; }
        if (q.resposta) { for (const l of quebrar(q.resposta, regular, 10.5, LARG)) { await caber(16); escrever(l, ESQ, y, 10.5, regular, GRAFITE); y -= 16; } }
        else { y += 9; await linhasPara(q.linhas); y -= 6; }
      }
    }

    let noSumario = false;
    if (proxima) {
      const linhas = quebrar(proxima, regular, 10.5, LARG);
      /* Sem espaço no fim, a leitura vai para o sumário, para não ocupar uma página sozinha. */
      const cabe = y - 44 - linhas.length * 16 >= BASE;
      noSumario = !cabe && fimPrimeira - 40 > BASE + 10 + (partes.length + 1) * 22;
      if (!noSumario) {
        await caber(44 + linhas.length * 16);
        y -= 30;
        rotulo("Próxima leitura", ESQ, y);
        y -= 18;
        const yy = y;
        for (const l of linhas) { escrever(l, ESQ, y, 10.5, regular, TINTA); y -= 16; }
        ligar(pagina, [ESQ, y + 10, ESQ + LARG, yy + 12], proximaUrl);
      }
    }
    function ligar(p, rect, url) {
      const a = doc.context.obj({ Type: "Annot", Subtype: "Link", Rect: rect, Border: [0, 0, 0], A: { Type: "Action", S: "URI", URI: PDFString.of(url) } });
      p.node.addAnnot(doc.context.register(a));
    }

    /* ---- sumário no pé da primeira página, se houver espaço ---- */
    if (noSumario) partes.push(["Próxima leitura: " + proxima, ""]);
    const todas = doc.getPages(), topoSumario = BASE + 10 + partes.length * 22;
    if (fimPrimeira - 40 > topoSumario) {
      pagina = primeira;
      rotulo("Neste PDF", ESQ, topoSumario + 10);
      partes.forEach(([nome, n], i) => {
        const yy = topoSumario - i * 22;
        fio(ESQ, ESQ + LARG, yy);
        escrever(quebrar(nome, regular, 10.5, LARG - 40)[0], ESQ, yy - 15, 10.5, regular, AZUL);
        if (!n) { ligar(primeira, [ESQ, yy - 20, ESQ + LARG, yy - 2], proximaUrl); return; }
        escrever(String(n), ESQ + LARG - negrito.widthOfTextAtSize(String(n), 10.5), yy - 15, 10.5, negrito, TINTA);
      });
    }
    todas.forEach((p, i) => {
      const texto = `${data}  ·  ${i + 1} de ${todas.length}`;
      p.drawText(texto, { x: ESQ + LARG - regular.widthOfTextAtSize(texto, 8), y: 24 * MM - 19.5, size: 8, font: regular, color: FRACO });
    });
    doc.setTitle(titulo);
    doc.setAuthor("Agência Tweed");
    doc.setSubject("Maior que a marca");
    doc.setLanguage("pt-BR");
    return doc.save();
  }
  window.montarPdf = montar;
})();
