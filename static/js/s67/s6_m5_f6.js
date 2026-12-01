/* s6_m5_f6: the graphs of S6_M5_F6, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
    (def.sliders||[]).forEach(function(s){outs[s.id].textContent=num(P[s.id],s.dec==null?2:s.dec);});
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

/* ---------- the explorers ---------- */
/* helpers for this lesson */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a||1;}
/* exact fraction p/q as text (p, q integers), e.g. "−7/3", "1.5", "2" */
function frac(p,q){if(q<0){p=-p;q=-q;}var g=gcd(p,q);p/=g;q/=g;if(q===1)return num(p);var d=q;while(d%2===0)d/=2;while(d%5===0)d/=5;if(d===1)return num(p/q,4);return (p<0?MINUS:"")+Math.abs(p)+"/"+q;}
/* horizontal factor 1/k for k = K/2 */
function hfac(K){var s1="1/"+num(K/2,1),f=frac(2,K);return s1===f?f:s1+" = "+f;}
/* a multiple of π: (p/q)π as text */
function piFrac(p,q){if(q<0){p=-p;q=-q;}if(p===0)return "0";var g=gcd(p,q);p/=g;q/=g;var s=p<0?MINUS:"",a=Math.abs(p);return s+(a===1?"":a)+"π"+(q===1?"":"/"+q);}
function snap(v,st){return Math.round(v/st)*st;}
function T(s){return s.replace(/<\/?[ib]>/g,"");}
/* coefficient in front of a letter or bracket: 1 → "", −1 → "−" */
function cf(a){return a===1?"":a===-1?MINUS:num(a,3);}
/* "x + 2", "x − 2", "x" */
function xp(c,v){v=v||I("x");return c===0?v:v+(c>0?" + ":" "+MINUS+" ")+num(Math.abs(c),3);}
/* the base function f of Key ideas 2-5: max M(−1, 2), min N(1, −1), y-intercept (0, 0.5) */
var FX0=-2.2,FX1=2.2;
function fB(x){return 0.5+0.75*(x*x*x-3*x);}
function pt(x,y){return "("+x+", "+y+")";}
function inF(F,x,y){var o=F.o;return x>=o.xmin-1e-9&&x<=o.xmax+1e-9&&y>=o.ymin-1e-9&&y<=o.ymax+1e-9;}
function off(F,x,y){return inF(F,x,y)?"":" (off the graph)";}
function baseF(F){F.path(fB,"g-curve2",FX0,FX1);F.dot(-1,2,"g-dotF",3.2);F.dot(1,-1,"g-dotF",3.2);F.label(-1,2,"M","g-lbl",-4,-7,"end");F.label(1,-1,"N","g-lbl",4,12,"start");}
function newPts(F,M,N){/* M, N = [x, y] */
  var top=F.o.ymax-0.7,bot=F.o.ymin+0.7;
  if(M){F.dot(M[0],M[1],"g-dot",4);F.label(M[0],M[1],"M′","g-readA",-6,M[1]>top?14:-7,"end");}
  if(N){F.dot(N[0],N[1],"g-dot",4);F.label(N[0],N[1],"N′","g-readA",6,N[1]<bot?-6:14);}}
var FRAME_F={xmin:-6,xmax:6,ymin:-4,ymax:5,xlab:1,ylab:1};

