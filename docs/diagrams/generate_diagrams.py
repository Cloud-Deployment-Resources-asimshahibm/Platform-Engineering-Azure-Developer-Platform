"""Render the repository's diagrams from diagrams/spec.json, with tool icons.

Three diagram kinds:
  layers    — architecture: titled bands of icon cards or icon chains
  stages    — chevron columns (one per stage) with badged tool cards
  swimlane  — actor lanes with numbered, badged steps and connectors

Icons live in ./icons: AWS and Azure architecture icons (via the `diagrams` package), Simple Icons (CC0),
Lucide (ISC) and project logos. Logos are trademarks of their owners, used only to identify the products.

Regenerate:
    pip install playwright && playwright install chromium     # once
    python docs/diagrams/generate_diagrams.py
"""

from __future__ import annotations

import asyncio
import base64
import html
import json
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ICONS = HERE / "icons"
OUT = HERE.parent.parent / "diagrams"
W = 1920

KIND = {
    "self": ("SELF-SERVICE", "#16a34a"),
    "approve": ("APPROVAL", "#7c3aed"),
    "auto": ("AUTOMATED", "#2563eb"),
    "guard": ("SECURITY GATE", "#dc2626"),
    "detect": ("DETECT", "#d97706"),
    "info": ("INFO", "#64748b"),
}


def uri(name: str) -> str:
    p = ICONS / name
    mime = "image/svg+xml" if p.suffix == ".svg" else "image/png"
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}"


def esc(t: str) -> str:
    return html.escape(t)


BASE = f"""
body {{ margin:0; background:#fff; font-family: Inter, "Segoe UI", Helvetica, Arial, sans-serif; color:#0f172a; }}
#c {{ width:{W}px; box-sizing:border-box; padding:18px 22px 20px; background:#fff; }}
h1 {{ margin:0; font-size:27px; letter-spacing:-.3px; }}
.sub {{ margin:6px 0 14px; font-size:13.5px; color:#475569; }}
i.b {{ font-style:normal; color:#fff; font-size:8.5px; font-weight:800; letter-spacing:.6px; padding:2px 5px; border-radius:4px; white-space:nowrap; }}
.band {{ border:2px solid; border-radius:14px; padding:10px 14px 12px; margin-top:12px; }}
.band h2 {{ margin:0 0 8px; font-size:15px; }}
.band h2 em {{ font-style:normal; font-weight:500; color:#475569; font-size:12.5px; margin-left:8px; }}
.grid {{ display:grid; gap:8px; }}
.card {{ position:relative; display:flex; gap:8px; align-items:center; background:#fff; border:1px solid #e2e8f0; border-radius:10px; padding:7px;
         box-shadow:0 1px 2px rgba(15,23,42,.06); }}
.card img {{ width:32px; height:32px; object-fit:contain; flex:none; }}
.card b {{ display:block; font-size:12.2px; line-height:1.2; }}
.card span {{ display:block; font-size:10.5px; color:#475569; line-height:1.25; margin-top:1px; }}
.card i.b {{ position:absolute; right:6px; top:-7px; font-size:7.8px; }}
.flow {{ display:flex; align-items:center; justify-content:space-between; }}
.step {{ text-align:center; font-size:11.3px; line-height:1.25; flex:1; min-width:0; }}
.step img {{ width:40px; height:40px; object-fit:contain; display:block; margin:0 auto 4px; background:#fff; border-radius:10px;
            padding:4px; box-shadow:0 1px 3px rgba(15,23,42,.2); }}
.step div::first-line {{ font-weight:700; }}
.arrow {{ font-size:22px; font-weight:700; flex:none; padding:0 2px; }}
.foot {{ margin-top:10px; font-size:11px; color:#64748b; }}
.legend {{ margin-top:10px; font-size:12px; color:#334155; }}
"""

FOOT = ("Logos and product names are trademarks of their owners and are used only to identify the products. "
        "Icons: AWS / Azure architecture icons, Simple Icons (CC0), Lucide (ISC).")


def page(title, body, css=""):
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>{esc(title)}</title><style>{BASE}{css}</style></head>'
            f'<body><div id="c">{body}<div class="foot">{FOOT}</div></div></body></html>')


def card(icon, title, detail="", kind=None):
    badge = ""
    if kind:
        lbl, col = KIND[kind]
        badge = f'<i class="b" style="background:{col}">{lbl}</i>'
    return f'<div class="card"><img src="{uri(icon)}"><div><b>{esc(title)}</b><span>{esc(detail)}</span></div>{badge}</div>'


