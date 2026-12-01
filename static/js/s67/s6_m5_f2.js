/* s6_m5_f2: the graphs of S6_M5_F2, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
   scripts/eursc_maths67_import.py; the page code is the site's (scripts/s67_import/graphs.py). */
/* Interactive graphs for the revision sheets.
   Reusable: a <div class="explorer" data-x="NAME"> becomes an interactive graph defined in EXPLORERS[NAME];
   a <div data-fig="NAME"> becomes a static graph defined in FIGS[NAME]. Styling uses the sheet's g-* classes. */
(function(){
"use strict";
var NS="http://www.w3.org/2000/svg";
function el(tag,attrs,parent,text){var e=document.createElementNS(NS,tag);for(var k in attrs)e.setAttribute(k,attrs[k]);if(text!=null)e.textContent=text;if(parent)parent.appendChild(e);return e;}
function h(tag,attrs,parent,html){var e=document.createElement(tag);for(var k in attrs)e.setAttribute(k,attrs[k]);if(html!=null)e.innerHTML=html;if(parent)parent.appendChild(e);return e;}
var MINUS="−";
function num(v,d){if(d==null)d=2;if(!isFinite(v))return "?";var r=Math.round(v*Math.pow(10,d))/Math.pow(10,d);if(Math.abs(r)<1e-12)r=0;var s=String(r);return s.replace("-",MINUS);}
function I(s){return "<i>"+s+"</i>";}
/* "2x² − 3x + 1" from coefficients */
function quad(a,b,c,v){v=v||"x";var t=[];function term(k,p){if(Math.abs(k)<1e-12)return;var s=k<0?MINUS:"+",m=Math.abs(k),cs=(m===1&&p)?"":num(m);t.push([s,cs+(p===2?I(v)+"²":p===1?I(v):"")]);}
 term(a,2);term(b,1);term(c,0);if(!t.length)return "0";var out=(t[0][0]===MINUS?MINUS:"")+t[0][1];for(var i=1;i<t.length;i++)out+=" "+t[i][0]+" "+t[i][1];return out;}
function signed(k){return (k<0?" "+MINUS+" ":" + ")+num(Math.abs(k));}
function xm(hv){return hv===0?I("x"):"("+I("x")+signed(-hv)+")";}
function interval(lo,hi,loIn,hiIn){var L=lo===-Infinity?"]"+MINUS+"∞":(loIn?"[":"]")+num(lo);var R=hi===Infinity?"+∞[":num(hi)+(hiIn?"]":"[");return L+", "+R;}

/* ---------- coordinate frame ---------- */
function Frame(svg,o){
  if(o.canvas){ /* free drawing area (no axes) for non-graph pictures: trees, slots, Pascal's triangle, ... coordinates are SVG units, 340 wide */
    var cH=o.height||(o.box===false?240:268),me=this;svg.setAttribute("viewBox","0 0 340 "+cH);svg.setAttribute("class","plot");
    this.o=o;this.svg=svg;this.el=el;this.dyn=el("g",{},svg);this.top=el("g",{},svg);
    if(o.box!==false){el("rect",{"class":"g-box",x:8,y:cH-26,width:324,height:17,rx:3},svg);this.boxText=el("text",{"class":"g-read",x:12,y:cH-14},svg);}
    this.clear=function(){me.dyn.textContent="";me.top.textContent="";};
    this.box=function(t){if(me.boxText)me.boxText.textContent=t;};
    this.text=function(x,y,t,cls,anchor){return el("text",{"class":(cls||"g-txt"),x:x,y:y,"text-anchor":anchor||"middle"},me.dyn,t);};
    this.rect=function(x,y,w,h,cls,rx){return el("rect",{"class":cls||"g-rule",x:x,y:y,width:w,height:h,rx:rx||3},me.dyn);};
    this.seg=function(x1,y1,x2,y2,cls){return el("line",{"class":cls||"g-line",x1:x1,y1:y1,x2:x2,y2:y2},me.dyn);};
    this.circ=function(x,y,r,cls){return el("circle",{"class":cls||"g-dot",cx:x,cy:y,r:r},me.dyn);};
    return;
  }
  var W=340,H=o.box===false?240:268,L=30,R=324,T=34,B=224;
  svg.setAttribute("viewBox","0 0 "+W+" "+H);svg.setAttribute("class","plot");
  var self=this;this.o=o;this.svg=svg;
  this.sx=function(x){return L+(x-o.xmin)/(o.xmax-o.xmin)*(R-L);};
  this.sy=function(y){return B-(y-o.ymin)/(o.ymax-o.ymin)*(B-T);};
  this.L=L;this.R=R;this.T=T;this.B=B;
  var xs=o.xstep||1,ys=o.ystep||1,xl=o.xlab||xs,yl=o.ylab||ys,eps=1e-9;
  var g=el("g",{},svg);
  for(var x=Math.ceil(o.xmin/xs)*xs;x<=o.xmax+eps;x+=xs)el("line",{"class":"g-grid",x1:this.sx(x),y1:B,x2:this.sx(x),y2:T},g);
  for(var y=Math.ceil(o.ymin/ys)*ys;y<=o.ymax+eps;y+=ys)el("line",{"class":"g-grid",x1:L,y1:this.sy(y),x2:R,y2:this.sy(y)},g);
  var ax=this.sy(Math.min(Math.max(0,o.ymin),o.ymax)),ay=this.sx(Math.min(Math.max(0,o.xmin),o.xmax));
  el("line",{"class":"g-axis",x1:L,y1:ax,x2:R+8,y2:ax},g);el("path",{"class":"g-axis",d:"M"+(R+3)+","+(ax-3)+" L"+(R+8)+","+ax+" L"+(R+3)+","+(ax+3),fill:"none"},g);
  el("line",{"class":"g-axis",x1:ay,y1:B,x2:ay,y2:T-8},g);el("path",{"class":"g-axis",d:"M"+(ay-3)+","+(T-3)+" L"+ay+","+(T-8)+" L"+(ay+3)+","+(T-3),fill:"none"},g);
  el("text",{"class":"g-name",x:R+10,y:ax-5,"text-anchor":"end"},g,o.xname||"x");
  el("text",{"class":"g-name",x:ay+6,y:T-4},g,o.yname||"y");
  for(x=Math.ceil(o.xmin/xl)*xl;x<=o.xmax+eps;x+=xl){if(Math.abs(x)<eps&&o.xmin<0)continue;el("text",{"class":"g-lbl",x:this.sx(x),y:ax+12,"text-anchor":"middle"},g,num(x));}
  for(y=Math.ceil(o.ymin/yl)*yl;y<=o.ymax+eps;y+=yl){if(Math.abs(y)<eps)continue;el("text",{"class":"g-lbl",x:ay-4,y:this.sy(y)+3.3,"text-anchor":"end"},g,num(y));}
  if(o.xmin<0&&o.ymin<0)el("text",{"class":"g-lbl",x:ay-4,y:ax+12,"text-anchor":"end"},g,"0");
  var id="clip"+Math.random().toString(36).slice(2,8);
  var d=el("defs",{},svg);var cp=el("clipPath",{id:id},d);el("rect",{x:L,y:T,width:R-L,height:B-T},cp);
  this.dyn=el("g",{"clip-path":"url(#"+id+")"},svg);
  this.top=el("g",{},svg);
  if(o.box!==false){el("rect",{"class":"g-box",x:8,y:242,width:324,height:17,rx:3},svg);this.boxText=el("text",{"class":"g-read",x:12,y:254},svg);}
  this.clear=function(){self.dyn.textContent="";self.top.textContent="";};
  this.path=function(f,cls,x0,x1,parent){x0=(x0==null)?o.xmin:x0;x1=(x1==null)?o.xmax:x1;var n=240,d="",span=o.ymax-o.ymin;
    for(var i=0;i<=n;i++){var xx=x0+(x1-x0)*i/n,yy=f(xx);yy=Math.max(o.ymin-span,Math.min(o.ymax+span,yy));d+=(i?" L":"M")+self.sx(xx).toFixed(1)+","+self.sy(yy).toFixed(1);}
    return el("path",{"class":cls,d:d},parent||self.dyn);};
  this.line=function(x1,y1,x2,y2,cls,parent){return el("line",{"class":cls,x1:self.sx(x1),y1:self.sy(y1),x2:self.sx(x2),y2:self.sy(y2)},parent||self.dyn);};
  this.dot=function(x,y,cls,r){if(x<o.xmin-.01||x>o.xmax+.01||y<o.ymin-.01||y>o.ymax+.01)return null;return el("circle",{"class":cls||"g-dot",cx:self.sx(x),cy:self.sy(y),r:r||3.6},self.top);};
  this.label=function(x,y,txt,cls,dx,dy,anchor){var X=self.sx(x)+(dx||0),Y=self.sy(y)+(dy||0);if(X<L-20||X>R+20||Y<T-6||Y>B+12)return null;return el("text",{"class":(cls||"g-txt")+" g-halo",x:X,y:Y,"text-anchor":anchor||"start"},self.top,txt);};
  this.box=function(txt){if(self.boxText)self.boxText.textContent=txt;};
}

/* ---------- controls ---------- */
function Explorer(host,def){
  var fig=h("div",{"class":"xwrap"},host);
  var svg=el("svg",{role:"img",xmlns:NS},fig);
  var F=new Frame(svg,def.frame);
  var ctr=h("div",{"class":"ctrls noprint"},fig);
  var P={},inputs={},outs={};
  (def.sliders||[]).forEach(function(s){
    var id="x"+Math.random().toString(36).slice(2,8);
    h("label",{"for":id},ctr,s.label||I(s.id));
    var inp=h("input",{type:"range",id:id,min:s.min,max:s.max,step:s.step,value:s.value},ctr);
    var out=h("output",{"for":id},ctr);
    inputs[s.id]=inp;outs[s.id]=out;P[s.id]=+s.value;
    inp.addEventListener("input",function(){stop();P[s.id]=+inp.value;draw();});
  });
  if(def.choice){var row=h("div",{"class":"xchoice",role:"group","aria-label":def.choice.label},ctr);P[def.choice.id]=def.choice.value;
    def.choice.options.forEach(function(op){var b=h("button",{type:"button","class":"xbtn"+(op===def.choice.value?" on":"")},row,op.replace("<","&lt;").replace(">","&gt;"));
      b.addEventListener("click",function(){P[def.choice.id]=op;Array.prototype.forEach.call(row.children,function(c){c.classList.toggle("on",c===b);});draw();});});}
  var btns=h("div",{"class":"xbtns noprint"},fig);
  var play=h("button",{type:"button","class":"xbtn"},btns,"▶ Play");
  var reset=h("button",{type:"button","class":"xbtn"},btns,"↺ Reset");
  var ro=h("div",{"class":"readout","aria-live":"polite"},fig);
  function setP(k,v){P[k]=v;if(inputs[k]){inputs[k].value=v;}}
  function draw(){
    if(def.fix)def.fix(P,setP);
    (def.sliders||[]).forEach(function(s){outs[s.id].textContent=s.fmt?s.fmt(P[s.id]):num(P[s.id],s.dec==null?2:s.dec);});
    F.clear();var r=def.draw(F,P)||{};ro.innerHTML=r.html||"";if(r.box!=null)F.box(r.box);
    svg.setAttribute("aria-label",(def.aria||"interactive graph")+". "+ro.textContent);
  }
  var timer=null;
  function stop(){if(timer){cancelAnimationFrame(timer);timer=null;play.textContent="▶ Play";}}
  play.addEventListener("click",function(){
    if(timer){stop();return;}
    var keys=def.tour(P),seg=0,t0=null;play.textContent="❚❚ Pause";
    var from=Object.assign({},P);
    function step(ts){if(t0==null)t0=ts;var k=keys[seg],dur=k.ms||1400,u=Math.min(1,(ts-t0)/dur),e=u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2;
      for(var key in k.to){var v=u>=1?k.to[key]:from[key]+(k.to[key]-from[key])*e;setP(key,v);}
      draw();
      if(u>=1){seg++;from=Object.assign({},P);t0=null;if(seg>=keys.length){stop();return;}}
      timer=requestAnimationFrame(step);}
    timer=requestAnimationFrame(step);
  });
  reset.addEventListener("click",function(){stop();(def.sliders||[]).forEach(function(s){setP(s.id,+s.value);});draw();});
  draw();
}

/* ---------- helpers ---------- */
function solveQ(a,b,c){var D=b*b-4*a*c;if(Math.abs(D)<1e-9)D=0;if(D<0)return {D:D,r:[]};if(D===0)return {D:D,r:[-b/(2*a)]};var s=Math.sqrt(D),r1=(-b-s)/(2*a),r2=(-b+s)/(2*a);return {D:D,r:[Math.min(r1,r2),Math.max(r1,r2)]};}
function sgnCurve(F,f){ /* green above the axis, orange below */
  var o=F.o,n=240,segs=[],cur=null;
  for(var i=0;i<=n;i++){var x=o.xmin+(o.xmax-o.xmin)*i/n,y=f(x),s=y>=0?"up":"down";if(!cur||cur.s!==s){if(cur)cur.x1=x;cur={s:s,x0:cur?cur.x1:x};segs.push(cur);}cur.x1=x;}
  segs.forEach(function(sg){F.path(f,sg.s==="up"?"g-up":"g-down",sg.x0,sg.x1);});
}

/* ---------- helpers for this lesson ---------- */
/* symmetric rounding to d decimals, so that a value and its opposite always print as opposites */
function r2(v,d){if(d==null)d=2;var m=Math.pow(10,d),r=Math.round(Math.abs(v)*m+1e-7)/m;r=v<0?-r:r;if(Math.abs(r)<1e-12)r=0;return r;}
function nm(v,d){var r=r2(v,d);return String(r).replace("-",MINUS);}
/* "x − 2", "x + 1.5", "x" */
function fac(v){return v===0?I("x"):I("x")+(v>0?" "+MINUS+" ":" + ")+num(Math.abs(v),1);}
function facP(v,m){var s=v===0?I("x"):"("+fac(v)+")";return s+(m===2?"²":m===3?"³":"");}
function plain(s){return s.replace(/<\/?i>/g,"").replace(/&lt;/g,"<").replace(/&gt;/g,">");}
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a;}
/* n/d of π as text: "0", "π", "2π", "π/2", "4π/3" */
function piFrac(n,d){if(n===0)return "0";var g=gcd(n,d);n/=g;d/=g;var t=(n===1?"":n===-1?MINUS:String(n).replace("-",MINUS))+"π";return d===1?t:t+"/"+d;}
/* union of the pieces of the real line where a condition holds.
   crit: sorted critical values; pin[i]: piece i (i = 0..n) is in; cin[i]: point crit[i] is in */
function unionText(crit,pin,cin){var n=crit.length,els=[],out=[],i;
  for(i=0;i<=n;i++){els.push({t:"piece",i:i,inn:pin[i]});if(i<n)els.push({t:"pt",i:i,inn:cin[i]});}
  for(i=0;i<els.length;i++){if(!els[i].inn)continue;var j=i;while(j+1<els.length&&els[j+1].inn)j++;
    var A=els[i],B=els[j];
    if(A.t==="pt"&&B.t==="pt"&&i===j){out.push("{"+num(crit[A.i],1)+"}");}
    else{var lo=A.t==="piece"?(A.i===0?-Infinity:crit[A.i-1]):crit[A.i],loIn=A.t==="pt";
      var hi=B.t==="piece"?(B.i===n?Infinity:crit[B.i]):crit[B.i],hiIn=B.t==="pt";
      if(lo===-Infinity&&hi===Infinity)out.push("ℝ");else out.push(interval(lo,hi,loIn,hiIn));}
    i=j;}
  if(!out.length)return "no "+I("x")+" (∅)";
  if(out.length===1&&out[0]==="ℝ")return "every "+I("x")+" (ℝ)";
  return I("x")+" ∈ "+out.join(" ∪ ");}
/* compare two printed values */
function cmpTxt(u,v){var a=r2(u),b=r2(v);if(a===b&&a===0)return "both 0";if(a===b)return "equal";if(a===-b)return "opposite";return "not equal and not opposite";}

/* ---------- the explorers ---------- */
var EXPLORERS={
 signTable:{aria:"interactive graph of a product or a quotient of factors, with its sign table",frame:{xmin:-4,xmax:5,ymin:-5,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"p",min:-3,max:4,step:.5,value:-2,dec:1},{id:"q",min:-3,max:4,step:.5,value:1,dec:1},{id:"r",min:-3,max:4,step:.5,value:3,dec:1}],
  choice:{id:"kind",label:"product or quotient",options:["¼(x − p)(x − q)(x − r)","(x − p)(x − q) / (x − r)"],value:"¼(x − p)(x − q)(x − r)"},
  fix:function(P,set){["p","q","r"].forEach(function(k){set(k,Math.round(P[k]*2)/2);});},
  tour:function(){return [{to:{p:-2,q:-3,r:3},ms:900},{to:{q:4},ms:6000},{to:{q:1},ms:1800}];},
  draw:function(F,P){var p=P.p,q=P.q,r=P.r,quo=P.kind.charAt(0)==="(";
   var f=quo?function(x){return (x-p)*(x-q)/(x-r);}:function(x){return .25*(x-p)*(x-q)*(x-r);};
   function sg(x){return (x>p?1:-1)*(x>q?1:-1)*(x>r?1:-1);}
   var crit=[p,q,r].filter(function(v,i,a){return a.indexOf(v)===i;}).sort(function(a,b){return a-b;}),n=crit.length;
   /* numerator groups (value, multiplicity) */
   var numer=quo?[p,q]:[p,q,r],groups=[];numer.slice().sort(function(a,b){return a-b;}).forEach(function(v){var g=groups.filter(function(G){return G.v===v;})[0];if(g)g.m++;else groups.push({v:v,m:1});});
   var cancel=quo&&(r===p||r===q);
   /* status of the points: "0", "‖" */
   var ptVal=crit.map(function(c){return (quo&&c===r)?"‖":"0";});
   var mids=[];for(var i=0;i<=n;i++){mids.push(i===0?crit[0]-1:i===n?crit[n-1]+1:(crit[i-1]+crit[i])/2);}
   var pieceSg=mids.map(sg);
   /* draw */
   var o=F.o,edges=[o.xmin].concat(crit.filter(function(c){return c>o.xmin&&c<o.xmax;})).concat([o.xmax]);
   if(quo&&!cancel)F.line(r,o.ymin,r,o.ymax,"g-dash");
   for(i=0;i+1<edges.length;i++){var lo=edges[i],hi=edges[i+1];if(hi-lo<1e-9)continue;F.path(f,sg((lo+hi)/2)>0?"g-up":"g-down",lo+1e-4,hi-1e-4);}
   var ints=crit.filter(function(c,i){return ptVal[i]==="0";});
   ints.forEach(function(c){F.dot(c,0,"g-dot",4);F.label(c,0,num(c,1),"g-read",0,-8,"middle");});
   if(quo){var L=r===p?r-q:r===q?r-p:null;if(cancel)F.dot(r,L,"g-open",4);else F.dot(r,0,"g-open",4);}
   /* expression */
   var expr=(quo?"":"¼")+groups.map(function(G){return facP(G.v,G.m);}).join("");
   if(quo)expr+=" / "+(r===0?I("x"):"("+fac(r)+")");
   /* sign table */
   function cell(s){return "<td>"+(s>0?"+":MINUS)+"</td>";}
   var head="<tr><th>"+I("x")+"</th>";crit.forEach(function(c){head+="<td></td><td>"+num(c,1)+"</td>";});head+="<td></td></tr>";
   var rows="";
   groups.forEach(function(G){var row="<tr><th>"+facP(G.v,G.m).replace(/^\((.*)\)$/,"$1")+"</th>";
     for(var i=0;i<=n;i++){row+=cell(Math.pow(mids[i]>G.v?1:-1,G.m));if(i<n)row+=crit[i]===G.v?"<td>0</td>":cell(Math.pow(crit[i]>G.v?1:-1,G.m));}
     rows+=row+"</tr>";});
   if(quo){var row="<tr><th>"+fac(r)+" (denominator)</th>";for(i=0;i<=n;i++){row+=cell(mids[i]>r?1:-1);if(i<n)row+=crit[i]===r?"<td>0</td>":cell(crit[i]>r?1:-1);}rows+=row+"</tr>";}
   var frow="<tr><th>"+I("f")+"("+I("x")+")</th>";for(i=0;i<=n;i++){frow+=cell(pieceSg[i]);if(i<n)frow+="<td>"+ptVal[i]+"</td>";}rows+=frow+"</tr>";
   var tbl="<table class='data mini'>"+head+rows+"</table>";
   /* solution sets */
   function set(want,withZero){return unionText(crit,pieceSg.map(function(s){return s===want;}),ptVal.map(function(v){return withZero&&v==="0";}));}
   var lines=[I("f")+"("+I("x")+") &gt; 0: "+set(1,false),I("f")+"("+I("x")+") ≥ 0: "+set(1,true),I("f")+"("+I("x")+") &lt; 0: "+set(-1,false),I("f")+"("+I("x")+") ≤ 0: "+set(-1,true)];
   /* notes */
   var notes=[];
   notes.push(ints.length?(ints.length>1?"x-intercepts: ":"x-intercept: ")+ints.map(function(c){return num(c,1);}).join(", ")+".":"No x-intercept.");
   groups.forEach(function(G){if(quo&&G.v===r)return;
     if(G.m===2)notes.push(facP(G.v,2)+" is never negative: at "+I("x")+" = "+num(G.v,1)+" the graph only touches the x-axis and the sign does not change.");
     if(G.m===3)notes.push(facP(G.v,3)+" changes sign at "+I("x")+" = "+num(G.v,1)+": the graph crosses the x-axis there, flattening out.");});
   if(quo&&!cancel)notes.push(I("f")+" is not defined at "+I("x")+" = "+num(r,1)+" (‖ in the table): the graph breaks there. This "+I("x")+" is never in an answer.");
   if(cancel)notes.push("The factor ("+fac(r)+") is on the top and the bottom, but "+I("f")+" is still not defined at "+I("x")+" = "+num(r,1)+": a hole in the graph (open dot). This "+I("x")+" is never in an answer.");
   var box="f(x) = "+plain(expr)+(quo?",  x ≠ "+num(r,1):"");
   return {box:box,html:"<b>"+I("f")+"("+I("x")+") = "+expr+"</b>"+tbl+lines.join("<br>")+"<br>"+notes.join(" ")};}},

 parity:{aria:"interactive graph testing whether a function is even, odd or neither",frame:{xmin:-3,xmax:3,ymin:-4,ymax:4,xlab:1,ylab:1},
  sliders:[{id:"e",label:"even part <i>e</i>",min:-1,max:1,step:.25,value:1,dec:2},{id:"o",label:"odd part <i>o</i>",min:-1,max:1,step:.25,value:0,dec:2},{id:"a",label:"test point <i>a</i>",min:-3,max:3,step:.1,value:1.5,dec:1}],
  fix:function(P,set){set("e",Math.round(P.e*4)/4);set("o",Math.round(P.o*4)/4);set("a",Math.round(P.a*10)/10);},
  tour:function(){return [{to:{e:1,o:0,a:1.5},ms:900},{to:{a:-1.5},ms:1800},{to:{o:1},ms:2400},{to:{e:0},ms:2400},{to:{a:1.5},ms:1800},{to:{e:1,o:0},ms:1600}];},
  draw:function(F,P){var e=P.e,o=P.o,a=P.a;
   var f=function(x){return e*(x*x*x*x/4-1.5*x*x+1)+o*(x*x*x/4-1.5*x);};
   var fa=f(a),fb=f(-a),A=nm(fa),B=nm(fb);
   F.path(f,"g-curve");
   if(a!==0){F.line(a,fa,-a,fa,"g-dash");F.line(a,fa,-a,-fa,"g-dash");F.dot(-a,fa,"g-open",3.4);F.dot(-a,-fa,"g-open",3.4);}
   F.dot(a,fa,"g-dot",4);F.dot(-a,fb,"g-dot2",4);
   F.label(a,fa,"("+num(a,1)+", "+A+")","g-readA",a>0?-6:6,-7,a>0?"end":"start");
   if(a!==0)F.label(-a,fb,"("+num(-a,1)+", "+B+")","g-readB",a>0?6:-6,14,a>0?"start":"end");
   var off=function(v){return Math.abs(v)>4?" (off the graph)":"";};
   var c=cmpTxt(fa,fb);
   var test=I("f")+"("+num(a,1)+") = "+A+off(fa)+" and "+I("f")+"("+num(-a,1)+") = "+B+off(fb)+": <b>"+c+"</b>.";
   var concl;
   if(e===0&&o===0)concl=I("f")+"("+I("x")+") = 0 for every "+I("x")+": the only function that is both <b>even and odd</b>.";
   else if(o===0)concl=I("o")+" = 0, so "+I("f")+" is <b class='okc'>even</b>: its graph is symmetric in the "+I("y")+"-axis.";
   else if(e===0)concl=I("e")+" = 0, so "+I("f")+" is <b class='okc'>odd</b>: its graph looks the same after a half-turn about the origin"+(a===0?", and "+I("f")+"(0) = 0":"")+".";
   else concl=I("e")+" ≠ 0 and "+I("o")+" ≠ 0, so "+I("f")+" is <b class='noc'>neither</b> even nor odd."+((a!==0&&(c==="equal"||c==="opposite"||c==="both 0"))?" The values at this "+I("x")+" happen to be "+c+", but not at other "+I("x")+": test another "+I("x")+".":"");
   var zero=a===0?"<br>"+I("x")+" = 0 tells you nothing, because −0 = 0. Move "+I("a")+".":"";
   return {box:"f("+num(a,1)+") = "+A+", f("+num(-a,1)+") = "+B+": "+c.replace("not equal and not opposite","not equal or opposite"),
    html:"<b>"+I("f")+"("+I("x")+") = "+num(e,2)+"·"+I("E")+"("+I("x")+") + "+num(o,2).replace(MINUS,"("+MINUS)+(o<0?")":"")+"·"+I("O")+"("+I("x")+")</b><br>"+test+zero+"<br>"+concl};}},

 period:{aria:"interactive graph of sin(ax), cos(ax) or tan(ax) with a shifted copy of one period",frame:{xmin:-.5,xmax:7,ymin:-2,ymax:2,xstep:Math.PI/4,xlab:100,ylab:1},
  sliders:[{id:"ai",label:"<i>a</i>",min:0,max:5,step:1,value:2,fmt:function(v){return num([.5,1,1.5,2,3,4][Math.round(v)],1);}},
           {id:"k",label:"shift <i>s</i>",min:0,max:24,step:1,value:4,fmt:function(v){return piFrac(Math.round(v),12);}}],
  choice:{id:"fn",label:"function",options:["sin(ax)","cos(ax)","tan(ax)"],value:"sin(ax)"},
  fix:function(P,set){set("ai",Math.round(P.ai));set("k",Math.round(P.k));},
  tour:function(){return [{to:{ai:2,k:0},ms:800},{to:{k:16},ms:4000},{to:{k:16},ms:900},{to:{k:24},ms:2000},{to:{k:4},ms:1500}];},
  draw:function(F,P){var Al=[1,2,3,4,6,8],A=Al[P.ai],a=A/2,k=P.k,fn=P.fn.slice(0,3),isTan=fn==="tan";
   var f=fn==="sin"?function(x){return Math.sin(a*x);}:fn==="cos"?function(x){return Math.cos(a*x);}:function(x){return Math.tan(a*x);};
   var Tk=isTan?24/A:48/A,T=Tk*Math.PI/12,s=k*Math.PI/12,fits=k>0&&k%Tk===0;
   var aT=num(a,1),Ttxt=piFrac(Tk,12),stxt=piFrac(k,12);
   var o=F.o;
   function seg(g,x0,x1,cls){ /* draw g on [x0,x1], split at the asymptotes of tan */
     if(!isTan){F.path(g,cls,x0,x1);return;}
     var cuts=[x0],m=Math.ceil((x0*a/Math.PI)-.5);for(;;m++){var xa=(m+.5)*Math.PI/a;if(xa>=x1)break;if(xa>x0)cuts.push(xa);}cuts.push(x1);
     for(var i=0;i+1<cuts.length;i++){var u=cuts[i]+(i?1e-3:0),w=cuts[i+1]-(i+2<cuts.length?1e-3:0);if(w>u)F.path(g,cls,u,w);}}
   if(isTan){for(var m=0;(m+.5)*Math.PI/a<o.xmax;m++)F.line((m+.5)*Math.PI/a,o.ymin,(m+.5)*Math.PI/a,o.ymax,"g-grid");}
   seg(f,o.xmin,o.xmax,"g-curve2");
   seg(f,0,Math.min(T,o.xmax),"g-curve");
   var g=function(x){return f(x-s);};
   seg(g,Math.max(s,o.xmin),Math.min(s+T,o.xmax),fits?"g-up":"g-down");
   F.line(0,o.ymin,0,o.ymax,"g-dash");if(T<o.xmax)F.line(T,o.ymin,T,o.ymax,"g-dash");if(k>0)F.line(s,o.ymin,s,o.ymax,"g-cursor");
   [1,2,3,4].forEach(function(j){F.label(j*Math.PI/2,0,piFrac(j,2),"g-lbl",0,12,"middle");});
   if(T<o.xmax)F.label(T,o.ymax,"one period","g-readA",T<2.5?3:-3,10,T<2.5?"start":"end");
   var name=fn+"("+(a===1?"":aT)+I("x")+")",pf=(isTan?"π":"2π")+"/"+aT,period=pf===Ttxt?pf:pf+" = "+Ttxt;
   var periodLine="<b>"+I("f")+"("+I("x")+") = "+name+"</b>: period "+period+" ≈ "+num(T,2)+".";
   var st;
   function val(v){if(Math.abs(v)>1e6)return null;var r=r2(v,2),ex=[0,1,-1,.5,-.5].some(function(z){return Math.abs(v-z)<1e-9;});return (ex?"= ":"≈ ")+String(r).replace("-",MINUS);}
   if(k===0)st="Shift "+I("s")+" = 0: the copy always fits, but a period must be more than 0. Move "+I("s")+".";
   else if(fits){var mult=k/Tk,inside=isTan?piFrac(mult,1):piFrac(2*mult,1);
     st="<b class='okc'>Shift "+I("s")+" = "+stxt+": the copy fits</b>, because "+fn+"("+(a===1?I("x")+" + "+stxt:aT+"("+I("x")+" + "+stxt+")")+") = "+(a===1?"":fn+"("+aT+I("x")+" + "+inside+") = ")+name+"."+(mult>1?" But "+stxt+" is "+mult+" periods: the period is the smallest shift that fits, "+Ttxt+".":" This is the period.");}
   else{var x0n=fn==="sin"?Tk/4:0,x0=x0n*Math.PI/12,x0t=fn==="sin"?piFrac(Tk,48):"0";
     var v0=f(x0),v1=f(x0+s),v1t=val(v1);
     st="<b class='noc'>Shift "+I("s")+" = "+stxt+" ≈ "+num(s,2)+": the copy does not fit.</b> Test "+I("x")+" = "+x0t+": "+I("f")+"("+x0t+") = "+nm(v0)+", but "+I("f")+"("+x0t+" + "+stxt+") "+(v1t?v1t:"is not defined")+"."+(Tk>24?" (The period "+Ttxt+" is longer than this slider goes.)":"");}
   return {box:"f(x) = "+plain(name)+":  period "+period+" ≈ "+num(T,2),html:periodLine+"<br>"+st};}},

 combine:{aria:"interactive graph of a sum or a product of even and odd functions",frame:{xmin:-3.5,xmax:3.5,ymin:-3.5,ymax:3.5,xlab:1,ylab:1},
  sliders:[{id:"a",label:"test point <i>a</i>",min:-3,max:3,step:.1,value:1,dec:1}],
  choice:{id:"c",label:"sum or product",options:["cos x + cos 2x","x + sin x","sin x · sin 2x","x · cos x","cos x + sin x"],value:"cos x + cos 2x"},
  fix:function(P,set){set("a",Math.round(P.a*10)/10);},
  tour:function(){return [{to:{a:0},ms:700},{to:{a:2.5},ms:3000},{to:{a:1},ms:1500}];},
  draw:function(F,P){var a=P.a,C={
     "cos x + cos 2x":[Math.cos,function(x){return Math.cos(2*x);},"+","even","even","even"],
     "x + sin x":[function(x){return x;},Math.sin,"+","odd","odd","odd"],
     "sin x · sin 2x":[Math.sin,function(x){return Math.sin(2*x);},"×","odd","odd","even"],
     "x · cos x":[function(x){return x;},Math.cos,"×","odd","even","odd"],
     "cos x + sin x":[Math.cos,Math.sin,"+","even","odd","neither"]}[P.c];
   var f=C[0],g=C[1],h=C[2]==="+"?function(x){return f(x)+g(x);}:function(x){return f(x)*g(x);};
   F.path(f,"g-curve2");F.path(g,"g-dash");F.path(h,"g-curve");
   var ha=h(a),hb=h(-a),A=nm(ha),B=nm(hb),cmp=cmpTxt(ha,hb);
   if(a!==0){F.line(a,ha,-a,ha,"g-dash");F.line(a,ha,-a,-ha,"g-dash");}
   F.dot(a,ha,"g-dot",4);F.dot(-a,hb,"g-dot2",4);
   var parts=P.c.split(C[2]==="+"?" + ":" · "),nameH=P.c.replace(/x/g,I("x"));
   var kind=C[5],rule=C[3]+" "+C[2]+" "+C[4]+(kind==="neither"?": usually neither":" = "+kind);
   var concl=kind==="neither"?"So "+I("h")+" is <b class='noc'>neither</b> even nor odd"+(a===0?".":(cmp==="equal"||cmp==="opposite"||cmp==="both 0")?". The values at this "+I("x")+" happen to be "+cmp+", but not at other "+I("x")+": test another "+I("x")+".":": at this "+I("x")+" the values are not equal and not opposite.")
     :"So "+I("h")+" is <b class='okc'>"+kind+"</b>: "+I("h")+"(−"+I("x")+") = "+(kind==="even"?"":MINUS)+I("h")+"("+I("x")+") for every "+I("x")+".";
   var zero=a===0?"<br>"+I("x")+" = 0 tells you nothing, because −0 = 0. Move "+I("a")+".":"";
   return {box:"h("+num(a,1)+") = "+A+", h("+num(-a,1)+") = "+B+": "+cmp.replace("not equal and not opposite","not equal or opposite"),
    html:"<b>"+I("h")+"("+I("x")+") = "+nameH+"</b> (dashed: "+parts[0].replace(/x/g,I("x"))+" and "+parts[1].replace(/x/g,I("x"))+")<br>"+parts[0].replace(/x/g,I("x"))+" is "+C[3]+" and "+parts[1].replace(/x/g,I("x"))+" is "+C[4]+": "+rule+".<br>"+I("h")+"("+num(a,1)+") = "+A+" and "+I("h")+"("+num(-a,1)+") = "+B+": <b>"+cmp+"</b>."+zero+"<br>"+concl};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_f2" */
  var mark='[data-s67="s6_m5_f2"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
