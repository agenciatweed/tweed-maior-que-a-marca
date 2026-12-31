/* Tela das ferramentas: lê o formulário, chama as regras (regras.js), mostra o resultado e baixa o PDF. */
(function () {
  const L = window.LIVRO, form = document.getElementById("perguntas");
  if (!L || !form) return;
  const { calcular, resumo } = window.LIVRO_REGRAS, x = L.x, F = L.codigo;
  const PASTA = document.currentScript.src.replace(/[^/]*$/, "");
  const $ = (s) => document.querySelector(s);
  const el = (tag, props = {}, ...filhos) => { const e = Object.assign(document.createElement(tag), props); e.append(...filhos); return e; };
  const saida = $("#resultado"), comp = $("#complemento");
  let ultimo = null, escolhida = "";

  function ler() {
    const r = { escolhida };
    for (const f of [form, comp]) for (const c of f.elements) {
      if (!c.name) continue;
      if (c.type === "checkbox") r[c.name] = c.checked;
      else if (c.type === "radio") { if (!(c.name in r)) r[c.name] = ""; if (c.checked) r[c.name] = c.value; }
      else r[c.name] = c.value;
    }
    return r;
  }

  /* Partes que dependem de outra resposta: data-se="nome=valor" ou "nome!=valor" */
  const condicionais = [...form.querySelectorAll("[data-se]")];
  function mostrarPartes() {
    const r = ler();
    condicionais.forEach((c) => {
      const [, nome, sinal, valor] = c.dataset.se.match(/^(\w+)(!?=)(\w+)$/);
      c.hidden = sinal === "=" ? r[nome] !== valor : r[nome] === valor;
    });
  }

  form.addEventListener("input", (e) => {
    const dono = e.target.closest(".falta");
    if (dono) { dono.classList.remove("falta"); $("#aviso").textContent = ""; }
    if (e.target.name === "c1-verdade" || /^c\d/.test(e.target.name)) escolhida = "";
    mostrarPartes();
    progresso();
    limpadores();
    if (ultimo) atualizar(false);
  });

  function progresso() {
    if (F !== "F02") return;
    const r = ler(), feitas = Array.from({ length: 12 }, (_, i) => r["q" + (i + 1)]).filter(Boolean).length;
    $("#contagem").textContent = `${feitas} de 12`;
    $("#barra").style.transform = `scaleX(${feitas / 12})`;
  }

  function limpadores() {
    form.querySelectorAll(".ponto").forEach((p) => { p.querySelector(".limpar").hidden = !p.querySelector("input:checked"); });
  }
  form.querySelectorAll(".limpar").forEach((b) => b.addEventListener("click", () => {
    const p = b.closest(".ponto"), i = p.querySelector("input");
    p.querySelectorAll("input").forEach((c) => { c.checked = false; });
    i.dispatchEvent(new Event("input", { bubbles: true }));
    i.focus({ preventScroll: true });
  }));

  const mais = $("#mais");
  if (mais) mais.addEventListener("click", () => {
    const c = form.querySelector(".candidata[hidden]");
    c.hidden = false;
    c.querySelector("textarea").focus();
    mais.hidden = !form.querySelector(".candidata[hidden]");
  });

  form.addEventListener("submit", (e) => { e.preventDefault(); atualizar(true); });
  comp.addEventListener("submit", (e) => e.preventDefault());

  function atualizar(rolar) {
    const r = ler(), c = calcular[F](r, x);
    form.querySelectorAll(".falta").forEach((f) => f.classList.remove("falta"));
    if (c.falta) {
      ultimo = null;
      saida.hidden = true;
      if (!rolar) return;
      $("#aviso").textContent = c.falta.msg;
      (c.vazias || [c.falta.campo]).forEach((n) => { const d = document.getElementById("c-" + n); if (d) d.classList.add("falta"); });
      const alvo = form.elements[c.falta.campo], campo = alvo.length && !alvo.tagName ? alvo[0] : alvo;
      const dobra = campo.closest("details");
      if (dobra) dobra.open = true;
      (campo.closest("fieldset,.campo-f,li") || campo).scrollIntoView({ block: "center" });
      campo.focus({ preventScroll: true });
      return;
    }
    $("#aviso").textContent = "";
    saida.hidden = false;
    desempate(c);
    $("#saida").hidden = !!c.empate;
    ultimo = c;
    if (!c.empate) mostrar(c, r);
    if (rolar) { saida.scrollIntoView(); $("#titulo-resultado").focus({ preventScroll: true }); }
  }

  /* Ferramenta 5: quando o empate persiste, a pessoa escolhe. */
  function desempate(c) {
    const caixa = $("#empate"), op = c.empate || c.desempate;
    caixa.hidden = !op;
    if (!op) return caixa.replaceChildren();
    const chave = JSON.stringify(op);
    if (caixa.dataset.chave === chave && caixa.childElementCount) return;
    caixa.dataset.chave = chave;
    const cartoes = el("div", { className: "cartoes largas" }, ...op.map((o) => {
      const i = el("input", { type: "radio", name: "escolhida", id: "esc" + o.i, value: o.i, checked: String(o.i) === String(escolhida) });
      i.addEventListener("change", () => { escolhida = i.value; atualizar(false); });
      return el("div", { className: "cartao" }, i, el("label", { htmlFor: i.id }, el("span", { textContent: o.texto })));
    }));
    caixa.replaceChildren(el("fieldset", { className: "grupo escolha" }, el("legend", {}, el("h2", { textContent: "Deu empate. Qual delas é a principal?" })),
      el("p", { className: "ajuda", textContent: "As candidatas empataram no total e em “é difícil de copiar”. Escolha a que você defenderia por mais tempo." }), cartoes));
  }

  function mostrar(c, r) {
    $("#blocos").replaceChildren(...c.codigos.map((k, i) => el("article", { className: "bloco" }, el(i ? "h3" : "h2", { textContent: L.blocos[k].titulo }), el("div", { innerHTML: L.blocos[k].tela }))));
    const p = c.placar;
    $("#placar").hidden = !p;
    $("#grade").classList.toggle("sem-placar", !p);
    if (p) {
      $("#pontos").textContent = p.valor;
      $("#pontos-legenda").textContent = p.legenda + (p.nota ? ". " + p.nota : "");
      $("#dimensoes").replaceChildren(...p.barras.map((d) => {
        const m = el("meter", { min: 0, max: d.max, value: d.pontos });
        m.setAttribute("aria-label", d.nome);
        return el("li", { className: d.destaque ? "fraca" : "" }, el("span", { textContent: d.nome }), m, el("strong", { textContent: `${d.pontos} de ${d.max}` }));
      }));
    }
    comp.hidden = !comp.childElementCount || (F === "F05" && !c.vencedora);
    $("#estado").textContent = "";
    pintarResumo(resumo[F](r, x, c));
  }

  function tabela({ cab, linhas }) {
    return el("div", { className: "tabela" }, el("table", {}, el("thead", {}, el("tr", {}, ...cab.map((c) => el("th", { scope: "col", textContent: c })))),
      el("tbody", {}, ...linhas.map((l) => el("tr", {}, ...l.map((v, i) => { const td = el("td", {}, i ? v : el("strong", { textContent: v })); td.dataset.rotulo = cab[i]; return td; }))))));
  }

  function pintarResumo(s) {
    const partes = s.grupos.filter((g) => !g.soPdf && !(g.vazio && !g.itens.length)).map((g) => {
      const d = el("section", { className: "resumo-g" }, el("header", {}, el("h3", { textContent: g.nome }), ...(g.valor ? [el("strong", { textContent: g.valor })] : [])));
      if (g.tabela) d.append(tabela(g.tabela));
      if (g.itens && g.itens.length) d.append(el("ul", {}, ...g.itens.map((i) => el("li", { className: i.texto ? "longo" : "" }, el("span", { textContent: i.p }), ...(i.curto ? [el("b", { textContent: i.curto, className: i.curto === "Não" ? "nao" : "" })] : []),
        ...(i.texto || i.detalhe ? [el("p", { textContent: i.texto || i.detalhe })] : [])))));
      return d;
    });
    if (s.noGlossario) { $("#resumo").hidden = true; $("#tabela-gl").replaceChildren(...partes); return; }
    $("#resumo").hidden = !partes.length;
    if (s.telaTitulo) $("#t-resumo").textContent = s.telaTitulo;
    $("#resumo-dentro").replaceChildren(...partes);
  }

  /* ---------- PDF ---------- */
  const lembrar = { ler(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, gravar(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* sem armazenamento */ } } };
  const caixa = $("#contato"), avisos = $("#pdf").dataset;
  /* Quem já deixou o e-mail vê um aviso no lugar do campo, e o download é registrado. A caixa some para quem já aceitou o contato. */
  function trocarConvite() {
    const tem = !!lembrar.ler("livro-email");
    if (tem) $("#pede-email").hidden = true;
    $("#ja-tem-email").hidden = !tem;
    if (tem) $("#baixar").setAttribute("aria-describedby", "ja-tem-email");
    $("#pede-contato").hidden = tem && lembrar.ler("livro-contato") === "sim";
  }
  trocarConvite();

  /* O download nunca espera pelo servidor. Na prévia, nada é enviado. */
  let registrado = false, falhou = null; /* envio que o servidor não recebeu: vai de novo no próximo clique */
  function registrarEmail(email, consentimento, contato) {
    if (registrado && !contato) return;
    if (falhou) { consentimento = falhou.consentimento; contato = contato || falhou.contato; }
    registrado = true;
    falhou = null;
    const api = document.body.dataset.api;
    if (api) fetch(api, { method: "POST", keepalive: true, headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, origem: "pdf", capitulo: L.capitulo, consentimento, contato }) })
      .then((r) => { if (!r.ok) throw r; }).catch(() => { registrado = false; falhou = { consentimento, contato }; });
  }

  const carregados = {};
  const carregar = (arq) => (carregados[arq] = carregados[arq] || new Promise((ok, erro) => {
    const s = el("script", { src: PASTA + arq, onload: ok, onerror: () => { delete carregados[arq]; s.remove(); erro(new Error("não carregou " + arq)); } });
    document.head.append(s);
  }));

  $("#pdf").addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const botao = $("#baixar"), campo = $("#email"), email = $("#pede-email").hidden ? "" : campo.value.trim(), valido = email && campo.checkValidity();
    const guardado = $("#ja-tem-email").hidden ? "" : lembrar.ler("livro-email"), aceita = !$("#pede-contato").hidden && caixa.checked;
    if (valido) lembrar.gravar("livro-email", email);
    if (valido || guardado) {
      registrarEmail(valido ? email : guardado, valido ? avisos.aviso : avisos.avisoJaTem, aceita);
      if (aceita) lembrar.gravar("livro-contato", "sim");
    }
    botao.disabled = true;
    $("#estado").textContent = "Montando o seu PDF…";
    try {
      const r = ler(), c = calcular[F](r, x);
      await Promise.all(["motor-pdf.js", `pdf/${F}-folha.js`, ...c.codigos.map((k) => `pdf/${k}.js`)].map(carregar));
      const arquivo = await window.montarPdf({ titulo: L.nome, codigo: F, blocos: c.codigos, placar: c.placar, textos: c.codigos.map((k) => L.blocos[k]), resumo: resumo[F](r, x, c),
        proxima: L.proxima, proximaUrl: L.proximaUrl, data: new Date().toLocaleDateString("pt-BR") });
      const url = URL.createObjectURL(new Blob([arquivo], { type: "application/pdf" }));
      const a = el("a", { href: url, download: L.arquivo });
      document.body.append(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
      $("#estado").textContent = email && !valido ? "PDF baixado. O e-mail parece incompleto e não foi considerado." : aceita && !valido && !guardado ? "PDF baixado. Para aceitar o contato, falta escrever o e-mail." : "Pronto. O PDF está nos seus downloads.";
      if (valido) $("#pede-email").hidden = true;
      trocarConvite();
    } catch (erro) {
      console.error(erro);
      $("#estado").textContent = "Não foi possível montar o PDF. Tente de novo em instantes.";
    }
    botao.disabled = false;
  });

  mostrarPartes();
  progresso();
  limpadores();
})();