def chain(items, color):
    out = []
    for i, it in enumerate(items):
        if i:
            out.append(f'<div class="arrow" style="color:{color}">&#10140;</div>')
        lines = "<br>".join(esc(x) for x in it["label"].split("\n"))
        out.append(f'<div class="step"><img src="{uri(it["icon"])}"><div>{lines}</div></div>')
    return "".join(out)


def legend(kinds):
    return '<div class="legend">' + " ".join(
        f'<i class="b" style="background:{KIND[k][1]}">{KIND[k][0]}</i>' for k in kinds) + "</div>"


def render_layers(d):
    bands = []
    for b in d["bands"]:
        col = b.get("color", "#334155")
        head = f'<h2 style="color:{col}">{esc(b["title"])}<em>{esc(b.get("note", ""))}</em></h2>'
        if "chain" in b:
            inner = f'<div class="flow">{chain(b["chain"], col)}</div>'
        else:
            cols = b.get("cols", 6)
            inner = (f'<div class="grid" style="grid-template-columns:repeat({cols},1fr)">'
                     + "".join(card(c["icon"], c["title"], c.get("detail", ""), c.get("kind")) for c in b["cards"]) + "</div>")
        bands.append(f'<div class="band" style="border-color:{col};background:{b.get("bg", "#fff")}">{head}{inner}</div>')
    body = f'<h1>{esc(d["title"])}</h1><div class="sub">{esc(d["subtitle"])}</div>{"".join(bands)}'
    return page(d["title"], body)


def render_stages(d):
    css = """
    .cols { display:flex; gap:8px; align-items:stretch; }
    .col { flex:1; display:flex; flex-direction:column; min-width:0; }
    .chev { color:#fff; font-weight:800; font-size:13.5px; letter-spacing:.5px; padding:10px 0 10px 22px; white-space:nowrap; overflow:hidden;
            clip-path: polygon(0 0, calc(100% - 14px) 0, 100% 50%, calc(100% - 14px) 100%, 0 100%, 11px 50%); }
    .col:first-child .chev { clip-path: polygon(0 0, calc(100% - 14px) 0, 100% 50%, calc(100% - 14px) 100%, 0 100%); padding-left:12px; }
    .chev small { font-size:10px; opacity:.85; margin-right:5px; }
    .cards { flex:1; margin-top:8px; border:2px solid; border-radius:12px; padding:7px 6px; background:#f8fafc; }
    .cards .card { margin-bottom:10px; padding:9px 5px 6px 5px; }
    .cards .card img { width:28px; height:28px; }
    .cards .card b { font-size:11.4px; } .cards .card span { font-size:10px; }
    """
    cols = []
    for i, s in enumerate(d["stages"]):
        cards = "".join(card(c["icon"], c["title"], c.get("detail", ""), c.get("kind")) for c in s["cards"])
        cols.append(f'<div class="col"><div class="chev" style="background:{s["color"]}"><small>{esc(s.get("tag", str(i)))}</small>'
                    f'{esc(s["name"])}</div><div class="cards" style="border-color:{s["color"]}55">{cards}</div></div>')
    bands = ""
    for b in d.get("bands", []):
        col = b.get("color", "#334155")
        bands += (f'<div class="band" style="border-color:{col};background:{b.get("bg", "#fff")}"><h2 style="color:{col}">{esc(b["title"])}'
                  f'<em>{esc(b.get("note", ""))}</em></h2>'
                  + (f'<div class="flow">{chain(b["chain"], col)}</div>' if "chain" in b else
                     f'<div style="font-size:12.5px;line-height:1.55">{b["html"]}</div>') + "</div>")
    body = (f'<h1>{esc(d["title"])}</h1><div class="sub">{esc(d["subtitle"])}</div><div class="cols">{"".join(cols)}</div>'
            f'{bands}{legend(d.get("legend", ["self", "approve", "auto", "guard", "detect"]))}')
    return page(d["title"], body, css)


