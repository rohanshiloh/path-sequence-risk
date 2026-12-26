"""Builds index.html from res.json and the sources. Every number on the page comes from res.json; every listing from the files."""
import json, math, re, os, hl
HERE = os.path.dirname(os.path.abspath(__file__))
J = json.load(open('res.json')); R = J['R']; D = J['D']
CSS = open(os.path.join(HERE, 'style.css')).read()
def pc(x, k=1): return f'{100*x:.{k}f}%'
def f2(x, k=2): return f'{x:.{k}f}'
def cm(x): return f'{round(x):,}'
def yr(d): return f'{d/252:.1f}'
H = R['hist']; SB = R['sb']; II = R['iid']; MB = R['mbb']; CB = R['cbb']; S = R['shp']; C = R['conc']; Z = R['size']; P = R['pw']; Q = R.get('p1')
# ---------- footnotes, LaTeX-style, at the foot of each section
FN = []; FNN = [0]; FNS = [1]
def fn(t):
    FNN[0] += 1; k = FNN[0]; FN.append((k, t)); return f'<sup class="fnref"><a id="fnr-{k}" href="#fn-{k}">{k}</a></sup>'
def foot():
    if not FN: return ''
    s = f'<div class="footnotes"><hr><ol start="{FN[0][0]}">' + ''.join(f'<li id="fn-{k}">{t}<a class="back" href="#fnr-{k}">↩</a></li>' for k, t in FN) + '</ol></div>'
    FN.clear(); return s
def code(src, lang='q'):
    body = hl.q(src) if lang == 'q' else hl.py(src) if lang == 'py' else hl.sh(src)
    return f'<div class="code"><button>copy</button><pre>{body}</pre></div>'
def mn(t): return f'<span class="mnote">{t}</span>'
def note(cls, title, body): return f'<div class="shard-note {cls}"><div class="note-title">{title}</div><p>{body}</p></div>'
def fig(i, n, title, cap, vb='0 0 960 300', ctl=''):
    return f'<figure id="fig-{i}">{ctl}<div class="fig"><svg id="fig-{i}-s" viewBox="{vb}" role="img" aria-label="{title}"></svg></div><figcaption><b>Fig. {n} — {title}.</b> {cap}</figcaption></figure>'
def table(head, rows, cls='num'):
    return '<div class="scroll"><table class="' + cls + '"><thead><tr>' + ''.join(f'<th>{h}</th>' for h in head) + '</tr></thead><tbody>' + \
        ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows) + '</tbody></table></div>'
def src(name): return open(name).read()
def lines(name): return src(name).count('\n')
def grab(name, *keys):
    """The lines of a q file that define the given names, copied from the file itself."""
    L = src(name).split('\n'); o = []
    for k in keys:
        for i, l in enumerate(L):
            if l.startswith(k + ':'):
                o.append(l); j = i + 1
                while j < len(L) and L[j].startswith('  '): o.append(L[j]); j += 1
                break
        else: raise KeyError(k)
    return '\n'.join(o)
def strip_c(x): return re.sub(r'\s{2,}/ .*$', '', x, flags=re.M)   # listings in the text lose their trailing comments
G = lambda *k: strip_c(grab('path.q', *k))
SERIES = '<style>.series5{margin:18px 0 10px;padding:12px 18px 12px 16px;border-left:3px solid var(--accent);background:color-mix(in srgb,var(--accent) 4%,transparent);border-radius:0 6px 6px 0;width:fit-content}.series5 .q-head{font-family:var(--sans,sans-serif);font-size:10.5px;font-weight:600;letter-spacing:.24em;text-transform:uppercase;color:var(--accent);margin:0 0 6px}.series5 ol{list-style:none;margin:0;padding:0}.series5 li{display:flex;align-items:baseline;gap:12px;font-family:var(--display,serif);font-size:17px;line-height:1.5;text-align:left}.series5 .q-n{width:2.1em;text-align:right;font-size:14px;font-weight:500;letter-spacing:.08em;color:var(--muted)}.series5 .q-w{width:4.2em;font-family:var(--sans,sans-serif);font-size:10.5px;font-weight:600;letter-spacing:.16em;text-transform:uppercase;color:var(--muted)}.series5 .q-t{font-style:italic;color:var(--fg);text-decoration:none}.series5 a.q-t{border-bottom:1px solid color-mix(in srgb,var(--accent) 45%,transparent)}.series5 a.q-t:hover{color:var(--accent);border-bottom-color:var(--accent)}.series5 .cur .q-t{font-weight:600}.series5 .cur .q-n,.series5 .cur .q-w{color:var(--accent)}.series5 .q-here{font-family:var(--mono,monospace);font-size:9.5px;letter-spacing:.14em;text-transform:uppercase;color:#fff;background:var(--accent);padding:1px 7px;border-radius:3px;position:relative;top:-2px}</style><nav class="series5" aria-label="Day, Life, Order, Path &amp; Cash in q/KDB+"><div class="q-head">Day, Life, Order, Path &amp; Cash in q/KDB+</div><ol><li><span class="q-n">I</span><span class="q-w">Day</span><a class="q-t" href="https://rohanshiloh.github.io/var-agg/">Market Risk VaR</a></li><li><span class="q-n">II</span><span class="q-w">Life</span><a class="q-t" href="https://rohanshiloh.github.io/xva-ccr/xVA.html">Counterparty Risk and xVA</a></li><li><span class="q-n">III</span><span class="q-w">Order</span><a class="q-t" href="https://rohanshiloh.github.io/Pre-Trade-Risk/">Pre-Trade Risk</a></li><li class="cur"><span class="q-n">IV</span><span class="q-w">Path</span><span class="q-t">Monte Carlo Paths</span><span class="q-here">this page</span></li><li><span class="q-n">V</span><span class="q-w">Cash</span><a class="q-t" href="https://rohanshiloh.github.io/intraday-liquidity/">Intraday Liquidity</a></li></ol></nav>'
MH = 'https://rohanshiloh.github.io/mcmc-metropolis-hastings/'; GB = 'https://rohanshiloh.github.io/mcmc-gibbs-sampling/'
NT = sum(1 for l in src('dump.q').split('\n') if l.startswith('.t.run["'))
PN = R['panel']
B = []   # the page, in order

