"""Mini-bibliothèque de schémas : un même modèle produit le XML draw.io et son rendu SVG.

Le fichier généré est un `.drawio.svg` : une image SVG ordinaire qui embarque, dans
l'attribut `content`, le diagramme draw.io complet. On peut donc l'afficher dans le blog
et l'ouvrir tel quel dans draw.io (app.diagrams.net ou l'application de bureau) pour le
retoucher.

Style commun à tous les schémas (voir PALETTE) :
- agent    : indigo, rectangle arrondi
- outil    : vert, rectangle arrondi
- service  : bleu-gris, rectangle
- donnees  : ambre, cylindre
- humain   : rose, rectangle arrondi
- externe  : gris, rectangle arrondi
- risque   : rouge
- cadre / frontiere : zones en pointillé, libellé en haut à gauche
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from html import escape
from pathlib import Path

FONT = "Inter, 'Helvetica Neue', Helvetica, Arial, sans-serif"
INK = "#0f172a"
MUTED = "#475569"
EDGE = "#334155"

PALETTE = {
    "agent": ("#eef2ff", "#4f46e5", INK),
    "outil": ("#ecfdf5", "#059669", INK),
    "service": ("#f1f5f9", "#475569", INK),
    "donnees": ("#fffbeb", "#d97706", INK),
    "humain": ("#fdf2f8", "#db2777", INK),
    "externe": ("#ffffff", "#94a3b8", INK),
    "risque": ("#fef2f2", "#dc2626", INK),
    "note": ("#fefce8", "#ca8a04", INK),
    "accent": ("#4f46e5", "#4f46e5", "#ffffff"),
}

FRAMES = {
    "zone": ("#f8fafc", "#cbd5e1", MUTED, False),
    "frontiere": ("none", "#dc2626", "#dc2626", True),
    "systeme": ("#f5f3ff", "#a5b4fc", "#4338ca", False),
    "groupe": ("none", "#64748b", "#475569", True),
}


def text_width(s: str, size: float, bold: bool = False) -> float:
    """Largeur approximative d'un texte en Inter."""
    narrow = "iljtfrI.,:;'|!() "
    wide = "mwMWOQGDCH@%"
    w = 0.0
    for ch in s:
        if ch in narrow:
            w += 0.32
        elif ch in wide:
            w += 0.78
        elif ch.isupper():
            w += 0.64
        else:
            w += 0.54
    return w * size * (1.06 if bold else 1.0)


@dataclass
class Box:
    id: str
    x: float
    y: float
    w: float
    h: float
    label: str
    kind: str = "service"
    sub: str | None = None
    shape: str = "rounded"  # rounded | rect | cylinder | ellipse
    size: int = 15

    @property
    def cx(self):
        return self.x + self.w / 2

    @property
    def cy(self):
        return self.y + self.h / 2

    def anchor(self, rx: float, ry: float):
        return (self.x + rx * self.w, self.y + ry * self.h)


@dataclass
class Frame:
    id: str
    x: float
    y: float
    w: float
    h: float
    label: str
    kind: str = "zone"


@dataclass
class Text:
    id: str
    x: float
    y: float
    w: float
    h: float
    label: str
    size: int = 14
    bold: bool = False
    italic: bool = False
    color: str = INK
    align: str = "left"


@dataclass
class Badge:
    id: str
    x: float  # centre
    y: float
    n: str
    r: float = 12


@dataclass
class Edge:
    id: str
    src: str | None
    dst: str | None
    label: str | None = None
    exit: tuple | None = None
    entry: tuple | None = None
    points: list = field(default_factory=list)
    p0: tuple | None = None  # point de départ libre (sans source)
    p1: tuple | None = None  # point d'arrivée libre (sans cible)
    dashed: bool = False
    arrow: str = "block"  # block | open | none
    start_arrow: str = "none"
    color: str = EDGE
    width: float = 1.6
    at: float = 0.0  # position du libellé le long du lien, de -1 à 1
    offset: tuple = (0, 0)
    size: int = 13


