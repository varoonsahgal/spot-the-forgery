"""Dev tool: draw the gallery wall (eight frames, one per lab) used on the home page and in the slides.
   python3 tools/hero.py   ->  pages/hero.svg"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GILT, LAMP, CLARET, CLARET_D, VERDI, LAPIS, WALL, WALL2, CREAM = "#D8B25C", "#F5DC94", "#D4566A", "#8C2333", "#6FCDB4", "#7FA4E8", "#12241E", "#1C372E", "#F3E9D2"
TITLES = ["The Signature Looks Right", "Provenance", "Under the Lamp", "What the Picture Leaves Out", "The Paint Is Too Fresh", "Too Big to Hang", "The Second Opinion", "Sale Night"]
FRAMES = [(18, 52, 118, 148), (156, 34, 172, 118), (348, 52, 92, 112), (460, 40, 92, 142),
          (18, 232, 152, 112), (190, 184, 128, 166), (338, 196, 102, 150), (460, 214, 92, 132)]


def art(n, w, h):
    """A small original picture for frame n, drawn in a w × h box."""
    if n == 1:  # a portrait and a signature
        return (f'<rect width="{w}" height="{h}" fill="{CREAM}"/><ellipse cx="{w/2}" cy="{h*.4}" rx="{w*.2}" ry="{h*.19}" fill="{LAPIS}"/>'
                f'<path d="M{w*.18} {h*.86}q{w*.32} -{h*.42} {w*.64} 0z" fill="{WALL2}"/>'
                f'<path d="M{w*.5} {h*.9}c6 -9 9 5 14 -3s7 6 12 -2 6 3 10 0" fill="none" stroke="{CLARET_D}" stroke-width="1.6" stroke-linecap="round"/>')
    if n == 2:  # a landscape with a paper label
        return (f'<rect width="{w}" height="{h}" fill="#BFD9E6"/><circle cx="{w*.76}" cy="{h*.3}" r="{h*.13}" fill="{LAMP}"/>'
                f'<path d="M0 {h*.62}q{w*.25} -{h*.3} {w*.5} -{h*.06}t{w*.5} -{h*.1}V{h}H0z" fill="{VERDI}"/><path d="M0 {h*.78}q{w*.3} -{h*.2} {w*.62} 0t{w*.38} -{h*.05}V{h}H0z" fill="#2F7D68"/>'
                f'<g transform="translate({w*.06} {h*.08}) rotate(-5)"><rect width="34" height="22" fill="#FFFDF5" stroke="#B9A77A" stroke-width=".6"/><path d="M4 6h26M4 11h20M4 16h23" stroke="#8C8369" stroke-width="1.2"/></g>')
    if n == 3:  # a still life in a pool of light
        return (f'<rect width="{w}" height="{h}" fill="#0C1713"/><circle cx="{w/2}" cy="{h*.52}" r="{w*.42}" fill="{LAMP}" opacity=".22"/><circle cx="{w/2}" cy="{h*.52}" r="{w*.28}" fill="{LAMP}" opacity=".3"/>'
                f'<path d="M{w*.5} {h*.36}c{w*.16} 0 {w*.2} {h*.34} 0 {h*.34}s-{w*.16} -{h*.34} 0 -{h*.34}z" fill="{GILT}"/><path d="M{w*.5} {h*.36}q2 -8 8 -10" stroke="#5B4A1B" stroke-width="1.6" fill="none"/><path d="M{w*.16} {h*.74}h{w*.68}" stroke="{CREAM}" stroke-width="1.2" opacity=".6"/>')
    if n == 4:  # a seascape with a piece missing
        return (f'<rect width="{w}" height="{h}" fill="#F0D9B8"/><rect y="{h*.55}" width="{w}" height="{h*.45}" fill="{LAPIS}"/><path d="M0 {h*.66}h{w}M0 {h*.78}h{w}" stroke="#fff" stroke-width="1" opacity=".5"/>'
                f'<path d="M{w*.2} {h*.55}l{w*.1} -{h*.26}v{h*.26}z" fill="#fff"/><rect x="{w*.46}" y="{h*.3}" width="{w*.36}" height="{h*.4}" fill="{WALL}" stroke="{CREAM}" stroke-width="1.2" stroke-dasharray="4 3"/>')
    if n == 5:  # wet paint
        d = "".join(f'<path d="M{w*x} {h*.2}v{h*l}" stroke="{c}" stroke-width="7" stroke-linecap="round"/>' for x, l, c in ((.2, .5, CLARET), (.36, .32, GILT), (.52, .62, VERDI), (.68, .4, LAPIS), (.84, .26, CLARET)))
        return f'<rect width="{w}" height="{h}" fill="{CREAM}"/><rect width="{w}" height="{h*.24}" fill="{WALL2}"/>{d}'
    if n == 6:  # shapes too large for the canvas
        return (f'<rect width="{w}" height="{h}" fill="{CREAM}"/><circle cx="{w*.9}" cy="{h*.2}" r="{w*.6}" fill="{CLARET}"/><rect x="-{w*.2}" y="{h*.5}" width="{w*.8}" height="{h*.7}" fill="{WALL2}"/>'
                f'<circle cx="{w*.3}" cy="{h*.92}" r="{w*.36}" fill="{GILT}"/><path d="M0 {h*.34}L{w} {h*.74}" stroke="{WALL}" stroke-width="5"/>')
    if n == 7:  # two views of one thing
        return (f'<rect width="{w}" height="{h}" fill="#20443A"/><circle cx="{w*.4}" cy="{h*.42}" r="{w*.28}" fill="{VERDI}" opacity=".85"/><circle cx="{w*.62}" cy="{h*.54}" r="{w*.28}" fill="none" stroke="{LAMP}" stroke-width="3.5"/>'
                f'<path d="M{w*.82} {h*.72}q{w*.1} {h*.14} -{w*.04} {h*.24}" fill="none" stroke="{LAMP}" stroke-width="1.6" stroke-dasharray="1 4" stroke-linecap="round"/>')
    # the hammer
    return (f'<rect width="{w}" height="{h}" fill="#3A1820"/><circle cx="{w*.2}" cy="{h*.16}" r="1.6" fill="{LAMP}"/><circle cx="{w*.8}" cy="{h*.26}" r="1.2" fill="{LAMP}"/><circle cx="{w*.66}" cy="{h*.1}" r="1" fill="{LAMP}"/>'
            f'<g transform="translate({w*.5} {h*.5}) rotate(-38)"><rect x="-{w*.26}" y="-{h*.09}" width="{w*.52}" height="{h*.18}" rx="4" fill="{GILT}"/><rect x="-4" y="{h*.09}" width="8" height="{h*.36}" rx="3" fill="{LAMP}"/></g>'
            f'<rect x="{w*.18}" y="{h*.84}" width="{w*.64}" height="{h*.07}" rx="3" fill="{GILT}"/>')


def frame(i, x, y, w, h):
    n, m = i + 1, 11
    pw, ph = w - 2 * m, h - 2 * m
    sx, sy = x + w - 9, y + h - 9
    return (f'<a href="lab{n:02d}.html" class="fr" data-lab="lab{n:02d}"><title>Lab {n} · {TITLES[i]}</title>'
            f'<rect x="{x+3}" y="{y+5}" width="{w}" height="{h}" rx="2" fill="#000" opacity=".35"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="url(#gilt)"/><rect x="{x+3.5}" y="{y+3.5}" width="{w-7}" height="{h-7}" fill="none" stroke="#7C5A12" stroke-width=".8" opacity=".7"/>'
            f'<rect x="{x+m-2.5}" y="{y+m-2.5}" width="{pw+5}" height="{ph+5}" fill="#5B4A1B"/>'
            f'<svg class="pic" x="{x+m}" y="{y+m}" width="{pw}" height="{ph}" viewBox="0 0 {pw} {ph}" preserveAspectRatio="none">{art(n, pw, ph)}</svg>'
            f'<g class="plate"><rect x="{x+w/2-13}" y="{y+h+7}" width="26" height="13" rx="2" fill="{GILT}"/><text x="{x+w/2}" y="{y+h+17}" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="10" fill="{WALL}">{n}</text></g>'
            f'<g class="seal"><circle cx="{sx}" cy="{sy}" r="15" fill="{CLARET_D}"/><circle cx="{sx}" cy="{sy}" r="12.5" fill="{CLARET}"/><circle cx="{sx-4}" cy="{sy-5}" r="4" fill="#fff" opacity=".22"/>'
            f'<path d="M{sx-5.5} {sy+.5}l3.8 3.8 7.4 -8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></g></a>')


def svg(links=True):
    lamp = (f'<path d="M242 6v12" stroke="{GILT}" stroke-width="3"/><rect x="192" y="16" width="100" height="8" rx="4" fill="{GILT}"/>'
            f'<path d="M196 24h92l52 150H144z" fill="url(#cone)"/>')
    body = "".join(frame(i, *f) for i, f in enumerate(FRAMES))
    out = (f'<svg class="gallery" viewBox="0 0 570 380" role="img" aria-label="A gallery wall with eight framed pictures, one for each lab">'
           f'<defs><linearGradient id="gilt" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{LAMP}"/><stop offset=".45" stop-color="{GILT}"/><stop offset="1" stop-color="#9C7A2A"/></linearGradient>'
           f'<linearGradient id="cone" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{LAMP}" stop-opacity=".34"/><stop offset="1" stop-color="{LAMP}" stop-opacity="0"/></linearGradient></defs>'
           f'{body}{lamp}<path d="M0 372h570" stroke="{GILT}" stroke-width="2" opacity=".5"/></svg>')
    return out


if __name__ == "__main__":
    (ROOT / "pages" / "hero.svg").write_text(svg(), "utf-8")
    print("wrote pages/hero.svg", len(svg()) // 1024, "KB")