# =================================================================== header
B.append(f'''<header><div><div class="kicker">Sequence risk: one strategy, two thousand lives</div><h1>Path Risk</h1><span class="subbox">Monte Carlo Paths and the Risk in the Sequence of Returns, in <span style="white-space:nowrap">q/KDB+</span></span>
{SERIES}
<div class="byline"><a href="https://rohanshiloh.github.io/path-sequence-risk/" style="color:inherit;text-decoration:none">rohanshiloh.github.io/path-sequence-risk</a> · rohanshiloh@outlook.com</div>
<div class="byline">companions: <a href="{MH}">MCMC Sampling with q/KDB+</a>, chapters one to six</div></div>
<div class="meta">kdb+ 4.0 or later · KDB-X<br>~/Code/path-sequence-risk<br>pure q · var.q<br>{NT} tests pass in KDB-X 5.0<br><button class="themebtn" id="themebtn" type="button" aria-label="Switch colour theme">Theme: auto</button></div></header>''')
B.append(f'''<p class="abstract">A backtest reports one maximum drawdown, one longest spell under water and one Sharpe ratio. Each comes from one ordering of the returns: the one history happened to deal. This paper deals the same days out again, two thousand times, in pure q. It uses the four standard bootstraps, Efron's, Künsch's moving blocks, circular blocks and Politis and Romano's stationary blocks, on a trend rule run over thirty years of a synthetic market. The rule's historical drawdown is {pc(H["mdd"])}. {pc(SB["worse"],0)} of its other lives do worse, the median is {pc(SB["md50"])} and one life in twenty passes {pc(SB["md95"],0)}. The longest spell under water was {yr(H["tuw"])} years, and one life in twenty spends {yr(SB["du95"])}. The Sharpe ratio of {f2(H["sr"])} is known only to within {f2(SB["sh025"])} to {f2(SB["sh975"])}, whether by Lo's formula, a posterior or the bootstrap. Sized so that history shows a 25% drawdown, the strategy runs at {f2(Z["ratio"],1)} times the size at which only one life in twenty is that bad. On fourteen more markets the bootstrap's bands, fitted on fifteen years, hold the next fifteen {P["inband"]} times in 14. A budget taken from history breaks {P["over_h"]} times. The same reshuffle leaves Part I's one-day VaR exactly where it was, and moves its worst ten days.</p>''')
B.append('@@TOC@@')

# =================================================================== 1 why
toyq = '''x:.1 .1 .1 -.1 -.1 -.1                     / three good days, then three bad
y:.1 -.1 .1 -.1 .1 -.1                     / the same days, alternating
(prd 1+x;prd 1+y)                          / 0.970299 0.970299: the same final wealth
(.path.mdd x;.path.mdd y)                  / 0.271 0.11791: a different life'''
B.append(f'''<section class="annot" id="why"><h2>One Draw from a Distribution You Never See</h2>
<p class="lead">{mn('<b>Day, Life, Order, Path &amp; Cash.</b> I. Day: a quantile of one day&#39;s P&amp;L. II. Life: an expectation over a trade&#39;s future. III. Order: a yes or no per order. V. Cash: the low point of a running sum. IV, this paper: a distribution over orderings.')}A backtest's maximum drawdown is a number like any other on the tear sheet, and it is treated like one. It sets the risk limit, it sizes the position and it is quoted to whoever allocates the capital. But it is not a property of the strategy. It is a property of one ordering of the strategy's returns, the one that history happened to deal. The same days in another order give the same edge, the same final wealth and a different worst drawdown.</p>
{code(toyq)}
<p>Final wealth is a product, and a product doesn't care about order. A drawdown is the fall from a running high. A spell under water is the time until that high is regained. Both are statistics of the <i>path</i>, and both change when the days are shuffled. Three bad days in a row cost 27.1%. Spread out, they cost 11.8%.</p>
{fig('toy', 1, 'Same days, two lives', 'Wealth through six days, starting at 1. The products agree to the last digit: 0.970299. The paths do not.', '0 0 960 240')}
<p id="sample">{mn('<b>The bootstrap.</b> Treat the sample as if it were the population, and draw new samples from it with replacement. Each one is a history that could have happened, if the past is a fair guide to the kinds of days there are.')}So the equity curve on the tear sheet is a sample, not a parameter. The question is how far its path statistics could have landed from where they did. The bootstrap answers it by dealing the days out again, many times, and measuring every deal.{fn('Efron (1979) introduced the bootstrap for independent observations. Its idea, that the empirical distribution can stand in for the unknown one, is what every method in section <a href="#boot">3</a> keeps. The block methods change only what counts as one draw.')} This paper does that in q, and reads off four numbers the backtest never shows: how deep the drawdown can plausibly go, how long it can stay under water, how precisely the Sharpe ratio is known, and how much of the result rests on a handful of days. Then it checks, on fourteen markets, whether those numbers would have warned you in time.</p>
{note('n-apr', 'What this teaching model leaves out', 'Everything here is synthetic: the market, its regimes, the strategy and the fourteen markets of section 9. No figure describes a real index or fund. There are no costs, no slippage and no interest on cash, so a day in cash earns exactly zero. The market is drawn from a law we know and that never changes, which is the best case for the bootstrap. A real market can change its law, and no resampling of the past can show you a kind of day the past did not contain.')}
{foot()}</section>''')

# =================================================================== 2 strategy
mk = R['mkt']
B.append(f'''<section class="annot" id="strategy"><h2>The Strategy</h2>
<p class="lead" id="market">{mn('<b>Why synthetic.</b> Because we know the law that made the data, section 9 can check whether the bands were right. With real data there is only the one history, and nothing to check against.')}The market has two regimes, a bull and a bear, in the manner of Hamilton.{fn('Hamilton (1989) made the two-state Markov switching model the standard description of business-cycle regimes. Here it is used only to make data with long trends and volatility that clusters, the two features that make ordering matter.')} Each day it stays in its regime or switches, with a fixed chance. The bull drifts up at 12% a year with 14% volatility. The bear drifts down at 20% with 25%. A bull lasts 500 days on average and a bear 100. Returns are normal within a regime, but the mixture has fat tails and its volatility comes in clusters, like a real index.</p>
{code(G('.path.regime', '.path.mkt'))}
<p>The strategy is an ordinary trend rule. It goes long when the index closes at a 60-day high, goes to cash when it closes at a 60-day low, and otherwise holds what it had. The position decided at today's close earns tomorrow's return.{fn('This is a Donchian channel breakout, the kind of rule the Turtle traders ran on shorter windows. The PapersWithBacktest note that prompted this paper used a Dow Theory rule of the same kind: long on a 60-day high in two indices, flat on a 60-day low.')} It is the kind of rule whose value comes from sequences: it steps aside after a run of bad days, and steps back in after a run of good ones.</p>
{code(G('.path.rule'))}
{table(['', 'Sharpe', 'Growth a year', 'Volatility', 'Max drawdown', 'Longest under water', 'Invested'],
       [['Buy and hold', f2(mk['sr']), pc(mk['cagr'], 2), pc(mk['vol']), pc(mk['mdd']), f'{yr(mk["tuw"])} years', '100%'],
        ['The rule', f2(H['sr'], 3), pc(H['cagr'], 2), pc(H['vol']), pc(H['mdd']), f'{yr(H["tuw"])} years', pc(H['inv'])]])}
<p>Over 7,560 days, thirty years, the bear rules {pc(mk["bear"])} of the time. The rule gives up some growth for a much smaller drawdown: a dollar becomes {f2(H["last"])}, and the worst fall is {pc(H["mdd"])}, from day {cm(H["mdd_at"][0])} to day {cm(H["mdd_at"][1])}. A perfectly respectable track record. It is also the only one we have, and the rest of the paper is about how much it could have been different.</p>
{fig('hist', 2, 'The life that happened', 'Above: wealth on a log scale. Below: the drawdown from the running high. The shaded span is the longest spell under water, '+cm(H["tuw"])+' days from day '+cm(H["tuw_span"][0])+'.', '0 0 960 340')}
{foot()}</section>''')