var EXPLORERS={
 vertexT:{aria:"interactive graph of y = a(x - h) squared + k compared with y = x squared",frame:{xmin:-5,xmax:5,ymin:-6,ymax:6,xlab:1,ylab:2},
  sliders:[{id:"a",min:-2,max:2,step:.5,value:1,dec:1},{id:"h",min:-3,max:3,step:.5,value:-2,dec:1},{id:"k",min:-4,max:4,step:.5,value:-3,dec:1}],
  fix:function(P,set){set("a",snap(P.a,.5));set("h",snap(P.h,.5));set("k",snap(P.k,.5));},
  tour:function(){return [{to:{a:1,h:0,k:0}},{to:{h:-2}},{to:{k:-3}},{to:{a:2}},{to:{a:-1},ms:1800},{to:{a:1,h:-2,k:-3}}];},
  draw:function(F,P){var a=P.a,hh=P.h,k=P.k;
   F.path(function(x){return x*x;},"g-curve2");F.label(2.45,6,"y = x²","g-lbl",4,10);
   if(hh!==0||k!==0)F.line(0,0,hh,k,"g-run");
   if(a===0){F.line(-5,k,5,k,"g-curve");
     return {box:"a = 0: y = "+T(num(k,1))+", a horizontal line",html:"<b>"+I("a")+" = 0</b>: "+I("y")+" = "+num(k,1)+" is a horizontal line, not a parabola. A quadratic needs "+I("a")+" ≠ 0."};}
   F.line(hh,-6,hh,6,"g-dash");
   F.path(function(x){return a*(x-hh)*(x-hh)+k;},"g-curve");
   F.dot(hh,k,"g-dot",4);F.label(hh,k,"V("+num(hh,1)+", "+num(k,1)+")","g-readA",6,a>0?14:-7);
   var eq=I("y")+" = "+cf(a)+(hh===0?I("x"):"("+xp(-hh)+")")+"²"+(k?(k>0?" + ":" "+MINUS+" ")+num(Math.abs(k),1):"");
   var B=-2*a*hh,C=a*hh*hh+k,ex;
   ex=(function(){var t=[];function term(c,p){if(Math.abs(c)<1e-12)return;var s=c<0?MINUS:"+",m=Math.abs(c),cs=(m===1&&p)?"":num(m,3);t.push([s,cs+(p===2?I("x")+"²":p===1?I("x"):"")]);}
     term(a,2);term(B,1);term(C,0);var o=(t[0][0]===MINUS?MINUS:"")+t[0][1];for(var i=1;i<t.length;i++)o+=" "+t[i][0]+" "+t[i][1];return o;})();
   var w=[];if(Math.abs(a)!==1)w.push("stretched vertically by factor "+num(Math.abs(a),1));if(a<0)w.push("reflected in the "+I("x")+"-axis (opens downwards)");
   if(hh>0)w.push("moved "+num(hh,1)+" to the right");if(hh<0)w.push("moved "+num(-hh,1)+" to the left");
   if(k>0)w.push("moved "+num(k,1)+" up");if(k<0)w.push("moved "+num(-k,1)+" down");
   var words=w.length?I("y")+" = "+I("x")+"² "+(w.length>1?w.slice(0,-1).join(", ")+" and "+w[w.length-1]:w[0])+".":"This is "+I("y")+" = "+I("x")+"² itself: no change.";
   var rng=a>0?"["+num(k,1)+", +∞[":"]"+MINUS+"∞, "+num(k,1)+"]";
   return {box:T(eq)+"   vertex ("+num(hh,1)+", "+num(k,1)+")",
    html:"<b>"+eq+"</b>"+(eq.replace(/<\/?i>/g,"")===("y = "+ex.replace(/<\/?i>/g,""))?"":" = "+ex)+"<br>"+words+"<br>Vertex <b>("+num(hh,1)+", "+num(k,1)+")</b>, a "+(a>0?"minimum":"maximum")+". Axis of symmetry "+I("x")+" = "+num(hh,1)+". Range <span style='white-space:nowrap'>"+rng+"</span>."};}},

 moveT:{aria:"interactive graph of y = f(x) + k or y = f(x + k) with the points M and N",frame:FRAME_F,
  sliders:[{id:"k",min:-3,max:3,step:.5,value:2,dec:1}],
  choice:{id:"w",label:"where k is added",options:["outside: f(x) + k","inside: f(x + k)"],value:"outside: f(x) + k"},
  fix:function(P,set){set("k",snap(P.k,.5));},
  tour:function(){return [{to:{k:0}},{to:{k:2}},{to:{k:-2},ms:2000},{to:{k:2},ms:1600}];},
  draw:function(F,P){var k=P.k,out=P.w.charAt(0)==="o";baseF(F);
   var kk=num(Math.abs(k),1),M,N,name;
   if(out){name=I("y")+" = "+I("f")+"("+I("x")+")"+(k?(k>0?" + ":" "+MINUS+" ")+kk:"");
     F.path(function(x){return fB(x)+k;},"g-curve",FX0,FX1);M=[-1,2+k];N=[1,-1+k];}
   else{name=I("y")+" = "+I("f")+"("+xp(k)+")";
     F.path(function(x){return fB(x+k);},"g-curve",FX0-k,FX1-k);M=[-1-k,2];N=[1-k,-1];}
   if(k===0){newPts(F,null,null);return {box:"k = 0: y = f(x), the graph does not move",html:"<b>"+I("k")+" = 0</b>: "+I("y")+" = "+I("f")+"("+I("x")+"), so the graph does not move. M(−1, 2) and N(1, −1) stay where they are."};}
   newPts(F,M,N);
   var dir=out?(k>0?"up "+kk:"down "+kk):(k>0?kk+" to the left":kk+" to the right");
   var why=out?"every "+I("y")+" goes "+(k>0?"up ":"down ")+kk+".":"the graph moves "+dir+" (the opposite way to the sign of "+I("k")+").";
   return {box:T(name)+": "+dir,
    html:"<b>"+name+"</b>: "+why+"<br>M(−1, 2) → M′"+pt(num(M[0],1),num(M[1],1))+off(F,M[0],M[1])+"; N(1, −1) → N′"+pt(num(N[0],1),num(N[1],1))+off(F,N[0],N[1])+"."};}},

 stretchT:{aria:"interactive graph of y = k f(x) or y = f(k x) with the points M and N",frame:FRAME_F,
  sliders:[{id:"k",min:.5,max:3,step:.5,value:3,dec:1}],
  choice:{id:"w",label:"where k multiplies",options:["outside: k·f(x)","inside: f(k·x)"],value:"outside: k·f(x)"},
  fix:function(P,set){set("k",Math.max(.5,snap(P.k,.5)));},
  tour:function(){return [{to:{k:1}},{to:{k:3},ms:1800},{to:{k:.5},ms:2200},{to:{k:3},ms:1800}];},
  draw:function(F,P){var k=P.k,K=Math.round(2*k),out=P.w.charAt(0)==="o";baseF(F);
   var ks=num(k,1),M,N,name,html;
   if(out){name=I("y")+" = "+(k===1?"":ks+"·")+I("f")+"("+I("x")+")";
     F.path(function(x){return k*fB(x);},"g-curve",FX0,FX1);M=[-1,2*k];N=[1,-k];}
   else{name=I("y")+" = "+I("f")+"("+(k===1?"":ks)+I("x")+")";
     F.path(function(x){return fB(k*x);},"g-curve",FX0/k,FX1/k);M=[-1/k,2];N=[1/k,-1];}
   if(k===1){return {box:"k = 1: no change",html:"<b>"+I("k")+" = 1</b>: "+I("y")+" = "+I("f")+"("+I("x")+"), so nothing changes. Try "+I("k")+" = 2 or "+I("k")+" = 0.5."};}
   newPts(F,M,N);
   if(out){var how=k>1?"taller":"flatter";
     html="<b>"+name+"</b>: vertical stretch by factor "+ks+": every "+I("y")+" is multiplied by "+ks+" (the graph gets "+how+").<br>M(−1, 2) → M′"+pt(num(-1),num(2*k,1))+off(F,M[0],M[1])+"; N(1, −1) → N′"+pt(num(1),num(-k,1))+off(F,N[0],N[1])+".<br>The "+I("x")+"-intercepts stay where they are.";
     return {box:T(name)+": vertical stretch, factor "+ks,html:html};}
   var fac=hfac(K),how2=k>1?"narrower":"wider";
   html="<b>"+name+"</b>: horizontal stretch by factor "+fac+": every "+I("x")+" is divided by "+ks+" (the graph gets "+how2+").<br>M(−1, 2) → M′"+pt(frac(-2,K),2)+off(F,M[0],M[1])+"; N(1, −1) → N′"+pt(frac(2,K),num(-1))+off(F,N[0],N[1])+".<br>The "+I("y")+"-intercept (0, 0.5) stays where it is.";
   return {box:T(name)+": horizontal stretch, factor "+fac,html:html};}},

 reflectT:{aria:"interactive graph of y = k f(x) or y = f(k x) for negative k, with the points M and N",frame:FRAME_F,
  sliders:[{id:"k",min:-3,max:3,step:.5,value:-1,dec:1}],
  choice:{id:"w",label:"where k multiplies",options:["outside: k·f(x)","inside: f(k·x)"],value:"outside: k·f(x)"},
  fix:function(P,set){set("k",snap(P.k,.5));},
  tour:function(){return [{to:{k:1}},{to:{k:-1},ms:2000},{to:{k:-2}},{to:{k:-1}}];},
  draw:function(F,P){var k=P.k,K=Math.round(2*k),out=P.w.charAt(0)==="o";baseF(F);
   var ks=num(k,1),ka=num(Math.abs(k),1),M,N,name;
   function nm(){if(out)return I("y")+" = "+(k===1?"":k===-1?MINUS:ks+"·")+I("f")+"("+I("x")+")";return I("y")+" = "+I("f")+"("+(k===1?"":k===-1?MINUS:ks)+I("x")+")";}
   name=nm();
   if(k===0){
     if(out){F.line(-6,0,6,0,"g-curve");F.dot(-1,0,"g-dot",4);F.dot(1,0,"g-dot",4);
       return {box:"k = 0: y = 0·f(x) = 0, the x-axis",html:"<b>"+I("k")+" = 0</b>: 0·"+I("f")+"("+I("x")+") = 0 for every "+I("x")+", so the graph is the "+I("x")+"-axis. M and N go to (−1, 0) and (1, 0)."};}
     var c0=fB(0);F.line(-6,c0,6,c0,"g-curve");
     return {box:"k = 0: y = f(0) = "+num(c0)+", a horizontal line",html:"<b>"+I("k")+" = 0</b>: "+I("f")+"(0·"+I("x")+") = "+I("f")+"(0) = "+num(c0)+" for every "+I("x")+", so the graph is the horizontal line "+I("y")+" = "+num(c0)+"."};}
   if(out){F.path(function(x){return k*fB(x);},"g-curve",FX0,FX1);M=[-1,2*k];N=[1,-k];}
   else{F.path(function(x){return fB(k*x);},"g-curve",Math.min(FX0/k,FX1/k),Math.max(FX0/k,FX1/k));M=[-1/k,2];N=[1/k,-1];}
   if(k===1)return {box:"k = 1: no change",html:"<b>"+I("k")+" = 1</b>: nothing changes. Make "+I("k")+" negative to see a reflection."};
   newPts(F,M,N);
   var what,mx;
   if(out){
     what=k<0?(k===-1?"reflection in the "+I("x")+"-axis: every "+I("y")+" changes sign":"vertical stretch by factor "+ka+" and reflection in the "+I("x")+"-axis"):"vertical stretch by factor "+ka+" (no reflection: make "+I("k")+" negative)";
     mx=k<0?" The maximum M becomes a minimum, and the minimum N becomes a maximum.":"";
     return {box:T(name)+(k<0?": reflection in the x-axis":": vertical stretch"),
      html:"<b>"+name+"</b>: "+what+".<br>M(−1, 2) → M′"+pt(num(-1),num(2*k,1))+off(F,M[0],M[1])+"; N(1, −1) → N′"+pt(num(1),num(-k,1))+off(F,N[0],N[1])+"."+mx};}
   var fac=hfac(Math.abs(K));
   what=k<0?(k===-1?"reflection in the "+I("y")+"-axis: every "+I("x")+" changes sign":"horizontal stretch by factor "+fac+" and reflection in the "+I("y")+"-axis"):"horizontal stretch by factor "+fac+" (no reflection: make "+I("k")+" negative)";
   mx=k<0?" M is still a maximum, now on the other side of the "+I("y")+"-axis.":"";
   return {box:T(name)+(k<0?": reflection in the y-axis":": horizontal stretch"),
    html:"<b>"+name+"</b>: "+what+".<br>M(−1, 2) → M′"+pt(frac(-2,K),2)+off(F,M[0],M[1])+"; N(1, −1) → N′"+pt(frac(2,K),num(-1))+off(F,N[0],N[1])+"."+mx};}},

 combineT:{aria:"interactive graph of y = f(bx + c) in two steps: a horizontal stretch, then a move",frame:FRAME_F,
  sliders:[{id:"b",min:1,max:3,step:.5,value:3,dec:1},{id:"c",min:-6,max:6,step:1,value:6,dec:0}],
  choice:{id:"s",label:"step",options:["step 1: stretch","step 2: move"],value:"step 2: move"},
  fix:function(P,set){set("b",Math.max(1,snap(P.b,.5)));set("c",snap(P.c,1));},
  tour:function(){return [{to:{c:0}},{to:{b:3}},{to:{c:6},ms:2000},{to:{c:-3},ms:2200},{to:{b:3,c:6},ms:1800}];},
  draw:function(F,P){var b=P.b,c=P.c,B=Math.round(2*b),st2=P.s.indexOf("2")>=0;baseF(F);
   var bs=num(b,1),hS=frac(-2*c,B),hA=frac(2*Math.abs(c),B);/* h = −c/b */
   var fb=I("y")+" = "+I("f")+"("+(b===1?"":bs)+I("x")+")";
   var inner=(b===1?"":bs)+I("x")+(c?(c>0?" + ":" "+MINUS+" ")+Math.abs(c):"");
   var fact=b===1||c===0?"":" = "+I("f")+"("+bs+"("+I("x")+(c>0?" + ":" "+MINUS+" ")+hA+"))";
   var full=I("y")+" = "+I("f")+"("+inner+")"+fact;
   var M1=[-1/b,2],N1=[1/b,-1],M2=[(-1-c)/b,2],N2=[(1-c)/b,-1];
   var stretchTxt=b===1?"no stretch ("+I("b")+" = 1)":"a horizontal stretch by factor "+hfac(B);
   var moveTxt=c===0?"no move ("+I("c")+" = 0)":"a move "+hA+(c>0?" to the left":" to the right")+(b===1?"":" (not "+Math.abs(c)+")");
   if(!st2){F.path(function(x){return fB(b*x);},"g-curve",FX0/b,FX1/b);newPts(F,M1,N1);
     return {box:"Step 1: "+T(fb)+(b===1?": no stretch":": stretch, factor "+frac(2,B)),
      html:"<b>Step 1: "+fb+"</b>: "+stretchTxt+".<br>M(−1, 2) → "+pt(frac(-2,B),2)+off(F,M1[0],M1[1])+"; N(1, −1) → "+pt(frac(2,B),num(-1))+off(F,N1[0],N1[1])+".<br>Choose step 2 to move this graph."};}
   if(b!==1)F.path(function(x){return fB(b*x);},"g-ghost",FX0/b,FX1/b);
   var wrong=(b!==1&&c!==0);
   if(wrong)F.path(function(x){return fB(b*(x+c));},"g-wrong",FX0/b-c,FX1/b-c);
   F.path(function(x){return fB(b*x+c);},"g-curve",(FX0-c)/b,(FX1-c)/b);newPts(F,M2,N2);
   var html="<b>"+full+"</b><br>"+(b===1&&c===0?"No change: this is "+I("y")+" = "+I("f")+"("+I("x")+").":"Step 1: "+stretchTxt+". Step 2: "+moveTxt+".")+
     "<br>M(−1, 2) → M′"+pt(frac(-2-2*c,B),2)+off(F,M2[0],M2[1])+"; N(1, −1) → N′"+pt(frac(2-2*c,B),num(-1))+off(F,N2[0],N2[1])+"."+
     (wrong?"<br><span class='noc'>The dashed orange graph is "+I("f")+"("+bs+I("x")+") moved by "+Math.abs(c)+": that would be wrong.</span>":"");
   var bx=b===1&&c===0?"y = f(x): no change":"y = "+T(I("f")+"("+inner+")"+fact)+(c===0?": no move":": "+hA+(c>0?" left":" right"));
   return {box:bx,html:html};}},

 hyperT:{aria:"interactive graph of y = m/(x - h) + k with its asymptotes",frame:{xmin:-6,xmax:6,ymin:-5,ymax:6,xlab:1,ylab:1},
  sliders:[{id:"m",min:-4,max:4,step:1,value:3,dec:0},{id:"h",min:-3,max:3,step:1,value:-1,dec:0},{id:"k",min:-3,max:4,step:1,value:2,dec:0}],
  fix:function(P,set){set("m",snap(P.m,1));set("h",snap(P.h,1));set("k",snap(P.k,1));},
  tour:function(){return [{to:{m:1,h:0,k:0}},{to:{m:3}},{to:{h:-1}},{to:{k:2}},{to:{m:-2},ms:1800},{to:{m:3,h:-1,k:2}}];},
  draw:function(F,P){var m=P.m,hh=P.h,k=P.k,e=1e-3;
   F.path(function(x){return 1/x;},"g-ghost",-6,-e);F.path(function(x){return 1/x;},"g-ghost",e,6);
   var den=xp(-hh),denT=hh===0?I("x"):"("+den+")";
   var ks=k?(k>0?" + ":" "+MINUS+" ")+Math.abs(k):"";
   if(m===0){F.line(-6,k,6,k,"g-curve");F.dot(hh,k,"g-open",3.6);
     return {box:"m = 0: y = "+num(k)+" (x ≠ "+num(hh)+"), a horizontal line",
      html:"<b>"+I("m")+" = 0</b>: "+I("y")+" = 0/"+denT+ks+" = "+num(k)+" for every "+I("x")+" ≠ "+num(hh)+". This is a horizontal line (with a gap at "+I("x")+" = "+num(hh)+"), not a hyperbola: there are no asymptotes."};}
   F.line(hh,-5,hh,6,"g-dash");F.line(-6,k,6,k,"g-dash");
   var f=function(x){return m/(x-hh)+k;};F.path(f,"g-curve",-6,hh-e);F.path(f,"g-curve",hh+e,6);
   F.label(hh,4.4,"x = "+num(hh),"g-readB",hh>=0?5:-5,0,hh>=0?"start":"end");F.label(-5.9,k,"y = "+num(k),"g-readB",0,-5);
   var eq=I("y")+" = "+(m<0?MINUS:"")+Math.abs(m)+"/"+denT+ks;
   var w=[];if(Math.abs(m)!==1)w.push("stretched vertically by factor "+Math.abs(m));if(m<0)w.push("reflected in the "+I("x")+"-axis");
   if(hh>0)w.push("moved "+hh+" to the right");if(hh<0)w.push("moved "+(-hh)+" to the left");if(k>0)w.push("moved "+k+" up");if(k<0)w.push("moved "+(-k)+" down");
   var words=w.length?I("y")+" = 1/"+I("x")+" "+(w.length>1?w.slice(0,-1).join(", ")+" and "+w[w.length-1]:w[0])+".":"this is "+I("y")+" = 1/"+I("x")+" itself.";
   var one="";if(k!==0){var c0=m-k*hh,nm=(k===1?"":k===-1?MINUS:num(k))+I("x")+(c0?(c0>0?" + ":" "+MINUS+" ")+Math.abs(c0):"");one="<br>As one fraction: "+I("y")+" = ("+nm+")/"+denT+".";}
   return {box:T(eq)+"   asymptotes x = "+num(hh)+", y = "+num(k),
    html:"<b>"+eq+"</b>: "+words+"<br>Asymptotes "+I("x")+" = "+num(hh)+" and "+I("y")+" = "+num(k)+". Domain: every "+I("x")+" except "+num(hh)+". Range: every "+I("y")+" except "+num(k)+"."+one};}},

 trigT:{aria:"interactive graph of y = lambda sin(ax + b) + c",frame:{xmin:-Math.PI,xmax:2*Math.PI,ymin:-5,ymax:5,xstep:Math.PI/2,xlab:100,ylab:1},
  sliders:[{id:"L",label:"λ",min:-3,max:3,step:.5,value:2,dec:1},{id:"a",min:.5,max:3,step:.5,value:3,dec:1},{id:"n",label:"<i>b</i>",min:-4,max:4,step:1,value:4,dec:0},{id:"c",min:-2,max:2,step:.5,value:-1,dec:1}],
  choice:{id:"fn",label:"function",options:["sin","cos"],value:"sin"},
  fix:function(P,set){set("L",snap(P.L,.5));set("a",Math.max(.5,snap(P.a,.5)));set("n",snap(P.n,1));set("c",snap(P.c,.5));},
  tour:function(){return [{to:{L:1,a:1,n:0,c:0}},{to:{L:2}},{to:{a:3},ms:1800},{to:{n:4},ms:1800},{to:{c:-1}},{to:{L:-2},ms:1800},{to:{L:2}}];},
  draw:function(F,P){var L=P.L,a=P.a,n=P.n,c=P.c,A=Math.round(2*a),cos=P.fn==="cos",g=cos?Math.cos:Math.sin,fn=cos?"cos":"sin";
   /* show b as a multiple of π on its slider */
   var outs=F.svg.parentNode.querySelectorAll("output");if(outs[2])outs[2].textContent=piFrac(n,4);
   [-2,-1,1,2,3,4].forEach(function(j){F.label(j*Math.PI/2,0,piFrac(j,2),"g-lbl",0,12,"middle");});
   F.path(g,"g-curve2");
   F.line(-Math.PI,c,2*Math.PI,c,"g-dash");
   var bS=piFrac(n,4),inner=(a===1?"":num(a,1))+I("x")+(n?(n>0?" + ":" "+MINUS+" ")+piFrac(Math.abs(n),4):"");
   var cS=c?(c>0?" + ":" "+MINUS+" ")+num(Math.abs(c),1):"";
   var eq=I("y")+" = "+(L===1?"":L===-1?MINUS:num(L,1)+" ")+fn+"("+inner+")"+cS;
   if(L===0){F.line(-Math.PI,c,2*Math.PI,c,"g-curve");
     return {box:"λ = 0: y = "+num(c,1)+", a horizontal line",html:"<b>λ = 0</b>: "+I("y")+" = "+num(c,1)+" for every "+I("x")+". This is a horizontal line (the midline), not a wave: no amplitude and no period."};}
   F.line(-Math.PI,c+Math.abs(L),2*Math.PI,c+Math.abs(L),"g-grid");F.line(-Math.PI,c-Math.abs(L),2*Math.PI,c-Math.abs(L),"g-grid");
   F.path(function(x){return L*g(a*x+n*Math.PI/4)+c;},"g-curve");
   /* move b/a = (n/4)/a = n/(2A) */
   var mv=piFrac(Math.abs(n),2*A),fact="";
   if(n!==0&&a!==1)fact=" = "+(L===1?"":L===-1?MINUS:num(L,1)+" ")+fn+"("+num(a,1)+"("+I("x")+(n>0?" + ":" "+MINUS+" ")+mv+"))"+cS;
   var per=piFrac(4,A);
   var amp=Math.abs(L)===L?"Amplitude <b>"+num(L,1)+"</b>.":"Amplitude |"+num(L,1)+"| = <b>"+num(-L,1)+"</b>, and a reflection in the "+I("x")+"-axis.";
   var move=n===0?"No horizontal move (b = 0).":"Move <b>"+mv+(n>0?" to the left":" to the right")+"</b>.";
   var lo=c-Math.abs(L),hi=c+Math.abs(L);
   return {box:T(eq)+"   period "+per,
    html:"<b>"+eq+"</b>"+fact+"<br>"+amp+" Period "+("2π/"+num(a,1)===per||a===1?"":"2π/"+num(a,1)+" = ")+"<b>"+per+"</b>. "+move+"<br>Midline "+I("y")+" = "+num(c,1)+". Range <b>["+num(lo,1)+", "+num(hi,1)+"]</b>."};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_f6" */
  var mark='[data-s67="s6_m5_f6"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
