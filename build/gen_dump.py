"""Writes dump.q from res.json, so every expected value is the mirror's, copied by machine."""
import json
R = json.load(open('res.json'))['R']
def q(v):
    if isinstance(v, bool): return '1b' if v else '0b'
    if isinstance(v, (list, tuple)): return ' '.join(q(x) for x in v)
    if isinstance(v, int): return str(v)
    s = repr(float(v)); return s if ('.' in s or 'e' in s) else s + '.0'
L = []
def t(name, expr, tol): L.append(f'.t.run["{name}";{{{expr}}};{tol}];')
def sec(x): L.append(''); L.append(f'/ ---- {x}')
H = R['hist']
sec('the market and the strategy')
t('market: 7,560 days, a bear 13.6% of the time', f'abs[7560-count .path.r]+abs {q(R["mkt"]["bear"])}-avg .path.M`st', 1e-6)
t('market: Sharpe and drawdown of buying and holding', f'abs[{q(R["mkt"]["sr"])}-.path.sr .path.r]+abs {q(R["mkt"]["mdd"])}-.path.mdd .path.r', 1e-5)
t('rule: invested 61.9% of days, the first return is zero', f'abs[{q(H["inv"])}-avg .path.S`pos]+abs first .path.s', 1e-6)
t('rule: Sharpe 0.487', f'abs {q(H["sr"])}-.path.sr .path.s', 1e-9)
t('rule: growth 5.29% a year', f'abs {q(H["cagr"])}-.path.cagr .path.s', 1e-9)
t('rule: the historical drawdown', f'abs {q(H["mdd"])}-.path.mdd .path.s', 1e-9)
t('rule: the longest spell under water, in days', f'abs {H["tuw"]}-.path.tuw .path.s', 0)
t('rule: a dollar becomes 4.69', f'abs {q(H["last"])}-prd 1+.path.s', 1e-8)
sec('one vector, two orders')
t('toy: same final wealth', 'a:.1 .1 .1 -.1 -.1 -.1; b:.1 -.1 .1 -.1 .1 -.1; abs (prd 1+a)-prd 1+b', 1e-12)
t('toy: drawdowns 27.1% and 11.8%', f'a:.1 .1 .1 -.1 -.1 -.1; b:.1 -.1 .1 -.1 .1 -.1; abs[{q(R["toy"]["md"][0])}-.path.mdd a]+abs {q(R["toy"]["md"][1])}-.path.mdd b', 1e-12)
t('toy: a permutation keeps prd, not mdd', 'x:.path.s 3000+til 500; p:x iasc .var.u[5;500]; $[(1e-12>abs (prd 1+x)-prd 1+p)&.path.mdd[x]<>.path.mdd p;0f;1f]', 0)
sec('the bootstraps')
N = 'n:.path.n; '
t('iid: the first path\'s first twelve days', N + f'max abs {q(R["iid"]["row0"])}-12#first .path.iid[201;n;n;1]', 0)
t('mbb: blocks of 21 consecutive days', N + f'max abs {q(R["mbb"]["row0"])}-12#first .path.mbb[203;n;n;1;21]', 0)
t('cbb: blocks wrap round the end', N + f'max abs {q(R["cbb"]["row0"])}-12#first .path.cbb[205;n;n;1;21]', 0)
t('sb: the first path\'s first twelve days', N + f'max abs {q(R["sb"]["row0"])}-12#first .path.sb[207;n;n;1;21]', 0)
t(f'sb: the first path has {int(R["sb"]["blocks"])} blocks', N + f'abs {int(R["sb"]["blocks"])}-1+sum 1<>1_deltas first .path.sb[207;n;n;1;21]', 0)
t('cbb: every index in range', 'x:raze .path.cbb[9;100;1000;5;21]; $[all x within 0 99;0f;1f]', 0)
L[-4] = L[-4].replace('.path.iid[201;n;n;1]', '.path.iid[201;n;n;1]')
for k, seed, extra in [('iid', 201, ''), ('mbb', 203, ';21'), ('cbb', 205, ';21'), ('sb', 207, ';21')]:
    sec(f'2,000 lives, {k}')
    L.append(f'V:.path.lives[.path.s;.path.{k}[{seed};.path.n;.path.n;2000{extra}]]; B:.path.band[.path.h .path.s;V];')
    for f_, tol in [('md50', 1e-9), ('md95', 1e-9), ('md99', 1e-9), ('worse', 1e-9), ('du50', 0), ('du95', 0), ('longer', 1e-9), ('p10y', 1e-9),
                    ('sh025', 1e-8), ('sh975', 1e-8), ('shle0', 1e-9), ('fw05', 1e-5), ('fw50', 1e-5), ('fw95', 1e-5)]:
        t(f'{k}: {f_}', f'abs {q(R[k][f_])}-B`{f_}', tol)
    if k == 'sb':
        L.append('XS:.path.s .path.sb[207;.path.n;.path.n;2000;21];                           / kept for sizing')
L.append('delete V,B from `.;')
sec('block length, one day to a year')
for i, b in enumerate(R['blk']):
    if b['b'] in (1, 21, 252):
        t(f'sb, b={b["b"]}: 95th percentile drawdown', f'abs {q(b["md95"])}-.path.pct[.95;.path.mdd each .path.s .path.sb[{301+2*i};.path.n;.path.n;1000;{b["b"]}]]', 1e-9)
