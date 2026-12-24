const $=i=>document.getElementById(i);
function nice(lo,hi,k=6){const r=hi-lo||1,p=Math.pow(10,Math.floor(Math.log10(r/4)));const s=[1,2,2.5,5,10].map(m=>m*p).find(m=>r/m<=k);const o=[];for(let v=Math.ceil(lo/s-1e-9)*s;v<=hi+1e-9;v+=s)o.push(+v.toFixed(6));return o}
// axes: a box [l,r,t,b] with x and y ranges; fx and fy format the tick labels
function axes(o){const {l=60,r=940,t=18,b=262,x0,x1,y0,y1,fx=v=>v,fy=v=>v,xl='',yl='',xt,yt}=o;
 const X=v=>l+(v-x0)/(x1-x0)*(r-l),Y=v=>t+(y1-v)/(y1-y0)*(b-t);let g='';
 (yt||nice(y0,y1)).forEach(v=>g+=`<line x1="${l}" x2="${r}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="${l-8}" y="${Y(v)+4}" text-anchor="end" fill="var(--muted)">${fy(v)}</text>`);
 (xt||nice(x0,x1,8)).forEach(v=>g+=`<text x="${X(v)}" y="${b+20}" text-anchor="middle" fill="var(--muted)">${fx(v)}</text>`);
 if(xl)g+=`<text x="${r}" y="${b+38}" text-anchor="end" fill="var(--muted)">${xl}</text>`;if(yl)g+=`<text x="${l+4}" y="${t-4}" fill="var(--muted)">${yl}</text>`;
 return{g,X,Y,l,r,t,b}}
const line=(A,xs,ys,c,w=1.8,d='',op=1)=>`<path d="${xs.map((x,i)=>(i?'L':'M')+A.X(x).toFixed(1)+' '+A.Y(ys[i]).toFixed(1)).join('')}" fill="none" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" ${d?`stroke-dasharray="${d}"`:''} opacity="${op}"/>`;
const vline=(A,x,c,t,d='',w=2.5)=>`<line x1="${A.X(x)}" x2="${A.X(x)}" y1="${A.t}" y2="${A.b}" stroke="${c}" stroke-width="${w}" ${d?`stroke-dasharray="${d}"`:''}/>`+(t?`<text x="${A.X(x)+7}" y="${A.t+14}" fill="${c}">${t}</text>`:'');
const hline=(A,y,c,t,d='6 4')=>`<line x1="${A.l}" x2="${A.r}" y1="${A.Y(y)}" y2="${A.Y(y)}" stroke="${c}" stroke-width="1.6" stroke-dasharray="${d}"/>`+(t?`<text x="${A.r}" y="${A.Y(y)-6}" text-anchor="end" fill="${c}">${t}</text>`:'');
function leg(a,x,y){let s='';a.forEach(([t,c,d])=>{s+=`<line x1="${x}" x2="${x+20}" y1="${y-4}" y2="${y-4}" stroke="${c}" stroke-width="3" ${d?`stroke-dasharray="${d}"`:''}/><text x="${x+26}" y="${y}" fill="var(--fg)">${t}</text>`;x+=46+t.length*7.4});return s}
// a histogram: counts h over bins starting at x0, width w; fill or outline
function bars(A,h,x0,w,c,fill=true){let s='';if(fill)h.forEach((n,i)=>s+=`<rect x="${A.X(x0+i*w)+.5}" y="${A.Y(n)}" width="${Math.max(A.X(x0+w)-A.X(x0)-1,1)}" height="${A.b-A.Y(n)}" fill="${c}" opacity=".55"/>`);
 else{let d=`M${A.X(x0)} ${A.b}`;h.forEach((n,i)=>d+=`V${A.Y(n).toFixed(1)}H${A.X(x0+(i+1)*w).toFixed(1)}`);s+=`<path d="${d}V${A.b}" fill="none" stroke="${c}" stroke-width="1.8"/>`}return s}
const P=v=>Math.round(v*100)+'%',W=v=>Math.exp(v).toFixed(v<1.6?1:0),yrs=D.n/252;

// 1: the toy
(function(){const w=D.toy.map(r=>{let x=1,o=[1];r.forEach(v=>o.push(x*=1+v));return o}),xs=[0,1,2,3,4,5,6];
 const A=axes({x0:0,x1:6,y0:.95,y1:1.35,b:200,fy:v=>v.toFixed(2),xl:'day',xt:xs});
 $('fig-toy-s').innerHTML=A.g+line(A,xs,w[0],'var(--s1)',2.6)+line(A,xs,w[1],'var(--s0)',2.6)+leg([['good days first: drawdown 27.1%','var(--s1)'],['alternating: 11.8%','var(--s0)']],380,30)})();

