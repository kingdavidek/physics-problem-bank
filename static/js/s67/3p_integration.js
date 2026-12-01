/* 3p_integration: the graphs of a lesson written without a sheet (Phase 5, plan section 20). The engine (frame,
   controls, helpers) is the sheets' own, as in s7_m5_i4.js; the explorers below are this lesson's. */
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

/* ---------- helpers ---------- */
function grp(s){return s.replace(/^(−?)(\d+)/,function(m,sg,d){return d.length>4?sg+d.replace(/\B(?=(\d{3})+(?!\d))/g," "):m;});}
function nm(v,d){return grp(num(v,d));}
function isEx(v,d){var p=Math.pow(10,d);return Math.abs(v*p-Math.round(v*p))<1e-7;}
function fx(v,d){return grp(v.toFixed(d).replace("-",MINUS));}
function eqs(v,d){return isEx(v,d)?"= "+nm(v,d):"≈ "+fx(v,d);}
function snap(v,st){return Math.round(v/st)*st;}
function r1(v){return Math.round(v*10)/10;}
var SUP={"0":"⁰","1":"¹","2":"²","3":"³","4":"⁴","5":"⁵","6":"⁶","7":"⁷","8":"⁸","9":"⁹","−":"⁻",".":"·"};
function sup(s){return String(s).split("").map(function(c){return SUP[c]||c;}).join("");}
function pw(base,ex){return base+"<sup>"+ex+"</sup>";}
var EE=Math.E;

/* ---------- the explorers ---------- */
/* ---------- 3p_integration ---------- */
function poly(F,pts,cls){return el("path",{"class":cls,d:"M"+pts.map(function(p){return F.sx(p[0]).toFixed(1)+","+F.sy(p[1]).toFixed(1);}).join(" L")+" Z"},F.dyn);}
function fill(F,f,x0,x1,cls){if(x1<=x0)return;var pts=[[x0,0]];for(var i=0;i<=100;i++){var x=x0+(x1-x0)*i/100;pts.push([x,f(x)]);}pts.push([x1,0]);poly(F,pts,cls);}
function signFill(F,f,x0,x1,roots){var cuts=[x0].concat(roots.filter(function(r){return r>x0&&r<x1;})).concat([x1]);
 for(var i=0;i<cuts.length-1;i++){var m=(cuts[i]+cuts[i+1])/2;fill(F,f,cuts[i],cuts[i+1],f(m)>=0?"g-shadeA":"g-shadeAlt");}return cuts;}
