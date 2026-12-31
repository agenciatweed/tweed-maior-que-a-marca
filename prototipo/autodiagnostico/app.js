(function () {
  const { grupos, blocos, chamada } = window.LIVRO;
  const CODIGO = { Clareza: "DIM-CLAREZA", Diferença: "DIM-DIFERENCA", Presença: "DIM-PRESENCA", Sustentação: "DIM-SUSTENTACAO" };
  const OPCOES = [["0", "Não"], ["1", "Em parte"], ["2", "Sim"]];
  const TOTAL = 12;

  /* Regra de conteudos/resultados/02-autodiagnostico.md */
  function calcular(notas) {
    const soma = (a) => a.reduce((x, y) => x + y, 0);
    const geral = soma(notas);
    const dimensoes = grupos.map((g, i) => ({ nome: g.nome, pontos: soma(notas.slice(i * 3, i * 3 + 3)) }));
    const codigos = [geral <= 8 ? "F02-GERAL-A" : geral <= 16 ? "F02-GERAL-B" : "F02-GERAL-C"];
    let fraca = null;
    if (geral < 24) {
      const menor = Math.min(...dimensoes.map((d) => d.pontos));
      fraca = dimensoes.find((d) => d.pontos === menor).nome;
      codigos.push("F02-" + CODIGO[fraca]);
    }
    return { geral, dimensoes, fraca, codigos };
  }
  window.calcularF02 = calcular;
  if (typeof document === "undefined") return;

  const $ = (s) => document.querySelector(s);
  const el = (tag, props = {}, ...filhos) => {
    const e = Object.assign(document.createElement(tag), props);
    e.append(...filhos);
    return e;
  };
  const form = $("#perguntas"), resultado = $("#resultado");
  let ultimo = null;

  let n = 0;
  grupos.forEach((g, gi) => {
    const secao = el("section", { className: "grupo" }, el("h2", { textContent: g.nome }));
    g.itens.forEach((texto) => {
      const id = "q" + ++n;
      const opcoes = el("div", { className: "opcoes" });
      OPCOES.forEach(([v, r]) => {
        const input = el("input", { type: "radio", name: id, value: v, id: `${id}-${v}` });
        opcoes.append(input, el("label", { htmlFor: input.id, textContent: r }));
      });
      const campo = el("fieldset", { id }, el("legend", {}, el("span", { className: "num", textContent: n }), el("span", { textContent: texto })), opcoes);
      secao.append(campo);
    });
    $("#grupos").append(secao);
  });

  const ler = () => Array.from({ length: TOTAL }, (_, i) => form.elements["q" + (i + 1)].value);

  form.addEventListener("change", (e) => {
    e.target.closest("fieldset").classList.remove("falta");
    const feitas = ler().filter((v) => v !== "").length;
    $("#contagem").textContent = `${feitas} de ${TOTAL}`;
    $("#barra").style.transform = `scaleX(${feitas / TOTAL})`;
    if (feitas === TOTAL) $("#aviso").textContent = "";
    if (ultimo) mostrar(false);
  });

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const faltam = ler().map((v, i) => (v === "" ? i + 1 : 0)).filter(Boolean);
    form.querySelectorAll("fieldset").forEach((f) => f.classList.toggle("falta", faltam.includes(+f.id.slice(1))));
    if (faltam.length) {
      $("#aviso").textContent = faltam.length === 1 ? `Falta responder a afirmação ${faltam[0]}.` : `Faltam ${faltam.length} respostas. A primeira é a ${faltam[0]}.`;
      const f = $("#q" + faltam[0]);
      f.scrollIntoView({ block: "center" });
      f.querySelector("input").focus({ preventScroll: true });
      return;
    }
    mostrar(true);
  });

  function mostrar(rolar) {
    ultimo = { ...calcular(ler().map(Number)), notas: ler().map(Number) };
    $("#pontos").textContent = ultimo.geral;
    $("#blocos").replaceChildren(
      ...ultimo.codigos.map((c, i) => {
        const b = el("article", { className: "bloco" }, el(i ? "h3" : "h2", { textContent: blocos[c].titulo }));
        b.append(el("div", { innerHTML: blocos[c].tela }));
        return b;
      })
    );
    $("#dimensoes").replaceChildren(
      ...ultimo.dimensoes.map((d) => {
        const medidor = el("meter", { min: 0, max: 6, value: d.pontos });
        medidor.setAttribute("aria-label", d.nome);
        return el("li", { className: d.nome === ultimo.fraca ? "fraca" : "" }, el("span", { textContent: d.nome }), medidor, el("strong", { textContent: `${d.pontos} de 6` }));
      })
    );
    $("#estado").textContent = "";
    resultado.hidden = false;
    if (rolar) {
      resultado.scrollIntoView();
      $("#titulo-resultado").focus({ preventScroll: true });
    }
  }

  $("#ch-titulo").textContent = chamada.titulo;
  $("#ch-texto").textContent = chamada.texto;
  $("#baixar").textContent = chamada.botao;

  /* O download nunca espera pelo livroapi. Sem endereço (prévia), nada é enviado. */
  function registrarEmail(dados) {
    const api = document.body.dataset.api;
    if (api) fetch(api, { method: "POST", keepalive: true, headers: { "Content-Type": "application/json" }, body: JSON.stringify(dados) }).catch(() => {});
  }

  $("#pdf").addEventListener("submit", async (e) => {
    e.preventDefault();
    const botao = $("#baixar"), campo = $("#email"), email = campo.value.trim();
    const valido = email && campo.checkValidity();
    if (valido) registrarEmail({ email, origem: "pdf", capitulo: 2, consentimento: "pdf-1" });
    botao.disabled = true;
    $("#estado").textContent = "Montando o seu PDF…";
    try {
      const arquivo = await window.montarPdf({
        titulo: "Autodiagnóstico de marca",
        blocos: ultimo.codigos,
        placar: {
          valor: String(ultimo.geral),
          legenda: "de 24 pontos",
          barras: ultimo.dimensoes.map((d) => ({ nome: d.nome, pontos: d.pontos, max: 6, destaque: d.nome === ultimo.fraca })),
          textos: ultimo.codigos.map((c) => blocos[c]),
        },
        grupos: grupos.map((g, i) => ({
          nome: g.nome,
          valor: `${ultimo.dimensoes[i].pontos} de 6`,
          itens: g.itens.map((pergunta, j) => ({ pergunta, curto: OPCOES[ultimo.notas[i * 3 + j]][1] })),
        })),
        proxima: "Capítulo 2 de Maior que a marca: A hora certa de investir em marca.",
        data: new Date().toLocaleDateString("pt-BR"),
      });
      const url = URL.createObjectURL(new Blob([arquivo], { type: "application/pdf" }));
      const a = el("a", { href: url, download: "maior-que-a-marca-autodiagnostico.pdf" });
      document.body.append(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
      $("#estado").textContent = email && !valido ? "PDF baixado. O e-mail parece incompleto e não foi considerado." : "Pronto. O PDF está nos seus downloads.";
    } catch (erro) {
      console.error(erro);
      $("#estado").textContent = "Não foi possível montar o PDF. Tente de novo em instantes.";
    }
    botao.disabled = false;
  });
})();
