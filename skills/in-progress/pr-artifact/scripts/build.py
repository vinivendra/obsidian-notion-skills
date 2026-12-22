#!/usr/bin/env python3
"""Build a PR artifact page from its JSON spec (format: SPEC.md).

build.py SPEC [--clone DIR]                 write SPEC's .html next to it
build.py SPEC [--clone DIR] --move-to SHA   point the spec at a new commit, then build

Code excerpts are read at the spec's commit, from a local clone when given,
otherwise from GitHub through `gh`. The working tree is never touched.
"""
import argparse, datetime, html, json, pathlib, re, subprocess, sys
from urllib.parse import quote

UI = {
    'en': dict(prev='Previous', next='Next', nextcase='Next case', step='Step {k} of {n}', case='Case', before='Before',
               after='After this PR', arow='After', same='Before and after: the same', none='None', stop='See code stop {n}',
               lines='lines {a} to {b}', code='Code for stop {n}', at='at commit', cards='Top first', flow='In order',
               asof='This page describes commit {sha}, as of {date}. Later commits may differ.',
               keys='Pick a case, then use Previous and Next. With a case or step number focused, the arrow keys move too.',
               links='If a link does not open from this preview, use the path and lines next to it.'),
    'pt': dict(prev='Anterior', next='Próximo', nextcase='Próximo caso', step='Passo {k} de {n}', case='Caso', before='Antes',
               after='Depois desta PR', arow='Depois', same='Antes e depois: igual', none='Nada', stop='Ver parada {n} do código',
               lines='linhas {a} a {b}', code='Código da parada {n}', at='no commit', cards='Do topo para a base', flow='Em ordem',
               asof='Esta página descreve o commit {sha}, em {date}. Commits seguintes podem mudar algo.',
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
    for i, stop in enumerate(spec['tour']['stops'], 1):
        yield i, stop
        for more in stop.get('more', []):
            yield i, more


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
            changed.append(f"stop {i}: {r['path']} {r['from']}-{r['to']}")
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
            die(f"stop {i}: the code at {r['path']} changed. Set its new lines and remove \"redo\"")
        total = len(src.lines(spec['commit'], r['path']))
        if not 1 <= r['from'] <= r['to'] <= total:
            die(f"stop {i}: lines {r['from']}-{r['to']} are outside {r['path']} ({total} lines)")
        for n in r.get('highlight', []):
            if not r['from'] <= n <= r['to']:
                die(f'stop {i}: highlighted line {n} is outside the excerpt')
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
            if s.get('stop') and not 1 <= s['stop'] <= len(spec['tour']['stops']):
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
                jump = ''
                if s.get('stop'):
                    # A plain #anchor link blanks the page inside GitHub's sandbox.
                    jump = (f' <button type="button" class="jump" onclick="var s=document.getElementById(&#39;stop-{s["stop"]}&#39;);'
                            f's.scrollIntoView();s.focus({{preventScroll:true}})">{t["stop"].format(n=s["stop"])}</button>')
                o.append(f'<div class="step p{k}"><h4><span>{t["step"].format(k=k, n=n)}</span> {md(s["title"])}</h4><p class="cap">{md(s.get("text", ""))}</p>{body}<p class="ev">{md(s["evidence"])}{jump}</p></div>')
            o.append('</div></section>')
        help_ = f'{t["keys"]} {md(sim.get("help", ""))}'
        return f'<section><h2>{e(sim["title"])}</h2><p class="help">{help_}</p><div class="sim">' + '\n'.join(o) + '</div></section>'

    def tour(self):
        o, sha, tour = [], self.s['commit'], self.s['tour']
        for i, s in enumerate(tour['stops'], 1):
            src = self.src.lines(sha, s['path'])[s['from'] - 1:s['to']]
            indent = min((len(l) - len(l.lstrip()) for l in src if l.strip()), default=0)
            code = ''.join(f'<span class="ln{" hl" if n in s.get("highlight", []) else ""}"><i>{n}</i>{e(l[indent:]) or " "}\n</span>' for n, l in enumerate(src, s['from']))
            links = ''.join(
                f'<li><a href="{self.url}/blob/{sha}/{quote(r["path"])}#L{r["from"]}-L{r["to"]}" target="_blank" rel="noopener">'
                f'{e(r["path"].split("/")[-1])}, {self.t["lines"].format(a=r["from"], b=r["to"])}</a><span class="path">{e(r["path"])}</span></li>'
                for r in [s] + s.get('more', []))
            o.append(f'<li id="stop-{i}" class="stop" tabindex="-1"><h3><span class="num">{i}</span>{md(s["title"])}</h3><p>{md(s["text"])}</p>'
                     f'<pre tabindex="0" role="region" aria-label="{self.t["code"].format(n=i)}"><code>{code}</code></pre><ul class="links">{links}</ul></li>')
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
        closing = ''.join(f'<p>{md(p)}</p>' for p in s['closing']['text'])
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
<p class="kicker"><a href="{self.url}/pull/{s['pr']}" target="_blank" rel="noopener">{e(s['repo'].split('/')[1])} PR {s['pr']}</a> {t['at']} <code>{s['commit'][:9]}</code></p>
<h1>{md(s['title'])}</h1>
<p class="lead">{md(s['lead'])}</p>
{self.contrast() if s.get('contrast') else ''}
</header>
{self.simulator() if s.get('simulator') else ''}
{self.tour()}
<section class="open"><h2>{e(s['closing']['title'])}</h2>{closing}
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
    check(spec, src)
    out = a.spec.with_suffix('.html')
    out.write_text(Page(spec, src).render())
    print(f'{out} ({out.stat().st_size} bytes)')


if __name__ == '__main__':
    main()
