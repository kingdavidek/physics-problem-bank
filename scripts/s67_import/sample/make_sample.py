"""Build the sample sheet pair the import smoke reads (scripts/test_eursc_maths67_import_smoke.py).

The sample copies the structure of David's revision sheets (docs/EURSC_MATHS_S6_S7_LESSONS_PLAN.md, sections 2 and 16)
with made-up, short content: a first-example pair (a header, two key ideas, one with a heavy animated figure, three
practice questions, and the solutions sheet with its answers at a glance), and an interactive sheet (v2: key ideas with
an explorer, a scripted figure and quick checks, two problems, the worked solutions in the same file, and a small copy
of the sheets' script). Its maths is typeset by MathJax 3.2.2 as the sheets were, so the smoke
sees real MathJax output. Run it again only when the sample has to change:

    NODE_PATH=~/mjnode/node_modules python scripts/s67_import/sample/make_sample.py
"""
import math
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CSS = """<style>
:root{--paper:#fff;--ink:#1b1b1f;--muted:#5d5d66;--accent:#2f5fb3;--alt:#d9771e}
.g-axis{stroke:var(--ink)} .g-curve{stroke:var(--accent);fill:none} .g-dot{fill:var(--accent)}
.g-tan{stroke:var(--ink)} .g-lbl{fill:var(--muted)} .g-readA{fill:var(--accent)}
</style>"""


def tangent_figure():
    """The heavy animation: a dot runs along y = x^2 / 120 with its tangent, one frame every 1/30 s for 12 s."""
    n = 361
    xs = [30 + 240 * i / (n - 1) for i in range(n)]
    def y(x):
        return 130 - (x - 30) ** 2 / 600
    def slope(x):
        return -(x - 30) / 300
    cx = ';'.join(f'{x:.3f}' for x in xs)
    cy = ';'.join(f'{y(x):.3f}' for x in xs)
    lines = []
    for x in xs:
        m = slope(x)
        lines.append(f'M{x - 40:.3f} {y(x) - 40 * m:.3f} L{x + 40:.3f} {y(x) + 40 * m:.3f}')
    curve = 'M' + ' L'.join(f'{30 + 6 * j} {y(30 + 6 * j):.2f}' for j in range(41))
    anim = f'dur="12s" repeatCount="indefinite"'
    return f"""<svg class="plot animfig" viewBox="0 0 300 150" width="340" role="img" aria-label="animation: a point moves along the curve y equals x squared and its tangent line turns with it; the steeper the curve, the steeper the tangent">
  <line class="g-axis" x1="20" y1="135" x2="285" y2="135"/><line class="g-axis" x1="25" y1="140" x2="25" y2="10"/>
  <path class="g-curve" d="{curve}"/>
  <g class="anim">
    <path class="g-tan" d="{lines[0]}"><animate attributeName="d" values="{';'.join(lines)}" {anim}/></path>
    <circle class="g-dot" r="3.5" cx="{xs[0]:.3f}" cy="{y(xs[0]):.3f}"><animate attributeName="cx" values="{cx}" {anim}/><animate attributeName="cy" values="{cy}" {anim}/></circle>
    <text class="g-readA" x="200" y="30">gradient<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" {anim}/></text>
  </g>
  <g class="still">
    <path class="g-tan" d="{lines[240]}"/><circle class="g-dot" r="3.5" cx="{xs[240]:.3f}" cy="{y(xs[240]):.3f}"/>
    <text class="g-lbl" x="200" y="30">tangent at one point</text>
  </g>
</svg>"""


def graph_figure():
    return """<svg class="plot" viewBox="0 0 160 110" width="200" role="img" aria-label="the graph of a parabola with its lowest point at x equals 2">
  <line class="g-axis" x1="10" y1="100" x2="150" y2="100"/><line class="g-axis" x1="20" y1="105" x2="20" y2="5"/>
  <path class="g-curve" d="M20 20 Q60 140 100 20"/><text class="g-lbl" x="56" y="108">2</text>
</svg>"""


