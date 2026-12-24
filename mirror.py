"""path.q in NumPy, step for step: every number in the paper. Needs no q.
The draws are the VaR paper's (Park-Miller, Box-Muller); section 10 also needs the VaR paper's own mirror, as var_mirror.py.
All markets, returns and strategies are synthetic. Run: python3 mirror.py   (writes res.json)"""
import numpy as np, json, math, sys

# ======================= lab data: the VaR paper's generator =======================
# Park-Miller, x(k+1) = 16807 x(k) mod 2^31-1. q runs it as a scan; here it runs a block at a time,
# x(k) = (16807^k mod m) x(0) mod m, which gives the same integers and is fast enough for 30 million draws.
PM = 2147483647; BL = 1 << 20
_A = np.empty(BL, np.int64); _x = 1
for _i in range(BL): _x = 16807*_x % PM; _A[_i] = _x
def u(s, n):
    o = np.empty(n, np.int64); k = 0; s = int(s)
    while k < n:
        m = min(BL, n - k); o[k:k+m] = (_A[:m]*s) % PM; s = int(o[k+m-1]); k += m
    return o/PM
def z(s, n): v = u(s, 2*n); return np.sqrt(-2*np.log(v[:n]))*np.cos(2*math.acos(-1)*v[n:])
def pct(a, x): return float(np.sort(x)[math.floor(1e-9 + a*(len(x) - 1))])   # nearest rank, from below
SQ = math.sqrt(252)

# ======================= the market and the strategy =======================
T = 7560                                                 # thirty years of 252 days
MU = np.array([.12, -.20]); SG = np.array([.14, .25]); PS = np.array([.998, .99])   # bull and bear: drift, vol, stay
def regime(s, n):
    U = u(s, n); st = np.empty(n, int); c = 0
    for t in range(n):
        if U[t] > PS[c]: c = 1 - c
        st[t] = c
    return st
def market(s, n=T):
    st = regime(s, n); return MU[st]/252 + SG[st]/SQ*z(s + 1, n), st
def mmax(p, w):
    from numpy.lib.stride_tricks import sliding_window_view as sw
    o = np.empty_like(p); o[:w-1] = np.maximum.accumulate(p[:w-1]); o[w-1:] = sw(p, w).max(1); return o
def mmin(p, w): return -mmax(-p, w)
W60 = 60
def rule(r, w=W60):
    """Long on a w-day high, flat on a w-day low, otherwise as you were. Tomorrow's return is earned on today's position."""
    p = np.cumprod(1 + r); hi = p >= mmax(p, w); lo = p <= mmin(p, w)
    sig = np.where(hi, 1., np.where(lo, 0., np.nan)); n = len(r)
    k = np.maximum.accumulate(np.where(np.isnan(sig), 0, np.arange(n))); pos = np.nan_to_num(sig[k])
    s = np.zeros(n); s[1:] = pos[:-1]*r[1:]; return s, pos

# ======================= one path: depth, duration, precision =======================
def wealth(x): return np.cumprod(1 + x, axis=-1)
def peak(W): return np.maximum.accumulate(np.maximum(W, 1), axis=-1)
def mdd(x): W = wealth(x); return (1 - W/peak(W)).max(-1)
def tuw(x):
    """Longest spell below a previous high, in days. A path that ends under water counts the spell so far."""
    W = wealth(x); n = W.shape[-1]; ar = np.arange(n); uw = W < peak(W)
    k = np.maximum.accumulate(np.where(uw, -1, ar), axis=-1); return (ar - k).max(-1)
def sr(x): return SQ*x.mean(-1)/x.std(-1, ddof=1)
def cagr(x): return wealth(x)[..., -1]**(252/x.shape[-1]) - 1

# ======================= the four bootstraps: index matrices, one row per path =======================
def iid(s, n, L, R): return np.floor(n*u(s, R*L)).astype(int).reshape(R, L)
def mbb(s, n, L, R, b):
    k = math.ceil(L/b); st = np.floor((n - b + 1)*u(s, R*k)).astype(int).reshape(R, k)
    return (st[:, :, None] + np.arange(b)).reshape(R, k*b)[:, :L]
def cbb(s, n, L, R, b):
    k = math.ceil(L/b); st = np.floor(n*u(s, R*k)).astype(int).reshape(R, k)
    return ((st[:, :, None] + np.arange(b)) % n).reshape(R, k*b)[:, :L]
