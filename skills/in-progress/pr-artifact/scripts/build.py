#!/usr/bin/env python3
"""Build a PR artifact page from its JSON spec (format: SPEC.md).

build.py SPEC [--clone DIR]                 write SPEC's .html next to it
build.py SPEC [--clone DIR] --move-to SHA   point the spec at a new commit, then build
build.py SPEC [--clone DIR] --public        write SPEC's .public.html, without the private review

Code excerpts are read at the spec's commit, from a local clone when given,
otherwise from GitHub through `gh`. The working tree is never touched.
"""
import argparse, datetime, html, json, pathlib, re, subprocess, sys
from urllib.parse import quote

sys.dont_write_bytecode = True  # keep the skill folder clean
import diagrams  # noqa: E402

UI = {
    'en': dict(prev='Previous', next='Next', nextcase='Next case', step='Step {k} of {n}', case='Case', before='Before',
               after='After this PR', arow='After', same='Before and after: the same', none='None', stop='See code stop {n}',
               lines='lines {a} to {b}', code='Code for stop {n}', at='at commit', cards='Top first', flow='In order',
               asof='This page describes commit {sha}, as of {date}. Later commits may differ.',
               new='new', changed='changed', removed='removed', arch='Pick a component to see its part in the change.',
               points='Points to review: {n}', private='Private: this section is left out of the published page.',
               verified='Checked', unverified='Not checked', where='Where', why='Why it matters',
               keys='Pick a case, then use Previous and Next. With a case or step number focused, the arrow keys move too.',
               links='If a link does not open from this preview, use the path and lines next to it.'),
    'pt': dict(prev='Anterior', next='Próximo', nextcase='Próximo caso', step='Passo {k} de {n}', case='Caso', before='Antes',
               after='Depois desta PR', arow='Depois', same='Antes e depois: igual', none='Nada', stop='Ver parada {n} do código',
               lines='linhas {a} a {b}', code='Código da parada {n}', at='no commit', cards='Do topo para a base', flow='Em ordem',
               asof='Esta página descreve o commit {sha}, em {date}. Commits seguintes podem mudar algo.',
               new='novo', changed='mudou', removed='removido', arch='Escolha um componente para ver o papel dele na mudança.',
               points='Pontos para revisar: {n}', private='Privado: esta seção fica fora da página publicada.',
               verified='Conferido', unverified='Não conferido', where='Onde', why='Por que importa',
               keys='Escolha um caso e use Anterior e Próximo. Com um caso ou número em foco, as setas também funcionam.',
               links='Se um link não abrir daqui, use o caminho e as linhas ao lado dele.'),
}
STATES = ('wait', 'load', 'ok', 'bad')
e = html.escape


def die(msg):
    sys.exit(f'error: {msg}')


def md(text):
    """Escape, then allow `code` and [text](https://...)."""
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', e(text))
    return re.sub(r'\[([^\]]+)\]\((https://[^)\s]+)\)', r'<a href="\2" target="_blank" rel="noopener">\1</a>', text)


def paragraphs(text):
    return text if isinstance(text, list) else [text]


class Source:
    def __init__(self, repo, clone):
        self.repo, self.clone, self.cache = repo, clone, {}

    def lines(self, sha, path):
        if (sha, path) not in self.cache:
            cmd = (['git', '-C', self.clone, 'show', f'{sha}:{path}'] if self.clone else
                   ['gh', 'api', f'repos/{self.repo}/contents/{quote(path)}?ref={sha}', '-H', 'Accept: application/vnd.github.raw'])
            r = subprocess.run(cmd, capture_output=True)
            if r.returncode:
                die(f'cannot read {path} at {sha[:9]}: {r.stderr.decode().strip()}')
            self.cache[sha, path] = r.stdout.decode().splitlines()
        return self.cache[sha, path]


def ranges(spec):
    for i, stop in enumerate(spec.get('tour', {}).get('stops', []), 1):
        yield f'stop {i}', stop
        for more in stop.get('more', []):
            yield f'stop {i}', more
    for i, point in enumerate(spec.get('review', {}).get('points', []), 1):
        if 'path' in point:
            yield f'point {i}', point