SHEET = f"""<html lang="en"><head><meta charset="utf-8"><title>S6 Maths 3P · The derivative · Revision</title>{CSS}</head>
<body><main class="sheet">
<header class="top"><span class="pill">S6 Maths 3P</span><span class="kind">Revision · Weeks 5–6</span>
<div class="fields"><span>Name ________</span><span>Class ____</span><span>Date ____</span><button class="print">Print</button></div></header>
<h1>The derivative</h1>
<p class="lede">The derivative measures how fast a function changes: the gradient of its graph at each point. Part 1 recaps the key ideas; Part 2 is practice.</p>
<h2 class="part-h">Part 1 · Key ideas</h2>
<p class="part-intro">Read each idea and watch its animation before you start the problems.</p>
<section class="idea"><div class="itext"><div class="ih"><span class="inum">Key idea 1</span><h3>The gradient of a curve</h3></div>
<p>The gradient of a curve at a point is the gradient of its <b>tangent</b> there. We write it \\(f'(x)\\) or \\(\\dfrac{{dy}}{{dx}}\\).</p>
<div class="key">\\[ f'(x) = \\lim_{{h \\to 0}} \\frac{{f(x+h) - f(x)}}{{h}} \\]</div>
<ul><li>Where the curve rises, \\(f'(x) > 0\\).</li><li>At a turning point, \\(f'(x) = 0\\).</li></ul></div>
<figure>{tangent_figure()}<figcaption><span class="cap-anim">▶ Watch the tangent turn as the point moves.</span><span class="cap-still">The tangent at one point of the curve.</span></figcaption></figure></section>
<section class="idea textonly"><div class="itext"><div class="ih"><span class="inum">Key idea 2</span><h3>The power rule</h3></div>
<div class="key">\\(f(x) = x^n \\;\\Rightarrow\\; f'(x) = n\\,x^{{n-1}}\\)</div>
<p>Multiply by the power, then lower it by 1: \\(x^3 \\to 3x^2\\), and a constant \\(\\to 0\\). For a sum, differentiate term by term: \\(\\big(3x^2 + 5\\big)' = 6x\\). Show every step on lined paper.</p></div></section>
<h2 class="part-h practice">Part 2 · Practice</h2>
<p class="part-intro">Work on lined paper and show every step.</p>
<div class="qgrid"><ol class="qcol">
<li class="q"><div class="qhead"><span class="qn">1</span><span class="tag">The power rule</span></div>
<div class="qbody"><p>Differentiate:</p><ul class="parts"><li><b class="pl">(a)</b> \\(x^5\\)</li><li><b class="pl">(b)</b> \\(4x^3 - 2x + 7\\)</li><li><b class="pl">(c)</b> \\(\\tfrac{{1}}{{2}}x^2\\)</li></ul></div></li>
<li class="q"><div class="qhead"><span class="qn">2</span><span class="tag">Reading a graph</span><span class="calc">calc</span></div>
<div class="qbody"><p>The graph shows \\(y = f(x)\\).</p>{graph_figure()}<ul class="parts"><li><b class="pl">(a)</b> At which \\(x\\) is \\(f'(x) = 0\\)?</li><li><b class="pl">(b)</b> Sketch the graph of \\(f'\\).</li></ul></div></li>
</ol><ol class="qcol" start="3">
<li class="q"><div class="qhead"><span class="qn">3</span><span class="tag">The gradient at a point</span></div>
<div class="qbody"><p>Let \\(f(x) = x^2 - 4x\\). Find \\(f'(3)\\), and explain what it tells you about the graph.</p></div></li>
</ol></div>
<div class="selfcheck"><table><tr><th>I can…</th><th>✓</th></tr><tr><td>differentiate a polynomial</td><td></td></tr></table></div>
<p class="foot">Bring this sheet to the next session.</p>
</main></body></html>"""

