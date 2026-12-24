"""Syntax colouring for the listings: q and Python, in the spans the series uses (k keyword, z name, y symbol, d number, c comment, s string)."""
import re, html
QK = set('''abs aj aj0 all and any asc asof avg avgs ceiling cols count cos cross cut deltas desc dev differ distinct div do each
enlist except exec exit exp fby fills first flip floor from get if in inter iasc idesc insert key keys last like lj log lower
max maxs mcount md5 mdev med meta min mins mmax mmin mod msum neg next not null or over parse peach pj prd prds prev prior rand
raze ratios reverse rotate scan select set sdev show signum sin sqrt ssr string sublist sum sums sv svar system tables til trim
type ungroup union update upsert value var view views vs wavg where while within wsum xasc xbar xcol xdesc xexp xgroup xkey
xlog xprev xrank by delete'''.split())
PK = set('def return for in if else elif import from as while not and or is None True False lambda try except raise with global print'.split())
def esc(x): return html.escape(x, quote=True)
QTOK = re.compile(r'(?P<s>"(?:[^"\\]|\\.)*")|(?P<y>`[A-Za-z0-9_.:/]*)|(?P<z>(?<![A-Za-z0-9_])\.[a-zA-Z][A-Za-z0-9_]*(?:\.[A-Za-z0-9_]+)*)'
                  r'|(?P<d>(?<![A-Za-z0-9_.])-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?[bfjhien]?(?![A-Za-z0-9_])|0[nNwW][fj]?)|(?P<w>[A-Za-z_][A-Za-z0-9_]*)')
def qline(l):
    m = re.search(r'(^|\s)/(\s|$)', l)                      # a comment starts with a slash after whitespace or at the start
    code, com = (l[:m.start()], l[m.start():]) if m else (l, '')
    if code.strip() == '' and com: return f'<span class="c">{esc(l)}</span>'
    o = []; i = 0
    for t in QTOK.finditer(code):
        o.append(esc(code[i:t.start()])); k = t.lastgroup; v = t.group()
        if k == 'w': o.append(f'<span class="k">{v}</span>' if v in QK else esc(v))
        else: o.append(f'<span class="{k}">{esc(v)}</span>')
        i = t.end()
    o.append(esc(code[i:]))
    if com: o.append(f'<span class="c">{esc(com)}</span>')
    return ''.join(o)
def q(src): return '\n'.join(qline(l) for l in src.rstrip('\n').split('\n'))
PTOK = re.compile(r'(?P<c>#.*$)|(?P<s>"""[\s\S]*?"""|\'(?:[^\'\\]|\\.)*\'|"(?:[^"\\]|\\.)*")|(?P<d>(?<![A-Za-z0-9_])\d+\.?\d*(?:e-?\d+)?)|(?P<w>[A-Za-z_][A-Za-z0-9_]*)', re.M)
def py(src):
    o = []; i = 0
    for t in PTOK.finditer(src):
        o.append(esc(src[i:t.start()])); k = t.lastgroup; v = t.group()
        if k == 'w': o.append(f'<span class="k">{v}</span>' if v in PK else esc(v))
        else: o.append(f'<span class="{k}">{esc(v)}</span>')
        i = t.end()
    o.append(esc(src[i:])); return ''.join(o)
def sh(src): return esc(src)
