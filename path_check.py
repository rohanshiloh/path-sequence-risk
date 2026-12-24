"""path.q against the mirror, through PyKX: the same numbers from q, embedded, and from NumPy.
Needs a licensed PyKX (pip install pykx numpy), var.q and var_mirror.py beside it, and res.json from mirror.py."""
import json, math, numpy as np, pykx as kx
R = json.load(open('res.json'))['R']
kx.q('\\l path.q')
def q(e): return kx.q(e).py()
ok = True
def chk(name, a, b, tol):
    global ok
    e = abs(float(a) - float(b)); p = e <= tol; ok &= p
    print(f'{name:<56}{"PASS" if p else "FAIL"}  {e:.3g}')
H = R['hist']
chk('Sharpe of the strategy', q('.path.sr .path.s'), H['sr'], 1e-9)
chk('historical drawdown', q('.path.mdd .path.s'), H['mdd'], 1e-9)
chk('longest spell under water', q('.path.tuw .path.s'), H['tuw'], 0)
kx.q('V:.path.lives[.path.s;.path.sb[207;.path.n;.path.n;2000;21]]; B:.path.band[.path.h .path.s;V]')
for k in ('md50', 'md95', 'du95', 'sh025', 'sh975'): chk(f'stationary bootstrap: {k}', q(f'B`{k}'), R['sb'][k], 1e-8)
# the same paths in NumPy, from q's own indices: q's draws, NumPy's arithmetic
ix = np.array(q('.path.sb[207;.path.n;.path.n;200;21]')); s = np.array(q('.path.s'))
X = s[ix]; W = np.cumprod(1 + X, 1); md = (1 - W/np.maximum.accumulate(np.maximum(W, 1), 1)).max(1)
chk('drawdowns of 200 paths: q against NumPy on q\'s indices', np.abs(md - np.array(q('.path.mdd each .path.s .path.sb[207;.path.n;.path.n;200;21]'))).max(), 0, 1e-12)
chk('Lo standard error', q('.path.lo .path.s'), R['shp']['se_lo'], 1e-10)
chk('Kelly leverage', q('.path.kelly .path.s'), R['size']['kel'], 1e-9)
if 'p1' in R: chk("Part I: the firm's VaR", q('.var.var[.99;.path.f[]]'), R['p1']['var'], 1e-6)
print('all passed' if ok else 'FAILED'); raise SystemExit(0 if ok else 1)