def render_swimlane(d, lanes_def):
    lanes = d["lanes"]
    steps = d["steps"]
    lane_h, head_w = 108, 205
    n = len(steps)
    col_w = (W - 44 - head_w) / n
    box_w, box_h = min(172, col_w - 20), 84
    height = lane_h * len(lanes)
    pos, boxes, paths = [], [], []
    for i, s in enumerate(steps):
        r = lanes.index(s["lane"])
        x = head_w + i * col_w + (col_w - box_w) / 2
        y = r * lane_h + (lane_h - box_h) / 2
        pos.append((x, y))
        lbl, kc = KIND[s["kind"]]
        boxes.append(
            f'<div class="sb" style="left:{x:.0f}px;top:{y:.0f}px;width:{box_w:.0f}px;height:{box_h}px;border-color:{kc}">'
            f'<span class="num" style="background:{kc}">{i + 1}</span><i class="b" style="background:{kc}">{lbl}</i>'
            f'<img src="{uri(s["icon"])}"><b>{esc(s["title"])}</b><span class="d">{esc(s.get("detail", ""))}</span></div>')
    for i in range(n - 1):
        (x1, y1), (x2, y2) = pos[i], pos[i + 1]
        sx, sy, ex, ey = x1 + box_w, y1 + box_h / 2, x2, y2 + box_h / 2
        mx = (sx + ex) / 2
        dd = f"M{sx:.0f},{sy:.0f} H{mx:.0f} V{ey:.0f} H{ex - 3:.0f}" if abs(sy - ey) > 1 else f"M{sx:.0f},{sy:.0f} H{ex - 3:.0f}"
        paths.append(f'<path d="{dd}" />')
    rows = "".join(
        f'<div class="lane" style="top:{r * lane_h}px;height:{lane_h}px;background:{"#f8fafc" if r % 2 else "#fff"}">'
        f'<div class="lh" style="border-color:{lanes_def[k]["color"]}"><img src="{uri(lanes_def[k]["icon"])}"><span>{esc(lanes_def[k]["label"])}</span></div></div>'
        for r, k in enumerate(lanes))
    css = f"""
    .sw {{ position:relative; width:{W - 44}px; height:{height}px; border:2px solid #cbd5e1; border-radius:12px; overflow:hidden; }}
    .lane {{ position:absolute; left:0; right:0; border-bottom:1px dashed #cbd5e1; }}
    .lh {{ position:absolute; left:0; top:0; bottom:0; width:{head_w - 14}px; display:flex; align-items:center; gap:8px; padding-left:12px;
           border-right:5px solid; background:#f1f5f9; font-weight:700; font-size:13px; box-sizing:border-box; }}
    .lh img {{ width:30px; height:30px; object-fit:contain; }}
    svg {{ position:absolute; left:0; top:0; }}
    svg path {{ fill:none; stroke:#475569; stroke-width:2; marker-end:url(#ah); }}
    .sb {{ position:absolute; box-sizing:border-box; background:#fff; border:2px solid; border-radius:11px; text-align:center;
           padding:7px 5px 4px; box-shadow:0 2px 4px rgba(15,23,42,.12); }}
    .sb img {{ width:27px; height:27px; object-fit:contain; display:block; margin:0 auto 3px; }}
    .sb b {{ display:block; font-size:11.3px; line-height:1.15; }}
    .sb .d {{ display:block; font-size:9.8px; color:#475569; line-height:1.2; margin-top:2px; }}
    .num {{ position:absolute; left:-9px; top:-9px; width:21px; height:21px; border-radius:50%; color:#fff; font-size:11px; font-weight:800;
           display:flex; align-items:center; justify-content:center; }}
    .sb i.b {{ position:absolute; right:5px; top:-8px; font-size:7.3px; }}
    """
    svg = (f'<svg width="{W - 44}" height="{height}"><defs><marker id="ah" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto">'
           f'<path d="M0,0 L9,4.5 L0,9 z" style="fill:#475569;stroke:none;marker-end:none"/></marker></defs>{"".join(paths)}</svg>')
    body = (f'<h1>{esc(d["title"])}</h1><div class="sub">{esc(d["subtitle"])}</div><div class="sw">{rows}{svg}{"".join(boxes)}</div>'
            + legend(["self", "approve", "auto", "guard", "detect"]))
    return page(d["title"], body, css)


async def shoot(items):
    from playwright.async_api import async_playwright

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        pg = await browser.new_page(viewport={"width": W, "height": 1200}, device_scale_factor=2)
        with tempfile.TemporaryDirectory() as td:
            for name, doc in items:
                f = Path(td) / f"{name}.html"
                f.write_text(doc, encoding="utf-8")
                await pg.goto(f.as_uri())
                await pg.locator("#c").screenshot(path=str(OUT / f"{name}.png"))
                print("wrote", f"diagrams/{name}.png")
        await browser.close()


def main():
    spec = json.loads((HERE / "spec.json").read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    items = []
    for d in spec["diagrams"]:
        if d["kind"] == "layers":
            items.append((d["name"], render_layers(d)))
        elif d["kind"] == "stages":
            items.append((d["name"], render_stages(d)))
        elif d["kind"] == "swimlane":
            items.append((d["name"], render_swimlane(d, spec["lanes"])))
    asyncio.run(shoot(items))


if __name__ == "__main__":
    main()