function simpson(f,a,b){var n=400,h=(b-a)/n,s=f(a)+f(b);for(var i=1;i<n;i++)s+=(i%2?4:2)*f(a+i*h);return s*h/3;}
var PRIM={
 "3x² − 2":{f:function(x){return 3*x*x-2;},F:function(x){return x*x*x-2*x;},Fs:I("x")+"³ − 2"+I("x"),rule:"each power of "+I("x")+" goes up by 1 and is divided by the new power",xr:[-2,2]},
 "2e^(0.5x)":{f:function(x){return 2*Math.exp(.5*x);},F:function(x){return 4*Math.exp(.5*x);},Fs:"4e<sup>0.5"+I("x")+"</sup>",rule:I("k")+"e<sup>"+I("ax")+" + "+I("b")+"</sup> gives ("+I("k")+"/"+I("a")+")e<sup>"+I("ax")+" + "+I("b")+"</sup>: 2/0.5 = 4",xr:[-2,2]},
 "4/(2x + 1)":{f:function(x){return 4/(2*x+1);},F:function(x){return 2*Math.log(2*x+1);},Fs:"2 ln(2"+I("x")+" + 1)",rule:I("k")+"/("+I("ax")+" + "+I("b")+") gives ("+I("k")+"/"+I("a")+") ln("+I("ax")+" + "+I("b")+"): 4/2 = 2",xr:[0,2]}
};
var EXPLORERS={
 /* Key idea 1: the family of primitives of x^2 - 1 */
 family:{aria:"interactive graph of the primitives y = x cubed over 3 minus x plus C, with the tangent at the same x on each curve",
  frame:{xmin:-3,xmax:3,ymin:-4,ymax:4,xstep:.5,xlab:1,ystep:1,ylab:1},
  sliders:[{id:"C",label:"<i>C</i>",min:-2,max:2,step:.5,value:0,dec:1},{id:"a",label:"<i>x</i>",min:-2.5,max:2.5,step:.5,value:1.5,dec:1}],
  fix:function(P,set){set("C",Math.round(P.C*2)/2);set("a",Math.round(P.a*2)/2);},
  tour:function(){return [{to:{C:-2},ms:900},{to:{C:2},ms:2600},{to:{C:0,a:-2},ms:1400},{to:{a:2},ms:2400},{to:{a:1.5},ms:800}];},
  draw:function(F,P){var Fn=function(c){return function(x){return x*x*x/3-x+c;};},k;
   for(k=-2;k<=2;k++)if(k!==P.C)F.path(Fn(k),"g-ghost");
   var G=Fn(P.C),a=P.a,y=G(a),s=a*a-1;F.path(G,"g-curve");F.path(function(x){return y+s*(x-a);},"g-tan",a-1,a+1);F.dot(a,y,"g-dot",4);
   var html="<b>"+I("F")+"("+I("x")+") = "+I("x")+"³/3 − "+I("x")+(P.C?" "+(P.C<0?MINUS:"+")+" "+num(Math.abs(P.C),1):"")+"</b>: "+I("F")+"′("+I("x")+") = "+I("x")+"² − 1 for every "+I("C")+".<br>"+
    "At "+I("x")+" = "+num(a,1)+" the slope is "+(a<0?"("+num(a,1)+")":num(a,1))+"² − 1 "+eqs(s,2)+" on every curve of the family: the curves are the same shape, moved up or down by "+I("C")+".";
   return {box:"C = "+num(P.C,1)+": slope at x = "+num(a,1)+" is "+num(s,2),html:html};}},

 /* Key idea 2: the area function A(x) under f(t) = t/2 + 1 from 0 */
 areafn:{aria:"interactive graph of the area under f from 0 to x, with a thin strip of width h showing that the area grows at the rate f(x)",
  frame:{xmin:0,xmax:6,ymin:0,ymax:4.5,xstep:.5,xlab:1,ystep:.5,ylab:1,xname:"t"},
  sliders:[{id:"x",label:"<i>x</i>",min:0,max:5,step:.1,value:2,dec:1},{id:"h",label:"strip <i>h</i>",min:.1,max:1,step:.1,value:.5,dec:1}],
  fix:function(P,set){set("x",Math.round(P.x*10)/10);set("h",Math.round(P.h*10)/10);},
  tour:function(){return [{to:{x:0},ms:600},{to:{x:5},ms:4200},{to:{h:.1},ms:1400},{to:{x:2,h:.5},ms:1200}];},
  draw:function(F,P){var f=function(t){return t/2+1;},A=function(x){return x*x/4+x;},x=P.x,h=P.h;
   fill(F,f,0,x,"g-shadeA");fill(F,f,x,x+h,"g-shadeAlt");F.path(f,"g-curve");F.dot(x,f(x),"g-dot",3.6);
   var dA=A(x+h)-A(x);
   var html="<b>"+I("A")+"("+I("x")+")</b> = the area under "+I("f")+"("+I("t")+") = "+I("t")+"/2 + 1 from 0 to "+I("x")+": "+I("A")+"("+num(x,1)+") "+eqs(A(x),3)+"."+
    "<br>The thin strip adds "+(isEx(dA,3)?nm(dA,3):"about "+fx(dA,3))+", so the area grows at the rate "+(isEx(dA/h,3)?nm(dA/h,3):"about "+fx(dA/h,3))+" per unit; "+I("f")+"("+num(x,1)+") = "+num(f(x),2)+". As "+I("h")+" → 0 the rate becomes "+I("f")+"("+I("x")+"): <b>"+I("A")+"′("+I("x")+") = "+I("f")+"("+I("x")+")</b>, so "+I("A")+" is a primitive of "+I("f")+".";
   return {box:"A("+num(x,1)+") = "+fx(A(x),3)+"; strip rate "+fx(dA/h,3)+" vs f = "+num(f(x),2),html:html};}},

 /* Key idea 3: a primitive F and its function f: the slope of F is f */
 prim:{aria:"interactive graph of a function f and its primitive F, with the tangent to F at x",
  frame:{xmin:-2,xmax:2.5,ymin:-4,ymax:8,xstep:.5,xlab:1,ystep:1,ylab:2},
  choice:{id:"g",label:"function f",options:["3x² − 2","2e^(0.5x)","4/(2x + 1)"],value:"3x² − 2"},
  sliders:[{id:"a",label:"<i>x</i>",min:-1.5,max:2,step:.1,value:1,dec:1}],
  fix:function(P,set){var r=PRIM[P.g].xr;set("a",Math.min(r[1],Math.max(r[0]+(P.g==="4/(2x + 1)"?.1:0),Math.round(P.a*10)/10)));},
  tour:function(P){var r=PRIM[P.g].xr;return [{to:{a:r[0]+.1},ms:700},{to:{a:r[1]},ms:3400},{to:{a:1},ms:900}];},
  draw:function(F,P){var M=PRIM[P.g],a=P.a,lo=P.g==="4/(2x + 1)"?-.45:-2;
   F.path(M.f,"g-curve2",lo,2.5);F.path(M.F,"g-curve",lo,2.5);
   var y=M.F(a),s=M.f(a);F.path(function(x){return y+s*(x-a);},"g-tan",a-.8,a+.8);F.dot(a,y,"g-dot",4);F.dot(a,s,"g-dot2",3.4);
   var html="<b>"+I("f")+"("+I("x")+") = "+P.g.replace("x",I("x")).replace("^(0.5"+I("x")+")","<sup>0.5"+I("x")+"</sup>")+"</b> (dashed), a primitive <b>"+I("F")+"("+I("x")+") = "+M.Fs+"</b> (orange): "+M.rule+"."+
    "<br>At "+I("x")+" = "+num(a,1)+": the slope of "+I("F")+" is "+fx(s,3)+", the value of "+I("f")+": "+I("F")+"′ = "+I("f")+". Add + "+I("C")+" for all the primitives.";
   return {box:"x = "+num(a,1)+": slope of F = f(x) ≈ "+fx(s,3),html:html};}},

 /* Key idea 4: the integral from a to b as F(b) - F(a) */
 ftc:{aria:"interactive graph of the area under y = x squared plus 1 from a to b, equal to F(b) minus F(a)",
  frame:{xmin:-1,xmax:3.5,ymin:0,ymax:11,xstep:.5,xlab:1,ystep:1,ylab:2},
  sliders:[{id:"a",label:"<i>a</i>",min:-1,max:3,step:.5,value:0,dec:1},{id:"b",label:"<i>b</i>",min:-1,max:3,step:.5,value:2,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);set("b",Math.round(P.b*2)/2);if(P.b<P.a)set("b",P.a);},
  tour:function(){return [{to:{a:0,b:0},ms:600},{to:{b:3},ms:2800},{to:{a:1},ms:1200},{to:{a:0,b:2},ms:1200}];},
  draw:function(F,P){var f=function(x){return x*x+1;},G=function(x){return x*x*x/3+x;},a=P.a,b=P.b,v=G(b)-G(a);
   fill(F,f,a,b,"g-shadeA");F.path(f,"g-curve");
   var html="<b>∫<sub>"+num(a,1)+"</sub><sup>"+num(b,1)+"</sup> ("+I("x")+"² + 1) "+I("dx")+" = ["+I("x")+"³/3 + "+I("x")+"]<sub>"+num(a,1)+"</sub><sup>"+num(b,1)+"</sup></b> = "+I("F")+"("+num(b,1)+") − "+I("F")+"("+num(a,1)+") = "+
    fx(G(b),3)+" − "+(G(a)<0?"(":"")+fx(G(a),3)+(G(a)<0?")":"")+" "+eqs(v,3)+"."+
    "<br>"+I("x")+"² + 1 is positive, so this is the shaded area"+(a===b?": with "+I("a")+" = "+I("b")+" it is 0.":".");
   return {box:"F(b) − F(a) ≈ "+fx(v,3),html:html};}},

 /* Key idea 5: additivity: from a to b plus from b to c */
 props:{aria:"interactive graph showing that the area from a to b plus the area from b to c is the area from a to c",
  frame:{xmin:0,xmax:6,ymin:0,ymax:5,xstep:.5,xlab:1,ystep:.5,ylab:1},
  sliders:[{id:"b",label:"<i>b</i>",min:1,max:5,step:.5,value:3,dec:1},{id:"k",label:"factor <i>k</i>",min:1,max:2,step:.5,value:1,dec:1}],
  fix:function(P,set){set("b",Math.round(P.b*2)/2);set("k",Math.round(P.k*2)/2);},
  tour:function(){return [{to:{b:1},ms:700},{to:{b:5},ms:3000},{to:{k:2},ms:1200},{to:{b:3,k:1},ms:1200}];},
  draw:function(F,P){var k=P.k,f=function(x){return k*(1+Math.sin(x)/2+x/6);},a=1,c=5,b=P.b,I1=simpson(f,a,b),I2=simpson(f,b,c);
   fill(F,f,a,b,"g-shadeA");fill(F,f,b,c,"g-shadeAlt");F.path(f,"g-curve");F.line(b,0,b,f(b),"g-cursor");
   var html="∫<sub>1</sub><sup>"+num(b,1)+"</sup> "+eqs(I1,3)+" (orange) + ∫<sub>"+num(b,1)+"</sub><sup>5</sup> "+eqs(I2,3)+" (teal) = <b>∫<sub>1</sub><sup>5</sup> "+eqs(I1+I2,3)+"</b>, wherever "+I("b")+" is."+
    "<br>"+(k===1?"Move "+I("k")+": multiplying "+I("f")+" by "+I("k")+" multiplies every area by "+I("k")+".":"The function is multiplied by "+num(k,1)+", and so is every area: ∫<sub>1</sub><sup>5</sup> "+num(k,1)+I("f")+" = "+num(k,1)+" ∫<sub>1</sub><sup>5</sup> "+I("f")+".");
   return {box:"∫₁ᵇ + ∫ᵇ₅ = ∫₁⁵ ≈ "+fx(I1+I2,3),html:html};}},

 /* Key idea 6: the integral and the area when the graph changes sign */
 sign:{aria:"interactive graph of y = x squared minus 4x, with the parts above and below the x-axis shaded in two colours",
  frame:{xmin:0,xmax:6,ymin:-5,ymax:12,xstep:.5,xlab:1,ystep:1,ylab:2},
  sliders:[{id:"b",label:"end <i>b</i>",min:.5,max:6,step:.5,value:5,dec:1}],
  fix:function(P,set){set("b",Math.round(P.b*2)/2);},
  tour:function(){return [{to:{b:.5},ms:600},{to:{b:6},ms:4200},{to:{b:5},ms:900}];},
  draw:function(F,P){var f=function(x){return x*x-4*x;},G=function(x){return x*x*x/3-2*x*x;},b=P.b;
   signFill(F,f,0,b,[4]);F.path(f,"g-curve");
   var integ=G(b),area=b<=4?-G(b):-G(4)+(G(b)-G(4));
   var html="<b>∫<sub>0</sub><sup>"+num(b,1)+"</sup> ("+I("x")+"² − 4"+I("x")+") "+I("dx")+" "+eqs(integ,3)+"</b>: the part below the axis (teal) counts as negative."+
    (b<=4?"<br>Here the whole region is below the axis: the area is "+(isEx(area,3)?nm(area,3):"about "+fx(area,3))+", the integral without its minus sign.":
     "<br>Split at the "+I("x")+"-intercept 4: ∫<sub>0</sub><sup>4</sup> = "+MINUS+"32/3 and ∫<sub>4</sub><sup>"+num(b,1)+"</sup> "+eqs(G(b)-G(4),3)+". <b>Area = 32/3 + "+fx(G(b)-G(4),3)+" "+eqs(area,3)+"</b>.");
   return {box:"integral "+fx(integ,3)+", area "+fx(area,3),html:html};}},

 /* Key idea 7: the GDC and |f(x)|: the parts below the axis are reflected */
 absval:{aria:"interactive graph of y = x cubed minus 3x and of its absolute value, comparing the integral of f with the integral of |f|",
  frame:{xmin:-2.5,xmax:2.5,ymin:-3,ymax:3,xstep:.5,xlab:1,ystep:.5,ylab:1},
  choice:{id:"v",label:"show",options:["f(x)","|f(x)|"],value:"|f(x)|"},
  sliders:[{id:"b",label:"end <i>b</i>",min:-1.5,max:2,step:.1,value:2,dec:1}],
  fix:function(P,set){set("b",Math.round(P.b*10)/10);},
  tour:function(){return [{to:{b:-1.5},ms:600},{to:{b:2},ms:4000}];},
  draw:function(F,P){var f=function(x){return x*x*x-3*x;},g=function(x){return Math.abs(f(x));},b=P.b,r=Math.sqrt(3);
   if(P.v==="f(x)")signFill(F,f,-2,b,[-r,0,r]);else fill(F,g,-2,b,"g-shadeA");
   F.path(f,P.v==="f(x)"?"g-curve":"g-ghost");if(P.v!=="f(x)")F.path(g,"g-curve");
   var I1=simpson(f,-2,b),I2=simpson(g,-2,b);if(Math.abs(I1)<5e-4)I1=0;
   var html="From −2 to "+num(b,1)+": ∫ "+I("f")+"("+I("x")+") "+I("dx")+" "+eqs(I1,3)+" (the parts below the axis count as negative), but <b>∫ |"+I("f")+"("+I("x")+")| "+I("dx")+" "+eqs(I2,3)+"</b>: the absolute value reflects those parts above the axis, so one integral on the GDC gives the whole area.";
   return {box:"∫f ≈ "+fx(I1,3)+", ∫|f| ≈ "+fx(I2,3),html:html};}}
};
var FIGS={};

function init(){
  var mark='[data-s67="3p_integration"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