SOLUTIONS = f"""<html lang="en"><head><meta charset="utf-8"><title>S6 Maths 3P · The derivative · Solutions</title>{CSS}</head>
<body><main class="sheet">
<header class="top"><span class="pill">S6 Maths 3P</span><span class="kind">Solutions · Weeks 5–6</span></header>
<h1>The derivative: solutions</h1>
<h2 class="sec">Answers at a glance</h2>
<table class="glance"><tr><th>Q</th><th>Answers</th></tr>
<tr><td>1</td><td><b>(a)</b> \\(5x^4\\) <b>(b)</b> \\(12x^2 - 2\\) <b>(c)</b> \\(x\\)</td></tr>
<tr><td>2</td><td><b>(a)</b> \\(x = 2\\) <b>(b)</b> a line through \\((2, 0)\\) with positive gradient</td></tr>
<tr><td>3</td><td>\\(f'(3) = 2\\): the graph rises at \\(x = 3\\)</td></tr></table>
<h2 class="sec">Worked solutions</h2>
<section class="sol"><div class="sol-h"><span class="qn">1</span><span class="skill">The power rule</span></div>
<p class="restate">Differentiate (a) \\(x^5\\) (b) \\(4x^3 - 2x + 7\\) (c) \\(\\tfrac{{1}}{{2}}x^2\\).</p>
<ol class="steps"><li class="part">(a)</li><li>Power to the front, power minus 1.<div class="m">\\(x^5 \\to 5x^4\\)</div></li>
<li class="part">(b)</li><li>Term by term; the constant goes.<div class="m">\\(4x^3 - 2x + 7 \\to 12x^2 - 2\\)</div></li>
<li class="part">(c)</li><li>The half stays as a factor.<div class="m">\\(\\tfrac{{1}}{{2}} \\cdot 2x = x\\)</div></li></ol>
<div class="answer"><b>Answer:</b> (a) \\(5x^4\\) (b) \\(12x^2 - 2\\) (c) \\(x\\)</div>
<div class="watch"><b>Watch out:</b> \\(-2x \\to -2\\), not \\(-2x\\) or \\(0\\); and \\(7 \\to 0\\).</div>
<p class="revisit">Revisit key idea 2.</p></section>
<section class="sol"><div class="sol-h"><span class="qn">2</span><span class="skill">Reading a graph</span></div>
<p class="restate">The graph of \\(y = f(x)\\) is given.</p>
<ol class="steps"><li class="part">(a)</li><li>The tangent is flat at the lowest point.<div class="m">\\(x = 2\\)</div></li>
<li class="part">(b)</li><li>Left of 2 the curve falls, right of 2 it rises: \\(f'\\) goes from negative to positive through \\((2, 0)\\).</li></ol>
<div class="answer"><b>Answer:</b> (a) \\(x = 2\\) (b) a line through \\((2, 0)\\) with positive gradient</div>
<div class="watch"><b>Watch out:</b> \\(f'(2) = 0\\) is a gradient, not the height of the curve.</div>
<p class="revisit">Revisit key ideas 1 and 2.</p></section>
<section class="sol"><div class="sol-h"><span class="qn">3</span><span class="skill">The gradient at a point</span></div>
<p class="restate">\\(f(x) = x^2 - 4x\\): find \\(f'(3)\\).</p>
<ol class="steps"><li>Differentiate first.<div class="m">\\(f'(x) = 2x - 4\\)</div></li><li>Then substitute.<div class="m">\\(f'(3) = 2 \\cdot 3 - 4 = 2 \\; \\checkmark\\)</div></li></ol>
<div class="answer"><b>Answer:</b> \\(f'(3) = 2\\): the graph rises at \\(x = 3\\)</div>
<div class="watch"><b>Watch out:</b> substitute into \\(f'\\), not into \\(f\\): \\(f(3) = -3\\).</div>
<p class="revisit">Revisit key idea 1.</p></section>
<p class="foot">Bring this sheet to the next session.</p>
</main></body></html>"""


