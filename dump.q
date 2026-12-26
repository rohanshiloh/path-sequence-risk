/ dump.q - the tests. Run: q dump.q   (var.q beside it). Expected values are mirror.py's, unless the test is an identity.
/ Each test is a niladic lambda: it uses neither x nor y nor z as a name, or q would make it a function of them
system"l path.q";
.t.F:0; .t.N:0;
.t.run:{[name;f;tol] r:@[{(1b;x[])};f;{(0b;x)}]; e:$[r 0;@["f"$;r 1;0w];0w]; p:(e<=tol)&not null e;
  .t.F+:not p; .t.N+:1; -1 (60$name),$[p;"PASS  ";"FAIL  "],$[r 0;string e;"'",r 1];}

/ ---- the market and the strategy
.t.run["market: 7,560 days, a bear 13.6% of the time";{abs[7560-count .path.r]+abs 0.135714285714286-avg .path.M`st};1e-06];
.t.run["market: Sharpe and drawdown of buying and holding";{abs[0.637388998767769-.path.sr .path.r]+abs 0.461309205537197-.path.mdd .path.r};1e-05];
.t.run["rule: invested 61.9% of days, the first return is zero";{abs[0.619312169312169-avg .path.S`pos]+abs first .path.s};1e-06];
.t.run["rule: Sharpe 0.487";{abs 0.487045628835412-.path.sr .path.s};1e-09];
.t.run["rule: growth 5.29% a year";{abs 0.05289059147719-.path.cagr .path.s};1e-09];
.t.run["rule: the historical drawdown";{abs 0.290565814269073-.path.mdd .path.s};1e-09];
.t.run["rule: the longest spell under water, in days";{abs 1646-.path.tuw .path.s};0];
.t.run["rule: a dollar becomes 4.69";{abs 4.693505669204912-prd 1+.path.s};1e-08];

/ ---- one vector, two orders
.t.run["toy: same final wealth";{a:.1 .1 .1 -.1 -.1 -.1; b:.1 -.1 .1 -.1 .1 -.1; abs (prd 1+a)-prd 1+b};1e-12];
.t.run["toy: drawdowns 27.1% and 11.8%";{a:.1 .1 .1 -.1 -.1 -.1; b:.1 -.1 .1 -.1 .1 -.1; abs[0.271-.path.mdd a]+abs 0.11791-.path.mdd b};1e-12];
.t.run["toy: a permutation keeps prd, not mdd";{x:.path.s 3000+til 500; p:x iasc .var.u[5;500]; $[(1e-12>abs (prd 1+x)-prd 1+p)&.path.mdd[x]<>.path.mdd p;0f;1f]};0];

