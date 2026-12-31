/* node testes/regras.test.js
   Confere as regras de pecas/regras.js contra uma segunda versão, escrita à parte a partir de conteudos/resultados/. */
const fs = require("fs"), path = require("path"), { calcular, resumo, numero } = require("../pecas/regras.js");
const SITE = path.join(__dirname, "../../site/ferramentas");
const D = {};
for (const p of fs.readdirSync(SITE)) {
  const h = fs.readFileSync(path.join(SITE, p, "index.html"), "utf8"), m = h.match(/window\.LIVRO=(\{.*\});<\/script>/);
  if (m) { const d = JSON.parse(m[1]); D[d.codigo] = d; }
}
let casos = 0, erros = 0; const vistos = new Set();
function confere(f, r, esperado) {
  casos++;
  const c = calcular[f](r, D[f].x), veio = c.falta ? "FALTA" : c.empate ? "EMPATE" : c.codigos.map((k) => k.slice(4)).join("+");
  if (veio !== esperado) { if (erros++ < 10) console.log("ERRO", f, JSON.stringify(r).slice(0, 300), "esperado", esperado, "veio", veio); return; }
  if (c.codigos) { c.codigos.forEach((k) => { vistos.add(k); if (!D[f].blocos[k]) { erros++; console.log("código sem texto", k); } }); if (casos % 97 === 0 || casos < 500) resumo[f](r, D[f].x, c); }
}
let semente = 7; const ale = (n) => (semente = (semente * 48271) % 2147483647) % n;

for (const [v, k] of [["identidade", "IDENTIDADE"], ["site", "SITE"], ["divulgacao", "DIVULGACAO"], ["indefinido", "INDEFINIDO"], ["", "FALTA"]]) confere("F01", { contratar: v }, k);

for (let n = 0; n < 3 ** 12; n++) { // todas as 531.441
  const d = n.toString(3).padStart(12, "0"), r = {}; let g = 0; const s = [0, 0, 0, 0];
  for (let i = 0; i < 12; i++) { r["q" + (i + 1)] = d[i]; g += +d[i]; s[(i / 3) | 0] += +d[i]; }
  let e = g > 16 ? "GERAL-C" : g > 8 ? "GERAL-B" : "GERAL-A";
  if (g !== 24) { let k = 0; if (s[1] < s[k]) k = 1; if (s[2] < s[k]) k = 2; if (s[3] < s[k]) k = 3; e += "+DIM-" + ["CLAREZA", "DIFERENCA", "PRESENCA", "SUSTENTACAO"][k]; }
  confere("F02", r, e);
}
confere("F02", {}, "FALTA");

const t3 = D.F03.x.grupos.flatMap((g) => g.itens.map((i) => [i.nome, g.nome === "Espaço e operação"]));
const pesados = t3.filter((i) => i[1]).map((i) => i[0]), leves = t3.filter((i) => !i[1]).map((i) => i[0]);
for (const [v, k] of [["ajuste", "AJUSTE"], ["renovacao", "RENOVACAO"], ["nome", "NOME"]]) for (let m = 0; m < 64; m++) for (const l of [[], leves.slice(0, 1), leves]) {
  const r = { tamanho: v }; let q = 0;
  pesados.forEach((n, i) => { r[n] = !!(m >> i & 1); q += m >> i & 1; }); l.forEach((n) => { r[n] = true; });
  confere("F03", r, !q && !l.length ? "FALTA" : k + (q > 3 ? "+APLICACAO" : ""));
}

confere("F04", { conversou: "" }, "FALTA"); confere("F04", { conversou: "nao", repetiu: "preco" }, "ANTES"); confere("F04", { conversou: "sim", repetiu: "" }, "FALTA");
for (const v of ["pessoa", "especialidade", "preco", "disperso"]) confere("F04", { conversou: "sim", repetiu: v }, v.toUpperCase());

