"""Build the static README assets: hero, projects, stack stickers, contact buttons, 3D STL.

Run: python3 scripts/build.py   (needs fonttools)
"""
import re

from nvg import *
from stl import stl_logo


def ruler(x0, x1, y):
    out = []
    for i, x in enumerate(range(x0, x1 + 1, 10)):
        long = i % 5 == 0
        out.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + (10 if long else 5)}" stroke="{CREAM}" stroke-opacity="{.55 if long else .3}" stroke-width="1.2"/>')
        if i % 10 == 0:
            out.append(f'<text x="{x + 3}" y="{y + 19}" font-family="{MONO}" font-size="8.5" fill="{CREAM}" fill-opacity=".45">{i // 10}</text>')
    return "".join(out)


LOGO = f"""
<rect x="-105" y="-31" width="210" height="62" rx="24" fill="#fff"/>
<clipPath id="lc"><rect x="-99" y="-25" width="198" height="50" rx="18"/></clipPath>
<g clip-path="url(#lc)">
  <rect x="-99" y="-25" width="198" height="50" fill="{INK}"/>
  <polygon points="-8,-25 99,-25 99,25 -24,25" fill="{CREAM}"/>
  <polygon points="-16,-25 -8,-25 -24,25 -32,25" fill="{ORANGE}"/>
  <polygon points="70,-25 99,-25 99,4" fill="{ORANGE}"/>
  <path class="peel" d="M70 -25 Q66 -2 99 4 Z" fill="#fff" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>
</g>
<rect x="-99" y="-25" width="198" height="50" rx="18" fill="none" stroke="{INK}" stroke-width="3"/>
<line x1="-8" y1="-25" x2="-24" y2="25" stroke="{INK}" stroke-width="2.5"/>
<text x="-86" y="9" font-family="{BODY}" font-weight="800" font-size="27" fill="{CREAM}">nvg</text>
<text x="-14" y="9" font-family="{BODY}" font-weight="800" font-size="27" fill="{INK}">labs</text>
"""

STAMP = """.st{transform-box:fill-box;transform-origin:center;animation:stamp .55s cubic-bezier(.2,1.5,.4,1) both}
@keyframes stamp{from{opacity:0;transform:scale(1.8) rotate(-12deg)}to{opacity:1;transform:none}}
.fade{animation:fade .7s ease both}
@keyframes fade{from{opacity:0;transform:translateY(10px)}}
"""