class Diagram:
    def __init__(self, title: str, width: int, height: int, name: str = "Schéma"):
        self.title = title
        self.width = width
        self.height = height
        self.name = name
        self.items: list = []
        self.boxes: dict[str, Box] = {}

    # --- construction ---------------------------------------------------
    def box(self, id, x, y, w, h, label, kind="service", sub=None, shape="rounded", size=15):
        b = Box(id, x, y, w, h, label, kind, sub, shape, size)
        self.items.append(b)
        self.boxes[id] = b
        return b

    def frame(self, id, x, y, w, h, label, kind="zone"):
        f = Frame(id, x, y, w, h, label, kind)
        self.items.append(f)
        return f

    def text(self, id, x, y, w, h, label, **kw):
        t = Text(id, x, y, w, h, label, **kw)
        self.items.append(t)
        return t

    def badge(self, id, x, y, n, r=12):
        b = Badge(id, x, y, str(n), r)
        self.items.append(b)
        return b

    def edge(self, id, src=None, dst=None, label=None, **kw):
        e = Edge(id, src, dst, label, **kw)
        self.items.append(e)
        return e

    # --- géométrie des liens --------------------------------------------
    def _clip(self, b: Box, toward):
        """Point du bord de b sur le segment centre → toward (périmètre draw.io)."""
        dx, dy = toward[0] - b.cx, toward[1] - b.cy
        if dx == 0 and dy == 0:
            return (b.cx, b.cy)
        if b.shape == "ellipse":
            a, c = b.w / 2, b.h / 2
            t = 1 / math.sqrt((dx / a) ** 2 + (dy / c) ** 2)
            return (b.cx + dx * t, b.cy + dy * t)
        tx = (b.w / 2) / abs(dx) if dx else math.inf
        ty = (b.h / 2) / abs(dy) if dy else math.inf
        t = min(tx, ty)
        return (b.cx + dx * t, b.cy + dy * t)

    def path(self, e: Edge):
        pts = list(e.points)
        s = self.boxes.get(e.src) if e.src else None
        d = self.boxes.get(e.dst) if e.dst else None
        if s is not None:
            if e.exit:
                start = s.anchor(*e.exit)
            else:
                nxt = pts[0] if pts else (d.anchor(*e.entry) if (d and e.entry) else (d.cx, d.cy) if d else e.p1)
                start = self._clip(s, nxt)
        else:
            start = e.p0
        if d is not None:
            if e.entry:
                end = d.anchor(*e.entry)
            else:
                prv = pts[-1] if pts else start
                end = self._clip(d, prv)
        else:
            end = e.p1
        return [start] + pts + [end]

    @staticmethod
    def _label_point(path, at):
        segs = [(a, b, math.dist(a, b)) for a, b in zip(path, path[1:])]
        total = sum(L for *_, L in segs) or 1
        target = total * (at + 1) / 2
        acc = 0
        for a, b, L in segs:
            if acc + L >= target and L > 0:
                t = (target - acc) / L
                return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            acc += L
        return path[-1]

    # --- SVG --------------------------------------------------------------
    def _lines(self, label):
        return label.split("\n") if label else []

    def _svg_text_block(self, out, lines, cx, cy, size, color, bold=False, align="middle", sub=None, left=None):
        """Bloc de texte centré verticalement sur cy."""
        lh = size * 1.3
        sub_lines = self._lines(sub) if sub else []
        sub_size = max(11, size - 3)
        sub_lh = sub_size * 1.3
        total = len(lines) * lh + (len(sub_lines) * sub_lh + (4 if sub_lines else 0))
        y = cy - total / 2
        anchor = "middle" if align == "middle" else "start"
        x = cx if align == "middle" else left
        weight = "600" if bold else "400"
        for ln in lines:
            y += lh
            out.append(
                f'<text x="{x:.1f}" y="{y - lh * 0.28:.1f}" font-family="{FONT}" font-size="{size}" '
                f'font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(ln)}</text>'
            )
        if sub_lines:
            y += 4
            for ln in sub_lines:
                y += sub_lh
                out.append(
                    f'<text x="{x:.1f}" y="{y - sub_lh * 0.28:.1f}" font-family="{FONT}" font-size="{sub_size}" '
                    f'fill="{MUTED}" text-anchor="{anchor}">{escape(ln)}</text>'
                )

    def _arrow(self, out, a, b, kind, color):
        if kind == "none":
            return
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        L, W = 11, 5.5
        p1 = (b[0] - L * math.cos(ang) + W * math.sin(ang), b[1] - L * math.sin(ang) - W * math.cos(ang))
        p2 = (b[0] - L * math.cos(ang) - W * math.sin(ang), b[1] - L * math.sin(ang) + W * math.cos(ang))
        if kind == "block":
            out.append(
                f'<path d="M{b[0]:.1f},{b[1]:.1f} L{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} Z" fill="{color}" stroke="{color}" stroke-width="1"/>'
            )
        else:
            out.append(
                f'<path d="M{p1[0]:.1f},{p1[1]:.1f} L{b[0]:.1f},{b[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f}" fill="none" stroke="{color}" stroke-width="1.6"/>'
            )

    def to_svg_body(self):
        out = [f'<rect x="0" y="0" width="{self.width}" height="{self.height}" fill="#ffffff"/>']
        if self.title:
            out.append(
                f'<text x="32" y="44" font-family="{FONT}" font-size="22" font-weight="700" fill="{INK}">{escape(self.title)}</text>'
            )
        # ordre : cadres, liens, boîtes, textes, pastilles
        order = {Frame: 0, Edge: 1, Box: 2, Text: 3, Badge: 4}
        for it in sorted(self.items, key=lambda i: order[type(i)]):
            if isinstance(it, Frame):
                fill, stroke, color, dashed = FRAMES[it.kind]
                da = ' stroke-dasharray="7 5"' if dashed else ""
                out.append(
                    f'<rect x="{it.x}" y="{it.y}" width="{it.w}" height="{it.h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"{da}/>'
                )
                out.append(
                    f'<text x="{it.x + 14}" y="{it.y + 24}" font-family="{FONT}" font-size="13" font-weight="600" '
                    f'fill="{color}" letter-spacing="0.4">{escape(it.label.upper())}</text>'
                )
            elif isinstance(it, Box):
                fill, stroke, color = PALETTE[it.kind]
                if it.shape == "cylinder":
                    ry = 9
                    x, y, w, h = it.x, it.y, it.w, it.h
                    out.append(
                        f'<path d="M{x},{y + ry} A{w / 2},{ry} 0 0 1 {x + w},{y + ry} L{x + w},{y + h - ry} '
                        f'A{w / 2},{ry} 0 0 1 {x},{y + h - ry} Z" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
                    )
                    out.append(
                        f'<path d="M{x},{y + ry} A{w / 2},{ry} 0 0 0 {x + w},{y + ry}" fill="none" stroke="{stroke}" stroke-width="1.6"/>'
                    )
                    cy = it.cy + ry / 2
                elif it.shape == "ellipse":
                    out.append(
                        f'<ellipse cx="{it.cx}" cy="{it.cy}" rx="{it.w / 2}" ry="{it.h / 2}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
                    )
                    cy = it.cy
                else:
                    rx = 10 if it.shape == "rounded" else 3
                    out.append(
                        f'<rect x="{it.x}" y="{it.y}" width="{it.w}" height="{it.h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
                    )
                    cy = it.cy
                self._svg_text_block(out, self._lines(it.label), it.cx, cy, it.size, color, bold=True, sub=it.sub)
            elif isinstance(it, Text):
                lines = self._lines(it.label)
                lh = it.size * 1.35
                anchor = {"left": "start", "center": "middle", "right": "end"}[it.align]
                x = {"left": it.x, "center": it.x + it.w / 2, "right": it.x + it.w}[it.align]
                style = ' font-style="italic"' if it.italic else ""
                weight = "600" if it.bold else "400"
                for i, ln in enumerate(lines):
                    out.append(
                        f'<text x="{x}" y="{it.y + it.size + i * lh:.1f}" font-family="{FONT}" font-size="{it.size}" '
                        f'font-weight="{weight}" fill="{it.color}" text-anchor="{anchor}"{style}>{escape(ln)}</text>'
                    )
            elif isinstance(it, Edge):
                p = self.path(it)
                da = ' stroke-dasharray="6 4"' if it.dashed else ""
                d = " ".join(("M" if i == 0 else "L") + f"{x:.1f},{y:.1f}" for i, (x, y) in enumerate(p))
                out.append(
                    f'<path d="{d}" fill="none" stroke="{it.color}" stroke-width="{it.width}" stroke-linejoin="round"{da}/>'
                )
                self._arrow(out, p[-2], p[-1], it.arrow, it.color)
                self._arrow(out, p[1], p[0], it.start_arrow, it.color)
                if it.label:
                    lx, ly = self._label_point(p, it.at)
                    lx += it.offset[0]
                    ly += it.offset[1]
                    lines = self._lines(it.label)
                    lh = it.size * 1.3
                    w = max(text_width(l, it.size) for l in lines) + 12
                    h = len(lines) * lh + 6
                    out.append(
                        f'<rect x="{lx - w / 2:.1f}" y="{ly - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="4" fill="#ffffff"/>'
                    )
                    self._svg_text_block(out, lines, lx, ly, it.size, MUTED)
            elif isinstance(it, Badge):
                out.append(f'<circle cx="{it.x}" cy="{it.y}" r="{it.r}" fill="#4f46e5"/>')
                out.append(
                    f'<text x="{it.x}" y="{it.y + 4.5}" font-family="{FONT}" font-size="13" font-weight="700" '
                    f'fill="#ffffff" text-anchor="middle">{escape(it.n)}</text>'
                )
        return "\n".join(out)

    # --- XML draw.io -------------------------------------------------------
    @staticmethod
    def _html(label, sub=None, sub_size=12):
        h = escape(label or "").replace("\n", "<br>")
        if sub:
            h = f"<b>{h}</b><br><font style=\"font-size:{sub_size}px\" color=\"{MUTED}\">{escape(sub).replace(chr(10), '<br>')}</font>"
        return h

    def to_mxfile(self):
        cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']

        def geo(x, y, w, h):
            return f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/>'

        def cell(id, value, style, inner, vertex=True, extra=""):
            kind = 'vertex="1"' if vertex else 'edge="1"'
            return f'<mxCell id="{id}" value="{escape(value, quote=True)}" style="{style}" {kind} parent="1"{extra}>{inner}</mxCell>'

        base = f"html=1;whiteSpace=wrap;fontFamily=Inter;"
        if self.title:
            cells.append(cell("titre", escape(self.title), base + f"text;fontSize=22;fontStyle=1;align=left;verticalAlign=middle;fontColor={INK};", geo(32, 22, self.width - 64, 30)))
        order = {Frame: 0, Edge: 1, Box: 2, Text: 3, Badge: 4}
        for it in sorted(self.items, key=lambda i: order[type(i)]):
            if isinstance(it, Frame):
                fill, stroke, color, dashed = FRAMES[it.kind]
                st = (base + f"rounded=1;arcSize=3;absoluteArcSize=1;fillColor={fill};strokeColor={stroke};strokeWidth=1.5;"
                      f"dashed={1 if dashed else 0};verticalAlign=top;align=left;spacingLeft=12;spacingTop=6;"
                      f"fontSize=13;fontStyle=1;fontColor={color};container=0;")
                cells.append(cell(it.id, escape(it.label.upper()), st, geo(it.x, it.y, it.w, it.h)))
            elif isinstance(it, Box):
                fill, stroke, color = PALETTE[it.kind]
                shape = {
                    "rounded": "rounded=1;arcSize=10;absoluteArcSize=1;",
                    "rect": "rounded=0;",
                    "cylinder": "shape=cylinder3;boundedLbl=1;size=9;",
                    "ellipse": "ellipse;",
                }[it.shape]
                st = base + shape + f"fillColor={fill};strokeColor={stroke};strokeWidth=1.6;fontColor={color};fontSize={it.size};" + ("" if it.sub else "fontStyle=1;")
                cells.append(cell(it.id, self._html(it.label, it.sub, max(11, it.size - 3)), st, geo(it.x, it.y, it.w, it.h)))
            elif isinstance(it, Text):
                fs = (1 if it.bold else 0) + (2 if it.italic else 0)
                st = base + f"text;fontSize={it.size};fontStyle={fs};align={it.align};verticalAlign=top;fontColor={it.color};spacing=0;"
                cells.append(cell(it.id, self._html(it.label), st, geo(it.x, it.y, it.w, it.h)))
            elif isinstance(it, Badge):
                st = base + f"ellipse;fillColor=#4f46e5;strokeColor=none;fontColor=#ffffff;fontSize=13;fontStyle=1;"
                cells.append(cell(it.id, escape(it.n), st, geo(it.x - it.r, it.y - it.r, 2 * it.r, 2 * it.r)))
            elif isinstance(it, Edge):
                p = self.path(it)
                st = (f"html=1;fontFamily=Inter;edgeStyle=none;rounded=0;endArrow={it.arrow};endFill={1 if it.arrow == 'block' else 0};"
                      f"startArrow={it.start_arrow};startFill={1 if it.start_arrow == 'block' else 0};"
                      f"strokeColor={it.color};strokeWidth={it.width};dashed={1 if it.dashed else 0};"
                      f"fontSize={it.size};fontColor={MUTED};labelBackgroundColor=#ffffff;")
                if it.exit:
                    st += f"exitX={it.exit[0]};exitY={it.exit[1]};exitDx=0;exitDy=0;"
                if it.entry:
                    st += f"entryX={it.entry[0]};entryY={it.entry[1]};entryDx=0;entryDy=0;"
                inner = f'<mxGeometry x="{it.at}" relative="1" as="geometry">'
                if it.src is None:
                    inner += f'<mxPoint x="{p[0][0]:.1f}" y="{p[0][1]:.1f}" as="sourcePoint"/>'
                if it.dst is None:
                    inner += f'<mxPoint x="{p[-1][0]:.1f}" y="{p[-1][1]:.1f}" as="targetPoint"/>'
                if it.points:
                    inner += '<Array as="points">' + "".join(f'<mxPoint x="{x}" y="{y}"/>' for x, y in it.points) + "</Array>"
                if it.offset != (0, 0):
                    inner += f'<mxPoint x="{it.offset[0]}" y="{it.offset[1]}" as="offset"/>'
                inner += "</mxGeometry>"
                extra = (f' source="{it.src}"' if it.src else "") + (f' target="{it.dst}"' if it.dst else "")
                cells.append(cell(it.id, self._html(it.label) if it.label else "", st, inner, vertex=False, extra=extra))
        model = (
            f'<mxGraphModel dx="{self.width}" dy="{self.height}" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
            f'arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.width}" pageHeight="{self.height}" math="0" shadow="0">'
            f"<root>{''.join(cells)}</root></mxGraphModel>"
        )
        return f'<mxfile host="app.diagrams.net" type="device"><diagram name="{escape(self.name, quote=True)}" id="d1">{model}</diagram></mxfile>'

    def save(self, path: str | Path):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        content = escape(self.to_mxfile(), quote=True)
        # Certains outils (image-size, utilisé par Docusaurus) ne lisent que le début du fichier :
        # ce commentaire leur donne les dimensions avant le long attribut `content`.
        svg = (
            f'<!-- Schéma draw.io, modifiable dans draw.io. Dimensions : '
            f'<svg width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}"> -->\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="{self.width}" height="{self.height}" '
            f'viewBox="0 0 {self.width} {self.height}" content="{content}">\n'
            f"{self.to_svg_body()}\n</svg>\n"
        )
        path.write_text(svg, encoding="utf-8")
        return path