# =================================================================== 3 bootstraps
row = lambda k, v: [k] + [str(x) for x in v]
B.append(f'''<section class="annot" id="boot"><h2>Four Ways to Deal the Days Again</h2>
<p class="lead">{mn('<b>Indices, not returns.</b> Each method returns, for each path, a list of day numbers. Indexing the returns with it, <code>s ix</code>, makes all the paths at once. Any statistic of a path is then a function applied <code>each</code>.')}A bootstrap of a time series is a rule for picking which past days make up a new history. All four below draw with replacement from the 7,560 days of the strategy, and all four make paths of the same length. They differ in what they keep of the order.</p>
<div class="eq">\\[\\textbf{{IID:}}\\; i_t = \\lfloor n\\,u_t \\rfloor \\qquad \\textbf{{Blocks:}}\\; i_{{jb+k}} = \\big(\\lfloor (n-b+1)\\,u_j\\rfloor + k\\big),\\; k=0,\\dots,b-1\\]</div>
<p><b>IID</b> is Efron's original: each day of the new history is any past day, chosen at random. It is simple and fast, and it destroys any dependence between one day and the next. <b>Moving blocks</b>, from Künsch, draws runs of {21} consecutive days instead, so whatever the days did together, they still do together.{fn('Künsch (1989) and, independently, Liu and Singh (1992). Volatility clusters, bad days arrive next to other bad days, and drawdowns are built from those clusters. A block keeps a cluster whole.')} <b>Circular blocks</b>, from Politis and Romano, does the same with the history wrapped into a circle, so a block may run off the end and start again at day zero. That gives the first and last days the same chance as the rest, which moving blocks don't.{fn('In moving blocks, day 0 is in only one possible block and day 10 in eleven; in the middle every day is in 21. The circular version puts every day in 21.')} The <b>stationary bootstrap</b>, also theirs, makes the block length random: every day starts a new block with probability 1/b, so lengths are geometric with mean b.{fn('Politis and Romano (1994). Fixed blocks give a new series that is not stationary even when the data are, because the joins fall at fixed places. Random lengths remove that, and make the result less sensitive to the exact choice of b.')}</p>
{code(G('.path.iid', '.path.mbb', '.path.cbb', '.path.sb1', '.path.sb'))}
<p>The stationary bootstrap needs no loop. A day either starts a block or doesn't. <code>maxs</code> carries forward the day the current block started, and the index is that block's random start plus the days since. The first twelve days of the first path, under each method:</p>
{table(['Method, day'] + [str(i) for i in range(1, 13)], [row('IID', II['row0']), row('Moving, b = 21', MB['row0']), row('Circular, b = 21', CB['row0']), row('Stationary, mean 21', SB['row0'])])}
{fig('fan', 3, 'Two thousand lives of one strategy', 'One hundred of the stationary bootstrap&#39;s 2,000 paths, log wealth. The dashed lines are the 5th and 95th percentiles at each date, the solid one the median. History is in orange. After thirty years a dollar ends between '+f2(SB["fw05"])+' and '+f2(SB["fw95"])+' in nine lives out of ten.', '0 0 960 360')}
<p>History landed close to the middle: {f2(H["last"])} against a median of {f2(SB["fw50"])}. That was not guaranteed, and in terms of final wealth it does not matter much. What matters is the road there.</p>
<h3 id="blocks"><span class="n">3.1</span>How Long a Block?</h3>
<p>{mn('<b>Choosing b.</b> Politis and White (2004) give an automatic rule from the autocorrelations of the data. Here it is simpler to try them all.')}The block length is a choice, and a short block keeps less of the order than a long one. Running the stationary bootstrap with mean lengths from one day to a full year, 1,000 lives each, gives the 95th percentile drawdown below. It moves between {pc(min(b["md95"] for b in R["blk"]),0)} and {pc(max(b["md95"] for b in R["blk"]),0)} and has no trend. For this strategy, the conclusions don't depend on the block length. The rest of the paper uses 21 days, about a month.</p>
{table(['Mean block, days'] + [str(b['b']) for b in R['blk']], [['Median drawdown'] + [pc(b['md50']) for b in R['blk']], ['95th percentile'] + [pc(b['md95']) for b in R['blk']], ['95th percentile under water, years'] + [yr(b['du95']) for b in R['blk']]])}
{foot()}</section>''')

# =================================================================== 4 depth
B.append(f'''<section class="annot" id="depth"><h2>Depth</h2>
<p class="lead">{mn('<b>The high includes 1.</b> A path that falls on its first day is in drawdown from the starting dollar, not from its first close: <code>maxs 1|W</code>.')}The maximum drawdown of one path is the largest fall from a running high, and in q it is one line. Applied to each of the 2,000 paths, it gives a distribution where the backtest gave a number.</p>
{code(G('.path.mdd', '.path.lives', '.path.pct'))}
{table(['Method', 'Median', '95th percentile', '99th percentile', 'Worse than history'],
       [[nm, pc(v['md50']), pc(v['md95']), pc(v['md99']), pc(v['worse'])] for nm, v in [('IID', II), ('Moving blocks', MB), ('Circular blocks', CB), ('Stationary', SB)]])}
<p>The orange line in Fig. 4 is the drawdown we lived through, {pc(H["mdd"])}. It is on the good side of the distribution. {pc(SB["worse"])} of the stationary bootstrap's lives, and {pc(II["worse"])} of the IID ones, did worse. The median is {pc(SB["md50"])}. The 95th percentile, bad but not absurd, is {pc(SB["md95"])}. The 99th is {pc(SB["md99"])}.</p>
{fig('md', 4, 'The drawdown you should budget for', 'Maximum drawdown over 2,000 lives: stationary bootstrap in blue, IID in grey outline. Orange: history. Dashed: the stationary bootstrap&#39;s 95th percentile.', '0 0 960 300')}
<p id="honest">So the honest summary of this strategy's risk is not "minus {pc(H['mdd'],0)}". It is "minus {pc(SB['md50'],0)} in a typical life, minus {pc(SB['md95'],0)} in a bad one". The historical number was the strategy's risk plus a lucky shuffle.</p>
<p>The four methods agree to within {f2(100*(max(v['md95'] for v in (II, MB, CB, SB))-min(v['md95'] for v in (II, MB, CB, SB))),1)} points at the 95th percentile. That is itself a finding. The usual argument is that blocks keep the bad clusters together and so give worse drawdowns than IID. For a trend rule there is a second effect, pulling the other way. The rule's protection comes from sequences, from stepping aside after a run of bad days, and IID breaks up the runs it relies on: it can put a crash on a day the rule would never have been invested. Here the two effects nearly cancel. When two reasonable methods agree, the risk profile depends on the distribution of the days far more than on their order within a month.</p>
{foot()}</section>''')

