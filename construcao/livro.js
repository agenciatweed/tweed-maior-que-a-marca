(function () {
  const guardar = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* sem armazenamento */ } };
  const calmo = matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Capa: e-mail e seguir para a abertura */
  const form = document.getElementById("entrada");
  if (form) {
    const campo = form.elements.email, erro = document.getElementById("erro");
    form.addEventListener("submit", (e) => {
      e.preventDefault();
      campo.value = campo.value.trim();
      if (!campo.value || !campo.checkValidity()) {
        erro.textContent = campo.value ? "Confira o e-mail. Parece que falta alguma parte." : "Escreva seu e-mail para continuar.";
        campo.setAttribute("aria-invalid", "true");
        campo.focus();
        return;
      }
      const contato = form.elements.contato.checked;
      guardar("livro-email", campo.value);
      guardar("livro-contato", contato ? "sim" : "");
      const api = document.body.dataset.api;
      if (api) {
        /* A leitura nunca espera o servidor. */
        fetch(api, { method: "POST", keepalive: true, headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email: campo.value, origem: "capa", consentimento: form.dataset.aviso, contato, site: form.elements.site.value }) }).catch(() => {});
      }
      location.href = form.dataset.destino;
    });
    campo.addEventListener("input", () => { erro.textContent = ""; campo.removeAttribute("aria-invalid"); });

    const maior = document.querySelector(".maior");
    if (!calmo && matchMedia("(hover: hover)").matches) {
      let marcado = false;
      addEventListener("pointermove", (e) => {
        if (marcado) return;
        marcado = true;
        requestAnimationFrame(() => {
          const r = maior.getBoundingClientRect();
          maior.style.setProperty("--x", ((e.clientX - r.left) / r.width) * 100 + "%");
          maior.style.setProperty("--y", ((e.clientY - r.top) / r.height) * 100 + "%");
          marcado = false;
        });
      }, { passive: true });
    }
  }

  /* Capa: apresentação do autor. Sem JavaScript, o nome é um link para a página da equipe. */
  const autor = document.getElementById("autor"), modal = document.getElementById("modal-autor");
  if (autor && modal && modal.showModal) {
    autor.setAttribute("role", "button");
    autor.setAttribute("aria-haspopup", "dialog");
    const abrir = (e) => {
      e.preventDefault();
      const foto = modal.querySelector("img[data-src]");
      if (foto) { foto.src = foto.dataset.src; foto.removeAttribute("data-src"); }
      modal.showModal();
    };
    autor.addEventListener("click", abrir);
    autor.addEventListener("keydown", (e) => { if (e.key === " ") abrir(e); });
    modal.querySelector(".fechar").addEventListener("click", () => modal.close());
    modal.addEventListener("click", (e) => { if (e.target === modal) modal.close(); });
    modal.addEventListener("close", () => autor.focus());
  }

  /* Capítulo: progresso e seção atual */
  const barra = document.querySelector(".lido i"), texto = document.querySelector(".miolo .texto");
  if (barra && texto) {
    let marcado = false;
    const medir = () => {
      const r = texto.getBoundingClientRect();
      barra.style.transform = `scaleX(${Math.min(1, Math.max(0, (innerHeight * 0.6 - r.top) / r.height))})`;
      marcado = false;
    };
    addEventListener("scroll", () => { if (!marcado) { marcado = true; requestAnimationFrame(medir); } }, { passive: true });
    medir();

    const detalhes = document.querySelector(".secoes details"), estreita = matchMedia("(max-width: 1000px)");
    const arrumar = () => { detalhes.open = !estreita.matches; };
    arrumar();
    estreita.addEventListener("change", arrumar);
    const links = new Map([...document.querySelectorAll(".secoes a")].map((a) => [a.hash.slice(1), a]));
    const titulos = [...links.keys()].map((id) => document.getElementById(id));
    const obs = new IntersectionObserver(() => {
      const atual = titulos.filter((t) => t.getBoundingClientRect().top < innerHeight * 0.35).pop();
      links.forEach((a, id) => (atual && atual.id === id ? a.setAttribute("aria-current", "true") : a.removeAttribute("aria-current")));
    }, { rootMargin: "0px 0px -65% 0px" });
    titulos.forEach((t) => obs.observe(t));
  }
})();