SCRIPT = r"""
/* Interactive graphs for the revision sheets (the sample's engine: a small copy of the sheets' shape). */
(function(){
"use strict";
var NS="http://www.w3.org/2000/svg";
function el(tag,attrs,parent,text){var e=document.createElementNS(NS,tag);for(var k in attrs)e.setAttribute(k,attrs[k]);if(text!=null)e.textContent=text;if(parent)parent.appendChild(e);return e;}
function Explorer(d,def){
 var w=document.createElement("div");w.className="xwrap";d.appendChild(w);
 var svg=el("svg",{viewBox:"0 0 340 200","class":"plot",role:"img","aria-label":def.aria},w);
 var c=document.createElement("div");c.className="ctrls";d.appendChild(c);
 var lab=document.createElement("label");lab.textContent="a";c.appendChild(lab);
 var inp=document.createElement("input");inp.type="range";inp.min=def.min;inp.max=def.max;inp.step=def.step;inp.value=def.value;c.appendChild(inp);
 var out=document.createElement("output");c.appendChild(out);
 var r=document.createElement("div");r.className="readout";d.appendChild(r);
 function draw(){svg.textContent="";var a=parseFloat(inp.value);out.textContent=String(a);def.draw(svg,a);r.innerHTML=def.read(a);}
 inp.addEventListener("input",draw);draw();
}
var EXPLORERS={
 /* Key idea 1: a line y = a x, whose slope is a (note: "f'(x)" in a comment must not confuse the port) */
 slope:{aria:"interactive graph: the line y = a x and its slope a",min:-3,max:3,step:0.5,value:1,
  draw:function(svg,a){el("line",{"class":"g-axis",x1:20,y1:100,x2:320,y2:100},svg);el("line",{"class":"g-sec",x1:20,y1:100+50*a,x2:320,y2:100-50*a},svg);},
  read:function(a){return "The slope is <b>"+String(a).replace("-","−")+"</b>"+(a<0?": the line falls.":".");}}
};
var FIGS={
 dots:function(d){var svg=el("svg",{viewBox:"0 0 100 40","class":"plot",role:"img","aria-label":"three dots in a row"},d);for(var i=0;i<3;i++)el("circle",{"class":"g-dot",cx:20+30*i,cy:20,r:5},svg);}
};

function init(){
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
  function sols(){return document.querySelectorAll("details.sol");}
  Array.prototype.forEach.call(document.querySelectorAll("[data-sols]"),function(b){b.addEventListener("click",function(){var o=b.getAttribute("data-sols")==="open";Array.prototype.forEach.call(sols(),function(s){s.open=o;});});});
}
function editMode(){var page=document.querySelector(".page");if(!page)return;}
var _init=init;init=function(){_init();editMode();};
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
"""