def hero():
    css = STAMP + """
.cut{animation:wipe 1.15s cubic-bezier(.7,0,.2,1) .55s both}
@keyframes wipe{from{clip-path:inset(0 100% 0 0)}to{clip-path:inset(0 0 0 0)}}
.line{stroke-dasharray:540;animation:draw 1.15s cubic-bezier(.7,0,.2,1) .55s both}
@keyframes draw{from{stroke-dashoffset:540}to{stroke-dashoffset:0}}
.knife{animation:knife 1.15s cubic-bezier(.7,0,.2,1) .55s both,out .4s ease 1.9s both}
@keyframes knife{from{transform:translateX(0)}to{transform:translateX(540px)}}
@keyframes out{to{opacity:0;transform:translate(560px,-30px) rotate(20deg)}}
.spin{transform-box:fill-box;transform-origin:center;animation:spin 24s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 1.6s ease-in-out infinite}
@keyframes pulse{50%{transform:scale(1.7);opacity:.3}}
.peel{transform-box:fill-box;transform-origin:100% 100%;animation:peel 5s ease-in-out 3s infinite}
@keyframes peel{0%,78%,100%{transform:none}86%{transform:scale(1.35) rotate(-6deg)}}
@media (prefers-reduced-motion:reduce){.knife{opacity:0}}
"""
    body = f"""<defs>
<pattern id="g" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="{CREAM}" stroke-opacity=".08"/></pattern>
<pattern id="G" width="100" height="100" x="40" y="40" patternUnits="userSpaceOnUse"><path d="M100 0H0V100" fill="none" stroke="{CREAM}" stroke-opacity=".2" stroke-width="1.3"/></pattern>
<path id="circ" d="M0,-47 a47,47 0 1,1 -0.01,0"/>
</defs>
<rect width="860" height="400" rx="22" fill="{GREEN}"/>
<rect width="860" height="400" rx="22" fill="url(#g)"/>
<rect x="40" y="40" width="780" height="320" fill="url(#G)"/>
<rect x="8" y="8" width="844" height="384" rx="16" fill="none" stroke="{CREAM}" stroke-opacity=".18"/>
{ruler(40, 820, 10)}
<g class="fade" style="animation-delay:.1s"><text x="44" y="74" font-family="{MONO}" font-size="12.5" letter-spacing="2.2" fill="{ORANGE}">NAIRVG LABS · LABORATORIO INDIE · COLOMBIA</text></g>
<g class="cut">
  {display("DISEÑO, PROGRAMO", 42, 166, 86, CREAM, width=548)}
  {display("Y ", 42, 254, 86, CREAM)}
  {display("LANZO.", 96, 254, 86, ORANGE, width=246)}
</g>
<line class="line" x1="44" y1="276" x2="584" y2="276" stroke="{ORANGE}" stroke-width="4" stroke-linecap="round"/>
<g transform="translate(44,276)"><g class="knife"><g transform="rotate(-38)">
  <path d="M0 0 L24 -8 L24 8 Z" fill="{CREAM}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>
  <rect x="24" y="-9" width="11" height="18" rx="2" fill="{TAN}" stroke="{INK}" stroke-width="2.5"/>
  <rect x="35" y="-8" width="64" height="16" rx="8" fill="{ORANGE}" stroke="{INK}" stroke-width="3"/>
  <line x1="48" y1="-2" x2="88" y2="-2" stroke="#fff" stroke-opacity=".6" stroke-width="2.5" stroke-linecap="round"/>
</g></g></g>
<g class="fade" style="animation-delay:1.6s">
  <text x="44" y="318" font-family="{BODY}" font-size="19" font-weight="600" fill="{CREAM}">Soy Nairobi Villazón, desarrollador indie en Colombia.</text>
  <text x="44" y="345" font-family="{BODY}" font-size="17" fill="{CREAM}" fill-opacity=".78">Construyo productos que la gente usa todos los días.</text>
</g>
<g transform="translate(724,96) rotate(-5)"><g class="st" style="animation-delay:.15s">{LOGO}</g></g>
<g transform="translate(748,236)"><g class="st" style="animation-delay:1.75s">
  <circle r="64" fill="#fff"/><circle r="58" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
  <g class="spin"><circle r="58" fill="none"/>
    <text font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="2.6" fill="{INK}"><textPath href="#circ" textLength="290">HECHO EN COLOMBIA ✦ NVG LABS ✦</textPath></text>
  </g>
  <circle r="24" fill="{ORANGE}" stroke="{INK}" stroke-width="3"/>
  <path d="M0 -13 L3.5 -3.5 L13 0 L3.5 3.5 L0 13 L-3.5 3.5 L-13 0 L-3.5 -3.5Z" fill="{CREAM}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>
</g></g>
<g transform="translate(706,340) rotate(4)"><g class="st" style="animation-delay:2.05s">
  <rect x="-92" y="-24" width="184" height="48" rx="24" fill="#fff"/>
  <rect x="-86" y="-18" width="172" height="36" rx="18" fill="{ORANGE}" stroke="{INK}" stroke-width="3"/>
  <circle class="pulse" cx="-64" cy="0" r="6" fill="{GREEN}"/><circle cx="-64" cy="0" r="6" fill="{GREEN}" stroke="{INK}" stroke-width="2"/>
  <text x="-50" y="6" font-family="{BODY}" font-size="16" font-weight="800" fill="{INK}">Hyntria · en vivo</text>
</g></g>
<text x="44" y="386" font-family="{MONO}" font-size="9.5" letter-spacing="1.5" fill="{CREAM}" fill-opacity=".5">SELF-HEALING · 3 MM · 1 CM GRID</text>
<text x="816" y="386" text-anchor="end" font-family="{MONO}" font-size="9.5" letter-spacing="1.5" fill="{CREAM}" fill-opacity=".5">NVG ©2026</text>"""
    svg("hero.svg", 860, 400, "NairVG Labs. Diseño, programo y lanzo. Soy Nairobi Villazón, desarrollador indie en Colombia.", body, css)