def move(spec, src, sha):
    """Shift every range whose text is unchanged; mark the others for a human or agent to redo."""
    changed = []
    for i, r in ranges(spec):
        old = src.lines(spec['commit'], r['path'])[r['from'] - 1:r['to']]
        try:
            new = src.lines(sha, r['path'])
        except SystemExit:
            new = []
        hits = [n for n in range(len(new) - len(old) + 1) if new[n:n + len(old)] == old]
        if not hits:
            r['redo'] = True
            changed.append(f"{i}: {r['path']} {r['from']}-{r['to']}")
            continue
        delta = min(hits, key=lambda n: abs(n - r['from'] + 1)) + 1 - r['from']
        r['from'] += delta
        r['to'] += delta
        if 'highlight' in r:
            r['highlight'] = [n + delta for n in r['highlight']]
    spec['commit'] = sha
    spec['date'] = datetime.date.today().isoformat()
    return changed


def check(spec, src):
    if not re.fullmatch(r'[0-9a-f]{40}', spec['commit']):
        die('commit must be the full 40-character SHA')
    for i, r in ranges(spec):
        if r.get('redo'):
            die(f"{i}: the code at {r['path']} changed. Set its new lines and remove \"redo\"")
        total = len(src.lines(spec['commit'], r['path']))
        if not 1 <= r['from'] <= r['to'] <= total:
            die(f"{i}: lines {r['from']}-{r['to']} are outside {r['path']} ({total} lines)")
        for n in r.get('highlight', []):
            if not r['from'] <= n <= r['to']:
                die(f'{i}: highlighted line {n} is outside the excerpt')
    stops = len(spec.get('tour', {}).get('stops', []))
    for i, p in enumerate(spec.get('review', {}).get('points', []), 1):
        if not p.get('title') or not p.get('text') or not (p.get('path') or p.get('where')):
            die(f'point {i}: give "title", "text", and "path" with lines or "where"')
        if len(' '.join(paragraphs(p['text'])).split()) < 50:
            die(f'point {i}: "text" is too short. Explain the context and the concern in one or two paragraphs')
    arch = spec.get('architecture')
    if arch:
        ids = [n['id'] for n in arch['nodes']]
        if len(set(ids)) != len(ids) or not all(re.fullmatch(r'[a-z][a-z0-9-]*', x) for x in ids):
            die('architecture: node ids must be unique, lowercase letters, digits and hyphens')
    for name, items in (('architecture', (arch or {}).get('nodes', []) + (arch or {}).get('edges', [])),
                        ('sequence', [m for q in spec.get('sequences', []) for m in q['participants'] + q['messages']])):
        for x in items:
            if x.get('change') and x['change'] not in diagrams.KINDS:
                die(f'{name}: change must be one of {", ".join(diagrams.KINDS)}')
            if x.get('stop') and not 1 <= x['stop'] <= stops:
                die(f'{name}: there is no code stop {x["stop"]}')
    for q in spec.get('sequences', []):
        if not q.get('evidence'):
            die(f'sequence "{q["title"]}": "evidence" is missing')
        if q.get('stop') and not 1 <= q['stop'] <= stops:
            die(f'sequence "{q["title"]}": there is no code stop {q["stop"]}')
    sim = spec.get('simulator')
    if not sim:
        return
    ids = [c['id'] for c in sim['cases']]
    if len(set(ids)) != len(ids) or not all(re.fullmatch(r'[a-z][a-z0-9-]*', x) for x in ids):
        die('case ids must be unique, lowercase letters, digits and hyphens')
    if sim.get('start', ids[0]) not in ids:
        die('simulator.start is not a case id')
    for c in sim['cases']:
        if not 0 <= c.get('group', 0) < len(sim.get('groups', [''])):
            die(f"case {c['id']}: no such group")
        for k, s in enumerate(c['steps'], 1):
            where = f"case {c['id']}, step {k}"
            if ('same' in s) == ('before' in s and 'after' in s):
                die(f'{where}: give either "same", or both "before" and "after"')
            if not s.get('evidence'):
                die(f'{where}: "evidence" is missing')
            if s.get('stop') and not 1 <= s['stop'] <= stops:
                die(f'{where}: there is no code stop {s["stop"]}')
            for side in ('same', 'before', 'after'):
                for card in s.get(side, {}).get('cards', []):
                    if card.get('state') and card['state'] not in STATES:
                        die(f'{where}: state must be one of {", ".join(STATES)}')


