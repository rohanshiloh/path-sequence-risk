/ path.q - Monte Carlo paths and the risk in the sequence of returns, in q.
/ A backtest is one ordering of its returns. Deal the same days out again, a few thousand times, and measure every life:
/ how deep the drawdown goes, how long it stays under water, how well the Sharpe ratio is known, and what that means for size.
/ Needs var.q (the generator and the VaR book, from var-agg) beside it. All markets, returns and strategies are synthetic.
system"l var.q";

/ ======================= the market and the strategy =======================
.path.T:7560;                                                                  / thirty years of 252 days
.path.MU:.12 -.2; .path.SG:.14 .25; .path.PS:.998 .99;                         / bull and bear: drift, volatility, chance of staying
.path.regime:{[s;n] {[p;c;x] $[x>p c;1-c;c]}[.path.PS]\[0;.var.u[s;n]]}       / 0 bull, 1 bear: a two-state Markov chain
.path.mkt:{[s;n] st:.path.regime[s;n]; `st`r!(st;(.path.MU[st]%252)+(.path.SG[st]%sqrt 252)*.var.z[s+1;n])}
/ the rule: long on a w-day high, flat on a w-day low, otherwise as you were. Tomorrow's return is earned on today's position
.path.rule:{[w;r] p:prds 1+r; pos:0f^fills ?[p>=w mmax p;1f;?[p<=w mmin p;0f;0n]]; `s`pos!(0f,(-1_pos)*1_r;pos)}
.path.M:.path.mkt[101;.path.T]; .path.r:.path.M`r;                            / the market we will trade
.path.S:.path.rule[60;.path.r]; .path.s:.path.S`s; .path.n:count .path.s;      / and the strategy's daily returns

/ ======================= one path: depth, duration, precision =======================
.path.mdd:{W:prds 1+x; max 1-W%maxs 1|W}                                       / maximum drawdown: the high includes the starting 1
.path.tuw:{W:prds 1+x; i:til count x; max i-maxs ?[W<maxs 1|W;-1;i]}           / longest spell below a previous high, in days
.path.sr:{sqrt[252]*avg[x]%sdev x}                                             / annualised Sharpe ratio, cash at zero
.path.cagr:{-1+(prd 1+x) xexp 252%count x}
.path.pct:{[a;x] asc[x] floor 1e-9+a*-1+count x}                               / nearest rank, from below

