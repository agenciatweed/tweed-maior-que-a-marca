/* Junta os PDFs prontos e acrescenta as páginas com o que a pessoa preencheu.
   Serve para qualquer ferramenta: recebe os códigos dos blocos e as respostas em grupos. */
(function () {
  const MM = 72 / 25.4, ESQ = 22 * MM, TOPO = 841.89 - 33 * MM, BASE = 28 * MM, LARG = 595.28 - 2 * ESQ;

  const bytes = (b64) => Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));

  /* Troca o que a fonte não tem (emojis, por exemplo) para o PDF nunca falhar. */
  function limpar(texto, fonte) {
    const tem = new Set(fonte.getCharacterSet());
    return Array.from(String(texto).normalize("NFC").replace(/\t/g, " ").replace(/\r\n?/g, "\n"))
      .map((c) => (c === "\n" || tem.has(c.codePointAt(0)) ? c : ""))
      .join("");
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

  async function montar({ titulo, blocos, placar, grupos, proxima, data }) {
    const { PDFDocument, rgb, setCharacterSpacing } = PDFLib;
    const cor = (h) => rgb(...[1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255));
    const AZUL = cor("#0b0c13"), GRAFITE = cor("#4a4f60"), FRACO = cor("#5f6578"), TINTA = cor("#00704d"),
      GELO = cor("#e3e6ed"), FIO = cor("#dcdee4");

    const doc = await PDFDocument.create();
    doc.registerFontkit(window.fontkit);
    const [regular, media, negrito] = await Promise.all(
      ["regular", "media", "negrito"].map((f) => doc.embedFont(bytes(window.LIVRO_FONTES[f])))
    );
    const abrir = (nome) => PDFDocument.load(bytes(window.LIVRO_PDFS[nome]));

    const base = await abrir("base");
    let pagina, y;
    const nova = async () => {
      [pagina] = await doc.copyPages(base, [0]);
      doc.addPage(pagina);
      y = TOPO;
    };
    const caber = async (altura) => { if (y - altura < BASE) await nova(); };
    const rotulo = (texto, x, yy) => {
      pagina.pushOperators(setCharacterSpacing(1.28));
      pagina.drawText(texto.toLocaleUpperCase("pt-BR"), { x, y: yy, size: 8, font: media, color: TINTA });
      pagina.pushOperators(setCharacterSpacing(0));
    };

    /* Primeira página: a mesma composição da tela, em tema claro. */
    if (placar) {
      await nova();
      const col = 48 * MM, x2 = ESQ + col + 13 * MM, larg2 = LARG - col - 13 * MM;
      rotulo("Seu resultado", ESQ, y - 8);
      const alto = y - 24;
      pagina.pushOperators(setCharacterSpacing(-4));
      pagina.drawText(placar.valor, { x: ESQ - 4, y: alto - 62, size: 86, font: negrito, color: AZUL });
      pagina.pushOperators(setCharacterSpacing(0));
      pagina.drawText(placar.legenda, { x: ESQ, y: alto - 84, size: 11, font: regular, color: FRACO });
      let yb = alto - 122;
      const pilula = (x, yy, w, h, c) => {
        const r = h / 2;
        pagina.drawSvgPath(`M${r},0 H${w - r} A${r},${r} 0 0 1 ${w - r},${h} H${r} A${r},${r} 0 0 1 ${r},0 Z`, { x, y: yy, color: c });
      };
      for (const b of placar.barras) {
        const f = b.destaque ? negrito : regular, c = b.destaque ? AZUL : GRAFITE, v = `${b.pontos} de ${b.max}`;
        pagina.drawText(b.nome, { x: ESQ, y: yb, size: 10, font: f, color: c });
        pagina.drawText(v, { x: ESQ + col - f.widthOfTextAtSize(v, 10), y: yb, size: 10, font: f, color: c });
        pilula(ESQ, yb - 7, col, 6, GELO);
        if (b.pontos) pilula(ESQ, yb - 7, Math.max(6, (col * b.pontos) / b.max), 6, b.destaque ? TINTA : FRACO);
        yb -= 34;
      }
      let yt = alto;
      placar.textos.forEach((t, i) => {
        const tam = i ? 15 : 28, entre = i ? 19 : 30.5;
        if (i) {
          yt -= 12;
          pagina.drawLine({ start: { x: x2, y: yt }, end: { x: x2 + larg2, y: yt }, thickness: 0.5, color: FIO });
          yt -= 12;
        }
        pagina.pushOperators(setCharacterSpacing(i ? -0.3 : -1));
        for (const l of quebrar(t.titulo, negrito, tam, larg2 + (i ? 0 : 12))) { yt -= entre; pagina.drawText(l, { x: x2, y: yt + (i ? 3 : 7), size: tam, font: negrito, color: AZUL }); }
        pagina.pushOperators(setCharacterSpacing(0));
        yt -= 8;
        for (const l of quebrar(t.texto, regular, 11, larg2)) { yt -= 17.5; pagina.drawText(l, { x: x2, y: yt + 4, size: 11, font: regular, color: GRAFITE }); }
        yt -= 8;
      });
    }

    for (const codigo of blocos) {
      const origem = await abrir(codigo);
      (await doc.copyPages(origem, origem.getPageIndices())).forEach((p) => doc.addPage(p));
    }

    await nova();
    rotulo("Suas respostas", ESQ, y - 8);
    y -= 38;
    pagina.pushOperators(setCharacterSpacing(-0.9));
    pagina.drawText("O que você respondeu", { x: ESQ, y, size: 26, font: negrito, color: AZUL });
    pagina.pushOperators(setCharacterSpacing(0));
    y -= 22;

    for (const g of grupos) {
      await caber(64);
      y -= 24;
      pagina.drawText(limpar(g.nome, negrito), { x: ESQ, y, size: 13, font: negrito, color: AZUL });
      if (g.valor) {
        const w = negrito.widthOfTextAtSize(g.valor, 11);
        pagina.drawText(g.valor, { x: ESQ + LARG - w, y, size: 11, font: negrito, color: TINTA });
      }
      y -= 8;
      for (const item of g.itens) {
        const lado = item.curto ? 70 : 0;
        const pergunta = quebrar(item.pergunta, regular, 10, LARG - lado);
        await caber(pergunta.length * 14.5 + 8);
        pagina.drawLine({ start: { x: ESQ, y }, end: { x: ESQ + LARG, y }, thickness: 0.5, color: FIO });
        y -= 15;
        if (item.curto) {
          const w = negrito.widthOfTextAtSize(item.curto, 10);
          pagina.drawText(item.curto, { x: ESQ + LARG - w, y, size: 10, font: negrito, color: AZUL });
        }
        for (const l of pergunta) { pagina.drawText(l, { x: ESQ, y, size: 10, font: regular, color: GRAFITE }); y -= 14.5; }
        if (item.texto) {
          y -= 4;
          for (const l of quebrar(item.texto, regular, 10.5, LARG)) {
            await caber(16);
            pagina.drawText(l, { x: ESQ, y, size: 10.5, font: regular, color: AZUL });
            y -= 16;
          }
        }
        y += 5;
      }
    }

    if (proxima) {
      const linhas = quebrar(proxima, regular, 10.5, LARG);
      await caber(44 + linhas.length * 16);
      y -= 30;
      rotulo("Próxima leitura", ESQ, y);
      y -= 18;
      for (const l of linhas) { pagina.drawText(l, { x: ESQ, y, size: 10.5, font: regular, color: AZUL }); y -= 16; }
    }

    const todas = doc.getPages();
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