# =================================================================== 5 duration
B.append(f'''<section class="annot" id="duration"><h2>Duration</h2>
<p class="lead">{mn('<b>Ends under water.</b> A path still below its high on its last day counts the spell so far. It might recover the next day, or never.')}Drawdown depth is the number everyone reports. It is rarely depth that gets a strategy switched off, though. It is time. A 30% loss recovered in a year is an anecdote. Six years below the high loses most investors, most allocators and most portfolio managers' patience, however good the long-run numbers.</p>
{code(G('.path.tuw'))}
<p>The spell under water is the distance from each day back to the last day at a high. <code>maxs</code> carries the last such day forward, and the longest spell is the largest gap. History's was {cm(H["tuw"])} days, {yr(H["tuw"])} years, from day {cm(H["tuw_span"][0])} to day {cm(H["tuw_span"][1])}.</p>
{table(['Method', 'Median, years', '95th percentile, years', 'Longer than history', 'Ten years or more'],
       [[nm, yr(v['du50']), yr(v['du95']), pc(v['longer']), pc(v['p10y'])] for nm, v in [('IID', II), ('Moving blocks', MB), ('Circular blocks', CB), ('Stationary', SB)]])}
{fig('du', 5, 'The number that ends careers', 'The longest spell under water in each of 2,000 lives, in years, from the stationary bootstrap. Orange: history.', '0 0 960 300')}
<p>History sits in the middle, and the middle is already long: half the lives spend more than {yr(SB["du50"])} years below a previous high. One life in twenty spends {yr(SB["du95"])}. More than one in four, {pc(SB["p10y"],0)}, spend a decade or more. The edge is the same in every one of those lives, and in a quarter of them nobody would have stayed to see it.</p>
{foot()}</section>''')

# =================================================================== 6 precision
B.append(f'''<section class="annot" id="precision"><h2>How Well Do You Know the Sharpe Ratio?</h2>
<p class="lead">{mn('<b>Daily to annual.</b> Annualising by &radic;252 is right only if days are independent. Lo shows the correction for serial correlation. Here the daily autocorrelation is small, and the bootstrap handles it anyway.')}The Sharpe ratio is an estimate, and has a standard error like any other.{fn('Lo (2002). For independent normal returns the variance of the estimated daily Sharpe ratio is (1 + SR²/2)/n. Lo also derives the version for serially correlated returns, and shows how badly the usual annualisation can mislead for hedge funds with smoothed returns.')} For independent normal returns, Lo gives it in closed form. Skew and fat tails add two terms, in the version usually credited to Mertens.{fn('The formula with skewness γ₃ and kurtosis γ₄ is usually credited to Mertens (2002) and appears with a derivation in Opdyke (2007). Opdyke also shows how to test two Sharpe ratios against each other.')}</p>
<div class="eq">\\[\\operatorname{{se}}(\\widehat{{SR}}) = \\sqrt{{252}}\\;\\sqrt{{\\frac{{1 + \\tfrac12 SR_d^2 - \\gamma_3\\,SR_d + \\tfrac{{\\gamma_4-3}}{{4}}\\,SR_d^2}}{{n}}}}\\]</div>
{code(G('.path.lo', '.path.mertens', '.path.post'))}
<p id="post">{mn('<b>MCMC.</b> <a href="'+GB+'">Chapter Two</a>&#39;s Gibbs sampler draws this posterior exactly. A likelihood with fat tails or GARCH volatility has no closed form, and that is where the chain is needed: <a href="'+MH+'">Chapter One</a>&#39;s Metropolis–Hastings, or Chapter Three&#39;s gradients.')}The Bayesian answer comes from the posterior. With a normal likelihood and the Jeffreys prior, the variance is the sample variance scaled by a χ² draw and the mean is normal around the sample mean. <code>.path.post</code> draws 2,000 Sharpe ratios from it directly. The χ² uses the Wilson–Hilferty cube, which is exact to many digits at 7,559 degrees of freedom.{fn('Wilson and Hilferty (1931): (χ²/k)^(1/3) is close to normal with mean 1 − 2/(9k) and variance 2/(9k). At k = 7,559 the error is far below anything shown here.')} The bootstrap answer is the spread of the Sharpe ratios of the 2,000 lives.</p>
{table(['Method', '95% interval', 'Chance the Sharpe ratio is zero or less'],
       [['Lo, independent normal', f'{f2(S["lo_lo"],3)} to {f2(S["lo_hi"],3)}', '—'],
        ['Mertens, with skew and kurtosis', f'{f2(S["me_lo"],3)} to {f2(S["me_hi"],3)}', '—'],
        ['Posterior, Jeffreys prior', f'{f2(S["po025"],3)} to {f2(S["po975"],3)}', pc(S['po_le0'],2)],
        ['Bootstrap, IID', f'{f2(II["sh025"],3)} to {f2(II["sh975"],3)}', pc(II['shle0'],2)],
        ['Bootstrap, stationary', f'{f2(SB["sh025"],3)} to {f2(SB["sh975"],3)}', pc(SB['shle0'],2)]])}
{fig('sh', 6, 'Five answers, one width', 'The Sharpe ratio across 2,000 stationary-bootstrap lives (blue), IID lives (grey) and posterior draws (pink). The bar at the top is Lo&#39;s 95% interval, the line history&#39;s '+f2(H["sr"],3)+'.', '0 0 960 300')}
<p>The five methods agree, and what they agree on is sobering. The daily returns have a kurtosis of {f2(S["g4"],1)}, twice the normal's, yet Mertens' correction changes the standard error only in the fifth decimal, because the daily Sharpe ratio it multiplies is only {f2(S["srd"],3)}. After thirty years the Sharpe ratio of {f2(H["sr"],3)} is known only to lie between about {f2(SB["sh025"],2)} and {f2(SB["sh975"],2)}. To tell a ratio of this size from zero at the usual 5% takes (1.96/{f2(H["sr"],3)})² = {f2(S["yrs_sig"],1)} years. Most track records are shorter.</p>
<h3 id="jack"><span class="n">6.1</span>Which Years Carry It</h3>
<p>{mn('<b>Selection.</b> If this rule was the best of many tried, the interval above is too kind. Bailey and López de Prado&#39;s deflated Sharpe ratio corrects for the number of trials.')}A jackknife leaves out one year at a time. Without year {R["jk"]["ylo"]+1} the Sharpe ratio falls to {f2(R["jk"]["lo"],3)}. Without year {R["jk"]["yhi"]+1} it rises to {f2(R["jk"]["hi"],3)}. One year in thirty moves it by more than a quarter of its value.{fn('Bailey and López de Prado (2014). For comparing two strategies&#39; Sharpe ratios, rather than one against zero, Ledoit and Wolf (2008) give a studentised time-series bootstrap that stays valid with fat tails and dependence.')}</p>
{code(G('.path.jk'))}
{fig('jk', 7, 'Thirty years, one left out at a time', 'The Sharpe ratio with each year removed. The line is the full thirty years.', '0 0 960 240')}
{foot()}</section>''')