SHEET_V2 = """<html lang="en"><head><meta charset="utf-8"><title>S6 Maths 3P · Sample · Revision</title><style>
:root{--paper:#ffffff;--ink:#1b1f24;--accent:#047857;--accent-soft:rgba(4,120,87,.10)}
:root{--alt:#7c3aed}
.explorer{max-width:340px}
</style></head>
<body><button class="printbtn noprint">Print / save PDF</button><button class="printbtn printsols noprint">Print with solutions</button>
<div class="page">
<header class="top"><div class="brand"><span class="pill">S6 Maths 3P</span><span class="kind">Functions 5 of 7 · Revision</span></div>
<div class="fields">Name <span class="wide"></span> Class <span></span> Date <span></span></div></header>
<h1>5 · The Slope of a Line</h1>
<p class="lede">The slope tells you how steep a line is. Part 1 recaps the ideas; Part 2 is practice; Part 3 has the solutions.</p>
<ol class="seq"><li><b>4</b> Rates of change</li><li class="cur"><b>5</b> The slope of a line</li></ol>
<h2 class="part-h"><span>Part 1</span> Revision: the key ideas</h2>
<p class="part-intro">Each idea gives the key facts in words, the formula and an example.</p>
<section class="idea"><div class="itext"><div class="ih"><span class="inum">Key idea 1</span><h3>The slope of <i>y</i> = <i>ax</i></h3></div>
<ul><li>The line \\(y = ax\\) has slope \\(a\\): it rises \\(a\\) for each step of 1 to the right.</li>
<li>If you are asked for the slope:<ul class="stp"><li><b>Step 1:</b> write the line as <span class="nw">\\(y = ax\\)</span>.</li><li><b>Step 2:</b> read \\(a\\).</li></ul></li></ul>
<div class="key">\\(y = ax\\) has slope \\(a\\)</div>
<div class="ex"><p><b>Example.</b> \\(y = 2x\\) has slope 2: from \\((0,0)\\) to \\((1,2)\\).</p></div>
<div class="watch"><b>Watch out:</b> \\(y = -x\\) has slope \\(-1\\), not 1.</div>
<div class="qc"><p class="qc-h"><b>Quick check 1</b></p><ol>
<li>What is the slope of <span class="nw">\\(y = 3x\\)?</span> <details class="ans"><summary>Answer</summary>\\(3\\)</details></li>
<li>Explain why \\(y = 0x\\) is flat. <details class="ans"><summary>Answer</summary>It rises 0 for each step.</details></li>
</ol></div></div>
<figure><div class="explorer" data-x="slope"></div><figcaption>Move <i>a</i> and watch the purple line turn.</figcaption></figure></section>
<section class="idea textonly"><div class="itext"><div class="ih"><span class="inum">Key idea 2</span><h3>Counting dots</h3></div>
<p>Three dots in a row are 2 gaps apart. Show every step on lined paper.</p><div class="fig" data-fig="dots"></div>
<table class="data"><tr><th>dots</th><td>3</td></tr><tr><th>gaps</th><td>2</td></tr></table>
<div class="qc"><p class="qc-h"><b>Quick check 2</b></p><ol><li>How many gaps do 5 dots have? <details class="ans"><summary>Answer</summary>4</details></li></ol></div>
</div></section>
<h2 class="part-h practice"><span>Part 2</span> Practice problems</h2>
<p class="part-intro">Work on lined paper and show every step.</p>
<div class="qgrid"><ol class="qcol">
<li class="q"><div class="qhead"><span class="qn">1</span><span class="tag">Slopes</span><a class="sollink noprint" href="#sol-1">solution</a></div>
<div class="qbody"><p>Give the slope of each line.</p><ul class="parts inline-parts"><li><b class="pl">(a)</b>\\(y = 4x\\)</li><li><b class="pl">(b)</b>\\(y = -x\\)</li></ul></div></li>
</ol><ol class="qcol" start="2">
<li class="q"><div class="qhead"><span class="qn">2</span><span class="tag">A sketch</span><span class="calc">calc</span><a class="sollink noprint" href="#sol-2">solution</a></div>
<div class="qbody"><p>Sketch \\(y = 2x\\). The method of <a href="#sol-1">solution 1</a> helps.</p></div></li>
</ol></div>
<h3 class="more-h">More practice</h3>
<div class="ican"><p class="ican-h"><b>I can …</b> tick each statement you could explain to a classmate</p><ul><li>read a slope</li></ul></div>
<div class="selfcheck"><p><b>Afterwards:</b> confident or unsure</p><table><tr><td>1</td><td>2</td></tr></table></div>
<div class="foot"><span>Maths support · S6 Maths 3P · 2026–27</span><span>Sample</span></div>
<section class="solutions noprint-sols" id="solutions"><h2 class="part-h practice"><span>Part 3</span> Worked solutions</h2>
<p class="part-intro">Try each problem first, then open its solution. <button type="button" class="xbtn" data-sols="open">Open all</button> <button type="button" class="xbtn" data-sols="close">Close all</button></p>
<details class="sol" id="sol-glance"><summary class="sol-h"><span class="tag">Answers at a glance</span></summary>
<table class="glance"><tbody><tr><th>1</th><td class="t">Slopes</td><td>4; \\(-1\\)</td></tr><tr><th>2</th><td class="t">A sketch</td><td>a line through \\((0,0)\\) and \\((1,2)\\)</td></tr></tbody></table></details>
<details class="sol" id="sol-1"><summary class="sol-h"><span class="qn">1</span><span class="tag">Slopes</span><span class="skill">read a from y = ax</span></summary>
<ol class="steps"><li class="part">(a) \\(y = 4x\\)</li><li><p>\\(a = 4\\).</p></li><li class="part">(b)</li><li><p>\\(y = -x = -1\\cdot x\\), so \\(a = -1\\).</p></li></ol>
<div class="answer"><b>Answer:</b> (a) 4 (b) \\(-1\\)</div><div class="watch"><b>Watch out:</b> keep the sign.</div></details>
<details class="sol" id="sol-2"><summary class="sol-h"><span class="qn">2</span><span class="tag">A sketch</span> <span class="calc">calc</span><span class="skill">two points</span></summary>
<ol class="steps"><li><p>Plot \\((0,0)\\) and \\((1,2)\\), then join them.</p></li></ol></details>
</section>
</div>
<script>""" + SCRIPT + """</script></body></html>"""


def main():
    env = dict(os.environ)
    env.setdefault('NODE_PATH', str(Path.home() / 'mjnode' / 'node_modules'))
    for name, page in (('S6_M3_Sample_Revision.html', SHEET), ('S6_M3_Sample_Revision_Solutions.html', SOLUTIONS),
                       ('S6_M3_Z9_Sample_Interactive_v2.html', SHEET_V2)):
        out = subprocess.run(['node', str(HERE.parent / 'typeset.js')], input=page, capture_output=True, text=True,
                             env=env, encoding='utf-8')
        if out.returncode:
            sys.exit(out.stderr)
        (HERE / name).write_text(out.stdout, encoding='utf-8')
        print(name, len(out.stdout.encode('utf-8')), 'bytes')


if __name__ == '__main__':
    main()
