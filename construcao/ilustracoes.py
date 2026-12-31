"""Uma ilustração por capítulo, sempre com os mesmos dois personagens:
a moldura (a marca) e a massa de luz (a empresa)."""
import math


def _q(x, y, w, h, extra=""):
    return f'<rect class="q" pathLength="1" x="{x}" y="{y}" width="{w}" height="{h}" rx="3" {extra}/>'


def _c(x, y, r, classe="m", extra=""):
    return f'<circle class="{classe}" cx="{x}" cy="{y}" r="{r}" {extra}/>'


def _abertura(i):
    return _c(265, 230, 205, "m", f'fill="url(#g{i})"') + _q(70, 318, 118, 84)


def _um(i):  # a marca mostra só uma parte da empresa
    return (f'<clipPath id="k{i}"><rect x="150" y="170" width="176" height="128"/></clipPath>'
            + _c(240, 240, 178, "m fraca", f'fill="url(#g{i})"')
            + f'<g clip-path="url(#k{i})">{_c(240, 240, 178, "m", f"""fill="url(#g{i})" """)}</g>' + _q(150, 170, 176, 128))


def _dois(i):  # a empresa cresce, a moldura não
    s = ""
    for x, y, r in ((88, 372, 24), (196, 288, 50), (338, 168, 118)):
        s += _c(x, y, r, "m", f'fill="url(#g{i})"') + _q(x - 46, y - 46, 92, 92)
    return s


def _tres(i):  # três tamanhos de mudança em volta do que se preserva
    return _q(180, 180, 120, 120) + _q(116, 116, 248, 248, 'opacity=".62"') + _q(44, 44, 392, 392, 'opacity=".32"') + _c(240, 240, 36, "m", f'fill="url(#g{i})"')


def _quatro(i):  # um lugar entre muitos
    s = "".join(_c(60 + 60 * a, 60 + 60 * b, 4, "p") for a in range(7) for b in range(7) if (a, b) != (4, 2))
    return s + _c(300, 180, 25, "m", f'fill="url(#g{i})"') + _q(258, 138, 84, 84)


def _cinco(i):  # quatro lentes
    s = _c(240, 240, 62, "m", f'fill="url(#g{i})"')
    return s + "".join(f'<circle class="q" pathLength="1" cx="{240 + dx}" cy="{240 + dy}" r="116"/>' for dx, dy in ((-66, -66), (66, -66), (-66, 66), (66, 66)))


def _onda(y, amp, fase):
    p = [f"{x},{y + amp * math.sin((x - 24) / 432 * math.pi * 4 + fase) * math.sin((x - 24) / 432 * math.pi):.1f}" for x in range(24, 457, 6)]
    return f'<polyline points="{" ".join(p)}"'


def _seis(i):  # a voz atravessa a moldura
    faixas = [(240 + k * 30, 58 - abs(k) * 13, k * .5) for k in range(-3, 4)]
    fora = "".join(_onda(*f) + ' class="q" pathLength="1" opacity=".34"/>' for f in faixas)
    dentro = "".join(_onda(*f) + ' class="t"/>' for f in faixas)
    return f'<clipPath id="k{i}"><rect x="150" y="108" width="180" height="264"/></clipPath>{fora}<g clip-path="url(#k{i})">{dentro}</g>' + _q(150, 108, 180, 264)


def _sete(i):  # o caminho do cliente
    pts = [(52, 396), (146, 318), (110, 206), (222, 146), (322, 236), (422, 92)]
    d = "M52,396 C100,396 164,376 146,318 S66,256 110,206 S182,130 222,146 S268,250 322,236 S380,92 422,92"
    s = f'<path class="q" pathLength="1" d="{d}"/>'
    for n, (x, y) in enumerate(pts):
        s += _c(x, y, 40, "m", f'fill="url(#g{i})"') if n == 3 else _c(x, y, 9, "p cheia")
    return s + _q(174, 98, 96, 96)


def _oito(i):  # dois lados e o que é de ambos
    return (f'<clipPath id="k{i}"><rect x="66" y="126" width="228" height="228"/></clipPath>'
            f'<g clip-path="url(#k{i})">{_c(300, 240, 116, "m", f"""fill="url(#g{i})" """)}</g>'
            + _q(66, 126, 228, 228) + '<circle class="q" pathLength="1" cx="300" cy="240" r="116"/>')


def _nove(i):  # a repetição e a que destoa
    s = ""
    for a in range(3):
        for b in range(3):
            x, y = 54 + a * 134, 54 + b * 134
            if (a, b) == (2, 1):
                s += f'<g transform="rotate(13 {x + 52} {y + 52}) skewX(-7) translate(24 0)" opacity=".5">{_q(x, y, 118, 84)}{_c(x + 72, y + 40, 20, "p cheia")}</g>'
            else:
                s += _c(x + 52, y + 52, 25, "m", f'fill="url(#g{i})"') + _q(x, y, 104, 104)
    return s


def _dez(i):  # sinais que crescem devagar e passam da moldura
    s = ""
    for n, h in enumerate((52, 74, 66, 112, 158, 296)):
        x = 74 + n * 57
        s += f'<rect class="{"m" if n == 5 else "coluna"}" x="{x}" y="{400 - h}" width="34" height="{h}" rx="3" {f"""fill="url(#g{i})" """ if n == 5 else ""}/>'
    return s + _q(50, 196, 380, 204)


def _onze(i):  # camadas de proteção
    s = _c(240, 240, 68, "m", f'fill="url(#g{i})"') + _q(152, 152, 176, 176) + _q(104, 104, 272, 272, 'opacity=".6"')
    a, b, t = 52, 428, 58
    for x, y, dx, dy in ((a, a, 1, 1), (b, a, -1, 1), (a, b, 1, -1), (b, b, -1, -1)):
        s += f'<path class="q" pathLength="1" d="M{x + dx * t},{y} H{x} V{y + dy * t}"/>'
    return s


def _doze(i):  # à altura
    return _c(240, 240, 168, "m", f'fill="url(#g{i})"') + _q(72, 72, 336, 336)


_TODAS = [_abertura, _um, _dois, _tres, _quatro, _cinco, _seis, _sete, _oito, _nove, _dez, _onze, _doze]


def ilustracao(n, sufixo=""):
    i = f"{n}{sufixo}"
    return (f'<svg class="ilustra" viewBox="0 0 480 480" aria-hidden="true" focusable="false"><defs>'
            f'<radialGradient id="g{i}" cx=".34" cy=".28" r=".9"><stop offset="0" stop-color="#99ffdf"/><stop offset=".34" stop-color="#08ffb1"/>'
            f'<stop offset=".74" stop-color="#06a98d"/><stop offset="1" stop-color="#0b3b3a"/></radialGradient></defs>{_TODAS[n](i)}</svg>')