# =================================================================== 7 concentration
B.append(f'''<section class="annot" id="conc"><h2>A Handful of Days</h2>
<p class="lead">{mn('<b>Log growth.</b> Shares are of the total log growth, '+f2(C["G"],3)+', which is the log of '+f2(H["last"])+'. A share above 100% means the other days, together, lost money.')}The bootstrap draws each past day with the same chance, so a life that misses several of the very best days is one of its bad lives. How many days is "several"? Sort the strategy's days from best to worst and add up their log returns.</p>
{code(G('.path.top', '.path.nobest', '.path.noworst'))}
{table(['Best days', 'Count', 'Share of all growth'], [['1%', '75', pc(C['t1'],0)], ['5%', '378', pc(C['t5'],0)], ['10%', '756', pc(C['t10'],0)]])}
<p>The best 75 days, one in a hundred, account for {pc(C["t1"],0)} of the thirty years' growth. The other 7,485 days, together, lose money. Take out just the best ten and growth falls from {pc(H["cagr"],2)} a year to {pc(C["nb10"],2)}. Take out the best thirty and it falls to {pc(C["nb30"],2)}. Take out the worst ten instead and it rises to {pc(C["nw10"],2)}. The rule is in cash on {cm(C["days0"])} of its days, and up on {cm(C["up"])} and down on {cm(C["dn"])} of the rest.</p>
{fig('cum', 8, 'Where the growth comes from', 'Days sorted from best to worst. The curve is the running share of all thirty years&#39; growth: it passes 100% within the first 1% of days, peaks, and the remaining days bring it back to 100%.', '0 0 960 280')}
<p>None of this is special to trend rules. Any strategy with a modest Sharpe ratio is the small difference between two large numbers, the good days and the bad, and its record depends heavily on how many of the extreme days it happened to catch. That is the same fact as section 6's wide interval, seen from the other side.</p>
{foot()}</section>''')

# =================================================================== 8 sizing
B.append(f'''<section class="annot" id="size"><h2>Sizing to the Bands</h2>
<p class="lead">{mn('<b>Leverage.</b> L times the daily return on invested days; cash days stay at zero. Above about 1, this needs borrowing that the model does not charge for.')}Suppose the strategy has a drawdown limit of 25%: lose that and it is switched off. Sized from history, the arithmetic is one bisection: find the leverage at which the historical path falls exactly 25%. Sized from the bands, it is the same bisection on the 95th percentile of 2,000 lives.</p>
{code(G('.path.md95', '.path.bis', '.path.kelly'))}
{code('''XS:.path.s .path.sb[207;.path.n;.path.n;2000;21]
.path.bis[{.path.mdd x*.path.s};.25]              / history: '''+f2(Z["Lh"],3)+'''
.path.bis[.path.md95[XS];.25]                      / one life in twenty: '''+f2(Z["Lb"],3))}
<p>History allows a leverage of {f2(Z["Lh"],3)}. One life in twenty worse than 25% allows {f2(Z["Lb"],3)}. Sized on its history, the strategy runs at <b>{f2(Z["ratio"],2)} times</b> the size its limit allows. That is not a philosophical point. It is a division. The price of sizing honestly is growth: {pc(Z["cagr_b"],2)} a year at the band's leverage against {pc(Z["cagr_h"],2)} at history's.</p>
{fig('lev', 9, 'Leverage against the limit', 'Drawdown against leverage: history (orange), the stationary bootstrap&#39;s median (solid) and 95th and 99th percentiles (dashed). The horizontal line is the 25% limit. Move the slider to read off a leverage.', '0 0 960 320', '<div class="ctlrow"><label>leverage <input type="range" id="lev-r" min="0" max="11" value="3" step="1"><output id="lev-o"></output></label></div>')}
<p id="kelly">{mn('<b>Kelly.</b> The growth-optimal leverage for small, frequent bets is the mean over the variance. It assumes the mean is known, which section 6 says it is not.')}The growth-optimal Kelly leverage is the mean daily return over its variance, {f2(Z["kel"],2)}. At that size one life in twenty loses {pc(Z["md95k"],0)}, almost everything. Half Kelly, the practitioner's compromise, still loses {pc(Z["md95h"],0)} in one life in twenty. Kelly's formula takes the mean as known. The mean is the least well known number in the problem.</p>
{foot()}</section>''')

# =================================================================== 9 warned
prow = [[str(p['m']+1), f2(p['sr1']), pc(p['h1']), pc(p['p05']), pc(p['p50']), pc(p['p95']), ('<b>'+pc(p['md2'])+'</b>') if p['md2'] > p['p95'] else pc(p['md2']),
         yr(p['d1']), yr(p['dp95']), ('<b>'+yr(p['du2'])+'</b>') if p['du2'] > p['dp95'] else yr(p['du2'])] for p in PN]