def projects():
    css = STAMP + """
.wave{transform-box:fill-box;transform-origin:center;animation:wave .9s ease-in-out infinite alternate}
@keyframes wave{from{transform:scaleY(.25)}to{transform:scaleY(1)}}
.peek{transform-box:fill-box;transform-origin:100% 50%;animation:peek 6s ease-in-out infinite}
@keyframes peek{0%,70%,100%{transform:none}78%,86%{transform:scaleX(.18)}}
.slam{transform-box:fill-box;transform-origin:center;animation:slam .45s cubic-bezier(.2,1.6,.4,1) 1.5s both}
@keyframes slam{from{opacity:0;transform:scale(2.6) rotate(10deg)}to{opacity:1;transform:none}}
"""
    bars = "".join(f'<rect class="wave" x="{110 + i * 10}" y="22" width="6" height="32" rx="3" fill="{INK}" style="animation-delay:{(i * 137) % 900 / 1000:.2f}s"/>' for i in range(8))
    rows = ""
    for i, (label, w) in enumerate([("QUÉ ES", 190), ("PARA QUIÉN", 160), ("LANZAMIENTO", 120)]):
        y = 8 + i * 30
        rows += (f'<text x="-172" y="{y}" font-family="{MONO}" font-size="11.5" letter-spacing="1.4" fill="{CREAM}" fill-opacity=".7">{label}</text>'
                 f'<text x="-50" y="{y}" font-family="{MONO}" font-size="12" font-weight="700" fill="{ORANGE}">¿? nop</text>'
                 f'<rect class="peek" style="animation-delay:{i * 1.3:.1f}s" x="-52" y="{y - 13}" width="{w}" height="17" rx="3" fill="{CREAM}"/>')
    body = f"""
<g transform="translate(214,165) rotate(-1.5)"><g class="st" style="animation-delay:.1s">
  <rect x="-206" y="-152" width="412" height="304" rx="28" fill="#fff"/>
  <rect x="-198" y="-144" width="396" height="288" rx="21" fill="{ORANGE}" stroke="{INK}" stroke-width="3.5"/>
  <circle cx="-166" cy="-112" r="6" fill="{GREEN}" stroke="{INK}" stroke-width="2"/>
  <text x="-152" y="-107" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="{INK}">01 · EN VIVO · HYNTRIA.COM</text>
  {display("HYNTRIA", -174, -40, 66, INK, width=200)}
  <text x="-172" y="-8" font-family="{BODY}" font-size="21" font-weight="800" fill="{INK}">Tu dinero, claro.</text>
  <g class="fade" style="animation-delay:.8s">
    <rect x="-172" y="14" width="268" height="48" rx="14" fill="{CREAM}" stroke="{INK}" stroke-width="3"/>
    <path d="M-150 60 L-156 76 L-136 61" fill="{CREAM}" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>
    <rect x="-152" y="56" width="18" height="6" fill="{CREAM}"/>
    <text x="-158" y="44" font-family="{BODY}" font-size="15.5" font-style="italic" fill="{INK}">“Gasté 25.000 en café”</text>
  </g>
  {bars}
  <g transform="translate(-172,80)"><g class="st" style="animation-delay:1.3s">
    <rect width="246" height="30" rx="15" fill="{INK}"/>
    <text x="14" y="20" font-family="{MONO}" font-size="12.5" fill="{CREAM}">Café · Comida · $25.000 <tspan fill="{ORANGE}">✦ IA</tspan></text>
  </g></g>
  <text x="-172" y="134" font-family="{MONO}" font-size="10.5" letter-spacing="1.3" fill="{INK}">GRATIS · WEB · ANDROID · iOS · WINDOWS · macOS</text>
</g></g>
<g transform="translate(646,165) rotate(1.6)"><g class="st" style="animation-delay:.35s">
  <rect x="-206" y="-152" width="412" height="304" rx="28" fill="#fff"/>
  <rect x="-198" y="-144" width="396" height="288" rx="21" fill="{INK}" stroke="{INK}" stroke-width="3.5"/>
  <rect x="-190" y="-136" width="380" height="272" rx="15" fill="none" stroke="{CREAM}" stroke-opacity=".18" stroke-dasharray="4 6"/>
  <text x="-172" y="-107" font-family="{MONO}" font-size="12" font-weight="700" letter-spacing="1.6" fill="{ORANGE}">02 · PRÓXIMAMENTE · EN DESARROLLO</text>
  {display("ATHINO", -174, -40, 66, CREAM, width=176)}
  <text x="-172" y="-10" font-family="{BODY}" font-size="16" fill="{CREAM}" fill-opacity=".85">El siguiente experimento del laboratorio.</text>
  <g transform="translate(0,34)">{rows}</g>
  <text x="-172" y="128" font-family="{MONO}" font-size="11" fill="{CREAM}" fill-opacity=".55">sellado… por ahora</text>
  <g transform="translate(126,-64) rotate(-10)"><g class="slam">
    <rect x="-82" y="-22" width="164" height="44" rx="6" fill="none" stroke="{ORANGE}" stroke-width="4"/>
    {display("CLASIFICADO", 0, 12, 30, ORANGE, width=140, anchor="middle")}
  </g></g>
</g></g>"""
    svg("projects.svg", 860, 330, "Proyectos. 01 Hyntria, en vivo: tu dinero, claro. 02 Athino: clasificado, el siguiente experimento del laboratorio.", body, css)