// 2: the life that happened
(function(){const xs=D.histW.map((_,i)=>i*42/252),A=axes({x0:0,x1:yrs,y0:0,y1:Math.max(...D.histW)+.05,b:170,fy:v=>Math.round(Math.exp(v)),yt:[1,2,3,4,5].map(Math.log),yl:'wealth, log scale'});
 const xd=D.histDD.map((_,i)=>i*10/252),B=axes({x0:0,x1:yrs,y0:-.32,y1:0,t:200,b:310,fy:P,fx:v=>v,xl:'years'});
 const s0=D.H.tuw_span[0]/252,s1=D.H.tuw_span[1]/252;let sh=`<rect x="${A.X(s0)}" y="${A.t}" width="${A.X(s1)-A.X(s0)}" height="${B.b-A.t}" fill="var(--sig)" opacity=".09"/>`;
 const m=D.H.mdd_at[1]/252;$('fig-hist-s').innerHTML=sh+A.g.replace(/<text[^>]*y="190"[^>]*>[^<]*<\/text>/g,'')+line(A,xs,D.histW,'var(--sig)',2.4)+B.g+line(B,xd,D.histDD,'var(--s0)',1.4)+
 `<circle cx="${B.X(m)}" cy="${B.Y(-D.H.mdd)}" r="4.5" fill="var(--s1)"/><text x="${B.X(m)+9}" y="${B.Y(-D.H.mdd)+4}" fill="var(--s1)">−${(100*D.H.mdd).toFixed(1)}%</text>`})();

// 3: the fan
(function(){const xs=D.histW.map((_,i)=>i*42/252);let hi=-9,lo=9;D.fanW.forEach(p=>p.forEach(v=>{hi=Math.max(hi,v);lo=Math.min(lo,v)}));
 const A=axes({x0:0,x1:yrs,y0:Math.min(lo,-.4),y1:hi,b:318,fy:W,xl:'years',yl:'wealth, log scale',yt:[-.5,0,Math.log(2),Math.log(5),Math.log(10),Math.log(20),Math.log(50)].filter(v=>v<=hi&&v>=Math.min(lo,-.4))});
 let s=A.g;D.fanW.forEach(p=>s+=line(A,xs,p,'var(--s0)',.8,'',.28));s+=line(A,xs,D.fanB[0],'var(--fg)',1.6,'6 4')+line(A,xs,D.fanB[2],'var(--fg)',1.6,'6 4')+line(A,xs,D.fanB[1],'var(--fg)',1.8);
 s+=line(A,xs,D.histW,'var(--sig)',3);$('fig-fan-s').innerHTML=s+leg([['history','var(--sig)'],['median','var(--fg)'],['5th and 95th','var(--fg)','6 4']],80,34)})();

// 4: drawdown histogram
(function(){const m=Math.max(...D.mdH,...D.mdHi),A=axes({x0:.1,x1:.8,y0:0,y1:m*1.08,fx:P,xl:'maximum drawdown',yl:'lives'});
 $('fig-md-s').innerHTML=A.g+bars(A,D.mdH,.1,.02,'var(--s0)')+bars(A,D.mdHi,.1,.02,'var(--muted)',false)+vline(A,D.H.mdd,'var(--sig)','history '+(100*D.H.mdd).toFixed(1)+'%')+vline(A,D.SB.md95,'var(--s1)','1 in 20: '+(100*D.SB.md95).toFixed(1)+'%','6 4',2)})();

// 5: duration histogram
(function(){const m=Math.max(...D.duH),A=axes({x0:0,x1:30,y0:0,y1:m*1.08,xl:'longest spell under water, years',yl:'lives'});
 $('fig-du-s').innerHTML=A.g+bars(A,D.duH,0,1,'var(--s0)')+vline(A,D.H.tuw/252,'var(--sig)','history '+(D.H.tuw/252).toFixed(1)+' years')})();

// 6: the Sharpe ratio
(function(){const m=Math.max(...D.shH.sb,...D.shH.iid,...D.shP),A=axes({x0:-.3,x1:1.3,t:62,y0:0,y1:m*1.08,fx:v=>v.toFixed(1),xl:'Sharpe ratio',yl:''});
 let s=A.g+bars(A,D.shH.sb,-.3,.04,'var(--s0)')+bars(A,D.shH.iid,-.3,.04,'var(--muted)',false)+bars(A,D.shP,-.3,.04,'var(--s1)',false)+vline(A,D.sr,'var(--sig)','');
 s+=`<line x1="${A.X(D.lo[0])}" x2="${A.X(D.lo[1])}" y1="50" y2="50" stroke="var(--fg)" stroke-width="3"/><text x="${A.X(D.lo[1])+8}" y="54" fill="var(--fg)">Lo, 95%</text>`;
 $('fig-sh-s').innerHTML=s+leg([['stationary','var(--s0)'],['IID','var(--muted)'],['posterior','var(--s1)']],70,22)})();

// 7: jackknife
(function(){const A=axes({x0:.5,x1:30.5,y0:.3,y1:.56,b:200,fy:v=>v.toFixed(2),xl:'year left out',xt:[1,5,10,15,20,25,30]});let s=A.g;
 D.jk.forEach((v,i)=>s+=`<rect x="${A.X(i+.6)}" y="${A.Y(Math.max(v,D.sr))}" width="${A.X(1.4)-A.X(.6)}" height="${Math.abs(A.Y(v)-A.Y(D.sr))}" fill="${v<D.sr?'var(--s1)':'var(--s0)'}" opacity=".7"/>`);
 $('fig-jk-s').innerHTML=s+hline(A,D.sr,'var(--sig)','','')+`<text x="${A.l+4}" y="12" fill="var(--sig)">all thirty years: ${D.sr.toFixed(3)}</text>`})();