const lentes = ["oferta", "processo", "relacao", "percepcao"];
function f05(cs, esc) {
  const r = { escolhida: esc || "" };
  cs.forEach((c, i) => { const p = `c${i + 1}-`; Object.assign(r, { [p + "texto"]: "x" + i, [p + "lente"]: lentes[c[3]], [p + "verdade"]: "" + c[0], [p + "importa"]: "" + c[1], [p + "copiar"]: "" + c[2] }); });
  const rank = cs.map((c, i) => ({ c, i: i + 1, nota: c[0] ? (c[0] + c[1] + c[2]) * 10 + c[2] : -1 })).filter((o) => o.nota >= 0).sort((a, b) => b.nota - a.nota);
  if (!rank.length) return confere("F05", r, "VAZIO");
  const topo = rank.filter((o) => o.nota === rank[0].nota), v = topo.length > 1 ? topo.find((o) => "" + o.i === esc) : topo[0];
  if (!v) return confere("F05", r, "EMPATE");
  const [a, b, c, l] = v.c;
  confere("F05", r, (!c ? "TATICA" : !b ? "IGNORADA" : a + b + c > 4 ? "FORTE" : "CONSTRUCAO") + "+LENTE-" + lentes[l].toUpperCase());
}
const notas = []; for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) for (let c = 0; c < 3; c++) notas.push([a, b, c]);
for (const n of notas) for (let l = 0; l < 4; l++) f05([[...n, l]]);
for (const a of notas) for (const b of notas) { f05([[...a, 0], [...b, 1]]); f05([[...a, 0], [...b, 1]], "1"); f05([[...a, 2], [...b, 3]], "2"); for (const c of notas) f05([[...a, 0], [...b, 1], [...c, 2]], "" + (1 + ale(3))); }
for (let i = 0; i < 50000; i++) f05(Array.from({ length: 4 + ale(3) }, () => [...notas[ale(27)], ale(4)]), ale(2) ? "" + (1 + ale(6)) : "");
confere("F05", {}, "FALTA"); confere("F05", { "c1-texto": "só texto" }, "FALTA");

for (const v of ["formal", "proxima", "direta", "humor"]) confere("F06", { tom: v }, v.toUpperCase()); confere("F06", {}, "FALTA");

const etapaDe = D.F07.x.etapas.flatMap((g, e) => g.pontos.map((p) => [p.nome, e]));
for (let i = 0; i < 200000; i++) { // sorteio dirigido, com poucas e muitas notas altas
  const r = {}, dens = 1 + ale(10), tab = [0, 0, 0, 0, 0]; let altos = 0, n = 0;
  for (const [p, e] of etapaDe) if (ale(10) < dens) { const alta = ale(8) === 0, m = alta ? 2 + ale(2) : 1 + ale(3), q = alta ? 3 : 1 + ale(i % 2 ? 2 : 3); r[p + "-m"] = "" + m; r[p + "-p"] = "" + q; n++; tab[e] = Math.max(tab[e], m * q); if (m * q === 6 || m * q === 9) altos++; }
  confere("F07", r, !n ? "FALTA" : !altos ? "ORDEM" : (altos >= 4 ? "FRENTES" : "FOCO") + "+ETAPA-" + ["CONFERIR", "PERGUNTAR", "COMPARAR", "RECEBER", "LEMBRAR"][tab.indexOf(Math.max(...tab))]);
}
confere("F07", { "p1-m": "2" }, "FALTA");

for (const [v, k] of [["primeira", "PRIMEIRA"], ["decepcao", "DECEPCAO"], ["comparando", "COMPARANDO"], ["agencia", "COM-AGENCIA"], ["", "FALTA"]]) for (let m = 0; m < 64; m++) {
  const r = { momento: v }; D.F08.x.assinar.forEach((i, j) => { r[i.nome] = !!(m >> j & 1); });
  confere("F08", r, k === "FALTA" || v === "agencia" ? k : k + (m === 63 ? "+ASSINATURA-PRONTO" : "+ASSINATURA-PENDENTE"));
}
for (const [a, b, k] of [["sim", "sim", "MANTER"], ["nao", "sim", "ARRUMAR"], ["sim", "nao", "REVER"], ["nao", "nao", "RECOMECAR"], ["", "sim", "FALTA"], ["sim", "", "FALTA"]]) confere("F09", { mesma: a, promessa: b }, k);

