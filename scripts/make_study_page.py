"""Build the chart page for the full study from the outputs of build_cohort, compare_party, compare_committees and stock_holdings.

Usage: python3 -B scripts/make_study_page.py RESULTS_DIR COHORT_CSV OUTPUT.html
RESULTS_DIR holds cohort_net_worth.csv, cohort_lines.csv, the full350_*.txt result files and full350_company_shares.csv.
The page contains data, so keep it out of the repository.
"""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import date

from compare_party import FLOOR, growth
from reviewed_cohort import UNUSABLE
from stock_holdings import value

CATS = ["Stocks, bonds and funds", "Retirement accounts", "Real estate", "Private business", "Cash", "Trusts, insurance and other"]

TEMPLATE = r'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Congress wealth study</title>
<meta name="claude:search" content="Charts for a study of 315 people who entered the US Congress from 2013 to 2022: how their net worth grew compared with the stock market and with other households, by party, committee, region and state income, which companies they own shares in, and a lookup of any one person. Teal header, dot chart, range bars and tables, built from official financial disclosures.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@700&family=Inter:wght@400;600&display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#191919);--ink:light-dark(#191919,#efefef);--mute:light-dark(#5c5c5c,#a8a8a8);--line:light-dark(#dedede,#3a3a3a);--zero:light-dark(#777,#999);--soft:light-dark(#eef5f3,#10302b);
--blue:light-dark(#257de0,#338ced);--red:light-dark(#ec4647,#eb6263);--orange:light-dark(#f47230,#e76624);--aqua:light-dark(#00b894,#00a888);--yellow:light-dark(#f2a600,#d28e05);--magenta:light-dark(#ee7fac,#e24d8b);--green:light-dark(#008a17,#0aac23);--gray:light-dark(#8b8b8b,#7f7f7f)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip}
.in{max-width:1080px;margin:auto;padding:0 16px}
header{background:#00463c;color:#fff;padding:36px 0 28px}
h1{font:700 clamp(32px,5vw,48px)/1.05 "Inter Tight",Inter,sans-serif;margin:0 0 14px;max-width:24ch;text-wrap:balance}
header p{max-width:68ch;margin:0}
.fig{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px 24px;margin:24px 0 0;padding:18px 0 0;border-top:1px solid #ffffff55}
.fig b{display:block;font:700 34px/1.1 "Inter Tight",Inter,sans-serif}.fig span{font-size:14px;line-height:1.35;display:block}
h2{font:700 28px/1.15 "Inter Tight",Inter,sans-serif;margin:48px 0 8px}h3{font-size:16px;margin:26px 0 6px}
p{max-width:70ch;margin:0 0 12px}.sm{font-size:14px;color:var(--mute)}
svg{display:block;width:100%;overflow:visible}svg text{font:13px Inter,system-ui,sans-serif;fill:var(--mute)}svg text.k{fill:var(--ink);font-weight:600}
#tip{position:fixed;z-index:9;pointer-events:none;background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:9px 12px;font-size:14px;line-height:1.4;box-shadow:0 6px 20px #0003;max-width:270px}
.r{display:grid;grid-template-columns:230px minmax(0,1fr) 130px;gap:0 16px;align-items:center;padding:8px 0;border-top:1px solid var(--line);font-size:15px}
.r small{display:block;color:var(--mute);font-size:13px}.r .v{font-variant-numeric:tabular-nums;font-size:14px}
.t{position:relative;height:22px}.t>*{position:absolute}.t s{top:-9px;bottom:-9px;width:1px;background:var(--line)}.t s.z{background:var(--zero)}
.t u{top:10px;height:2px;background:var(--ink)}.t i{top:5px;width:12px;height:12px;margin-left:-6px;border-radius:50%;background:var(--blue);border:2px solid var(--bg);box-sizing:content-box;margin-top:-2px;margin-left:-8px}
.t i.o{background:var(--bg);box-shadow:inset 0 0 0 2px var(--gray)}.t em{top:10px;height:3px;background:var(--line)}
.ax{font-size:13px;color:var(--mute)}.ax .t span{transform:translateX(-50%);white-space:nowrap}
.b{display:grid;grid-template-columns:180px minmax(0,1fr) 34px;gap:12px;align-items:center;font-size:15px;padding:3px 0}.b i{display:block;height:14px;border-radius:0 4px 4px 0;background:var(--blue)}.b span:last-child{font-variant-numeric:tabular-nums}
.two{display:grid;grid-template-columns:1fr 1fr;gap:8px 48px}
.look{background:var(--soft);margin-top:48px;padding:4px 0 36px}
label{font-weight:600;display:block;margin:14px 0 6px}input{font:16px Inter,system-ui,sans-serif;width:min(420px,100%);height:44px;padding:0 12px;border:1px solid var(--zero);border-radius:8px;background:var(--bg);color:var(--ink)}
input:focus-visible,summary:focus-visible{outline:2px solid var(--blue);outline-offset:2px}
.mix{display:flex;height:30px;margin:8px 0}.mix i{border-right:2px solid var(--soft)}.mix i:last-child{border:0;border-radius:0 4px 4px 0}
.key{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:14px}.key span{display:inline-flex;align-items:center;gap:7px}.key i{width:14px;height:12px;border-radius:3px}
.s{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:16px 0}.s b{display:block;font:700 24px/1.15 "Inter Tight",Inter,sans-serif}.s span{font-size:14px;color:var(--mute);display:block;line-height:1.4}
details{margin:18px 0}summary{cursor:pointer;font-weight:600;padding:10px 0}
.scroll{overflow-x:auto}table{border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}th,td{padding:6px 10px;border-bottom:1px solid var(--line);text-align:right;white-space:nowrap}th:first-child,td:first-child{text-align:left}
li{margin-bottom:8px;max-width:72ch}ul{padding-left:20px}footer{padding:0 0 48px}
@media(max-width:700px){.fig{grid-template-columns:1fr 1fr}.r{grid-template-columns:minmax(0,1fr) 92px;gap:2px 10px}.r>:first-child{grid-column:1/-1}.r>:first-child small{display:inline;margin-left:6px}.ax .t{margin-right:6px}.two{grid-template-columns:minmax(0,1fr)}.b{grid-template-columns:140px minmax(0,1fr) 28px}.s{grid-template-columns:minmax(0,1fr)}.ax .t span:nth-child(even){display:none}}
</style></head><body>
<header><div class="in"><h1>Neither party clearly gains more wealth in Congress</h1>
<p>__N__ people who first entered Congress from 2013 to 2022, compared from their first readable financial report to their last. Values are reported in ranges, so every figure is an estimate.</p>
<div class="fig"><div><b>__MED__</b><span>points a year: typical growth compared with the stock market</span></div><div><b>__REAL__</b><span>a year: typical growth after inflation</span></div><div><b>__AHEAD__</b><span>came out ahead of the market on the best estimate</span></div><div><b>__SHARES__</b><span>own shares in at least one listed company</span></div></div></div></header>
<main><div class="in">
<h2>Both parties mostly trail the market, by about the same</h2>
<p>Each dot is one person: yearly growth in net worth minus the S&amp;P 500's over the same years. Dots right of the line beat the market.<span id="hint"> Hover over or tap a dot to see who it is.</span></p>
<svg id="dots" role="img" aria-label="Dot chart of yearly growth compared with the market. Republicans above the axis, Democrats below, with nearly the same spread. The table below lists every person."></svg>
<p class="sm">__G__ Republicans and Democrats who started with at least $100,000. Smaller starting amounts make growth rates meaningless.</p>
<details><summary>Table of all __N__ people</summary><div class="scroll" id="all" style="max-height:480px;overflow-y:auto"></div></details>

<h2>They don't clearly outgain households that were as rich</h2>
<p>The stock market is a tough test, so this compares members with ordinary US households in the same wealth group, leaving out homes. Right of zero means members gained more, in points a year. The dot is the typical member and the line is the likely range. Each member is counted once, in the highest group they reach.</p>
<div id="house"></div>
<p class="sm" style="margin-top:14px">Added together, members ended with __RATIO__ of what they would have if they had grown like those households (likely range __RLO__ to __RHI__). The Fed figures are group averages, and people who start unusually rich tend to slip back while those who start lower tend to rise, so don't read much into the differences between groups.</p>

<h2>No committee stands out either</h2>
<p>The gap in yearly growth between people on a committee and others in the same chamber, after adjusting for starting wealth, start year and chamber. The dot is the estimate and the line is the likely range. A line that crosses zero can't be told apart from luck.</p>
<div id="gaps"></div>
<p class="sm" style="margin-top:14px">Committees were chosen before any result was seen. Real gaps smaller than about 5 or 6 points a year could be missed, and the two Senate committees have too few people to judge.</p>

<h2>Members from richer states did better; regions didn't clearly differ</h2>
<p>Typical yearly growth compared with the stock market, by the median household income of the member's state. Zero would match the market. Every group trailed it, but the poorer the state, the further behind.</p>
<div id="inc"></div>
<p class="sm" style="margin-top:14px">After adjusting for starting wealth, start year, chamber and party, each extra $10,000 of state income goes with about __SLOPE__ points a year (likely range __SLO__ to __SHI__). It holds when any one state is left out. The four groups were drawn after seeing the link, to show its shape. This doesn't show why: it could be true of anyone living in those states, not just members of Congress. Census figures on households' savings by state don't explain it, but they are too rough to rule that out.</p>
<h3>Regions, each against the rest of the country</h3>
<div id="regs"></div>

<h2>Investments, property and businesses bring in most of their other money</h2>
<p>Yearly income apart from the $174,000 federal salary, before tax, from each person's last report. The typical person had about __OUTMID__, and __OUTANY__ had more than $1,000. For __OUTTOP__ it came to more than the salary on the best estimate, and for __OUTSURE__ even at the lowest figures.</p>
<div class="two"><div><h3>People with over $1,000 from each source</h3><div id="who_has"></div></div><div><h3>Share of all the dollars</h3><div id="dollars"></div></div></div>
<p class="sm" style="margin-top:14px">The 10 people with the most outside income have __OUTTEN__ of the dollars. Members can't keep speaking fees, so the few speeches here are mostly a spouse's. A spouse's investments and businesses are included, but not a spouse's pay, which usually has no stated amount: __SPJOB__ list a spouse's job. Money inside retirement accounts and withdrawals from them are left out. Each person counts for one year, so a big sale can make that year unusual. Outside income didn't clearly change between people's first and last reports, or differ clearly between the parties. Reports don't say what was inherited or given.</p>

<h2>Apple and Microsoft are the most widely held shares</h2>
<p>Number of members, out of __M__ with a readable last report, who own shares directly, including through a spouse or dependent child. Funds aren't counted: __FUNDS__ members own at least one.</p>
<div class="two"><div><h3>Most widely held companies</h3><div id="firms"></div></div><div><h3>Industries</h3><div id="inds"></div></div></div>

<h2>Members don't clearly own more of what their committees oversee</h2>
<p>Share of people owning any company in the industry. The filled dot is people on the committee and the open dot is everyone else in that chamber.</p>
<div class="key"><span><i style="background:var(--blue);border-radius:50%;width:12px"></i>On the committee</span><span><i style="box-shadow:inset 0 0 0 2px var(--gray);border-radius:50%;width:12px"></i>Not on it</span></div>
<div id="own" style="margin-top:12px"></div>
<p class="sm" style="margin-top:14px">House Financial Services is the nearest to a real difference, but luck could explain it once six committees are tested. __CASES__ individual cases exist of someone owning shares in an industry their committee oversees. That is legal and was disclosed; it shows a possible conflict of interest, not wrongdoing.</p>

<h2>The shares they buy don't clearly beat the ones they sell</h2>
<p>If members traded on an edge, the shares they buy should do better afterward than the shares they sell. Right of zero means the purchases did better, in percentage points against the S&amp;P 500. The dot is the average member and the line is the likely range. Only people with at least 10 purchases and 10 sales count, __TRADERS__ for the 12-month test.</p>
<div id="trades"></div>
<p class="sm" style="margin-top:14px">Based on __BUYS__ purchases and __SELLS__ sales from 2012 on. With every trade counted equally the 12-month gap is __POOL__ points (__POLO__ to __POHI__), but __BUSY__ of the trades come from five people, and the shares did no better than if bought on other days. Purchases in industries a member's own committee oversees didn't clearly do better than their other purchases. About a fifth of trades have no price, mostly in companies since bought or closed, and paper reports are missing. This is about the group, so it can't clear or accuse any one person.</p>
</div>

<div class="look"><div class="in"><h2>Look up a member</h2>
<label for="who">Name</label><input id="who" list="names" autocomplete="off" placeholder="Type a last name"><datalist id="names"></datalist>
<div id="card" aria-live="polite"></div></div></div>

<div class="in"><h2>How far to trust this</h2>
<ul>
<li><strong>The market is a tough yardstick.</strong> Anyone holding cash, land or bonds usually falls behind it. Saving and spending also move net worth, and reports show neither.</li>
<li><strong>Some wealth is missing.</strong> Homes without rent and their loans are left out. Most spouses' pay and often federal retirement savings aren't reported. Blind trusts and funds hide what is inside.</li>
<li><strong>What counts took judgment.</strong> Written rules alone got 12% of new members clearly wrong. About 1,060 unclear entries were then read by hand and the errors found were fixed, but some may remain.</li>
<li><strong>35 of the 350 people are missing</strong> because they lacked two usable reports to compare. One more, Valadao, is left out of growth figures because the report doesn't show whether two dairies' values are after their large loans.</li>
<li><strong>A small party or committee effect could still exist.</strong> The party gap is most likely between __PLO__ and __PHI__ points a year.</li>
<li><strong>Holdings are at year's end.</strong> Trades come from separate reports, which give the date and a dollar range but not the reason.</li>
</ul></div></main>
<footer><div class="in sm">Sources: financial disclosures from the Clerk of the House and the US Senate; committee lists from the unitedstates/congress-legislators project; Robert Shiller's S&amp;P 500 series; Census Bureau household income by state, 2019, and household wealth by state; Federal Reserve Distributional Financial Accounts, from FRED; share prices from a public copy of Yahoo Finance data. Built __TODAY__.</div></footer>
<div id="tip" hidden></div>
<script>
{const D=__DATA__,$=i=>document.getElementById(i),P=D.people,tip=$('tip');
const E=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const M=v=>{const a=Math.abs(v),s=v<0?'−':'';return a>=1e6?s+'$'+(a/1e6).toFixed(a>=1e7?0:1)+' million':a>=1e3?s+'$'+Math.round(a/1e3)+',000':s+'$'+Math.round(a)};
const S=v=>(v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(1);
const full=p=>`${p.n} (${p.p[0]}-${p.s})`;
const show=(h,x,y)=>{tip.innerHTML=h;tip.hidden=false;const r=tip.getBoundingClientRect();tip.style.left=Math.max(8,Math.min(innerWidth-r.width-8,x+14))+'px';tip.style.top=(y+r.height+20>innerHeight?y-r.height-12:y+14)+'px'};
const hide=()=>tip.hidden=true;
// dots
const G=P.filter(p=>p.g!=null&&p.p!='Independent'),sv=$('dots');let pts=[];
const draw=()=>{const w=sv.clientWidth,lo=-75,hi=51,step=3,n=(hi-lo)/step,c=w/n,d=Math.min(c,11),x=v=>(v-lo)/(hi-lo)*w,bins={};pts=[];
 const med=a=>{a=a.map(p=>p.g).sort((a,b)=>a-b);const m=a.length>>1;return a.length%2?a[m]:(a[m-1]+a[m])/2};
 for(const p of [...G].sort((a,b)=>a.g-b.g)){const k=Math.floor((p.g-lo)/step),q=p.p+k;bins[q]=(bins[q]||0)+1;pts.push({p,k,i:bins[q]})}
 const top=q=>Math.max(...pts.filter(a=>a.p.p==q).map(a=>a.i))*d,up=top('Republican')+30,ax=26,H=up+ax+top('Democrat')+30;
 sv.setAttribute('height',H);sv.setAttribute('viewBox',`0 0 ${w} ${H}`);
 let h=`<line x1="${x(0)}" x2="${x(0)}" y1="0" y2="${H}" stroke="var(--zero)"/><text x="${x(0)+6}" y="12">Matched the market</text>`;
 for(const v of (w<600?[-60,-30,0,30]:[-60,-45,-30,-15,0,15,30,45]))h+=`<text x="${x(v)}" y="${up+18}" text-anchor="middle">${v>0?'+':v<0?'−':''}${Math.abs(v)}</text>`;
 for(const a of pts){a.x=(a.k+.5)*c;a.y=a.p.p=='Republican'?up-(a.i-.5)*d:up+ax+(a.i-.5)*d;h+=`<circle cx="${a.x}" cy="${a.y}" r="${d/2-.9}" fill="var(--${a.p.p=='Republican'?'red':'blue'})"/>`}
 for(const [q,y] of [['Republican',up-top('Republican')*.72],['Democrat',up+ax+top('Democrat')*.55]]){const a=G.filter(p=>p.p==q);h+=`<text class="k" x="0" y="${y}">${q}s</text><text x="0" y="${y+18}">${a.length} people</text><text x="0" y="${y+35}">typical: ${S(med(a))}</text>`}
 sv.innerHTML=h};
const ro=new ResizeObserver(draw);ro.observe(sv);
const near=e=>{const r=sv.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;let b,m=300;for(const a of pts){const q=(a.x-x)**2+(a.y-y)**2;if(q<m){m=q;b=a}}
 if(!b)return hide();const p=b.p;show(`<strong>${E(full(p))}</strong><br>${S(p.g)} points a year against the market<br>${M(p.a[1])} in ${p.y[0]}, ${M(p.z[1])} in ${p.y[1]}`,e.clientX,e.clientY)};
sv.addEventListener('pointermove',near);sv.addEventListener('pointerdown',near);sv.addEventListener('pointerleave',hide);addEventListener('scroll',hide,{passive:true});
// ranges
const range=(id,a)=>{const lo=-10,hi=10,x=v=>(v-lo)/(hi-lo)*100,T=[-10,-5,0,5,10],g=T.map(v=>`<s class="${v?'':'z'}" style="left:${x(v)}%"></s>`).join('');
$(id).innerHTML=`<div class="r ax" style="border:0"><span></span><div class="t">${T.map(v=>`<span style="left:${x(v)}%">${v>0?'+':v<0?'−':''}${Math.abs(v)}</span>`).join('')}</div><span class="v">Gap</span></div>`+a.map(q=>`<div class="r"><div>${E(q.n)}<small>${E(q.d)}</small></div><div class="t">${g}<u style="left:${x(q.l)}%;width:${x(q.h)-x(q.l)}%"></u><i style="left:${x(q.m)}%"></i></div><div class="v">${S(q.m)}<small>${S(q.l)} to ${S(q.h)}</small></div></div>`).join('')};
range('gaps',D.gaps);range('regs',D.regs);range('house',D.house);range('trades',D.trades);
{const x=v=>(v+12)/12*100,T=[-12,-9,-6,-3,0],g=T.map(v=>`<s class="${v?'':'z'}" style="left:${x(v)}%"></s>`).join('');
$('inc').innerHTML=`<div class="r ax" style="border:0"><span>State income</span><div class="t">${T.map(v=>`<span style="left:${x(v)}%">${v?'−'+-v:0}</span>`).join('')}</div><span class="v">Typical</span></div>`+D.inc.map(q=>`<div class="r"><div>${E(q.n)}<small>${q.k} people</small></div><div class="t">${g}<em style="left:${x(q.m)}%;width:${100-x(q.m)}%;height:12px;top:5px;border-radius:4px 0 0 4px;background:var(--blue)"></em></div><div class="v">${S(q.m)}</div></div>`).join('')}
const bars=(a,id,u='')=>{const m=Math.max(...a.map(q=>q[1]));$(id).innerHTML=a.map(q=>`<div class="b"><span>${E(q[0])}</span><i style="width:${q[1]/m*100}%"></i><span>${u&&!q[1]?'<1':q[1]}${u}</span></div>`).join('')};
bars(D.firms,'firms');bars(D.inds,'inds');bars(D.src,'who_has');bars(D.usd,'dollars','%');
{const x=v=>v*2,T=[0,10,20,30,40,50],g=T.map(v=>`<s style="left:${x(v)}%"></s>`).join('');
$('own').innerHTML=`<div class="r ax" style="border:0"><span></span><div class="t">${T.map(v=>`<span style="left:${x(v)}%">${v}%</span>`).join('')}</div><span class="v">On / not on</span></div>`+D.own.map(q=>`<div class="r"><div>${E(q.n)}<small>${E(q.i)}</small></div><div class="t">${g}<em style="left:${x(Math.min(q.a,q.b))}%;width:${x(Math.abs(q.a-q.b))}%"></em><i class="o" style="left:${x(q.b)}%"></i><i style="left:${x(q.a)}%"></i></div><div class="v">${q.a}% / ${q.b}%<small>${q.k} of ${q.t} on it</small></div></div>`).join('')}
// table
const V={ahead:'Clearly ahead',behind:'Clearly behind',overlap:"Can't tell",unknown:'Unknown'};
$('all').innerHTML='<table><thead><tr>'+['Name','Years','Start, estimate','End, estimate','End, lowest','End, highest','Points a year against the market','Against the market'].map(h=>`<th>${h}</th>`).join('')+'</tr></thead><tbody>'+P.map(p=>`<tr><td>${E(full(p))}</td><td>${p.y.join('–')}</td><td>${M(p.a[1])}</td><td>${M(p.z[1])}</td><td>${M(p.z[0])}</td><td>${M(p.z[2])}</td><td>${p.g==null?'–':S(p.g)}</td><td>${V[p.v]}</td></tr>`).join('')+'</tbody></table>';
// lookup
const C=['blue','orange','aqua','yellow','magenta','green'];
$('names').innerHTML=P.map(p=>`<option value="${E(full(p))}">`).join('');
const card=()=>{const q=$('who').value.trim().toLowerCase(),f=q?P.filter(p=>full(p).toLowerCase()==q):[],h=f.length?f:q.length>1?P.filter(p=>p.n.toLowerCase().startsWith(q)):[],c=$('card');
 if(!q)return c.innerHTML='';
 if(!h.length)return c.innerHTML='<p style="margin-top:14px">No match. The study covers only people who first entered Congress from 2013 to 2022 and had two readable reports.</p>';
 if(h.length>1)return c.innerHTML='<p style="margin-top:14px">Did you mean: '+h.slice(0,8).map(p=>E(full(p))).join(', ')+'?</p>';
 if(h[0].x)return c.innerHTML='<p style="margin-top:14px">No reliable figure. The first report lists large loans to two family dairies but doesn\'t show whether the dairies\' values are after those loans.</p>';
 const p=h[0],t=p.c.reduce((a,b)=>a+b,0);
 c.innerHTML=`<div class="s"><div><b>${M(p.a[1])}</b><span>net worth in ${p.y[0]}<br>could be ${M(p.a[0])} to ${M(p.a[2])}</span></div><div><b>${M(p.z[1])}</b><span>net worth in ${p.y[1]}<br>could be ${M(p.z[0])} to ${M(p.z[2])}</span></div><div><b>${p.a[1]>0?M(p.a[1]*p.m):'–'}</b><span>if the starting amount had matched the market<br>${V[p.v]+(p.v=='overlap'?': the ranges are too wide':'')}</span></div></div>`
 +(t?`<h3>What they owned in ${p.y[1]}</h3><div class="mix">${p.c.map((v,i)=>v/t>.004?`<i style="width:${v/t*100}%;background:var(--${C[i]})"></i>`:'').join('')}</div><div class="key">${p.c.map((v,i)=>v?`<span><i style="background:var(--${C[i]})"></i>${E(D.cats[i])} ${M(v)}</span>`:'').join('')}</div>`:'<p>The last report lists no assets that count here.</p>')
 +(p.d?`<p style="margin-top:10px">Debts counted: ${M(p.d)}</p>`:'')
 +(p.f.length?`<h3>Company shares</h3><p>${p.k} ${p.k==1?'company':'companies'}${p.k>p.f.length?', the largest being':':'} ${p.f.map(E).join(', ')}.</p>`:'')
 +(p.o?`<h3>Income in ${p.y[1]} apart from the federal salary</h3><p>${p.o[1]>1000?`About ${M(p.o[1])} (could be ${M(p.o[0])} to ${M(p.o[2])}), most of it from ${E(p.o[3])}.`:'Little or none with a stated amount.'}</p>`:'')};
$('who').addEventListener('input',card);$('who').value='__FIRST__';card();$('who').addEventListener('focus',e=>e.target.select())}
</script></body></html>'''


SOURCE = {"Investments": "investments", "Rent, property and farms": "rent, property and farms", "Own businesses": "businesses", "Books": "books", "Speeches": "speeches",
          "Pensions and Social Security": "pensions or Social Security", "Other jobs": "other jobs"}


def main(folder, cohort_csv, output):
    people = {r["bioguide"]: r for r in csv.DictReader(open(cohort_csv))}
    text = {k: open(f"{folder}/full350_{k}.txt").read() for k in ("party_comparison", "committee_comparison", "stock_holdings", "region_comparison", "state_income_checks", "household_comparison", "trade_comparison", "outside_income")}
    mix, debts = defaultdict(lambda: [0] * len(CATS)), Counter()
    for r in csv.DictReader(open(f"{folder}/cohort_lines.csv")):
        if r["end"] == "last" and r["counted"] == "True":
            if r["kind"] == "asset":
                mix[r["bioguide"]][CATS.index(r["category"])] += value(r["value"])
            else:
                debts[r["bioguide"]] += value(r["value"])
    shares = defaultdict(Counter)
    extra = {r["bioguide"]: [int(r["outside_low"]), int(r["outside_mid"]), int(r["outside_high"]), SOURCE.get(r["largest"], "")] for r in csv.DictReader(open(f"{folder}/full350_outside_income.csv"))}
    for r in csv.DictReader(open(f"{folder}/full350_company_shares.csv")):
        shares[r["bioguide"]][r["company"]] += value(r["value"])
    out = []
    for r in csv.DictReader(open(f"{folder}/cohort_net_worth.csv")):
        b, p = r["bioguide"], people[r["bioguide"]]
        ok = b not in UNUSABLE and float(r["start_mid"]) >= FLOOR
        num = lambda e: [round(float(r[f"{e}_{k}"])) for k in ("low", "mid", "high")]
        out.append(dict(o=extra[r["bioguide"]], n=f'{p["last"]}, {p["nickname"] or p["first"]}', p=p["party"], s=p["state"], y=[int(r["first_year"]), int(r["last_year"])],
                        a=num("start"), z=num("end"), m=float(r["market_multiple"]), g=round(growth(r), 2) if ok else None, v=r["vs_market"],
                        c=[round(v) for v in mix[b]], d=round(debts[b]), f=[c for c, _ in shares[b].most_common(8)], k=len(shares[b]), x=int(b in UNUSABLE),
                        real=growth({**r, "market_multiple": r["inflation_multiple"]}) if ok else None))
    out.sort(key=lambda p: p["n"])
    assert len({(p["n"], p["s"]) for p in out}) == len(out)
    med = lambda v: (sorted(v)[(len(v) - 1) // 2] + sorted(v)[len(v) // 2]) / 2
    g = [p["g"] for p in out if p["g"] is not None]
    real = med([p.pop("real") for p in out if p["real"] is not None] )
    for p in out:
        p.pop("real", None)
    triple = r"\s*([+-][\d.]+) \(([+-][\d.]+) to ([+-][\d.]+)\)"
    a = re.search(r"adjusted gap R-D:" + triple, text["party_comparison"])
    gaps = [dict(n="Republicans, against Democrats", d="163 and 111 people", m=float(a[1]), l=float(a[2]), h=float(a[3]))]
    for m in re.finditer(r"\n((?:House|Senate) [^:\n]+): (\d+) on, .*?adjusted gap:" + triple, text["committee_comparison"], re.S):
        gaps.append(dict(n=m[1], d=f"{m[2]} people on it", m=float(m[3]), l=float(m[4]), h=float(m[5])))
    st = text["stock_holdings"]
    label = {"Communication Services, Energy, Health Care, Utilities": "energy, utilities, health, communications"}
    own = [dict(n=m[1], i=label.get(m[2], m[2].lower()), t=int(m[3]), a=int(m[4]), k=int(m[5]), b=int(m[6])) for m in
           re.finditer(r"\n((?:House|Senate) [^(\n]+) \(([^)]+)\): (\d+) on, .*?own any: on (\d+)% \((\d+)\), not (\d+)%", st, re.S)]
    firms = [[m[2], int(m[1])] for m in re.finditer(r"\n +(\d+) (.+) \([A-Z][^)]+\)(?=\n)", st.split("INDUSTRIES")[0])][:15]
    inds = [[m[2].replace("(Defense)", "Defense companies").capitalize(), int(m[1])] for m in
            re.finditer(r"\n +(\d+) \(\d+%\) ([^|\n]+?)(?= \||\n)", st.split("INDUSTRIES")[1].split("COMMITTEES")[0])]
    assert len(gaps) == 8 and len(own) == 6 and len(firms) == 15 and len(inds) == 12, (len(gaps), len(own), len(firms), len(inds))
    regs = [dict(n=m[1], d=f"{m[2]} people", m=float(m[3]), l=float(m[4]), h=float(m[5])) for m in
            re.finditer(r"\n(\w+): (\d+) people, \d+ states.*?adjusted gap:" + triple, text["region_comparison"], re.S)]
    inc = [dict(n=m[1], k=int(m[2]), m=float(m[3])) for m in
           re.finditer(r"state income (\S+) thousand: (\d+) people, median ([+-][\d.]+)", text["state_income_checks"])]
    names = ["Under $57,000", "$57,000 to $62,000", "$62,000 to $70,000", "$70,000 and over"]
    assert len(regs) == 4 and [q["n"] for q in inc] == ["$0-57", "$57-62", "$62-70", "$70-90"]
    for q, n in zip(inc, names):
        q["n"] = n
    label2 = {"(a) everyone": "All members", "next 40%": "Started in the top half", "next 9%": "Started in the top 10%", "top 1%": "Started in the top 1%"}
    house = [dict(n=label2[m[1]], d=f"{m[2]} people", m=float(m[3]), l=float(m[4]), h=float(m[5])) for m in
             re.finditer(r"\n  (\(a\) everyone|next 40%|next 9%|top 1%): (\d+) people, typical ([+-][\d.]+) \(([+-][\d.]+) to ([+-][\d.]+)\)", text["household_comparison"])]
    assert len(house) == 4
    ratio = re.search(r"all groups: .*ratio ([\d.]+) \(([\d.]+) to ([\d.]+)\)", text["household_comparison"])
    tr = text["trade_comparison"]
    rows = {"1 month": "After 1 month", "3 months": "After 3 months", "6 months": "After 6 months", "MAIN, purchases minus sales": "After 12 months (main test)"}
    trades = [dict(n=n, d=f"{m[1]} people", m=float(m[2]), l=float(m[3]), h=float(m[4])) for k, n in rows.items()
              for m in [re.search(re.escape(k) + r": (\d+) people, average ([+-][\d.]+) \(([+-][\d.]+) to ([+-][\d.]+)\)", tr)]]
    pool = re.search(r"pooled: .*gap ([+-][\d.]+) \(([+-][\d.]+) to ([+-][\d.]+)\)", tr)
    oi = text["outside_income"]
    src = [(m[1], int(m[2]), int(m[3])) for m in re.finditer(r"\n  ([A-Z][^:\n]+): (\d+) \(\d+%\) \| \d+ \| (\d+)% \|", oi)]
    assert len(src) == 7
    of = lambda pat: re.search(pat, oi)[1]
    slope = re.search(r"per \$10,000 of state income:" + triple, text["region_comparison"])
    first = next(p for p in out if p["n"].startswith("Suozzi")) if any(p["n"].startswith("Suozzi") for p in out) else out[0]
    sign = lambda v: f"{v:+.1f}".replace("-", "−")
    cases = sum(1 for _ in csv.DictReader(open(f"{folder}/full350_committee_share_matches.csv")))
    fill = dict(N=len(out), MED=sign(med(g)), REAL=sign(real) + "%", AHEAD=f"{sum(v > 0 for v in g) / len(g):.0%}", G=sum(p["g"] is not None and p["p"] != "Independent" for p in out),
                SHARES=re.search(r"listed company: \d+ \((\d+%)\)", st)[1], M=re.search(r"^(\d+) members", st)[1], FUNDS=re.search(r"own a fund: (\d+)", st)[1],
                CASES=cases, OUTMID=f'${round(int(of(r"typical outside income: .([\d,]+)").replace(",", "")), -3):,}', OUTANY=of(r"over \$1,000: \d+ \((\d+%)"), OUTTOP=of(r"salary: \d+ \((\d+%)\) at the middle"),
                OUTSURE=of(r"middle, \d+ \((\d+%)\) surely"), OUTTEN=of(r"highest people have (\d+%)"), SPJOB=of(r"job listed: \d+ \((\d+%)"), TRADERS=trades[-1]["d"], POOL=sign(float(pool[1])), POLO=sign(float(pool[2])), POHI=sign(float(pool[3])),
                BUSY=re.search(r"made (\d+%)", tr)[1], BUYS=f'{int(re.search(r"purchases: (\d+) used", tr)[1]):,}', SELLS=f'{int(re.search(r"sales: (\d+) used", tr)[1]):,}', **{k: f"{float(ratio[i]):.0%}" for i, k in ((1, "RATIO"), (2, "RLO"), (3, "RHI"))}, SLOPE=sign(float(slope[1])), SLO=sign(float(slope[2])), SHI=sign(float(slope[3])), PLO=sign(gaps[0]["l"]), PHI=sign(gaps[0]["h"]), TODAY=f"{date.today():%B} {date.today().day}, {date.today().year}",
                FIRST=f'{first["n"]} ({first["p"][0]}-{first["s"]})')
    page = TEMPLATE
    for k, v in fill.items():
        page = page.replace(f"__{k}__", str(v))
    data = json.dumps(dict(people=out, gaps=gaps, regs=regs, house=house, trades=trades, src=sorted(([a, b] for a, b, c in src), key=lambda q: -q[1]), usd=sorted(([a, c] for a, b, c in src), key=lambda q: -q[1]), inc=inc, firms=firms, inds=inds, own=own, cats=CATS), separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    open(output, "w").write(page.replace("__DATA__", data))
    print(len(page) + len(data), "characters;", fill)


if __name__ == "__main__":
    main(*sys.argv[1:])