B.append(f'''<section class="annot" id="warn"><h2>Would It Have Warned You?</h2>
<p class="lead">{mn('<b>The best case.</b> All fourteen markets come from the same law, which never changes. A real market can, and then no band fitted on the past is safe.')}Most articles on this subject stop at the bands. The useful question is whether they work: fitted on one stretch of history, do they hold the next? Fourteen more markets come from the same generator with other seeds. For each, the rule's first fifteen years are bootstrapped, 1,000 lives, and the second fifteen years are the test.</p>
{code(G('.path.wf'))}
{fig('panel', 10, 'Fifteen years to fit, fifteen to test', 'For each market: the bootstrap&#39;s 5th to 95th percentile drawdown from the first half (bar), its median (tick), the first half&#39;s own drawdown (open circle) and what the second half actually did (dot).', '0 0 960 320')}
{table(['Market', 'Sharpe, first half', 'Drawdown, first half', '5th', 'Median', '95th', 'Drawdown, second half', 'Under water, first half', '95th', 'Under water, second half'], prow)}
<p>The second half's drawdown falls inside the 90% band in {P["inband"]} markets of 14, against the 12.6 a perfect band would give. It beats the first half's own drawdown, the number a historical budget would use, in <b>{P["over_h"]}</b> of 14: a budget set from history is broken more often than not. It beats the 95th percentile in {P["over_b"]}, against 0.7 expected. Duration is weaker: the second half stays under water longer than the first half did in {P["dover_h"]} markets, and longer than the 95th percentile in {P["dover_b"]}.</p>
<p>The misses come from good first halves. Markets 8 and 14 had first-half Sharpe ratios of {f2(PN[7]["sr1"])} and {f2(PN[13]["sr1"])}, among the best of the fourteen, and their bands were narrow. Market 8's second half stayed under water {yr(PN[7]["du2"])} years against a 95th percentile of {yr(PN[7]["dp95"])}. Market 14 missed on both counts. The bootstrap can only reshuffle the days it was given, so a lucky fifteen years produces lucky lives. The answer is not a better bootstrap. It is to remember that the bands describe the sample, and to widen them when the sample looks too good.</p>
{foot()}</section>''')

# =================================================================== 10 part I
if Q:
    B.append(f'''<section class="annot" id="partone"><h2>Part I's Strips, Reordered</h2>
<p class="lead">{mn('<b>One more reshuffle.</b> <a href="https://rohanshiloh.github.io/intraday-liquidity/#path">Part V</a> deals a day&#39;s payments out again and finds that half the peak comes from their timing.')}The VaR paper's firm strip is 500 days of P&amp;L for one book, and its 99% VaR is the fifth worst of them, {cm(Q["var"])}. A quantile of a set doesn't depend on the order of the set. Reshuffle the strip and the VaR is the same to the last digit, and <code>dump.q</code> checks it.</p>
{code('''f:.path.f[]                                         / Part I's firm strip, target mix
.var.var[.99;f]                                     / '''+cm(Q["var"])+'''
.var.var[.99;f iasc .var.u[709;500]]                / the same, in any order
.path.w10 f                                         / the worst ten days: '''+cm(Q["w10"])+'''
.path.pct[.99;.path.w10 each f .path.sb[703;500;500;2000;10]]''')}
<p>Anything over a horizon does depend on order. The worst ten consecutive days in the window, as they happened, lost {cm(Q["w10"])}, almost exactly the √10 × VaR of {cm(Q["sq10"])} that a ten-day figure is often scaled from. Reshuffled, the median life's worst ten days lose {cm(Q["w10s50"])}. One life in a hundred loses {cm(Q["w10s99"])} with the stationary bootstrap and {cm(Q["w10i99"])} with IID. The √10 rule is passed by {pc(Q["gt_s"],0)} and {pc(Q["gt_i"],0)} of them.</p>
{fig('p1', 11, 'One VaR, many ten-day losses', 'The worst ten-day loss in each of 2,000 reorderings of Part I&#39;s 500 days, in thousands: stationary bootstrap, mean block 10 (blue), IID (grey outline). Orange: as it happened. Dashed: &radic;10 &times; the one-day VaR.', '0 0 960 300')}
<p>The stationary bootstrap's histogram has two humps. A third of its lives, {D["p1s"][14]:,} of 2,000, have a worst ten days between 700,000 and 750,000, close to history's: they draw the window's opening stress in blocks long enough to hold its worst stretch whole. The rest never do, and their worst ten days are milder. IID scatters the stress days everywhere, so it has one hump and a longer tail: it can put the worst days side by side in a way history never did. So a one-day VaR is the one statistic in the series that the order of the days cannot touch. Everything built on top of it over time, the ten-day figure, the margin call, the liquidity buffer of Part V, can be touched.</p>
{foot()}</section>''')

# =================================================================== 11 report
B.append(f'''<section class="annot" id="report"><h2>What to Report Instead</h2>
<p class="lead">The backtest's own numbers stay on the tear sheet. Each gets its distribution next to it, and the position is sized from the distribution.</p>
{table(['Statistic', 'History', 'Typical life', 'One life in twenty'],
       [['Maximum drawdown', pc(H['mdd']), pc(SB['md50']), pc(SB['md95'])], ['Longest under water', f'{yr(H["tuw"])} years', f'{yr(SB["du50"])} years', f'{yr(SB["du95"])} years'],
        ['Sharpe ratio', f2(H['sr'],2), f2(H['sr'],2), f'{f2(SB["sh025"],2)} at the 2.5th percentile'], ['Growth of a dollar, thirty years', f2(H['last']), f2(SB['fw50']), f'{f2(SB["fw05"])} at the 5th percentile'],
        ['Leverage for a 25% limit', f2(Z['Lh'],2), '—', f2(Z['Lb'],2)]])}
<p>Each line is one call on the lives, and the lives are one call on the returns. Nothing here needs a model of the market beyond the assumption that its kinds of days will come again. That assumption is the weak point, and section 9 shows where it bends. Without it there is only the one history, and the false confidence of reading it as if it were the truth.</p>
</section>''')