def sb(s, n, L, R, b):
    """Politis-Romano: each day starts a new block with probability 1/b, so blocks have geometric lengths with mean b."""
    U = u(s, 2*R*L); u1 = U[:R*L].reshape(R, L); u2 = U[R*L:].reshape(R, L)
    w = u1 < 1/b; w[:, 0] = True; ar = np.arange(L)
    k = np.maximum.accumulate(np.where(w, ar, 0), axis=1); st = np.floor(n*u2).astype(int)
    return (np.take_along_axis(st, k, 1) + ar - k) % n

R = {}; D = {}
def rd(x, k=15): return float(round(float(x), k))
r, st = market(101); s, pos = rule(r); n = T
R['mkt'] = dict(bear=rd(st.mean()), sr=rd(sr(r)), cagr=rd(cagr(r)), vol=rd(r.std(ddof=1)*SQ), mdd=rd(mdd(r)), tuw=int(tuw(r)))
R['hist'] = dict(sr=rd(sr(s)), cagr=rd(cagr(s)), vol=rd(s.std(ddof=1)*SQ), mdd=rd(mdd(s)), tuw=int(tuw(s)),
                 inv=rd(pos.mean()), mean=rd(s.mean()*252), last=rd(wealth(s)[-1]))
Wh = wealth(s); ddh = 1 - Wh/peak(Wh); ih = int(ddh.argmax()); ip = int(np.argmax(Wh[:ih+1] >= peak(Wh)[ih]))
R['hist']['mdd_at'] = [ip, ih]
uwh = Wh < peak(Wh); kh = np.maximum.accumulate(np.where(uwh, -1, np.arange(n))); du = np.arange(n) - kh; je = int(du.argmax())
R['hist']['tuw_span'] = [int(kh[je]), je]

# ======================= 3-5: 2,000 lives of one strategy, four ways =======================
NR = 2000; BK = 21
IX = dict(iid=iid(201, n, n, NR), mbb=mbb(203, n, n, NR, BK), cbb=cbb(205, n, n, NR, BK), sb=sb(207, n, n, NR, BK))
ST = {}
for k, ix in IX.items():
    X = s[ix]; md = mdd(X); du_ = tuw(X); sh = sr(X); fw = wealth(X)[:, -1]
    ST[k] = dict(md=md, du=du_, sh=sh)
    R[k] = dict(md50=rd(pct(.5, md)), md95=rd(pct(.95, md)), md99=rd(pct(.99, md)), worse=rd((md > R['hist']['mdd']).mean()),
                du50=int(pct(.5, du_)), du95=int(pct(.95, du_)), longer=rd((du_ > R['hist']['tuw']).mean()),
                p10y=rd((du_ >= 2520).mean()),
                sh025=rd(pct(.025, sh)), sh975=rd(pct(.975, sh)), shle0=rd((sh <= 0).mean()),
                fw05=rd(pct(.05, fw)), fw50=rd(pct(.5, fw)), fw95=rd(pct(.95, fw)))
    if k == 'sb':
        D['fanW'] = [[rd(math.log(v), 3) for v in wealth(X[i])[::42]] for i in range(100)]
        L = np.log(wealth(X)); D['fanB'] = [[rd(np.quantile(L[:, t], q), 3) for t in range(0, n, 42)] for q in (.05, .5, .95)]
        D['mdH'] = np.histogram(md, bins=np.arange(.1, .801, .02))[0].tolist()
        D['duH'] = np.histogram(du_/252, bins=np.arange(0, 30.01, 1))[0].tolist()
    if k == 'iid':
        D['mdHi'] = np.histogram(md, bins=np.arange(.1, .801, .02))[0].tolist()
D['histW'] = [rd(math.log(v), 3) for v in Wh[::42]]
D['histDD'] = [rd(-v, 4) for v in ddh[::10]]
_s1 = sb(207, n, n, 1, BK)[0]; R['sb']['row0'] = _s1[:12].tolist(); R['iid']['row0'] = IX['iid'][0, :12].tolist()
R['mbb']['row0'] = IX['mbb'][0, :12].tolist(); R['cbb']['row0'] = IX['cbb'][0, :12].tolist()
R['sb']['blocks'] = int(1 + (np.diff(_s1) != 1).sum())

# the toy: one vector, two orders
toy = np.array([.1, .1, .1, -.1, -.1, -.1]); toy2 = np.array([.1, -.1, .1, -.1, .1, -.1])
R['toy'] = dict(w=[rd(wealth(toy)[-1], 12), rd(wealth(toy2)[-1], 12)], md=[rd(mdd(toy), 12), rd(mdd(toy2), 12)])

