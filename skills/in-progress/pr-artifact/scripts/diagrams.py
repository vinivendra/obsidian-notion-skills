"""SVG and HTML for the architecture map and the sequence diagrams.

Drawn at build time, because GitHub blocks <script> inside artifacts. Arrowheads are
plain polygons and colours are classes in style.css.
"""
import html
import textwrap

e = html.escape
W, H, GX, GY, PAD = 164, 66, 136, 74, 14   # map: node size, gaps, margin
COL, CHAR = 190, 6.9                        # sequence: column width; px per character at 12.5px
KINDS = ('new', 'changed', 'removed')


class DiagramError(Exception):
    pass


def plain(text):
    return text.replace('`', '')


def head(x, y, dx, dy, cls):
    """Arrowhead with its tip at x, y, pointing along dx, dy."""
    n = (dx * dx + dy * dy) ** .5 or 1
    dx, dy = dx / n, dy / n
    bx, by = x - 9 * dx, y - 9 * dy
    return f'<polygon class="tip {cls}" points="{x:.1f},{y:.1f} {bx - 4.5 * dy:.1f},{by + 4.5 * dx:.1f} {bx + 4.5 * dy:.1f},{by - 4.5 * dx:.1f}"/>'


def hit(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def map_layout(nodes, edges):
    """Return (width, height, positions, svg). Raises DiagramError when something would overlap."""
    pos, cells = {}, {}
    for n in nodes:
        cell = (n['col'], n['row'])
        if cell in cells:
            raise DiagramError(f"{n['id']} and {cells[cell]} are in the same cell")
        cells[cell] = n['id']
        pos[n['id']] = (PAD + (n['col'] - 1) * (W + GX), PAD + (n['row'] - 1) * (H + GY))
    boxes = {k: (x, y, x + W, y + H) for k, (x, y) in pos.items()}
    svg, labels, pairs = '', [], set()
    for ed in edges:
        a, b = ed['from'], ed['to']
        name = f'{a} -> {b}'
        if a not in pos or b not in pos or a == b:
            raise DiagramError(f'edge {name}: unknown or repeated node')
        if frozenset((a, b)) in pairs:
            raise DiagramError(f'edge {name}: this pair is already linked; use one edge, with "both" if it goes both ways')
        pairs.add(frozenset((a, b)))
        (ax, ay), (bx, by) = pos[a], pos[b]
        if ay == by:
            s = 1 if bx > ax else -1
            p0 = (ax + (W if s > 0 else 0), ay + H / 2)
            p3 = (bx + (0 if s > 0 else W), by + H / 2)
            mid = (p0[0] + p3[0]) / 2
            p1, p2 = (mid, p0[1]), (mid, p3[1])
        else:
            s = 1 if by > ay else -1
            p0 = (ax + W / 2, ay + (H if s > 0 else 0))
            p3 = (bx + W / 2, by + (0 if s > 0 else H))
            mid = (p0[1] + p3[1]) / 2
            p1, p2 = (p0[0], mid), (p3[0], mid)
        at = lambda t: tuple((1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * p1[i] + 3 * (1 - t) * t * t * p2[i] + t ** 3 * p3[i] for i in (0, 1))
        for k in range(1, 40):
            x, y = at(k / 40)
            for other, box in boxes.items():
                if other not in (a, b) and hit((x - 3, y - 3, x + 3, y + 3), box):
                    raise DiagramError(f'edge {name} runs over {other}: move one of them to another cell')
        cls = ed.get('change', '')
        svg += f'<path class="edge {cls}" d="M{p0[0]:.0f},{p0[1]:.0f} C{p1[0]:.0f},{p1[1]:.0f} {p2[0]:.0f},{p2[1]:.0f} {p3[0]:.0f},{p3[1]:.0f}"/>'
        svg += head(*p3, p3[0] - p2[0], p3[1] - p2[1], cls)
        if ed.get('both'):
            svg += head(*p0, p0[0] - p1[0], p0[1] - p1[1], cls)
        if ed.get('label'):
            lines = textwrap.wrap(plain(ed['label']), 17)
            w, h = max(map(len, lines)) * CHAR + 6, 15 * len(lines) + 2
            for t in (.5, .4, .6, .3, .7):
                x, y = at(t)
                box = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
                if min(box[0], box[1]) >= 0 and not any(hit(box, o) for o in list(boxes.values()) + [l[0] for l in labels]):
                    break
            else:
                raise DiagramError(f'edge {name}: its label does not fit; shorten it or move a node')
            labels.append((box, lines, cls))
    for (x0, y0, x1, y1), lines, cls in labels:
        svg += f'<rect class="lbg" x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" rx="3"/>'
        for i, line in enumerate(lines):
            svg += f'<text class="lbl {cls}" x="{(x0 + x1) / 2:.1f}" y="{y0 + 13 + 15 * i:.1f}" text-anchor="middle">{e(line)}</text>'
    width = max(max(b[2] for b in boxes.values()), max((l[0][2] for l in labels), default=0)) + PAD
    height = max(b[3] for b in boxes.values()) + PAD
    return width, height, pos, svg


def sequence(seq, words):
    """One sequence diagram. `words` holds the translated names of the change kinds."""
    people = seq['participants']
    ids = [p['id'] for p in people]
    if len(set(ids)) != len(ids):
        raise DiagramError('participant ids repeat')
    x = {k: PAD + COL / 2 + i * COL for i, k in enumerate(ids)}
    top, y, body, alt, n = 44, 44 + 16, '', [], 0
    right = PAD * 2 + COL * len(ids)
    for m in seq['messages']:
        if 'divider' in m:
            y += 30
            text = plain(m['divider'])
            w = len(text) * CHAR + 16
            c = (PAD * 2 + COL * len(ids)) / 2
            body += (f'<line class="div" x1="{PAD}" x2="{PAD + COL * len(ids)}" y1="{y}" y2="{y}"/><rect class="lbg" x="{c - w / 2:.1f}" y="{y - 10}" width="{w:.1f}" height="20"/>'
                     f'<text class="divt" x="{c:.1f}" y="{y + 4}" text-anchor="middle">{e(text)}</text>')
            alt.append(text)
            y += 8
            continue
        for end in ('from', 'to'):
            if m[end] not in x:
                raise DiagramError(f'message "{m["text"]}": unknown participant {m[end]}')
        n += 1
        cls = m.get('change', '')
        mark = f' ({words[cls]})' if cls else ''
        text = f'{n}. {plain(m["text"])}{mark}'
        a, b = x[m['from']], x[m['to']]
        kind = 'reply' if m.get('reply') else ''
        room = COL - 34 if a == b else abs(a - b) - 14
        lines = textwrap.wrap(text, max(12, int(room / CHAR)))
        y += 14 + 15 * len(lines)
        if a == b:
            for i, line in enumerate(lines):
                body += f'<text class="lbl {cls}" x="{a + 30}" y="{y - 15 * (len(lines) - 1 - i) + 4}">{e(line)}</text>'
            body += f'<path class="edge {cls} {kind}" d="M{a},{y - 10} h20 v20 h-14"/>' + head(a, y + 10, -1, 0, cls)
            right = max(right, a + 30 + max(map(len, lines)) * CHAR + PAD)
            y += 14
        else:
            s = 1 if b > a else -1
            for i, line in enumerate(lines):
                body += f'<text class="lbl {cls}" x="{(a + b) / 2}" y="{y - 7 - 15 * (len(lines) - 1 - i)}" text-anchor="middle">{e(line)}</text>'
            body += f'<line class="edge {cls} {kind}" x1="{a}" x2="{b - 8 * s}" y1="{y}" y2="{y}"/>' + head(b, y, s, 0, cls)
        name = {p['id']: plain(p['name']) for p in people}
        alt.append(f'{text}: {name[m["from"]]} → {name[m["to"]]}')
    height = y + 26
    heads = ''
    for p in people:
        cx, cls = x[p['id']], p.get('change', '')
        lines = textwrap.wrap(plain(p['name']) + (f' ({words[cls]})' if cls else ''), 22)
        if len(lines) > 2:
            raise DiagramError(f'participant name too long: {p["name"]}')
        heads += f'<line class="life" x1="{cx}" x2="{cx}" y1="{top}" y2="{height}"/><rect class="who {cls}" x="{cx - COL / 2 + 8}" y="4" width="{COL - 16}" height="40" rx="6"/>'
        for i, line in enumerate(lines):
            heads += f'<text class="whot" x="{cx}" y="{(29 if len(lines) == 1 else 21) + 15 * i}" text-anchor="middle">{e(line)}</text>'
    label = e('; '.join(alt), quote=True)
    return f'<svg class="dia" role="img" aria-label="{label}" width="{right:.0f}" height="{height}" viewBox="0 0 {right:.0f} {height}">{heads}{body}</svg>'