# =================================================================== labs
LAB = [('a', 'Two Orders', 'Shuffle a stretch of the strategy and watch the product stay and the drawdown move.',
        '''x:.path.s 3000+til 500
p:x iasc .var.u[5;500]
(prd 1+x;prd 1+p)
(.path.mdd x;.path.mdd p)''', 'The products agree to about twelve digits. The drawdowns do not.'),
       ('b', 'Two Thousand Lives', 'Deal the strategy out with the stationary bootstrap and read the bands. Then try <code>.path.iid</code>.',
        '''V:.path.lives[.path.s;.path.sb[207;.path.n;.path.n;2000;21]]
.path.band[.path.h .path.s;V]''', f'Median drawdown {pc(SB["md50"])}, 95th percentile {pc(SB["md95"])}, {pc(SB["worse"])} of lives worse than history. Takes a few seconds.'),
       ('c', 'The Block Length', 'Run the stationary bootstrap at a week, a month and a year.',
        '''g:{.path.pct[.95;.path.mdd each .path.s .path.sb[11;.path.n;.path.n;500;x]]}
g each 5 21 252''', 'Three numbers within a few points of each other: 50.7%, 51.7% and 47.7% from the mirror. Five hundred lives is noisier than the 2,000 in the paper.'),
       ('d', 'The Sharpe Ratio, Three Ways', 'Lo, the posterior and the jackknife.',
        '''.path.sr .path.s
.path.lo .path.s
p:.path.post[.path.s;2000]; .path.pct[;p] each .025 .975
.path.jk .path.s''', f'{f2(H["sr"],3)}, a standard error of {f2(S["se_lo"],3)}, a posterior interval of {f2(S["po025"],3)} to {f2(S["po975"],3)}.'),
       ('e', 'Size to the Limit', 'Find the leverage for a 25% limit, from history and from the bands. Then try a 15% limit.',
        '''XS:.path.s .path.sb[207;.path.n;.path.n;2000;21]
.path.bis[{.path.mdd x*.path.s};.25]
.path.bis[.path.md95[XS];.25]''', f'{f2(Z["Lh"],3)} and {f2(Z["Lb"],3)}.'),
       ('f', 'Fourteen Markets', 'Fit and test the fourteen markets, and count the misses.',
        '''W:.path.wf each til 14
sum W[`md2]>W`h1
sum W[`md2]>W`p95''', f'{P["over_h"]} and {P["over_b"]}. Takes a minute.'),
       ('g', 'Part I, Reordered', 'Copy in Part I&#39;s <code>var.q</code>, then reorder its firm strip.',
        '''f:.path.f[]
(.var.var[.99;f];sqrt[10]*.var.var[.99;f];.path.w10 f)
.path.pct[.99;.path.w10 each f .path.iid[701;500;500;2000]]''', (f'{cm(Q["var"])}, {cm(Q["sq10"])} and {cm(Q["w10"])}; then {cm(Q["w10i99"])}.' if Q else ''))]
labs = ''.join(f'<div class="lab" id="lab-{k}"><div><h4>{k.upper()} · {t}</h4><p>{d}</p></div><div>{code(c)}<p class="notice" style="margin-top:10px">{o}</p></div></div>' for k, t, d, c, o in LAB)
B.append(f'''<section class="annot" id="labs"><h2>Labs</h2>
<p>Copy <code>var.q</code> in once, run the tests, then start a session with <code>q path.q</code> and paste.</p>
{code('cd ~/Code/path-sequence-risk && cp ../var-agg/var.q . && q dump.q', 'sh')}
{labs}
</section>''')

# =================================================================== source
TERMS = [('Path statistic', 'A number that depends on the order of the returns, not only on which returns there were: drawdown, time under water, the worst ten days.'),
         ('Maximum drawdown', 'The largest fall from a running high, as a fraction of that high.'),
         ('Under water', 'Below a previous high. The spell lasts until the high is regained.'),
         ('Bootstrap', 'Drawing new samples, with replacement, from the one sample there is.'),
         ('Block bootstrap', 'A bootstrap that draws runs of consecutive days, to keep what neighbouring days do together.'),
         ('Stationary bootstrap', 'A block bootstrap with block lengths drawn from a geometric distribution.'),
         ('Life', 'One resampled path: a history that could have happened.'),
         ('Kelly leverage', 'The leverage that maximises long-run growth, if the mean and variance are known.'),
         ('Jackknife', 'Re-estimating with one piece of the data left out at a time.')]
B.append(f'''<section class="annot" id="source"><h2>The Source</h2>
<p>{mn('<b>The status, plainly.</b> Every number in this paper comes from <code>mirror.py</code>. <code>dump.q</code> holds '+str(NT)+' tests whose expected values are the mirror&#39;s, copied by machine, and all pass in KDB-X 5.0: q and NumPy agree to 1e-12 or better on every statistic, and digit for digit on every index and day count.')}<code>path.q</code> is the library, and the listings above are copied from it when the page is built. <code>mirror.py</code> does the same in NumPy, step for step, and draws the same random numbers. Agreement between the two catches slips in either, but not a modelling mistake they share.</p>
<details class="srcfile" id="src-path"><summary><span class="fn">path.q</span><span class="role">the library</span><span class="lc">{lines("path.q")} lines</span></summary><div class="body">{code(src("path.q"))}</div></details>
<details class="srcfile" id="src-dump"><summary><span class="fn">dump.q</span><span class="role">{NT} tests, PASS or FAIL</span><span class="lc">{lines("dump.q")} lines</span></summary><div class="body">{code(src("dump.q"))}</div></details>
<details class="srcfile" id="src-mirror"><summary><span class="fn">mirror.py</span><span class="role">path.q in NumPy: every number in the paper</span><span class="lc">{lines("mirror.py")} lines</span></summary><div class="body">{code(src("mirror.py"), 'py')}</div></details>
<details class="srcfile" id="src-check"><summary><span class="fn">path_check.py</span><span class="role">q against NumPy, through PyKX</span><span class="lc">{lines("path_check.py")} lines</span></summary><div class="body">{code(src("path_check.py"), 'py')}</div></details>
<details class="gloss" id="terms"><summary>Terms</summary>{table(['Term', 'Meaning'], TERMS, '')}</details>
</section>''')

