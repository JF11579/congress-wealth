"""Build the chart page from the summary CSVs (build_summary.py, build_years.py and compare_market.py).

Usage: python3 scripts/make_charts.py SUMMARY_DIR OUTPUT.html
The page contains data, so keep it out of the repository.
"""
import csv, json, sys
from pathlib import Path

TEMPLATE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Congress wealth pilot</title>
<meta name="claude:search" content="Charts for a pilot of 20 members of Congress: growth compared with the stock market, estimated net worth year by year, net worth by asset type in an early filing and in 2025, 2025 income by source, and outside income by year. Built from official financial disclosures, with ranges, exact tables and a list of limits.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@700&family=Inter:wght@400;600&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#191919);--ink:light-dark(#191919,#efefef);--mute:light-dark(#5c5c5c,#a8a8a8);--line:light-dark(#dedede,#3a3a3a);--zero:light-dark(#777,#999);
--blue:light-dark(#257de0,#338ced);--orange:light-dark(#f47230,#e76624);--aqua:light-dark(#00b894,#00a888);--yellow:light-dark(#f2a600,#d28e05);--magenta:light-dark(#ee7fac,#e24d8b);--green:light-dark(#008a17,#0aac23);--violet:light-dark(#6a4ce2,#9887ef);--gray:light-dark(#8b8b8b,#7f7f7f)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}
.in{max-width:1080px;margin:auto;padding:0 16px}
header{background:#00463c;color:#fff;padding:40px 0 32px}
h1{font:700 clamp(32px,5vw,48px)/1.05 "Inter Tight",Inter,sans-serif;margin:0 0 14px;max-width:20ch;text-wrap:balance}
header p{max-width:68ch;margin:0}
h2{font:700 28px/1.15 "Inter Tight",Inter,sans-serif;margin:44px 0 8px}h3{font-size:16px;margin:28px 0 6px}
p{max-width:70ch;margin:0 0 12px}
.key{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px;margin:14px 0 0}
.key span{display:inline-flex;align-items:center;gap:7px}.key i{width:14px;height:12px;border-radius:3px}.key .rng{height:2px;width:22px;border-radius:0;background:var(--ink)}
.row{display:grid;grid-template-columns:150px minmax(0,1fr) 170px;gap:0 14px;align-items:center;padding:7px 0;border-top:1px solid var(--line)}
.who{font-weight:600}.who small{display:block;font-weight:400;color:var(--mute);font-size:13px}
.bar{display:grid;grid-template-columns:42px minmax(0,1fr);align-items:center;gap:8px;font-size:13px;color:var(--mute);padding:6px 0;border-radius:4px;outline-offset:1px}
.bar:hover,.bar:focus-visible{background:color-mix(in srgb,var(--ink) 7%,transparent)}
.plot{position:relative;height:24px}
.plot b{position:absolute;top:0;height:14px;border-right:2px solid var(--bg)}.plot b.end{border-right:0;border-radius:0 4px 4px 0}.plot b.neg{border-right:0;border-radius:4px 0 0 4px}
.plot u{position:absolute;top:19px;height:2px;background:var(--ink)}.plot u::after{content:"";position:absolute;left:var(--m);top:-3px;width:8px;height:8px;margin-left:-4px;border-radius:50%;background:var(--ink)}
.plot s{position:absolute;top:-6px;bottom:-6px;width:1px;background:var(--line)}.plot s.z{background:var(--zero)}
.val{font-size:14px;font-variant-numeric:tabular-nums}.val div{height:36px;line-height:1.1;display:flex;flex-direction:column;justify-content:center}.val small{color:var(--mute);font-size:13px}
.axis{display:grid;grid-template-columns:150px minmax(0,1fr) 170px;gap:0 14px;font-size:13px;color:var(--mute)}.axis div{position:relative;height:22px;margin-left:50px;grid-column:2}.axis span{position:absolute;transform:translateX(-50%);white-space:nowrap}
#tip{position:fixed;z-index:9;pointer-events:none;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:8px;padding:10px 12px;font-size:14px;box-shadow:0 6px 20px #0003;max-width:300px}
#tip p{margin:0;display:flex;gap:8px;align-items:center}#tip i{width:12px;height:3px;flex:none}#tip strong{min-width:62px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:26px 22px;margin:22px 0}
.cell strong{display:block;line-height:1.2}.cell small{color:var(--mute);font-size:13px}.cell svg{display:block;width:100%;height:150px;touch-action:pan-y}
.mk{position:relative;height:30px;margin-left:0;overflow:hidden;border-radius:4px}.mk i,.mk b,.mk u,.mk s{position:absolute}.mk i{top:3px;bottom:3px;background:light-dark(#d9d9d9,#444)}.mk b{top:10px;height:10px;background:var(--blue);border-radius:4px;min-width:4px}.mk u{top:9px;width:12px;height:12px;margin-left:-6px;border-radius:50%;background:var(--blue);border:2px solid var(--bg)}.mk s{top:0;bottom:0;width:2px;background:var(--ink)}
.row .mk:focus-visible{outline:2px solid var(--blue)}.axis.m div{margin-left:0}@media(max-width:700px){#c3 .row,.axis.m{grid-template-columns:minmax(0,1fr) 84px}.axis.m span:nth-child(even){display:block}}
svg text{font:13px Inter,system-ui,sans-serif;fill:var(--mute)}
details{margin:18px 0}summary{cursor:pointer;font-weight:600;padding:10px 0}
.scroll{overflow-x:auto}table{border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}th,td{padding:6px 10px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}th:first-child,td:first-child{text-align:left}
li{margin-bottom:8px;max-width:72ch}footer{padding:0 0 48px}a{color:inherit}
@media(max-width:700px){.row,.axis{grid-template-columns:minmax(0,1fr) 64px;gap:0 8px}.who{grid-column:1/-1}.who small{display:inline;margin-left:6px}.axis div{grid-column:1}.val small{display:none}.axis span:nth-child(even){display:none}}
</style></head><body>
<header><div class="in"><h1>__HEAD1__</h1><p>__SUB1__</p></div></header>
<main class="in">
<h2>Compared with the stock market</h2>
<p>Suppose each member's whole starting net worth had gone into a fund tracking the S&amp;P 500, with dividends reinvested and nothing added or spent. The vertical line is where that would stand at the end of 2025. Blue is the member's actual net worth on the same scale, so a dot at 50% means half the market result.</p>
<div class="key"><span><i style="background:light-dark(#d9d9d9,#444)"></i>Possible market result</span><span><i style="background:var(--blue)"></i>Possible actual net worth, with estimate as a dot</span></div>
<div id="c3"></div>
<p style="margin-top:16px">Clearly ahead or behind means the blue and gray ranges don't touch. Bars that reach either edge continue past the scale.</p>
<h3>How to read this</h3>
<ul>
<li><strong>It is a tough yardstick.</strong> Stocks rose far more than cash, land or bonds over these years, and most members held a mix. Falling behind the market is normal for anyone who isn't fully in stocks.</li>
<li><strong>It ignores saving and spending.</strong> Money saved from pay lifts the blue bar, and money spent or given away lowers it. Filings don't show either.</li>
<li><strong>Savings could explain the leaders.</strong> The gap between the two estimates would close if the household had invested about __SAVE__.</li>
<li><strong>Some results are firmer than others.</strong> Smith and Tuberville are behind from every starting year tested. Baldwin is behind from the start and from four of ten later years. Evans can't be judged from a sparse 2015 campaign form, but is behind when measured from 2016, 2017, 2018 or 2019. DesJarlais, Lummis and Cotton are behind only from their first filing, which is a scan typed in by eye, and Cotton's result flips if market returns are slightly lower than assumed.</li>
</ul>
<details><summary>Market comparison table</summary><div class="scroll" id="t4"></div></details>
<h2>Net worth year by year</h2>
<p>The line is the estimate and the shaded band runs from the lowest to the highest possible total. A dashed line crosses years with no usable report. Each panel has its own scale, so compare shapes, not heights.</p>
<div class="grid" id="g1"></div>
<h3>What drives the biggest moves</h3>
<ul>__MOVES__</ul>
<details><summary>Year-by-year table</summary><div class="scroll" id="t3"></div></details>
<h2>Net worth: early filing and 2025</h2>
<p>Each colour is a type of asset, drawn at the middle of its reported range. Debts sit left of zero. The dot is estimated net worth; the line under each bar runs from the lowest to the highest possible total.</p>
<div class="key" id="k1"></div><div id="c1"></div>
<details><summary>Net worth table</summary><div class="scroll" id="t1"></div></details>
<h2>__HEAD2__</h2>
<p>__SUB2__</p>
<div class="key" id="k2"></div><div id="c2"></div>
<details><summary>Income table, with sources that gave no amount</summary><div class="scroll" id="t2"></div></details>
<h2>Outside income by year</h2>
<p>Bars show estimated income from everything except the federal salary. The dashed line is the $174,000 salary. A tall bar often means one large sale. A blank year has no usable yearly report, and each panel has its own scale.</p>
<div class="grid" id="g2"></div>
<h2>What these figures leave out</h2>
<ul>
<li><strong>27 scanned reports.</strong> Older reports for Castor and Baldwin (2008 to 2012), DesJarlais (2011 and 2012), Lummis (2009 to 2016) and Cotton (2012 to 2018) are images and haven't been read yet.</li>
<li><strong>Market data.</strong> Market and price figures come from Robert Shiller's monthly S&amp;P 500 series, which uses monthly averages. No fees or taxes are taken off.</li>
<li><strong>Steps can be exaggerated.</strong> When a holding passes $1 million its range becomes $1 million to $5 million, so the estimate jumps from $750,000 to $3 million even if the value barely moved.</li>
<li><strong>Homes and home loans.</strong> Members usually don't have to list the house they live in, so both are left out. Loans described only as "mortgage" are treated as home loans, except one of Lummis's that fits ranch land listed in the same filing.</li>
<li><strong>Exact values.</strong> Filings give ranges. A business listed at $5 million to $25 million is drawn at $15 million, which could be far off. Clyde, Kelly and Lummis are the most affected.</li>
<li><strong>Unlimited ranges.</strong> A spouse's asset can be listed as just "over $1,000,000". Fletcher's spouse's law firm is counted at exactly $1 million in both years, so Fletcher's true total may be higher.</li>
<li><strong>Some pensions.</strong> Castor, Fletcher, Baldwin, Ernst and Tuberville list pensions with no stated value.</li>
<li><strong>Most spouses' pay.</strong> Filings name the employer but not the amount, so it isn't in the income chart.</li>
<li><strong>Early filings differ in date.</strong> They run from 2007 to 2022 and aren't adjusted for inflation or for the stock market. Baldwin had already served nine years before that first online filing.</li>
<li><strong>Why wealth changed.</strong> Filings don't say whether growth came from markets, saving, marriage, inheritance or anything else.</li>
</ul>
<footer><p>Sources: financial disclosures from the <a href="https://disclosures-clerk.house.gov/FinancialDisclosure">House Clerk</a> and <a href="https://efdsearch.senate.gov/search/home/">Senate</a>. Six early filings were scans and were typed in by eye. The 20 members were picked at random within party and chamber, and are too few to compare parties, states or committees.</p></footer>
</main><div id="tip" hidden></div>
<script>{
const W=__WEALTH__,I=__INCOME__,Y=__YEARS__,K=__MARKET__;
const A=[["Stocks, bonds and funds","blue"],["Retirement accounts","orange"],["Real estate","aqua"],["Private business","yellow"],["Cash","magenta"],["Trusts, insurance and other","green"]],D=["Debts","gray"];
const N=[["Federal salary","gray"],["Investments","blue"],["Rent and business","aqua"],["Books and royalties","violet"],["Pensions and other jobs","orange"]];
const $=i=>document.getElementById(i),el=(t,c,x)=>{const e=document.createElement(t);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
const f=n=>{const a=Math.abs(n),s=n<0?"\u2212$":"$";return a>=999500?s+(a/1e6).toFixed(1)+"M":a>=1000?s+Math.round(a/1000)+"K":s+Math.round(a)};
const key=(id,L)=>{L.forEach(([n,c])=>{const s=el("span"),i=el("i");i.style.background=`var(--${c})`;s.append(i,n);$(id).append(s)});const s=el("span");s.append(el("i","rng"),"Lowest to highest possible");$(id).append(s)};
key("k1",[...A,D]);key("k2",N);
const tip=$("tip");
const show=(e,t,L,r,lo,mid,hi)=>{tip.replaceChildren(el("strong",0,t));L.forEach(([n,c])=>{if(!r[n])return;const p=el("p"),i=el("i");i.style.background=`var(--${c})`;p.append(i,el("strong",0,f(r[n])),n);tip.append(p)});tip.append(el("p",0,`Total ${f(mid)}, possible ${f(lo)} to ${f(hi)}`));tip.hidden=false;const b=e.currentTarget.getBoundingClientRect(),w=tip.offsetWidth,h=tip.offsetHeight;tip.style.left=Math.max(8,Math.min(innerWidth-w-8,(e.clientX||b.left+60)+12))+"px";tip.style.top=(b.bottom+h+8>innerHeight?b.top-h-6:b.bottom+6)+"px"};
function bar(r,L,neg,lab,t,k,min,max,ticks){
 const x=v=>(v-min)/(max-min)*100,b=el("div","bar"),p=el("div","plot");b.append(el("span",0,lab),p);b.tabIndex=0;
 ticks.forEach(v=>{const s=el("s",v?"":"z");s.style.left=x(v)+"%";p.append(s)});
 let at=0,last;L.forEach(([n,c])=>{if(!(r[n]>0))return;const s=el("b");s.style.cssText=`left:${x(at)}%;width:${x(at+r[n])-x(at)}%;background:var(--${c})`;at+=r[n];p.append(last=s)});last?.classList.add("end");
 if(neg&&r.Debts<0){const s=el("b","neg");s.style.cssText=`left:${x(r.Debts)}%;width:${x(0)-x(r.Debts)}%;background:var(--gray)`;p.append(s)}
 const[lo,mid,hi]=k.map(q=>r[q]),u=el("u");u.style.cssText=`left:${x(lo)}%;width:${x(hi)-x(lo)}%;--m:${hi>lo?(mid-lo)/(hi-lo)*100:50}%`;p.append(u);
 const go=e=>show(e,t,neg?[...L,D]:L,r,lo,mid,hi);b.onpointermove=go;b.onfocus=go;b.onpointerleave=b.onblur=()=>tip.hidden=true;
 b.setAttribute("aria-label",`${t}: ${f(mid)}, possible ${f(lo)} to ${f(hi)}`);return b}
function panel(id,title,rows,L,neg,k,min,max,step){
 const h=$(id);h.append(el("h3",0,title));const ticks=[];for(let v=Math.ceil(min/step)*step;v<=max;v+=step)ticks.push(v);
 const ax=el("div","axis"),a=el("div");ticks.forEach(v=>{const s=el("span",0,v?f(v).replace(".0M","M"):"$0");s.style.left=(v-min)/(max-min)*100+"%";a.append(s)});ax.append(a);h.append(ax);
 rows.forEach(g=>{const r=el("div","row"),w=el("div","who",g[0].member);w.append(el("small",0,`${g[0].party}-${g[0].state}, ${g[0].chamber}`));const m=el("div"),v=el("div","val");
  g.forEach(q=>{m.append(bar(q,L,neg,q.year||2025,`${q.member}, ${q.year||2025}`,k,min,max,ticks));const c=el("div",0,f(q[k[1]]));c.append(el("small",0,`${f(q[k[0]])} to ${f(q[k[2]])}`));v.append(c)});r.append(w,m,v);h.append(r)})}
const P=[];for(let i=0;i<W.length;i+=2)P.push([W[i],W[i+1]]);P.sort((a,b)=>b[1].net_mid-a[1].net_mid);
const top=g=>Math.max(...g.map(r=>r.net_high)),nk=["net_low","net_mid","net_high"],wide=g=>top(g)>18e6||Math.min(...g.map(r=>Math.min(r.net_low,r.Debts)))<-1e6;
panel("c1","Widest ranges (scale to $85 million)",P.filter(wide),A,1,nk,-20e6,85e6,20e6);
panel("c1","Middle group (scale to $18 million)",P.filter(g=>!wide(g)&&top(g)>5e6),A,1,nk,-1e6,18e6,5e6);
panel("c1","Smaller totals (scale to $4.5 million)",P.filter(g=>!wide(g)&&top(g)<=5e6),A,1,nk,-.5e6,4.5e6,1e6);
const Q=[...I].sort((a,b)=>b.total_mid-a.total_mid).map(r=>[r]),ik=["total_low","total_mid","total_high"];
panel("c2","Higher incomes (scale to $4.5 million)",Q.filter(g=>g[0].total_high>6e5),N,0,ik,0,4.5e6,1e6);
panel("c2","Other members (scale to $400,000)",Q.filter(g=>g[0].total_high<=6e5),N,0,ik,0,4e5,1e5);
const NS="http://www.w3.org/2000/svg",sv=(t,a,x)=>{const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);if(x!=null)e.textContent=x;return e};
const nice=v=>{const m=10**Math.floor(Math.log10(v));return[1,2,2.5,5,10].map(q=>q*m).find(q=>q>=v)};
const lab=v=>f(v).replace(".0M","M");
function mini(id,rows,inc){
 const c=el("div","cell"),last=rows.at(-1),s=sv("svg",{role:"img",tabindex:0});c.append(el("strong",0,last.member),el("small",0,`${last.party}-${last.state}, ${last.chamber}`),s);$(id).append(c);
 const K=inc?["outside_low","outside_mid","outside_high"]:["net_low","net_mid","net_high"],R=rows.filter(r=>r[K[1]]!=="");
 s.setAttribute("aria-label",`${last.member}: `+R.map(r=>`${r.year} ${f(r[K[1]])}`).join(", "));
 let hot=-1;const draw=()=>{
  const w=s.clientWidth,h=150,L=46,B=128,T=8,X=v=>L+6+(v-2007)/18*(w-L-14);
  let hi=nice(Math.max(...R.map(r=>r[inc?K[1]:K[2]]),inc?2e5:1)),lo=inc?0:Math.min(0,...R.map(r=>r[K[0]]));if(lo<0)lo=-nice(-lo);
  const V=v=>B-(v-lo)/(hi-lo)*(B-T);s.replaceChildren();
  for(const v of new Set([lo,0,hi])){s.append(sv("line",{x1:L,x2:w,y1:V(v),y2:V(v),stroke:v?"var(--line)":"var(--zero)"}));if(v==0&&lo<0&&V(lo)-V(0)<14)continue;s.append(sv("text",{x:L-5,y:V(v)+4,"text-anchor":"end"},v?lab(v):"$0"))}
  for(const y of[2007,2016,2025])s.append(sv("text",{x:X(y),y:146,"text-anchor":y==2025?"end":y==2007?"start":"middle"},y));
  if(inc){const bw=Math.max(3,(w-L-14)/18-2);R.forEach((r,i)=>{const t=Math.min(V(r[K[1]]),B-1.5);s.append(sv("rect",{x:X(r.x)-bw/2,y:t,width:bw,height:B-t,rx:Math.min(2,(B-t)/2),fill:"var(--blue)",opacity:hot<0||hot==i?1:.45}))});s.append(sv("line",{x1:L,x2:w,y1:V(174000),y2:V(174000),stroke:"var(--mute)","stroke-width":1.5,"stroke-dasharray":"6 4"}))}
  else{const runs=[];R.forEach((r,i)=>{if(i&&r.x-R[i-1].x<=1)runs.at(-1).push(r);else runs.push([r])});
   runs.forEach((g,i)=>{if(i){const a=runs[i-1].at(-1),b=g[0];s.append(sv("line",{x1:X(a.x),y1:V(a[K[1]]),x2:X(b.x),y2:V(b[K[1]]),stroke:"var(--mute)","stroke-width":1.5,"stroke-dasharray":"2 4"}))}
    if(g.length>1){s.append(sv("path",{d:"M"+g.map(r=>X(r.x)+","+V(r[K[2]])).join("L")+"L"+[...g].reverse().map(r=>X(r.x)+","+V(r[K[0]])).join("L")+"Z",fill:"var(--blue)",opacity:.18}),sv("path",{d:"M"+g.map(r=>X(r.x)+","+V(r[K[1]])).join("L"),fill:"none",stroke:"var(--blue)","stroke-width":2,"stroke-linejoin":"round"}))}
    else s.append(sv("line",{x1:X(g[0].x),x2:X(g[0].x),y1:V(g[0][K[0]]),y2:V(g[0][K[2]]),stroke:"var(--blue)","stroke-width":5,opacity:.3}),sv("circle",{cx:X(g[0].x),cy:V(g[0][K[1]]),r:4,fill:"var(--blue)"}))});
   const e=R[hot<0?R.length-1:hot];if(hot>=0)s.append(sv("line",{x1:X(e.x),x2:X(e.x),y1:T,y2:B,stroke:"var(--mute)"}));s.append(sv("circle",{cx:X(e.x),cy:V(e[K[1]]),r:4.5,fill:"var(--blue)",stroke:"var(--bg)","stroke-width":2}))}
  s._X=X};
 const go=(i,ev)=>{hot=i;draw();const r=R[i],b=s.getBoundingClientRect();tip.replaceChildren(el("strong",0,`${r.member}, ${r.report=="mid-year"?"during":"end of"} ${r.year}`),el("p",0,f(r[K[1]])+(inc?" outside income":" estimate")),el("p",0,`Possible ${f(r[K[0]])} to ${f(r[K[2]])}`));tip.hidden=false;const x=b.left+s._X(r.x);tip.style.left=Math.max(8,Math.min(innerWidth-tip.offsetWidth-8,x+12))+"px";tip.style.top=Math.max(8,b.top-tip.offsetHeight+6)+"px"};
 s.onpointermove=e=>{const x=e.clientX-s.getBoundingClientRect().left;let k=0;R.forEach((r,i)=>{if(Math.abs(s._X(r.x)-x)<Math.abs(s._X(R[k].x)-x))k=i});go(k)};
 s.onfocus=()=>{if(hot<0)go(R.length-1)};s.onkeydown=e=>{const d={ArrowLeft:-1,ArrowRight:1}[e.key];if(d){e.preventDefault();go(Math.max(0,Math.min(R.length-1,hot+d)))}};
 s.onpointerleave=s.onblur=()=>{hot=-1;tip.hidden=true;draw()};
 const ro=new ResizeObserver(draw);ro.observe(s);draw()}
const order=P.map(g=>g[0].member),by=m=>Y.filter(r=>r.member==m);
order.forEach(m=>mini("g1",by(m),0));order.forEach(m=>mini("g2",by(m),1));
const table=(id,H,R)=>{const t=el("table"),h=el("tr");H.forEach(x=>h.append(el("th",0,x)));t.append(h);R.forEach(r=>{const q=el("tr");r.forEach(x=>q.append(el("td",0,x)));t.append(q)});$(id).append(t)};
const n=x=>Number(x).toLocaleString("en-US");
table("t1",["Member","Year",...A.map(a=>a[0]),"Debts","Lowest","Estimate","Highest"],P.flat().map(r=>[r.member,r.year,...A.map(a=>n(r[a[0]])),n(r.Debts),...nk.map(k=>n(r[k]))]));
table("t2",["Member",...N.map(a=>a[0]),"Lowest","Estimate","Highest","No amount given"],Q.flat().map(r=>[r.member,...N.map(a=>n(r[a[0]])),...ik.map(k=>n(r[k])),r.amount_not_disclosed||"\u2013"]));
{const c=$("c3"),mx=350,pc=(v,r)=>100*v/r.market_mid,cl=v=>Math.max(0,Math.min(mx,v))/mx*100,nm={ahead:"Clearly ahead",behind:"Clearly behind",overlap:"Can't tell"};
K.sort((a,b)=>b.now_mid/b.market_mid-a.now_mid/a.market_mid);
const ax=el("div","axis m"),ad=el("div");for(const v of[0,100,200,300]){const q=el("span",0,v==100?"Market":v+"%");q.style.left=v/mx*100+"%";if(!v)q.style.transform="none";ad.append(q)}ax.append(ad);c.append(ax);
for(const r of K){const w=el("div","row"),n=el("div","who",r.member);n.append(el("small",0,`${r.party}-${r.state}, since ${r.start.slice(0,4)}`));
 const m=el("div","mk");m.tabIndex=0;m.setAttribute("role","img");m.setAttribute("aria-label",`${r.member}: ${nm[r.vs_market]}. Actual ${f(r.now_mid)}, market ${f(r.market_mid)}`);
 const put=(t,a,b)=>{const e=el(t);e.style.left=cl(a)+"%";if(b!=null)e.style.width=cl(b)-cl(a)+"%";m.append(e)};
 put("i",pc(r.market_low,r),pc(r.market_high,r));put("s",100);put("b",pc(r.now_low,r),pc(r.now_high,r));put("u",Math.max(3,pc(r.now_mid,r)));
 const v=el("div","val",nm[r.vs_market]);v.append(el("br"),el("small",0,`${f(r.now_mid)} vs ${f(r.market_mid)}`));
 const show=()=>{tip.replaceChildren(el("strong",0,`${r.member}, since ${r.start.slice(0,4)}`),el("p",0,`Start ${f(r.start_mid)}`),el("p",0,`Actual 2025: ${f(r.now_mid)} (${f(r.now_low)} to ${f(r.now_high)})`),el("p",0,`Market result: ${f(r.market_mid)} (${f(r.market_low)} to ${f(r.market_high)})`));tip.hidden=false;const b=m.getBoundingClientRect();tip.style.left=Math.max(8,Math.min(innerWidth-tip.offsetWidth-8,b.left+20))+"px";tip.style.top=Math.max(8,b.top-tip.offsetHeight-6)+"px"};
 m.onpointerenter=m.onfocus=show;m.onpointerleave=m.onblur=()=>tip.hidden=true;w.append(n,m,v);c.append(w)}
table("t4",["Member","Start","Starting estimate","Market multiple","Market result, low","Market result, estimate","Market result, high","2025 lowest","2025 estimate","2025 highest","Against market","Against inflation"],K.map(r=>[r.member,r.start,n(r.start_mid),r.market_multiple,...["market_low","market_mid","market_high","now_low","now_mid","now_high"].map(k=>n(r[k])),nm[r.vs_market],nm[r.vs_inflation]]));}
table("t3",["Member","Year","Lowest","Estimate","Highest","Outside income, estimate","Report"],order.flatMap(by).map(r=>[r.member,r.year,...nk.map(k=>n(r[k])),r.outside_mid===""?"\u2013":n(r.outside_mid),r.report=="mid-year"?"Part-year form":"Year-end"]));
}</script></body></html>'''


MOVES = [  # checked line by line against the filings, 2026-12-21
    ("Suozzi", "The estimate doubles from $5.1 million in 2023 to $10.2 million in 2024. Most of that is Nvidia shares moving into the $1 million to $5 million range in two accounts."),
    ("Lummis", "The swings follow bank debt. A loan of $5 million to $25 million is listed in 2019 and 2020, is gone in 2021, and one of the same size appears in 2025."),
    ("Evans", "The whole rise falls between a 2015 campaign form listing three assets and the 2017 report. It may partly reflect fuller reporting. The estimate has drifted down since."),
    ("Hawley", "The step up in 2019 is mostly a spouse's one-third share of a ranch, listed only as over $1 million that year."),
    ("Tuberville", "The fall in 2024 is mostly steel and technology shares, led by Cleveland-Cliffs, that were listed in 2023 and largely gone a year later."),
]


def load(p):
    rows = list(csv.DictReader(open(p, encoding="utf-8")))
    for r in rows:
        for k, v in r.items():
            if v == "" or k in ("report", "source_filing"):
                continue
            if k == "x":
                r[k] = float(v)
            elif k not in ("member", "chamber", "party", "state", "when", "amount_not_disclosed"):
                r[k] = int(v)
    return rows


def main(src, out):
    w, i = load(Path(src) / "pilot_net_worth.csv"), load(Path(src) / "pilot_income_2025.csv")
    y = load(Path(src) / "pilot_by_year.csv")
    k = []
    for q in csv.DictReader(open(Path(src) / "pilot_vs_market.csv")):
        k.append({c: float(v) if c.startswith(("start_", "market_", "now_")) else v for c, v in q.items()})
    ahead, behind = ([q["member"] for q in k if q["vs_market"] == t] for t in ("ahead", "behind"))
    assert not ahead and behind, "headline assumes nobody is clearly ahead"
    save = {q["member"]: f"${round(int(q['yearly_saving_to_close_gap']), -3):,} a year" for q in k if q["yearly_saving_to_close_gap"]}
    print("behind", behind, "| estimate above market", save)
    pairs = list(zip(w[::2], w[1::2]))
    up = [b["member"] for a, b in pairs if b["net_low"] > a["net_high"]]
    down = [b["member"] for a, b in pairs if b["net_high"] < a["net_low"]]
    more = [r["member"] for r in i if r["total_low"] > 2 * 174000]
    print("clearly up", up, "| clearly down", down, "| midpoint up", sum(b["net_mid"] > a["net_mid"] for a, b in pairs), "| outside income surely above salary", more)
    words = "No One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve".split()
    names = lambda L: ", ".join(L[:-1]) + " and " + L[-1]
    rep = {
        "__HEAD1__": "No member clearly beat the stock market",
        "__SUB1__": f"{words[len(up)]} of the 20 are clearly richer on paper than in their early filing: {names(up)}. But none clearly did better than an ordinary stock fund would have, and {words[len(behind)].lower()} clearly did worse. For the rest, the filings are too vague to tell. Homes are left out.",
        "__SAVE__": f"{save['Castor']} for Castor, {save['Suozzi']} for Suozzi and {save['Kim']} for Kim. Yakym's estimate also leads, but their range is far too wide to rely on",
        "__MARKET__": json.dumps(k),
        "__HEAD2__": f"{words[len(more)]} households took in more from outside than from Congress in 2025",
        "__SUB2__": f"That holds even at the lowest possible figures for {names(more)}. Most of it is investments, rent and business income. Figures are before tax, include spouses' investments, and can include one-time asset sales. Every member's federal salary was $174,000.",
        "__MOVES__": "".join(f"<li><strong>{a}.</strong> {b}</li>" for a, b in MOVES),
        "__YEARS__": json.dumps(y), "__WEALTH__": json.dumps(w).replace("<", "\\u003c"), "__INCOME__": json.dumps(i).replace("<", "\\u003c")}
    t = TEMPLATE
    for k, v in rep.items():
        t = t.replace(k, v)
    Path(out).write_text(t, encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