/ ---- the bootstraps
.t.run["iid: the first path's first twelve days";{n:.path.n; max abs 11 3319 6627 1426 651 81 3447 3415 4071 6601 634 3044-12#first .path.iid[201;n;n;1]};0];
.t.run["mbb: blocks of 21 consecutive days";{n:.path.n; max abs 11 12 13 14 15 16 17 18 19 20 21 22-12#first .path.mbb[203;n;n;1;21]};0];
.t.run["cbb: blocks wrap round the end";{n:.path.n; max abs 12 13 14 15 16 17 18 19 20 21 22 23-12#first .path.cbb[205;n;n;1;21]};0];
.t.run["sb: the first path's first twelve days";{n:.path.n; max abs 3483 3484 3485 3486 3487 3488 3489 3490 3491 3492 3493 3494-12#first .path.sb[207;n;n;1;21]};0];
.t.run["sb: the first path has 350 blocks";{n:.path.n; abs 350-1+sum 1<>1_deltas first .path.sb[207;n;n;1;21]};0];
.t.run["cbb: every index in range";{x:raze .path.cbb[9;100;1000;5;21]; $[all x within 0 99;0f;1f]};0];

/ ---- 2,000 lives, iid
V:.path.lives[.path.s;.path.iid[201;.path.n;.path.n;2000]]; B:.path.band[.path.h .path.s;V];
.t.run["iid: md50";{abs 0.332781755494557-B`md50};1e-09];
.t.run["iid: md95";{abs 0.519774779403056-B`md95};1e-09];
.t.run["iid: md99";{abs 0.620418951782564-B`md99};1e-09];
.t.run["iid: worse";{abs 0.699-B`worse};1e-09];
.t.run["iid: du50";{abs 1718-B`du50};0];
.t.run["iid: du95";{abs 4570-B`du95};0];
.t.run["iid: longer";{abs 0.5395-B`longer};1e-09];
.t.run["iid: p10y";{abs 0.249-B`p10y};1e-09];
.t.run["iid: sh025";{abs 0.098661287706427-B`sh025};1e-08];
.t.run["iid: sh975";{abs 0.837726986640799-B`sh975};1e-08];
.t.run["iid: shle0";{abs 0.0035-B`shle0};1e-09];
.t.run["iid: fw05";{abs 1.438070179977374-B`fw05};1e-05];
.t.run["iid: fw50";{abs 4.673401400471031-B`fw50};1e-05];
.t.run["iid: fw95";{abs 13.613340471530066-B`fw95};1e-05];

/ ---- 2,000 lives, mbb
V:.path.lives[.path.s;.path.mbb[203;.path.n;.path.n;2000;21]]; B:.path.band[.path.h .path.s;V];
.t.run["mbb: md50";{abs 0.328956101208614-B`md50};1e-09];
.t.run["mbb: md95";{abs 0.508689089715827-B`md95};1e-09];
.t.run["mbb: md99";{abs 0.606744034472242-B`md99};1e-09];
.t.run["mbb: worse";{abs 0.697-B`worse};1e-09];
.t.run["mbb: du50";{abs 1741-B`du50};0];
.t.run["mbb: du95";{abs 4194-B`du95};0];
.t.run["mbb: longer";{abs 0.5445-B`longer};1e-09];
.t.run["mbb: p10y";{abs 0.2435-B`p10y};1e-09];
.t.run["mbb: sh025";{abs 0.132102207356163-B`sh025};1e-08];
.t.run["mbb: sh975";{abs 0.85664332272714-B`sh975};1e-08];
.t.run["mbb: shle0";{abs 0.005-B`shle0};1e-09];
.t.run["mbb: fw05";{abs 1.62960974114827-B`fw05};1e-05];
.t.run["mbb: fw50";{abs 4.804567034577276-B`fw50};1e-05];
.t.run["mbb: fw95";{abs 14.773133504230117-B`fw95};1e-05];

/ ---- 2,000 lives, cbb
V:.path.lives[.path.s;.path.cbb[205;.path.n;.path.n;2000;21]]; B:.path.band[.path.h .path.s;V];
.t.run["cbb: md50";{abs 0.328379736371283-B`md50};1e-09];
.t.run["cbb: md95";{abs 0.493226621355547-B`md95};1e-09];
.t.run["cbb: md99";{abs 0.583307280527412-B`md99};1e-09];
.t.run["cbb: worse";{abs 0.6955-B`worse};1e-09];
.t.run["cbb: du50";{abs 1749-B`du50};0];
.t.run["cbb: du95";{abs 4250-B`du95};0];
.t.run["cbb: longer";{abs 0.548-B`longer};1e-09];
.t.run["cbb: p10y";{abs 0.246-B`p10y};1e-09];
.t.run["cbb: sh025";{abs 0.13219718457115-B`sh025};1e-08];
.t.run["cbb: sh975";{abs 0.852934931450201-B`sh975};1e-08];
.t.run["cbb: shle0";{abs 0.0035-B`shle0};1e-09];
.t.run["cbb: fw05";{abs 1.622610738280815-B`fw05};1e-05];
.t.run["cbb: fw50";{abs 4.687601214085875-B`fw50};1e-05];
.t.run["cbb: fw95";{abs 13.780114753973894-B`fw95};1e-05];

/ ---- 2,000 lives, sb
V:.path.lives[.path.s;.path.sb[207;.path.n;.path.n;2000;21]]; B:.path.band[.path.h .path.s;V];
.t.run["sb: md50";{abs 0.33951188402614-B`md50};1e-09];
.t.run["sb: md95";{abs 0.528480616955211-B`md95};1e-09];
.t.run["sb: md99";{abs 0.627548512549541-B`md99};1e-09];
.t.run["sb: worse";{abs 0.7415-B`worse};1e-09];
.t.run["sb: du50";{abs 1791-B`du50};0];
.t.run["sb: du95";{abs 4398-B`du95};0];
.t.run["sb: longer";{abs 0.568-B`longer};1e-09];
.t.run["sb: p10y";{abs 0.2665-B`p10y};1e-09];
.t.run["sb: sh025";{abs 0.128672401256096-B`sh025};1e-08];
.t.run["sb: sh975";{abs 0.865894361478694-B`sh975};1e-08];
.t.run["sb: shle0";{abs 0.005-B`shle0};1e-09];
.t.run["sb: fw05";{abs 1.529720775284051-B`fw05};1e-05];
.t.run["sb: fw50";{abs 4.595914359873161-B`fw50};1e-05];
.t.run["sb: fw95";{abs 14.842969996864635-B`fw95};1e-05];
XS:.path.s .path.sb[207;.path.n;.path.n;2000;21];                           / kept for sizing
delete V,B from `.;

/ ---- block length, one day to a year
.t.run["sb, b=1: 95th percentile drawdown";{abs 0.510402918795136-.path.pct[.95;.path.mdd each .path.s .path.sb[301;.path.n;.path.n;1000;1]]};1e-09];
.t.run["sb, b=21: 95th percentile drawdown";{abs 0.52090222377153-.path.pct[.95;.path.mdd each .path.s .path.sb[309;.path.n;.path.n;1000;21]]};1e-09];
.t.run["sb, b=252: 95th percentile drawdown";{abs 0.481930738854297-.path.pct[.95;.path.mdd each .path.s .path.sb[315;.path.n;.path.n;1000;252]]};1e-09];

/ ---- precision of the Sharpe ratio
.t.run["Lo: standard error 0.183";{abs 0.18261714611-.path.lo .path.s};1e-10];
.t.run["Mertens: skew and kurtosis change little";{abs 0.18257028656-.path.mertens .path.s};1e-10];
.t.run["posterior: 95% interval";{p:.path.post[.path.s;2000]; abs[0.133126097266672-.path.pct[.025;p]]+abs 0.858023357145639-.path.pct[.975;p]};1e-08];
.t.run["jackknife: the Sharpe without each year";{j:.path.jk .path.s; abs[0.355946485388905-min j]+abs[0.536232291209445-max j]+abs[28-j?min j]};1e-09];

/ ---- concentration
.t.run["the best 1% of days: 126% of the growth";{abs 1.263193339046027-.path.top[.path.s;75]};1e-08];
.t.run["the best 10%: seven times the growth";{abs 7.224696200468175-.path.top[.path.s;756]};1e-08];
.t.run["without the best ten days";{abs 0.04033420109075-.path.nobest[.path.s;10]};1e-09];
.t.run["without the worst ten days";{abs 0.066062144540279-.path.noworst[.path.s;10]};1e-09];
.t.run["2,879 days in cash";{abs 2879-sum 0=.path.s};0];

/ ---- sizing to the bands
.t.run["leverage at which history shows a 25% drawdown";{abs 0.846718423959055-.path.bis[{.path.mdd x*.path.s};.25]};1e-08];
.t.run["leverage at which 1 life in 20 is worse than 25%";{abs 0.406259587379964-.path.bis[.path.md95[XS];.25]};1e-08];
.t.run["Kelly leverage";{abs 4.03157733622531-.path.kelly .path.s};1e-09];
.t.run["95th percentile drawdown at half Kelly";{abs 0.809249083170544-.path.md95[XS;.5*.path.kelly .path.s]};1e-08];
delete XS from `.;

/ ---- would it have warned you?
W:.path.wf each til 14;
.t.run["panel: h1, fourteen markets";{max abs 0.355692826162469 0.56989120077688 0.303403093122982 0.189151658682396 0.421372565713463 0.372053619323262 0.270806293035029 0.334269042225319 0.369769178755486 0.418528386336603 0.245913258498625 0.32406069511239 0.332814946480313 0.227036574433191-W`h1};1e-09];
.t.run["panel: p05, fourteen markets";{max abs 0.211175205891534 0.204083265514036 0.198524482923899 0.159695028411215 0.202201221076423 0.229223998583205 0.155550739022646 0.154027111293036 0.182434483875887 0.199602762354925 0.172685982634372 0.183944336472634 0.222176254415942 0.172032980709088-W`p05};1e-09];
.t.run["panel: p95, fourteen markets";{max abs 0.598109039281656 0.538211756347832 0.500838418669274 0.388040576473198 0.490171520842325 0.612179417206969 0.361141236267633 0.337863591802309 0.457614828982491 0.579843133761123 0.416243728660301 0.44905999075382 0.557053022963171 0.39832671449104-W`p95};1e-09];
.t.run["panel: md2, fourteen markets";{max abs 0.301851836225278 0.328324786087736 0.325024603618985 0.266322800054837 0.240754644988134 0.376147007635875 0.282885682613368 0.285568924667331 0.2877824921629 0.447515598481099 0.467639975610337 0.280234816373552 0.343927587095454 0.398424211146088-W`md2};1e-09];
.t.run["panel: d1, fourteen markets";{max abs 3008 1933 1200 769 1310 2566 1038 837 2109 3678 841 1515 1900 1076-W`d1};0];
.t.run["panel: dp95, fourteen markets";{max abs 3745 3206 2687 2029 3047 3743 1642 1330 2524 3738 2509 2844 3581 1771-W`dp95};0];
.t.run["panel: du2, fourteen markets";{max abs 2619 1384 1140 978 967 3549 1063 2419 885 2728 1870 964 1874 2565-W`du2};0];
.t.run["panel: 12 of 14 inside the 90% band";{abs 12-sum W[`md2] within'flip W[`p05`p95]};0];
.t.run["panel: history's drawdown beaten 8 times, the 95th percentile 2";{abs[8-sum W[`md2]>W`h1]+abs 2-sum W[`md2]>W`p95};0];

/ ---- Part I's strips, reordered
f:.path.f[];
.t.run["VaR: the firm, 223,337, as in Part I";{abs 223337.17451253656-.var.var[.99;f]};1e-06];
.t.run["VaR: the same in any order";{abs .var.var[.99;f]-.var.var[.99;f iasc .var.u[709;500]]};0];
.t.run["the worst ten days, as they happened";{abs 707978.7582251104-.path.w10 f};0.0001];
.t.run["the worst ten days: 99th percentile, IID";{abs 1042037.9345565354-.path.pct[.99;.path.w10 each f .path.iid[701;500;500;2000]]};0.0001];
.t.run["the worst ten days: 99th percentile, stationary";{abs 866786.9129767711-.path.pct[.99;.path.w10 each f .path.sb[703;500;500;2000;10]]};0.0001];
.t.run["drawdown of the P&L";{abs 1060540.4637521363-.path.pdd f};0.0001];
-1 $[.t.F;string[.t.F]," of ",string[.t.N]," FAILED";"all ",string[.t.N]," passed"];
exit .t.F
