"""Build the two-chart web page from the summary CSVs.

Usage: python3 scripts/make_charts.py SUMMARY_DIR OUTPUT.html
The page contains data, so keep it out of the repository.
"""
import csv, json, sys
from pathlib import Path

TEMPLATE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Congress wealth pilot</title>
<meta name="claude:search" content="Two stacked bar charts for a pilot of 20 members of Congress: estimated net worth by asset type in an early filing and in 2025, and 2025 income by source. Built from official financial disclosures, with ranges, exact tables and a list of limits.">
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
details{margin:18px 0}summary{cursor:pointer;font-weight:600;padding:10px 0}
.scroll{overflow-x:auto}table{border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}th,td{padding:6px 10px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}th:first-child,td:first-child{text-align:left}
li{margin-bottom:8px;max-width:72ch}footer{padding:0 0 48px}a{color:inherit}
@media(max-width:700px){.row,.axis{grid-template-columns:minmax(0,1fr) 64px;gap:0 8px}.who{grid-column:1/-1}.who small{display:inline;margin-left:6px}.axis div{grid-column:1}.val small{display:none}.axis span:nth-child(even){display:none}}
</style></head><body>
<header><div class="in"><h1>__HEAD1__</h1><p>__SUB1__</p></div></header>
<main class="in">
<h2>Net worth: early filing and 2025</h2>
<p>Each colour is a type of asset, drawn at the middle of its reported range. Debts sit left of zero. The dot is estimated net worth; the line under each bar runs from the lowest to the highest possible total.</p>
<div class="key" id="k1"></div><div id="c1"></div>
<details><summary>Net worth table</summary><div class="scroll" id="t1"></div></details>
<h2>__HEAD2__</h2>
<p>__SUB2__</p>
<div class="key" id="k2"></div><div id="c2"></div>
<details><summary>Income table, with sources that gave no amount</summary><div class="scroll" id="t2"></div></details>
<h2>What these figures leave out</h2>
<ul>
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
const W=__WEALTH__,I=__INCOME__;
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
const top=g=>Math.max(...g.map(r=>r.net_high)),nk=["net_low","net_mid","net_high"];
panel("c1","Widest ranges (scale to $85 million)",P.filter(g=>top(g)>18e6),A,1,nk,-20e6,85e6,20e6);
panel("c1","Middle group (scale to $18 million)",P.filter(g=>top(g)>5e6&&top(g)<=18e6),A,1,nk,-1e6,18e6,5e6);
panel("c1","Smaller totals (scale to $4.5 million)",P.filter(g=>top(g)<=5e6),A,1,nk,-.5e6,4.5e6,1e6);
const Q=[...I].sort((a,b)=>b.total_mid-a.total_mid).map(r=>[r]),ik=["total_low","total_mid","total_high"];
panel("c2","Higher incomes (scale to $4.5 million)",Q.filter(g=>g[0].total_high>6e5),N,0,ik,0,4.5e6,1e6);
panel("c2","Other members (scale to $400,000)",Q.filter(g=>g[0].total_high<=6e5),N,0,ik,0,4e5,1e5);
const table=(id,H,R)=>{const t=el("table"),h=el("tr");H.forEach(x=>h.append(el("th",0,x)));t.append(h);R.forEach(r=>{const q=el("tr");r.forEach(x=>q.append(el("td",0,x)));t.append(q)});$(id).append(t)};
const n=x=>Number(x).toLocaleString("en-US");
table("t1",["Member","Year",...A.map(a=>a[0]),"Debts","Lowest","Estimate","Highest"],P.flat().map(r=>[r.member,r.year,...A.map(a=>n(r[a[0]])),n(r.Debts),...nk.map(k=>n(r[k]))]));
table("t2",["Member",...N.map(a=>a[0]),"Lowest","Estimate","Highest","No amount given"],Q.flat().map(r=>[r.member,...N.map(a=>n(r[a[0]])),...ik.map(k=>n(r[k])),r.amount_not_disclosed||"\u2013"]));
}</script></body></html>'''


def load(p):
    rows = list(csv.DictReader(open(p, encoding="utf-8")))
    for r in rows:
        for k, v in r.items():
            if k not in ("member", "chamber", "party", "state", "when", "amount_not_disclosed"):
                r[k] = int(v)
    return rows


def main(src, out):
    w, i = load(Path(src) / "pilot_net_worth.csv"), load(Path(src) / "pilot_income_2025.csv")
    pairs = list(zip(w[::2], w[1::2]))
    up = [b["member"] for a, b in pairs if b["net_low"] > a["net_high"]]
    down = [b["member"] for a, b in pairs if b["net_high"] < a["net_low"]]
    more = [r["member"] for r in i if r["total_low"] > 2 * 174000]
    print("clearly up", up, "| clearly down", down, "| midpoint up", sum(b["net_mid"] > a["net_mid"] for a, b in pairs), "| outside income surely above salary", more)
    words = "No One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve".split()
    names = lambda L: ", ".join(L[:-1]) + " and " + L[-1]
    rep = {
        "__HEAD1__": f"{words[len(up)]} of 20 members are clearly richer on paper",
        "__SUB1__": f"{names(up)} each have a lowest possible 2025 net worth above the highest possible figure in their early filing. For the rest the ranges overlap, so the filings can't prove a rise or a fall. Homes are left out.",
        "__HEAD2__": f"{words[len(more)]} households took in more from outside than from Congress in 2025",
        "__SUB2__": f"That holds even at the lowest possible figures for {names(more)}. Most of it is investments, rent and business income. Figures are before tax, include spouses' investments, and can include one-time asset sales. Every member's federal salary was $174,000.",
        "__WEALTH__": json.dumps(w).replace("<", "\\u003c"), "__INCOME__": json.dumps(i).replace("<", "\\u003c")}
    t = TEMPLATE
    for k, v in rep.items():
        t = t.replace(k, v)
    Path(out).write_text(t, encoding="utf-8")


if __name__ == "__main__":
    main(*sys.argv[1:])