# block length, from one day to a year: the stationary bootstrap, 1,000 lives each
BS = [1, 2, 5, 10, 21, 63, 126, 252]; NS = 1000
R['blk'] = []
for i, b in enumerate(BS):
    X = s[sb(301 + 2*i, n, n, NS, b)]; md = mdd(X); du_ = tuw(X)
    R['blk'].append(dict(b=b, md50=rd(pct(.5, md)), md95=rd(pct(.95, md)), du95=int(pct(.95, du_))))

# ======================= 6: precision of the Sharpe ratio =======================
m_ = s.mean(); sd_ = s.std(ddof=1); srd = m_/sd_; c = s - m_; mp2 = (c**2).mean()
g3 = (c**3).mean()/mp2**1.5; g4 = (c**4).mean()/mp2**2
se_lo = SQ*math.sqrt((1 + .5*srd**2)/n); se_me = SQ*math.sqrt((1 + .5*srd**2 - g3*srd + (g4 - 3)/4*srd**2)/n)
# Jeffreys posterior for a normal mean and variance: sigma^2 = (n-1)s^2/chi2(n-1), mu | sigma^2 ~ N(xbar, sigma^2/n).
# chi2 by Wilson-Hilferty, one normal per draw; Chapter Two's Gibbs sampler draws the same posterior exactly.
ND = 2000; kf = n - 1; z1 = z(601, ND); z2 = z(603, ND)
chi = kf*(1 - 2/(9*kf) + z1*math.sqrt(2/(9*kf)))**3; sig2 = kf*sd_**2/chi; mu = m_ + np.sqrt(sig2/n)*z2; ps = SQ*mu/np.sqrt(sig2)
R['shp'] = dict(srd=rd(srd, 12), g3=rd(g3), g4=rd(g4), se_lo=rd(se_lo, 12), se_me=rd(se_me, 12),
                lo_lo=rd(R['hist']['sr'] - 1.96*se_lo), lo_hi=rd(R['hist']['sr'] + 1.96*se_lo),
                me_lo=rd(R['hist']['sr'] - 1.96*se_me), me_hi=rd(R['hist']['sr'] + 1.96*se_me),
                po025=rd(pct(.025, ps)), po975=rd(pct(.975, ps)), po_le0=rd((ps <= 0).mean()),
                yrs_sig=rd((1.96/(R['hist']['sr']))**2, 3))
# jackknife by year: the Sharpe ratio with each of the thirty years left out
yrs = s.reshape(30, 252); jk = np.array([sr(np.delete(yrs, y, 0).ravel()) for y in range(30)])
R['jk'] = dict(lo=rd(jk.min()), hi=rd(jk.max()), ylo=int(jk.argmin()), yhi=int(jk.argmax()))
D['jk'] = [rd(v, 4) for v in jk]
D['shH'] = {k: np.histogram(ST[k]['sh'], bins=np.arange(-.3, 1.31, .04))[0].tolist() for k in ('iid', 'sb')}
D['shP'] = np.histogram(ps, bins=np.arange(-.3, 1.31, .04))[0].tolist()

# ======================= 7: concentration =======================
G = np.log1p(s).sum(); o = np.sort(s)[::-1]
def top(k): return np.log1p(o[:k]).sum()/G
def without(k, worst=False):
    i = np.argsort(s, kind='stable'); keep = np.ones(n, bool); keep[i[:k] if worst else i[n-k:]] = False
    return cagr(s[keep])
R['conc'] = dict(G=rd(G), t1=rd(top(75)), t5=rd(top(378)), t10=rd(top(756)),
                 nb10=rd(without(10)), nw10=rd(without(10, True)), nb30=rd(without(30)),
                 days0=int((s == 0).sum()), up=int((s > 0).sum()), dn=int((s < 0).sum()))
D['cum'] = [rd(v, 4) for v in (np.cumsum(np.log1p(o))/G)[::20]]

# ======================= 8: sizing to the bands =======================
LIM = .25; XS = s[IX['sb']]
def md95L(Lv): return pct(.95, mdd(Lv*XS))
def bis(f, lo=.1, hi=4.):
    for _ in range(40):
        mid = (lo + hi)/2
        if f(mid) > LIM: hi = mid
        else: lo = mid
    return (lo + hi)/2