STACK = [("TypeScript", CREAM, INK), ("Node.js", ORANGE, INK), ("NestJS", INK, CREAM), ("FeathersJS", GREEN, CREAM),
         ("Express", CREAM, INK), ("PostgreSQL", ORANGE, INK), ("MongoDB", INK, CREAM), ("AWS", CREAM, INK),
         ("Docker", GREEN, CREAM), ("React", ORANGE, INK), ("Python", INK, CREAM), ("n8n", CREAM, INK)]


def stack():
    out, x, y = [], 20, 40
    for i, (name, bg, fg) in enumerate(STACK):
        w = len(name) * 10.5 + 40
        if x + w > 845:
            x, y = 20, y + 62
        rot = [-3, 2, -1.5, 3, -2, 1.5][i % 6]
        out.append(f'<g transform="translate({x + w / 2:.1f},{y}) rotate({rot})"><g class="st" style="animation-delay:{i * 90}ms">'
                   f'<rect x="{-w / 2 - 6:.1f}" y="-24" width="{w + 12:.1f}" height="48" rx="24" fill="#fff"/>'
                   f'<rect x="{-w / 2:.1f}" y="-18" width="{w:.1f}" height="36" rx="18" fill="{bg}" stroke="{INK}" stroke-width="3"/>'
                   f'<text y="6" text-anchor="middle" font-family="{BODY}" font-size="16" font-weight="800" fill="{fg}">{name}</text></g></g>')
        x += w + 18
    svg("stack.svg", 860, 140, "Stack: " + ", ".join(n for n, _, _ in STACK), "".join(out), STAMP)


BUTTONS = [
    ("btn-web.svg", "nairvglabs.com ↗", "el laboratorio", ORANGE, INK, -2),
    ("btn-mail.svg", "Escríbeme", "nvillazon2000@gmail.com", CREAM, INK, 1.5),
    ("btn-linkedin.svg", "LinkedIn", "trayectoria completa", INK, CREAM, -1),
    ("btn-x.svg", "𝕏 @NairCodeVG", "x.com/NairCodeVG", GREEN, CREAM, 2),
]


def buttons():
    for i, (name, label, sub, bg, fg, rot) in enumerate(BUTTONS):
        body = (f'<g transform="translate(100,37) rotate({rot})"><g class="st" style="animation-delay:{i * .12:.2f}s">'
                f'<rect x="-94" y="-31" width="188" height="62" rx="18" fill="#fff"/>'
                f'<rect x="-88" y="-25" width="176" height="50" rx="13" fill="{bg}" stroke="{INK}" stroke-width="3"/>'
                f'<text y="-1" text-anchor="middle" font-family="{BODY}" font-size="16" font-weight="800" fill="{fg}">{label}</text>'
                f'<text y="15" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{fg}" fill-opacity=".75">{sub}</text></g></g>')
        svg(name, 200, 74, label, body, STAMP)


def readme_stl():
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    block = "<!-- stl:start -->\n```stl\n" + stl_logo() + "```\n<!-- stl:end -->"
    new, n = re.subn(r"<!-- stl:start -->.*?<!-- stl:end -->", lambda _: block, text, flags=re.S)
    if n != 1:
        raise SystemExit("README.md needs exactly one <!-- stl:start --> ... <!-- stl:end --> block")
    readme.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    hero(); projects(); stack(); buttons(); readme_stl()
    print("assets:", ", ".join(sorted(p.name for p in ASSETS.glob("*.svg"))))