class Page:
    def __init__(self, spec, src):
        self.s, self.src = spec, src
        self.t = UI[spec.get('lang', 'en')]
        self.url = f"https://github.com/{spec['repo']}"

    def panel(self, p, label, cls, layout):
        cards = ''
        for card in p.get('cards', []):
            state = card.get('state')
            sub = f'<span>{md(card["sub"])}</span>' if card.get('sub') else ''
            badge = f'<span class="ontop">{e(card["badge"])}</span>' if card.get('badge') else ''
            cards += (f'<li class="card {"main " + state if state else "page"}"><span class="ico" aria-hidden="true"></span>'
                      f'<span class="ct"><b>{md(card["name"])}</b>{sub}</span>{badge}</li>')
        if cards:
            cards = f'<ol class="{layout}" aria-label="{self.t["cards" if layout == "stack" else "flow"]}">{cards}</ol>'
        facts = ''
        for name, value in p.get('facts', {}).items():
            if isinstance(value, list) and value:
                value = '<ul class="calls">' + ''.join(f'<li>{md(v)}</li>' for v in value) + '</ul>'
            else:
                value = md(value or self.t['none'])
            facts += f'<div><dt>{md(name)}</dt><dd>{value}</dd></div>'
        flag = f'<span class="flag">{e(p["flag"])}</span>' if p.get('flag') else ''
        note = f'<p class="note">{md(p["note"])}</p>' if p.get('note') else ''
        return f'<section class="side {cls}"><h5>{label}{flag}</h5>{cards}<dl>{facts}</dl>{note}</section>'

    def jump(self, target, text):
        # A plain #anchor link blanks the page inside GitHub's sandbox.
        return (f'<button type="button" class="jump" onclick="var s=document.getElementById(&#39;{target}&#39;);'
                f's.scrollIntoView();s.focus({{preventScroll:true}})">{text}</button>')

    def stop(self, item):
        n = item.get('stop')
        return ' ' + self.jump(f'stop-{n}', self.t['stop'].format(n=n)) if n else ''

    def excerpt(self, r, label):
        src = self.src.lines(self.s['commit'], r['path'])[r['from'] - 1:r['to']]
        indent = min((len(l) - len(l.lstrip()) for l in src if l.strip()), default=0)
        code = ''.join(f'<span class="ln{" hl" if n in r.get("highlight", []) else ""}"><i>{n}</i>{e(l[indent:]) or " "}\n</span>' for n, l in enumerate(src, r['from']))
        return f'<pre tabindex="0" role="region" aria-label="{label}"><code>{code}</code></pre>'

    def links(self, ranges_):
        return '<ul class="links">' + ''.join(
            f'<li><a href="{self.url}/blob/{self.s["commit"]}/{quote(r["path"])}#L{r["from"]}-L{r["to"]}" target="_blank" rel="noopener">'
            f'{e(r["path"].split("/")[-1])}, {self.t["lines"].format(a=r["from"], b=r["to"])}</a><span class="path">{e(r["path"])}</span></li>'
            for r in ranges_) + '</ul>'

    def architecture(self):
        a, t = self.s['architecture'], self.t
        nodes = a['nodes']
        try:
            w, h, pos, svg = diagrams.map_layout(nodes, a.get('edges', []))
        except diagrams.DiagramError as err:
            die(f'architecture: {err}')
        start = a.get('start', nodes[0]['id'])
        radios = boxes = panels = css = ''
        for i, n in enumerate(nodes, 1):
            nid, change = n['id'], n.get('change', '')
            tag = f'<span class="tag">{t[change]}</span>' if change else ''
            x, y = pos[nid]
            radios += f'<input class="vh ar{i}" type="radio" name="arch" id="ar-{nid}" aria-label="{e(diagrams.plain(n["name"]))}"{" checked" if nid == start else ""}>'
            boxes += (f'<label class="node nd{i} {change}" for="ar-{nid}" style="left:{x}px;top:{y}px;width:{diagrams.W}px;height:{diagrams.H}px">'
                      f'<b>{md(n["name"])}</b><span>{md(n.get("sub", ""))}</span>{tag}</label>')
            panels += f'<div class="info in{i}"><h3>{md(n["name"])}{tag}</h3><p>{md(n["text"])}{self.stop(n)}</p></div>'
        return (f'<section><h2>{e(a["title"])}</h2><p class="help">{t["arch"]} {md(a.get("help", ""))}</p><div class="sim arch">{radios}'
                f'<div class="scroll"><div class="map" style="width:{w:.0f}px;height:{h:.0f}px"><svg class="dia" aria-hidden="true" width="{w:.0f}" height="{h:.0f}">{svg}</svg>{boxes}</div></div>{panels}</div></section>')

    def sequences(self):
        o = ''
        for q in self.s['sequences']:
            try:
                svg = diagrams.sequence(q, self.t)
            except diagrams.DiagramError as err:
                die(f'sequence "{q["title"]}": {err}')
            o += (f'<section><h2>{e(q["title"])}</h2><p class="help">{md(q.get("text", ""))}</p>'
                  f'<div class="sim"><div class="scroll" tabindex="0" role="region" aria-label="{e(q["title"])}">{svg}</div><p class="ev">{md(q["evidence"])}{self.stop(q)}</p></div></section>')
        return o

    def review(self):
        v, t, o = self.s['review'], self.t, ''
        for i, p in enumerate(v['points'], 1):
            kind = f'<span class="flag">{e(p["kind"])}</span>' if p.get('kind') else ''
            text = ''.join(f'<p>{md(x)}</p>' for x in paragraphs(p['text']))
            text += f'<p>{self.stop(p)}</p>' if p.get('stop') else ''
            why = f'<p><b>{t["why"]}:</b> {md(p["why"])}</p>' if p.get('why') else ''
            if 'path' in p:
                where = self.excerpt(p, f'P{i}') + self.links([p])
            else:
                where = f'<p><b>{t["where"]}:</b> {md(p["where"])}</p>'
            o += f'<li class="point"><h3><span class="num">P{i}</span> {md(p["title"])}{kind}</h3>{text}{why}{where}</li>'
        lists = ''
        for key in ('verified', 'unverified'):
            if v.get(key):
                lists += f'<div class="side {"after" if key == "verified" else "before"}"><h5>{t[key]}</h5><ul class="ticks">' + ''.join(f'<li>{md(x)}</li>' for x in v[key]) + '</ul></div>'
        return (f'<section id="review" class="stop" tabindex="-1"><h2>{e(v["title"])}</h2><p class="help">{t["private"]}</p><p class="lead">{md(v.get("lead", ""))}</p>'
                f'<ol class="points">{o}</ol><div class="sides">{lists}</div></section>')

    def simulator(self):
        sim, t, o = self.s['simulator'], self.t, []
        cases, layout = sim['cases'], sim.get('layout', 'stack')
        start = sim.get('start', cases[0]['id'])
        for i, c in enumerate(cases, 1):
            o.append(f'<input class="vh sc sc{i}" type="radio" name="sc" id="sc-{c["id"]}" aria-label="{t["case"]}: {e(c["name"])}"{" checked" if c["id"] == start else ""}>')
        o.append('<div class="picker">')
        for g, name in enumerate(sim.get('groups', [''])):
            pills = ''.join(f'<label class="pl{i}" for="sc-{c["id"]}">{e(c["name"])}</label>' for i, c in enumerate(cases, 1) if c.get('group', 0) == g)
            o.append((f'<div><p class="gt">{e(name)}</p>' if name else '<div>') + f'<div class="pills">{pills}</div></div>')
        o.append('</div>')
        for i, c in enumerate(cases, 1):
            n, cid = len(c['steps']), c['id']
            o.append(f'<section class="scn scn{i}" aria-labelledby="h-{cid}"><h3 id="h-{cid}">{e(c["name"])}</h3><p class="intro">{md(c.get("intro", ""))}</p><div class="run">')
            for k, s in enumerate(c['steps'], 1):
                o.append(f'<input class="vh r{k}" type="radio" name="st-{cid}" id="{cid}-{k}" aria-label="{t["step"].format(k=k, n=n)}: {e(s["title"])}"{" checked" if k == 1 else ""}>')
            o.append('<div class="bar"><div class="dots">' + ''.join(f'<label class="d{k}" for="{cid}-{k}">{k}</label>' for k in range(1, n + 1)) + '</div>')
            for k in range(1, n + 1):
                back = f'<label class="btn" for="{cid}-{k - 1}">{t["prev"]}</label>' if k > 1 else f'<span class="btn off">{t["prev"]}</span>'
                if k < n:
                    fwd = f'<label class="btn go" for="{cid}-{k + 1}">{t["next"]}</label>'
                elif i < len(cases):
                    fwd = f'<label class="btn go" for="sc-{cases[i]["id"]}">{t["nextcase"]}</label>'
                else:
                    fwd = f'<span class="btn off">{t["next"]}</span>'
                o.append(f'<div class="nav n{k}">{back}{fwd}</div>')
            o.append('</div>')
            for k, s in enumerate(c['steps'], 1):
                if 'same' in s:
                    body = f'<div class="sides one">{self.panel(s["same"], t["same"], "same", layout)}</div>'
                else:
                    body = f'<div class="sides">{self.panel(s["before"], t["before"], "before", layout)}{self.panel(s["after"], t["after"], "after", layout)}</div>'
                jump = self.stop(s)
                o.append(f'<div class="step p{k}"><h4><span>{t["step"].format(k=k, n=n)}</span> {md(s["title"])}</h4><p class="cap">{md(s.get("text", ""))}</p>{body}<p class="ev">{md(s["evidence"])}{jump}</p></div>')
            o.append('</div></section>')
        help_ = f'{t["keys"]} {md(sim.get("help", ""))}'
        return f'<section><h2>{e(sim["title"])}</h2><p class="help">{help_}</p><div class="sim">' + '\n'.join(o) + '</div></section>'

    def tour(self):
        o, tour = [], self.s['tour']
        for i, s in enumerate(tour['stops'], 1):
            o.append(f'<li id="stop-{i}" class="stop" tabindex="-1"><h3><span class="num">{i}</span>{md(s["title"])}</h3><p>{md(s["text"])}</p>'
                     f'{self.excerpt(s, self.t["code"].format(n=i))}{self.links([s] + s.get("more", []))}</li>')
        return f'<section><h2>{e(tour["title"])}</h2><p class="help">{md(tour.get("help", ""))} {self.t["links"]}</p><ol class="tour">' + '\n'.join(o) + '</ol></section>'

    def contrast(self):
        rows = ''
        for key, label in (('before', self.t['before']), ('after', self.t['arow'])):
            items = ''
            for x in self.s['contrast'][key]:
                x = x if isinstance(x, dict) else {'text': x}
                small = f'<small>{md(x["small"])}</small>' if x.get('small') else ''
                items += f'<li{" class=gate" if x.get("key") else ""}>{md(x["text"])}{small}</li>'
            rows += f'<div class="row {key}"><b>{label}</b><ol>{items}</ol></div>'
        return f'<div class="rule">{rows}</div>'

    def css(self):
        base = (pathlib.Path(__file__).parent / 'style.css').read_text()
        nodes = range(1, len(self.s.get('architecture', {}).get('nodes', [])) + 1)
        if nodes:
            base += (','.join(f'.ar{i}:checked~.in{i}' for i in nodes) + '{display:block}\n'
                     + ','.join(f'.ar{i}:checked~.scroll .nd{i}' for i in nodes) + '{background:var(--sel);box-shadow:0 0 0 2px var(--link)}\n'
                     + ','.join(f'.ar{i}:focus-visible~.scroll .nd{i}' for i in nodes) + '{outline:3px solid var(--focus);outline-offset:3px}\n')
        cases = self.s.get('simulator', {}).get('cases', [])
        if not cases:
            return base
        N, M = range(1, len(cases) + 1), range(1, max(len(c['steps']) for c in cases) + 1)
        on = '{background:var(--sel);border-color:var(--link);box-shadow:inset 0 0 0 1px var(--link);font-weight:600}\n'
        j = ','.join
        return (base + j(f'.sc{i}:checked~.scn{i}' for i in N) + '{display:block}\n' + j(f'.sc{i}:checked~.picker .pl{i}' for i in N) + on
                + j([f'.sc{i}:focus-visible~.picker .pl{i}' for i in N] + [f'.r{k}:focus-visible~.bar .d{k}' for k in M]) + '{outline:3px solid var(--focus);outline-offset:2px}\n'
                + j(f'.r{k}:checked~.p{k}' for k in M) + '{display:block}\n' + j(f'.r{k}:checked~.bar .n{k}' for k in M) + '{display:flex}\n'
                + j(f'.r{k}:checked~.bar .d{k}' for k in M) + on)

    def render(self):
        s, t = self.s, self.t
        close = s.get('closing', {})
        closing = (f'<h2>{e(close["title"])}</h2>' if close else '') + ''.join(f'<p>{md(p)}</p>' for p in close.get('text', []))
        sections = '\n'.join(getattr(self, k)() for k in ('architecture', 'simulator', 'sequences', 'tour', 'review') if s.get(k))
        points = ' · ' + self.jump('review', t['points'].format(n=len(s['review']['points']))) if s.get('review') else ''
        asof = t['asof'].format(sha=f'<code class="sha">{s["commit"]}</code>', date=s['date'])
        return f'''<!DOCTYPE html>
<html lang="{'pt-BR' if s.get('lang') == 'pt' else 'en'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark">
<title>{e(s['title'])}</title>
<style>
{self.css()}</style>
</head>
<body>
<main>
<header>
<p class="kicker"><a href="{self.url}/pull/{s['pr']}" target="_blank" rel="noopener">{e(s['repo'].split('/')[1])} PR {s['pr']}</a> {t['at']} <code>{s['commit'][:9]}</code>{points}</p>
<h1>{md(s['title'])}</h1>
<p class="lead">{md(s['lead'])}</p>
{self.contrast() if s.get('contrast') else ''}
</header>
{sections}
<section class="open">{closing}
<p class="help">{asof}</p></section>
</main>
</body>
</html>
'''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec', type=pathlib.Path)
    ap.add_argument('--clone', help='local clone that has the commit')
    ap.add_argument('--move-to', metavar='SHA', help='full SHA of the new PR head')
    ap.add_argument('--public', action='store_true', help='build the page to publish, without the review section')
    a = ap.parse_args()
    spec = json.loads(a.spec.read_text())
    spec.setdefault('date', datetime.date.today().isoformat())
    src = Source(spec['repo'], a.clone)
    if a.move_to:
        if not re.fullmatch(r'[0-9a-f]{40}', a.move_to):
            die('--move-to needs the full 40-character SHA')
        changed = move(spec, src, a.move_to)
        a.spec.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
        if changed:
            die('the code changed at these ranges, marked "redo" in the spec:\n  ' + '\n  '.join(changed))
    if a.public:
        spec.pop('review', None)
    check(spec, src)
    out = a.spec.with_name(a.spec.stem + ('.public.html' if a.public else '.html'))
    out.write_text(Page(spec, src).render())
    print(f'{out} ({out.stat().st_size} bytes)')


if __name__ == '__main__':
    main()