Lb = bis(md95L); Lh = bis(lambda Lv: mdd(Lv*s))
kel = s.mean()/s.var(ddof=1)
R['size'] = dict(Lb=rd(Lb), Lh=rd(Lh), ratio=rd(Lh/Lb), kel=rd(kel), md95k=rd(md95L(kel)), md95h=rd(md95L(kel/2)),
                 md95_1=rd(md95L(1.)), cagr_b=rd(cagr(Lb*s)), cagr_h=rd(cagr(Lh*s)))
GRID = [round(.25*i, 2) for i in range(1, 13)]
D['lev'] = []
for Lv in GRID:
    X = Lv*XS; md = mdd(X); du_ = tuw(X); cg = cagr(X)
    D['lev'].append([Lv, rd(mdd(Lv*s), 4), rd(pct(.5, md), 4), rd(pct(.95, md), 4), rd(pct(.99, md), 4), rd(pct(.5, du_)/252, 2),
                     rd(pct(.95, du_)/252, 2), rd(pct(.05, cg), 4), rd(pct(.5, cg), 4)])

# ======================= 9: would it have warned you? fourteen markets =======================
HH = T//2; NW = 1000; R['panel'] = []
for j in range(14):
    rr, _ = market(103 + 2*j); ss, _ = rule(rr); s1, s2 = ss[:HH], ss[HH:]
    X = s1[sb(501 + 2*j, HH, HH, NW, BK)]; md = mdd(X); du_ = tuw(X)
    R['panel'].append(dict(m=j, sr1=rd(sr(s1)), h1=rd(mdd(s1)), p05=rd(pct(.05, md)), p50=rd(pct(.5, md)), p95=rd(pct(.95, md)),
                           md2=rd(mdd(s2)), d1=int(tuw(s1)), dp95=int(pct(.95, du_)), du2=int(tuw(s2))))
PN = R['panel']
R['pw'] = dict(inband=sum(p['p05'] <= p['md2'] <= p['p95'] for p in PN), over_h=sum(p['md2'] > p['h1'] for p in PN),
               over_b=sum(p['md2'] > p['p95'] for p in PN), dover_h=sum(p['du2'] > p['d1'] for p in PN),
               dover_b=sum(p['du2'] > p['dp95'] for p in PN))

# ======================= 10: Part I's strips, reordered =======================
try:
    import var_mirror as vm
    H = vm.hist(501); I = vm.isp(H); X0 = vm.pick(vm.build(vm.win(H, 1), vm.win(I, 1)), vm.TARGET)
    f = np.array(sum(q['strip'] for q in X0), float)
    def worst10(x): return -np.convolve(x, np.ones(10), 'valid').min(-1) if x.ndim == 1 else -np.array([np.convolve(y, np.ones(10), 'valid').min() for y in x])
    def pdd(x): c_ = np.cumsum(x, -1); return (np.maximum.accumulate(np.maximum(c_, 0), -1) - c_).max(-1)
    v99 = vm.var(.99, f); Fi = f[iid(701, 500, 500, NR)]; Fs = f[sb(703, 500, 500, NR, 10)]
    w10i = worst10(Fi); w10s = worst10(Fs)
    R['p1'] = dict(var=rd(v99), var_perm=rd(vm.var(.99, f[np.argsort(u(709, 500))])), sq10=rd(math.sqrt(10)*v99),
                   w10=rd(worst10(f)), w10i50=rd(pct(.5, w10i)), w10i99=rd(pct(.99, w10i)),
                   w10s50=rd(pct(.5, w10s)), w10s99=rd(pct(.99, w10s)), dd=rd(pdd(f)),
                   ddi95=rd(pct(.95, pdd(Fi))), dds95=rd(pct(.95, pdd(Fs))), tot=rd(f.sum()),
                   gt_i=rd((w10i > math.sqrt(10)*v99).mean()), gt_s=rd((w10s > math.sqrt(10)*v99).mean()))
    D['p1i'] = np.histogram(w10i/1e3, bins=np.arange(0, 1501, 50))[0].tolist(); D['p1s'] = np.histogram(w10s/1e3, bins=np.arange(0, 1501, 50))[0].tolist()
except ImportError:
    print('var_mirror.py not found: copy ../var-agg/mirror.py in as var_mirror.py for section 10', file=sys.stderr)

if __name__ == '__main__':
    json.dump(dict(R=R, D=D), open('res.json', 'w'), default=float)
    for k, v in R.items(): print(k, v)