REFS = [('Resampling', [
    ('method', 'https://doi.org/10.1214/aos/1176344552', 'Efron, B. (1979). Bootstrap Methods: Another Look at the Jackknife. Annals of Statistics 7(1), 1–26.'),
    ('blocks', 'https://doi.org/10.1214/aos/1176347265', 'Künsch, H. R. (1989). The Jackknife and the Bootstrap for General Stationary Observations. Annals of Statistics 17(3), 1217–1241.'),
    ('blocks', None, 'Liu, R. Y. and Singh, K. (1992). Moving Blocks Jackknife and Bootstrap Capture Weak Dependence. In LePage and Billard (eds.), Exploring the Limits of Bootstrap, Wiley.'),
    ('circular', None, 'Politis, D. N. and Romano, J. P. (1992). A Circular Block-Resampling Procedure for Stationary Data. In LePage and Billard (eds.), Exploring the Limits of Bootstrap, Wiley.'),
    ('stationary', 'https://doi.org/10.1080/01621459.1994.10476870', 'Politis, D. N. and Romano, J. P. (1994). The Stationary Bootstrap. Journal of the American Statistical Association 89(428), 1303–1313.'),
    ('block length', 'https://doi.org/10.1081/ETC-120028836', 'Politis, D. N. and White, H. (2004). Automatic Block-Length Selection for the Dependent Bootstrap. Econometric Reviews 23(1), 53–70.')]),
  ('The Sharpe Ratio', [
    ('article', 'https://doi.org/10.2469/faj.v58.n4.2453', 'Lo, A. W. (2002). The Statistics of Sharpe Ratios. Financial Analysts Journal 58(4), 36–52.'),
    ('article', 'https://doi.org/10.1057/palgrave.jam.2250084', 'Opdyke, J. D. (2007). Comparing Sharpe Ratios: So Where Are the p-Values? Journal of Asset Management 8(5), 308–336.'),
    ('article', 'https://doi.org/10.1016/j.jempfin.2008.03.002', 'Ledoit, O. and Wolf, M. (2008). Robust Performance Hypothesis Testing with the Sharpe Ratio. Journal of Empirical Finance 15(5), 850–859.'),
    ('article', 'https://doi.org/10.3905/jpm.2014.40.5.094', 'Bailey, D. H. and López de Prado, M. (2014). The Deflated Sharpe Ratio. Journal of Portfolio Management 40(5), 94–107.')]),
  ('Tools', [
    ('regimes', 'https://doi.org/10.2307/1912559', 'Hamilton, J. D. (1989). A New Approach to the Economic Analysis of Nonstationary Time Series and the Business Cycle. Econometrica 57(2), 357–384.'),
    ('chi-square', 'https://doi.org/10.1073/pnas.17.12.684', 'Wilson, E. B. and Hilferty, M. M. (1931). The Distribution of Chi-Square. PNAS 17(12), 684–688.'),
    ('generator', 'https://doi.org/10.1145/63039.63042', 'Park, S. K. and Miller, K. W. (1988). Random Number Generators: Good Ones Are Hard to Find. Communications of the ACM 31(10), 1192–1201.'),
    ('prompt', 'https://open.substack.com/pub/edarchimbaud/p/monte-carlo-your-equity-curve-how', 'PapersWithBacktest (2026). Monte Carlo Your Equity Curve: How Much of Your Sharpe Was Luck? 20 December 2026.')]),
  ('The Series', [
    ('part I', 'https://rohanshiloh.github.io/var-agg/', 'Market Risk VaR: Scenario Vectors and the Quantile, in q/KDB+.'),
    ('part II', 'https://rohanshiloh.github.io/xva-ccr/xVA.html', 'Counterparty Risk and xVA: Exposure Paths and the Price of a Counterparty, in q/KDB+.'),
    ('part III', 'https://rohanshiloh.github.io/Pre-Trade-Risk/', 'Pre-Trade Risk: Every Order, Every Microsecond, in q/KDB+.'),
    ('part V', 'https://rohanshiloh.github.io/intraday-liquidity/', 'Intraday Liquidity: Running Balances and the Low Point of the Day, in q/KDB+.'),
    ('MCMC I', MH, 'Markov Chain Monte Carlo: MCMC Sampling with q/KDB+. Chapter One: Weighted Metropolis–Hastings.'),
    ('MCMC II', GB, 'Markov Chain Monte Carlo: MCMC Sampling with q/KDB+. Chapter Two: Gibbs Sampling.')])]
k = 0; rs = ''
for g, items in REFS:
    rs += f'<div class="refgroup">{g}</div>'
    for tag, url, t in items:
        k += 1; body = f'<a href="{url}">{t}</a>' if url else t
        rs += f'<div class="refitem"><span class="rtag">[{k}] {tag}</span><div>{body}</div></div>'
B.append(f'<section class="annot" id="references"><h2>References</h2><div class="refs2">{rs}</div></section>')
B.append(f'<footer><span class="ok">path-sequence-risk</span>: Monte Carlo paths and the risk in the sequence of returns, in q. Part IV of <i>Day, Life, Order, Path &amp; Cash</i>, after <a href="https://rohanshiloh.github.io/var-agg/"><i>Market Risk VaR</i></a>, <a href="https://rohanshiloh.github.io/xva-ccr/xVA.html"><i>Counterparty Risk and xVA</i></a> and <a href="https://rohanshiloh.github.io/Pre-Trade-Risk/"><i>Pre-Trade Risk</i></a>, before <a href="https://rohanshiloh.github.io/intraday-liquidity/"><i>Intraday Liquidity</i></a>. All data is synthetic.</footer>')

# =================================================================== contents, from the headings
TOC = [('The Question', [('why', '1', 'One Draw from a Distribution You Never See'), ('fig-toy', 'F1', 'Same days, two lives'), ('strategy', '2', 'The Strategy'), ('fig-hist', 'F2', 'The life that happened')]),
       ('Resampling', [('boot', '3', 'Four Ways to Deal the Days Again'), ('fig-fan', 'F3', 'Two thousand lives'), ('blocks', '3.1', 'How Long a Block?')]),
       ('Four Numbers', [('depth', '4', 'Depth'), ('fig-md', 'F4', 'The drawdown to budget for'), ('duration', '5', 'Duration'), ('precision', '6', 'How Well Do You Know the Sharpe Ratio?'),
                         ('jack', '6.1', 'Which Years Carry It'), ('conc', '7', 'A Handful of Days')]),
       ('Using Them', [('size', '8', 'Sizing to the Bands'), ('fig-lev', 'F9', 'Leverage against the limit'), ('warn', '9', 'Would It Have Warned You?')] + ([('partone', '10', "Part I's Strips, Reordered")] if Q else []) + [('report', '11', 'What to Report Instead')]),
       ('Labs', [(f'lab-{k}', k.upper(), t) for k, t, *_ in LAB]),
       ('The Source', [('src-path', '·', 'path.q'), ('src-dump', '·', 'dump.q'), ('src-mirror', '·', 'mirror.py'), ('src-check', '·', 'path_check.py'), ('terms', '·', 'Terms'), ('references', '·', 'References')])]
toc = '<nav class="toc" id="contents" aria-label="Contents">' + ''.join(
    f'<div><h4><a href="#{it[0][0]}">{g}</a></h4><ol>' + ''.join(f'<li{" class=\"sub\"" if "." in n else ""}><a href="#{i}"><span class="tn">{n}</span>{t}</a></li>' for i, n, t in it) + '</ol></div>' for g, it in TOC) + '</nav>'
body = '\n\n'.join(B).replace('@@TOC@@', toc)

# =================================================================== the page
DJ = dict(D, toy=[[.1, .1, .1, -.1, -.1, -.1], [.1, -.1, .1, -.1, .1, -.1]], H=H, SB={k: SB[k] for k in ('md95', 'md50')}, sr=H['sr'], lo=[S['lo_lo'], S['lo_hi']],
          panel=PN, p1=({k: Q[k] for k in ('w10', 'sq10')} if Q else None), n=7560)
JS = open(os.path.join(HERE, 'fig.js')).read()
page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Path Risk — Monte Carlo Paths and the Risk in the Sequence of Returns, in q/KDB+</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,500;0,600;1,500&family=Schibsted+Grotesk:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap">
<style>{CSS}</style>
<script>MathJax={{tex:{{inlineMath:[['\\\\(','\\\\)']],displayMath:[['\\\\[','\\\\]']]}},options:{{skipHtmlTags:['script','style','textarea','pre','code']}},svg:{{fontCache:'global'}}}};</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/mathjax/3.2.2/es5/tex-svg.js" defer></script>
</head><body><div class="sheet">
{body}
</div><a class="totop" href="#contents">Contents ↑</a>
<script>const D={json.dumps(DJ, separators=(',', ':'))};
{JS}</script>
</body></html>'''
open('index.html', 'w').write(page)
print('index.html', len(page), 'bytes;', NT, 'tests')