S = R['shp']
sec('precision of the Sharpe ratio')
t('Lo: standard error 0.183', f'abs {q(S["se_lo"])}-.path.lo .path.s', 1e-10)
t('Mertens: skew and kurtosis change little', f'abs {q(S["se_me"])}-.path.mertens .path.s', 1e-10)
t('posterior: 95% interval', f'p:.path.post[.path.s;2000]; abs[{q(S["po025"])}-.path.pct[.025;p]]+abs {q(S["po975"])}-.path.pct[.975;p]', 1e-8)
t('jackknife: the Sharpe without each year', f'j:.path.jk .path.s; abs[{q(R["jk"]["lo"])}-min j]+abs[{q(R["jk"]["hi"])}-max j]+abs[{R["jk"]["ylo"]}-j?min j]', 1e-9)
C = R['conc']
sec('concentration')
t('the best 1% of days: 126% of the growth', f'abs {q(C["t1"])}-.path.top[.path.s;75]', 1e-8)
t('the best 10%: seven times the growth', f'abs {q(C["t10"])}-.path.top[.path.s;756]', 1e-8)
t('without the best ten days', f'abs {q(C["nb10"])}-.path.nobest[.path.s;10]', 1e-9)
t('without the worst ten days', f'abs {q(C["nw10"])}-.path.noworst[.path.s;10]', 1e-9)
t('2,879 days in cash', f'abs {C["days0"]}-sum 0=.path.s', 0)
Z = R['size']
sec('sizing to the bands')
t('leverage at which history shows a 25% drawdown', f'abs {q(Z["Lh"])}-.path.bis[{{.path.mdd x*.path.s}};.25]', 1e-8)
t('leverage at which 1 life in 20 is worse than 25%', f'abs {q(Z["Lb"])}-.path.bis[.path.md95[XS];.25]', 1e-8)
t('Kelly leverage', f'abs {q(Z["kel"])}-.path.kelly .path.s', 1e-9)
t('95th percentile drawdown at half Kelly', f'abs {q(Z["md95h"])}-.path.md95[XS;.5*.path.kelly .path.s]', 1e-8)
L.append('delete XS from `.;')
sec('would it have warned you?')
L.append('W:.path.wf each til 14;')
PN = R['panel']
for f_, tol in [('h1', 1e-9), ('p05', 1e-9), ('p95', 1e-9), ('md2', 1e-9), ('d1', 0), ('dp95', 0), ('du2', 0)]:
    t(f'panel: {f_}, fourteen markets', f'max abs {q([p[f_] for p in PN])}-W`{f_}', tol)
P = R['pw']
t(f'panel: {P["inband"]} of 14 inside the 90% band', f'abs {P["inband"]}-sum W[`md2] within\'flip W[`p05`p95]', 0)
t(f'panel: history\'s drawdown beaten {P["over_h"]} times, the 95th percentile {P["over_b"]}', f'abs[{P["over_h"]}-sum W[`md2]>W`h1]+abs {P["over_b"]}-sum W[`md2]>W`p95', 0)
if 'p1' in R:
    Q = R['p1']
    sec("Part I's strips, reordered")
    L.append('f:.path.f[];')
    t('VaR: the firm, 223,337, as in Part I', f'abs {q(Q["var"])}-.var.var[.99;f]', 1e-6)
    t('VaR: the same in any order', 'abs .var.var[.99;f]-.var.var[.99;f iasc .var.u[709;500]]', 0)
    t('the worst ten days, as they happened', f'abs {q(Q["w10"])}-.path.w10 f', 1e-4)
    t('the worst ten days: 99th percentile, IID', f'abs {q(Q["w10i99"])}-.path.pct[.99;.path.w10 each f .path.iid[701;500;500;2000]]', 1e-4)
    t('the worst ten days: 99th percentile, stationary', f'abs {q(Q["w10s99"])}-.path.pct[.99;.path.w10 each f .path.sb[703;500;500;2000;10]]', 1e-4)
    t('drawdown of the P&L', f'abs {q(Q["dd"])}-.path.pdd f', 1e-4)
head = '''/ dump.q - the tests. Run: q dump.q   (var.q beside it). Expected values are mirror.py's, unless the test is an identity.
/ Each test is a niladic lambda: it uses neither x nor y nor z as a name, or q would make it a function of them
system"l path.q";
.t.F:0; .t.N:0;
.t.run:{[name;f;tol] r:@[{(1b;x[])};f;{(0b;x)}]; e:$[r 0;@["f"$;r 1;0w];0w]; p:(e<=tol)&not null e;
  .t.F+:not p; .t.N+:1; -1 (60$name),$[p;"PASS  ";"FAIL  "],$[r 0;string e;"'",r 1];}'''
tail = '''
-1 $[.t.F;string[.t.F]," of ",string[.t.N]," FAILED";"all ",string[.t.N]," passed"];
exit .t.F'''
open('dump.q', 'w').write(head + '\n' + '\n'.join(L) + tail + '\n')
print(sum(1 for x in L if x.startswith('.t.run')), 'tests')