const P = (p, o) => ({ [p + "-propostas"]: "" + o[0], [p + "-vendas"]: "" + o[1], [p + "-faturamento"]: "" + o[2], [p + "-descontos"]: "" + o[3] });
function f10(a, b) { // comparação em inteiros, sem divisão
  const lado = (an, ad, bn, bd) => { if (!an || !ad || !bd) return 0; const x = 10 * bn * ad, y = an * bd; return x >= 11 * y ? 1 : x <= 9 * y ? -1 : 0; };
  const s = [lado(a[1], a[0], b[1], b[0]), lado(a[2], a[1], b[2], b[1]), -lado(a[3], a[0], b[3], b[0])];
  const bom = s.filter((v) => v > 0).length, ruim = s.filter((v) => v < 0).length;
  confere("F10", { comparar: "sim", ...P("a", a), ...P("b", b) }, (bom > 1 ? "AVANCO" : ruim > 1 ? "ALERTA" : "ESTAVEL") + (Math.min(a[0], b[0]) < 10 ? "+VOLUME" : ""));
}
f10([100, 20, 10000, 50], [100, 22, 12100, 45]); f10([100, 20, 10000, 50], [100, 18, 8100, 55]); f10([100, 0, 0, 0], [100, 10, 5000, 10]); f10([10, 2, 1000, 1], [9, 2, 1000, 1]);
for (let i = 0; i < 200000; i++) { const g = () => { const p = 1 + ale(40); return [p, ale(p + 1), ale(60) * 500, ale(p + 1)]; }; f10(g(), g()); }
for (const n of [1, 9, 10, 50]) confere("F10", { comparar: "nao", ...P("b", [n, 1, 100, 0]) }, n < 10 ? "BASE+VOLUME" : "BASE");
confere("F10", { comparar: "nao" }, "FALTA"); confere("F10", { comparar: "nao", ...P("b", [0, 0, 0, 0]) }, "FALTA");
for (const [t, v] of [["12.500,50", 12500.5], ["R$ 12.500", 12500], ["12500", 12500], ["12.5", 12.5], ["1.234.567,8", 1234567.8], ["abc", null], ["", null], ["-5", null]]) { casos++; if (numero(t) !== v) { erros++; console.log("ERRO número", t, numero(t)); } }

for (const [v, k] of [["nunca", "SEM-PEDIDO"], ["naosei", "SEM-PEDIDO"], ["andamento", "PEDIDO"], ["registrada", "REGISTRADA"]]) for (const c of [true, false]) confere("F11", { situacao: v, i11: c }, k + (c ? "" : "+CRIACAO"));
if (D.F11.x.grupos.flatMap((g) => g.itens).find((i) => i.nome === "i11").texto !== "O contrato transfere os direitos por escrito") { erros++; console.log("ERRO: item do contrato fora do lugar"); }

const g12 = D.F12.x.grupos.map((g) => g.itens.map((i) => i.nome));
for (let m = 0; m < 8192; m++) {
  const r = {}; let j = 0, tot = 0; const pr = g12.map((g) => { let k = 0; for (const n of g) { const b = m >> j++ & 1; r[n] = !!b; k += b; } tot += k; return k * (6 / g.length); });
  confere("F12", r, (tot > 10 ? "PRONTA" : tot > 6 ? "QUASE" : "CEDO") + (tot === 13 ? "" : "+GRUPO-" + ["ENTREGA", "DIFERENCA", "APARENCIA", "PROVA", "CONVICCAO"][pr.indexOf(Math.min(...pr))]));
}
const todos = Object.values(D).flatMap((d) => Object.keys(d.blocos)), fora = todos.filter((k) => !vistos.has(k));
if (Object.keys(D).length !== 12 || todos.length !== 68 || fora.length) { erros++; console.log("ERRO: respostas nunca alcançadas", fora, todos.length); }
console.log(`${casos.toLocaleString("pt-BR")} combinações, ${vistos.size} de ${todos.length} respostas alcançadas, ${erros} erros`);
process.exit(erros ? 1 : 0);