// 8: where the growth comes from
(function(){const xs=D.cum.map((_,i)=>i*20/D.n),m=Math.max(...D.cum),A=axes({x0:0,x1:1,y0:0,y1:Math.ceil(m),fx:P,fy:v=>Math.round(v*100)+'%',xl:'share of days, best first',yl:'share of growth'});
 $('fig-cum-s').innerHTML=A.g+hline(A,1,'var(--muted)','100%')+line(A,xs,D.cum,'var(--s0)',2.4)+vline(A,.01,'var(--s1)','best 1%','2 3',1.5)})();

// 9: leverage, with a slider
(function(){const L=D.lev.map(r=>r[0]),A=axes({x0:0,x1:3,y0:0,y1:1,b:282,fx:v=>v+'×',fy:P,xl:'leverage',yl:'maximum drawdown'});
 const base=A.g+hline(A,.25,'var(--muted)','limit 25%')+line(A,L,D.lev.map(r=>r[1]),'var(--sig)',2.4)+line(A,L,D.lev.map(r=>r[2]),'var(--s0)',2.4)+line(A,L,D.lev.map(r=>r[3]),'var(--s0)',1.8,'6 4')+line(A,L,D.lev.map(r=>r[4]),'var(--s1)',1.6,'2 3')+
  leg([['history','var(--sig)'],['median','var(--s0)'],['95th','var(--s0)','6 4'],['99th','var(--s1)','2 3']],80,34);
 const r=$('lev-r');function d(){const v=D.lev[+r.value];$('fig-lev-s').innerHTML=base+vline(A,v[0],'var(--fg)','','',1.2)+[1,2,3].map(k=>`<circle cx="${A.X(v[0])}" cy="${A.Y(v[k])}" r="5" fill="${k==1?'var(--sig)':'var(--s0)'}"/>`).join('');
  $('lev-o').textContent=`${v[0]}× · drawdown: history ${P(v[1])}, median ${P(v[2])}, 1 in 20 ${P(v[3])} · growth ${(100*v[8]).toFixed(1)}% a year`}r.oninput=d;d()})();

// 10: fourteen markets
(function(){const A=axes({x0:.4,x1:14.6,y0:.1,y1:.7,fy:P,xl:'market',xt:[...Array(14)].map((_,i)=>i+1)});let s=A.g;
 D.panel.forEach((p,i)=>{const x=A.X(i+1),miss=p.md2>p.p95;s+=`<rect x="${x-9}" y="${A.Y(p.p95)}" width="18" height="${A.Y(p.p05)-A.Y(p.p95)}" fill="var(--s0)" opacity=".25"/><line x1="${x-11}" x2="${x+11}" y1="${A.Y(p.p50)}" y2="${A.Y(p.p50)}" stroke="var(--s0)" stroke-width="2"/>`+
  `<circle cx="${x}" cy="${A.Y(p.h1)}" r="5.5" fill="none" stroke="var(--fg)" stroke-width="1.8"/><circle cx="${x}" cy="${A.Y(p.md2)}" r="5" fill="${miss?'var(--s1)':'var(--sig)'}"><title>market ${i+1}: second half ${P(p.md2)}, band ${P(p.p05)} to ${P(p.p95)}</title></circle>`});
 $('fig-panel-s').innerHTML=s+leg([['5th to 95th, first half','var(--s0)'],['second half','var(--sig)'],['above the 95th','var(--s1)']],80,34)+`<circle cx="620" cy="30" r="5.5" fill="none" stroke="var(--fg)" stroke-width="1.8"/><text x="632" y="34" fill="var(--fg)">first half&#39;s own</text>`})();

// 11: Part I reordered
(function(){if(!D.p1)return;const m=Math.max(...D.p1s,...D.p1i),A=axes({x0:0,x1:1500,y0:0,y1:m*1.08,xl:'worst ten-day loss, thousands',yl:'reorderings'});
 $('fig-p1-s').innerHTML=A.g+bars(A,D.p1s,0,50,'var(--s0)')+bars(A,D.p1i,0,50,'var(--muted)',false)+vline(A,D.p1.w10/1e3,'var(--sig)','as it happened')+vline(A,D.p1.sq10/1e3,'var(--s1)','','6 4',2)})();

document.querySelectorAll('.code button').forEach(b=>b.onclick=()=>{navigator.clipboard.writeText(b.nextElementSibling.innerText);b.textContent='copied';setTimeout(()=>b.textContent='copy',1200)});
(function(){const b=$('themebtn'),m=['auto','light','dark'];let i=0;b.onclick=()=>{i=(i+1)%3;if(i)document.documentElement.dataset.theme=m[i];else delete document.documentElement.dataset.theme;b.textContent='Theme: '+m[i]}})();