/ ======================= the four bootstraps: one list of indices per path =======================
/ s seed, n days to draw from, L days per path, R paths, b block length
.path.iid:{[s;n;L;R] L cut floor n*.var.u[s;R*L]}                                                          / Efron
.path.mbb:{[s;n;L;R;b] k:ceiling L%b; {[L;b;x] L#raze x+\:til b}[L;b] each k cut floor (1+n-b)*.var.u[s;R*k]}   / Kunsch
.path.cbb:{[s;n;L;R;b] k:ceiling L%b; {[n;L;b;x] L#raze (x+\:til b) mod n}[n;L;b] each k cut floor n*.var.u[s;R*k]}   / circular
/ Politis-Romano: each day starts a new block with probability 1/b, so block lengths are geometric with mean b
.path.sb1:{[n;b;a;c] w:a<1%b; w[0]:1b; i:til count a; k:maxs ?[w;i;0]; mod[(floor[n*c] k)+i-k;n]}
.path.sb:{[s;n;L;R;b] U:.var.u[s;2*R*L]; .path.sb1[n;b]'[L cut (R*L)#U;L cut (R*L)_U]}

/ ======================= lives: every path measured =======================
.path.lives:{[x;ix] X:x ix; `md`du`sh`fw!(.path.mdd each X;.path.tuw each X;.path.sr each X;{prd 1+x} each X)}
.path.h:{[x] `mdd`tuw`sr!(.path.mdd x;.path.tuw x;.path.sr x)}               / the one life that happened
.path.band:{[h;V] p:.path.pct[;V`md]; q:.path.pct[;V`du]; e:.path.pct[;V`sh]; f:.path.pct[;V`fw];
  `md50`md95`md99`worse`du50`du95`longer`p10y`sh025`sh975`shle0`fw05`fw50`fw95!(p .5;p .95;p .99;avg V[`md]>h`mdd;
   q .5;q .95;avg V[`du]>h`tuw;avg V[`du]>=2520;e .025;e .975;avg V[`sh]<=0;f .05;f .5;f .95)}

/ ======================= precision of the Sharpe ratio =======================
.path.lo:{[x] d:avg[x]%sdev x; sqrt[252]*sqrt (1+.5*d*d)%count x}             / Lo (2002), returns independent and normal
.path.mertens:{[x] d:avg[x]%sdev x; c:x-avg x; m2:avg c*c; g3:(avg c*c*c)%m2 xexp 1.5; g4:(avg c*c*c*c)%m2*m2;
  sqrt[252]*sqrt (1+(.5*d*d)+(neg g3*d)+.25*(g4-3)*d*d)%count x}               / Mertens (2002): skew and fat tails
/ the Jeffreys posterior under a normal likelihood: sigma^2 = (n-1)s^2/chi2, mu | sigma^2 ~ N(mean, sigma^2/n).
/ chi2(n-1) by Wilson-Hilferty, one normal per draw. Chapter Two's Gibbs sampler draws the same posterior exactly
.path.post:{[x;N] k:-1+count x; d:sdev x; a:2%9*k; chi:k*((1-a)+.var.z[601;N]*sqrt a) xexp 3; v:k*(d*d)%chi;
  sqrt[252]*(avg[x]+(sqrt v%count x)*.var.z[603;N])%sqrt v}
.path.jk:{[x] y:252 cut x; {[y;i] .path.sr raze y (til count y) except i}[y] each til count y}   / each year left out

/ ======================= concentration: how much rests on a handful of days =======================
.path.top:{[x;k] (sum log 1+k#desc x)%sum log 1+x}                            / share of the log growth from the best k days
.path.nobest:{[x;k] .path.cagr x where not (til count x) in (neg k)#iasc x}   / growth with the best k days taken out
.path.noworst:{[x;k] .path.cagr x where not (til count x) in k#iasc x}

/ ======================= sizing to the bands =======================
.path.md95:{[X;L] .path.pct[.95;.path.mdd each L*X]}                          / the 95th percentile drawdown at leverage L
.path.bis:{[f;lim] avg 40 {[f;lim;b] m:avg b; $[lim<f m;(b 0;m);(m;b 1)]}[f;lim]/ .1 4f}   / the L where f crosses lim
.path.kelly:{[x] avg[x]%svar x}                                                / growth-optimal leverage, to second order

/ ======================= would it have warned you? =======================
/ fit on the first half of market j, then see where the second half lands
.path.wf:{[j] st:(.path.rule[60;(.path.mkt[103+2*j;.path.T])`r])`s; h:.path.T div 2; s1:h#st; s2:h _ st;
  V:.path.lives[s1;.path.sb[501+2*j;h;h;1000;21]]; p:.path.pct[;V`md]; q:.path.pct[;V`du];
  `m`sr1`h1`p05`p50`p95`md2`d1`dp95`du2!(j;.path.sr s1;.path.mdd s1;p .05;p .5;p .95;.path.mdd s2;.path.tuw s1;q .95;.path.tuw s2)}

/ ======================= Part I's strips, reordered =======================
.path.f:{[] H:.var.hist 501; I:.var.isp H; sum exec strip from .var.pick[.var.build[.var.win[H;1];.var.win[I;1]];.var.target]}
.path.w10:{neg min .var.hsum[x;10]}                                            / the worst ten-day loss, overlapping windows
.path.pdd:{c:sums x; max (maxs 0|c)-c}                                         / drawdown of cumulative P&L, in currency
