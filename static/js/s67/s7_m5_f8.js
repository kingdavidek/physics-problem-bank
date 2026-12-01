/* s7_m5_f8: the graphs of S7_M5_F8, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- F8 helpers ---------- */
function rnd(v,d){var p=Math.pow(10,d),r=(v<0?-1:1)*Math.round(Math.abs(v)*p+1e-7)/p;return r===0?0:r;}
function nf(v,d){if(d==null)d=2;if(!isFinite(v))return "?";return String(rnd(v,d)).replace("-",MINUS);}
function isEx(v,d){return Math.abs(v-rnd(v,d))<1e-9;}
function eqs(v,d){return (isEx(v,d)?"= ":"≈ ")+nf(v,d);}
function par(v,d){return v<0?"("+nf(v,d)+")":nf(v,d);}
function snap(v,st){return Math.round(v/st)*st;}
function signWord(v){return v>0?"&gt; 0":v<0?"&lt; 0":"= 0";}
function poly(F,pts,cls){var d="";pts.forEach(function(p,i){d+=(i?" L":"M")+F.sx(p[0]).toFixed(1)+","+F.sy(p[1]).toFixed(1);});return el("path",{"class":cls,d:d+" Z"},F.dyn);}

/* ---------- the explorers ---------- */
var EXPLORERS={
 closedInterval:{aria:"interactive graph: the largest and smallest value of f(x) = x squared times e to the minus x on an interval from a to b",
  frame:{xmin:-1.5,xmax:6,ymin:-0.5,ymax:3,xstep:.5,xlab:1,ystep:.5,ylab:1},
  sliders:[{id:"a",label:"left end <i>a</i>",min:-1,max:4,step:.5,value:-1,dec:1},{id:"b",label:"right end <i>b</i>",min:-0.5,max:6,step:.5,value:5,dec:1}],
  fix:function(P,set){var A=Math.max(-1,Math.min(4,snap(P.a,.5))),B=Math.max(-0.5,Math.min(6,snap(P.b,.5)));
    if(B<A+0.5){if(B-0.5>=-1)A=B-0.5;else B=A+0.5;}set("a",rnd(A,1));set("b",rnd(B,1));},
  tour:function(){return [{to:{a:-1,b:5},ms:500},{to:{b:1.5},ms:1700},{to:{b:1.5},ms:900},{to:{a:0.5,b:5},ms:1700},{to:{a:0.5,b:5},ms:900},{to:{a:3},ms:1500},{to:{a:3},ms:900},{to:{a:-1,b:5},ms:1700}];},
  draw:function(F,P){var a=P.a,b=P.b,f=function(t){return t*t*Math.exp(-t);};
   F.path(f,"g-curve2");F.path(f,"g-curve",a,b);
   var ex=function(t){return t===0?"0":t===-1?"e":t===2?"4/e²":null;};
   var val=function(t){var e=ex(t);return I("f")+"("+nf(t,1)+") "+(t===0?"= 0":e?"= "+e+" ≈ "+nf(f(t),2):"≈ "+nf(f(t),2));};
   var inside=[0,2].filter(function(t){return t>a+1e-9&&t<b-1e-9;});
   var test=[a].concat(inside,[b]);
   var vals=test.map(f),mx=Math.max.apply(null,vals),mn=Math.min.apply(null,vals);
   var atMx=test.filter(function(t){return Math.abs(f(t)-mx)<1e-12;}),atMn=test.filter(function(t){return Math.abs(f(t)-mn)<1e-12;});
   [0,2].forEach(function(t){if(t>=a-1e-9&&t<=b+1e-9)F.dot(t,f(t),"g-dot",3);});
   F.dot(a,f(a),"g-dot2",3.6);F.dot(b,f(b),"g-dot2",3.6);
   atMx.forEach(function(t){F.dot(t,f(t),"g-dot",5.4);F.label(t,f(t),"largest","g-readA",8,f(t)>2.2?4:-7);});
   atMn.forEach(function(t){F.dot(t,f(t),"g-dot2",5.4);F.label(t,f(t),"smallest","g-readB",6,-8);});
   var where=function(t){return (t===a||t===b)?"at the end point "+I("x")+" = "+nf(t,1)+(t===0||t===2?" (where "+I("f")+"′("+I("x")+") = 0 too)":""):"at "+I("x")+" = "+nf(t,1)+", where "+I("f")+"′("+I("x")+") = 0";};
   var list=function(arr){return arr.map(where).join(" and ");};
   var iv="["+nf(a,1)+", "+nf(b,1)+"]";
   var lead=inside.length?"Step 1: "+I("f")+"′("+I("x")+") = 0 at "+inside.map(function(t){return I("x")+" = "+t;}).join(" and ")+", inside "+iv+". Step 2: test "+(inside.length>1?"these":"it")+" and the two end points.":
     "Step 1: no solution of "+I("f")+"′("+I("x")+") = 0 lies inside "+iv+" (they are "+I("x")+" = 0 and "+I("x")+" = 2). Step 2: test only the end points.";
   var vline=test.map(val).join(", ");
   var mxw=atMx.length>1?"the same at "+list(atMx):list(atMx),mnw=atMn.length>1?"the same at "+list(atMn):list(atMn);
   var bv=function(t){var e=ex(t);return e==="0"?"0":e?e+" ≈ "+nf(f(t),2):"≈ "+nf(f(t),2);};
   return {box:"largest f("+nf(atMx[0],1)+") "+(ex(atMx[0])==="0"?"= 0":"≈ "+nf(mx,2))+", smallest f("+nf(atMn[0],1)+") "+(atMn[0]===0?"= 0":"≈ "+nf(mn,2)),
    html:"<b>"+I("f")+"("+I("x")+") = "+I("x")+"²"+I("e")+"<sup>"+MINUS+I("x")+"</sup> on "+iv+"</b><br>"+lead+"<br>"+vline+".<br>Step 3: largest value <b>"+bv(atMx[0])+"</b>, "+mxw+".<br>Smallest value <b>"+bv(atMn[0])+"</b>, "+mnw+"."};}},

 poster:{aria:"interactive picture: a poster with a printed part of area 50 square centimetres and margins, and the graph of the paper area",
  frame:{canvas:true,height:268},
  sliders:[{id:"x",label:"width <i>x</i>",min:2,max:12,step:.5,value:2,dec:1}],
  fix:function(P,set){set("x",rnd(Math.max(2,Math.min(12,snap(P.x,.5))),1));},
  tour:function(){return [{to:{x:2},ms:400},{to:{x:5},ms:2200},{to:{x:5},ms:1000},{to:{x:12},ms:2200},{to:{x:5},ms:1600}];},
  draw:function(F,P){var x=P.x,hp=50/x,W=x+4,H=hp+8,A=8*x+200/x+82,dA=8-200/(x*x);if(Math.abs(dA)<1e-9)dA=0;
   var s=6,X0=12,Y0=14;
   F.rect(X0,Y0,W*s,H*s,"g-rule",1);
   F.rect(X0+2*s,Y0+4*s,x*s,hp*s,"g-fillA",0);
   F.text(X0+W*s/2,Y0+4*s-5,"4","g-lbl");F.text(X0+W*s/2,Y0+H*s-6,"4","g-lbl");
   F.text(X0+s,Y0+H*s/2+3,"2","g-lbl");F.text(X0+W*s-s,Y0+H*s/2+3,"2","g-lbl");
   F.text(X0,Y0+H*s+12,"paper "+nf(W,1)+" × "+(isEx(H,2)?"":"≈ ")+nf(H,2)+" cm","g-lbl","start");
   /* mini graph of A(x) */
   var gx0=158,gx1=330,gy0=212,gy1=24,xa=0,xb=12,ya=150,yb=210;
   var px=function(v){return gx0+(v-xa)/(xb-xa)*(gx1-gx0);},py=function(v){return gy0-(v-ya)/(yb-ya)*(gy0-gy1);};
   for(var t=2;t<=12;t+=2){F.seg(px(t),gy0,px(t),gy1,"g-grid");F.text(px(t),gy0+11,String(t),"g-lbl");}
   for(var y=160;y<=210;y+=10){F.seg(gx0,py(y),gx1,py(y),"g-grid");if(y%20===0)F.text(gx0-3,py(y)+3,String(y),"g-lbl","end");}
   F.seg(gx0,gy0,gx1+6,gy0,"g-axis");F.seg(gx0,gy0,gx0,gy1-6,"g-axis");
   F.text(gx1+6,gy0-4,"x","g-name","end");F.text(gx0+5,gy1-2,"A","g-name","start");
   var d="";for(var i=0;i<=200;i++){var u=1.85+(12-1.85)*i/200,v=8*u+200/u+82;if(v>yb+4)continue;d+=(d?" L":"M")+px(u).toFixed(1)+","+py(v).toFixed(1);}
   el("path",{"class":"g-curve",d:d},F.dyn);
   F.circ(px(5),py(162),3,"g-dot");
   F.circ(px(x),py(A),4.6,"g-dot2");
   var line="A("+nf(x,1)+") = 8·"+nf(x,1)+" + 200/"+nf(x,1)+" + 82 "+eqs(A,2)+" cm²";
   var dim="Printed part: "+nf(x,1)+" cm by 50/"+nf(x,1)+" "+eqs(hp,2)+" cm (area 50 cm²).<br>Paper: "+nf(x,1)+" + 4 = "+nf(W,1)+" cm wide, "+nf(hp,2)+" + 8 "+eqs(H,2)+" cm high.";
   if(dA===0)return {box:"x = 5: paper 9 cm × 18 cm, area 162 cm², the least",
    html:dim+"<br>"+line+".<br><b>"+I("A")+"′(5) = 8 "+MINUS+" 200/25 = 0: the least paper area</b>, 9 cm × 18 cm = 162 cm²."};
   return {box:"x = "+nf(x,1)+": paper area A "+eqs(A,2)+" cm²",
    html:dim+"<br>"+line+".<br>"+I("A")+"′("+nf(x,1)+") = 8 "+MINUS+" 200/"+nf(x*x,2)+" "+eqs(dA,2)+" "+signWord(dA)+": "+(dA<0?"the area decreases as "+I("x")+" grows.":"the area increases as "+I("x")+" grows.")};}},

 tangentTriangle:{aria:"interactive graph: the triangle formed by the tangent to y = e to the minus x at x = a and the two axes",
  frame:{xmin:-0.3,xmax:5.5,ymin:-0.15,ymax:1.3,xstep:.5,xlab:1,ystep:.2,ylab:.2},
  sliders:[{id:"a",min:0,max:4,step:.05,value:.5,dec:2}],
  fix:function(P,set){set("a",rnd(Math.max(0,Math.min(4,snap(P.a,.05))),2));},
  tour:function(){return [{to:{a:0},ms:500},{to:{a:1},ms:2000},{to:{a:1},ms:1000},{to:{a:3},ms:2200},{to:{a:0.5},ms:1600}];},
  draw:function(F,P){var a=P.a,ea=Math.exp(-a),base=a+1,ht=(a+1)*ea,area=0.5*base*ht,dA=0.5*(a+1)*(1-a)*ea;if(Math.abs(a-1)<1e-9)dA=0;
   poly(F,[[0,0],[base,0],[0,ht]],"g-shadeA");
   F.path(function(t){return Math.exp(-t);},"g-curve");
   F.line(-0.3,ht+0.3*ea,base+0.3,-0.3*ea,"g-tan");
   F.dot(a,ea,"g-dot2",4.4);F.label(a,ea,"P","g-readB",6,-6);
   F.dot(base,0,"g-dot",3.4);F.label(base,0,"a + 1","g-readA",4,-6);
   F.dot(0,ht,"g-dot",3.4);F.label(0,ht,"(a + 1)e⁻ᵃ","g-readA",6,ht>1.05?14:-5);
   var A_=nf(a,2),bl="Base "+I("a")+" + 1 = "+nf(base,2)+", height ("+I("a")+" + 1)"+I("e")+"<sup>"+MINUS+I("a")+"</sup> = "+(a===0?"1 × "+I("e")+"<sup>0</sup> = 1":nf(base,2)+I("e")+"<sup>"+MINUS+A_+"</sup> ≈ "+nf(ht,3))+".";
   var head="Tangent at "+I("x")+" = "+A_+": it meets the "+I("x")+"-axis at "+nf(base,2)+" and the "+I("y")+"-axis at "+(a===0?"1":"≈ "+nf(ht,3))+".<br>";
   if(dA===0)return {box:"a = 1: area 2/e ≈ 0.736, the largest (A′(1) = 0)",
     html:head+"Base 2, height 2"+I("e")+"<sup>"+MINUS+"1</sup> = 2/"+I("e")+" ≈ 0.736.<br><b>Area = ½ × 2 × 2/"+I("e")+" = 2/"+I("e")+" ≈ 0.736</b>.<br>"+I("A")+"′(1) = 0, with "+I("A")+"′ &gt; 0 before and "+I("A")+"′ &lt; 0 after: <b>the largest triangle</b>."};
   var arl=a===0?"Area = ½ × 1 × 1 = 0.5.":"Area = ½ × "+nf(base,2)+" × "+nf(base,2)+I("e")+"<sup>"+MINUS+A_+"</sup> ≈ "+nf(area,3)+".";
   return {box:"a = "+A_+": base "+nf(base,2)+", height "+(a===0?"1":"≈ "+nf(ht,2))+", area "+(a===0?"0.5":"≈ "+nf(area,3)),
     html:head+bl+"<br><b>"+arl+"</b><br>"+I("A")+"′("+A_+") "+eqs(dA,3)+" "+signWord(dA)+": the area "+(dA>0?"increases":"decreases")+" as "+I("a")+" grows."+(a===0?" (a = 0 is the end value.)":"")};}},

 shortestDistance:{aria:"interactive graph: the distance from A(4, 0) to a point P on the curve y = square root of x",
  frame:{xmin:-0.5,xmax:7,ymin:-0.6,ymax:4.25,xlab:1,ylab:1},
  sliders:[{id:"x",min:0,max:7,step:.1,value:1,dec:1}],
  fix:function(P,set){set("x",rnd(Math.max(0,Math.min(7,snap(P.x,.1))),1));},
  tour:function(){return [{to:{x:0},ms:500},{to:{x:3.5},ms:2400},{to:{x:3.5},ms:1000},{to:{x:7},ms:2000},{to:{x:1},ms:1800}];},
  draw:function(F,P){var x=P.x,y=Math.sqrt(x),D=rnd((x-4)*(x-4)+x,2),AP=Math.sqrt(D),dD=rnd(2*x-7,1);
   F.path(function(t){return t<0?NaN:Math.sqrt(t);},"g-curve",0,7);
   F.line(4,0,x,y,"g-sec");
   F.dot(4,0,"g-dot",4);F.label(4,0,"A(4, 0)","g-readA",4,-6);
   F.dot(x,y,"g-dot2",4.4);F.label(x,y,"P","g-readB",-4,-7,"end");
   var sq=isEx(y,6)?nf(y,0):"√"+nf(x,1)+" ≈ "+nf(y,2);
   var apS=isEx(AP,6)?"= "+nf(AP,0):"= √"+nf(D,2)+" ≈ "+nf(AP,2);
   var lines="P("+nf(x,1)+", "+sq+").<br>"+I("AP")+"² = ("+nf(x,1)+" "+MINUS+" 4)² + "+nf(x,1)+" = "+nf(D,2)+", so "+I("AP")+" "+apS+".";
   if(dD===0)return {box:"x = 3.5: AP² = 3.75, AP ≈ 1.94, the shortest",
     html:lines+"<br><b>"+I("D")+"′(3.5) = 2·3.5 "+MINUS+" 7 = 0: the shortest distance</b>, "+I("AP")+" = √3.75 ≈ 1.94."};
   return {box:"x = "+nf(x,1)+": AP² = "+nf(D,2)+", AP "+(isEx(AP,6)?"= "+nf(AP,0):"≈ "+nf(AP,2)),
     html:lines+"<br>"+I("D")+"′("+nf(x,1)+") = 2·"+nf(x,1)+" "+MINUS+" 7 = "+nf(dD,1)+" "+signWord(dD)+": "+I("AP")+" "+(dD<0?"gets shorter":"gets longer")+" as P moves right."};}},

 stripArea:{aria:"interactive graph: the area under y = 4x - x squared from x = a to x = a + 1",
  frame:{xmin:-0.3,xmax:4.5,ymin:-0.5,ymax:4.5,xlab:1,ylab:1},
  sliders:[{id:"a",min:0,max:3,step:.1,value:.5,dec:1}],
  fix:function(P,set){set("a",rnd(Math.max(0,Math.min(3,snap(P.a,.1))),1));},
  tour:function(){return [{to:{a:0},ms:500},{to:{a:1.5},ms:2200},{to:{a:1.5},ms:1000},{to:{a:3},ms:2200},{to:{a:3},ms:700},{to:{a:0.5},ms:1600}];},
  draw:function(F,P){var a=P.a,f=function(t){return 4*t-t*t;},A=-a*a+3*a+5/3,dA=rnd(-2*a+3,1);
   var pts=[[a,0]];for(var i=0;i<=60;i++){var t=a+i/60;pts.push([t,f(t)]);}pts.push([a+1,0]);
   poly(F,pts,"g-shadeA");
   F.path(f,"g-curve");
   F.label(a,0,"a","g-readA",3,-5);F.label(a+1,0,"a + 1","g-readA",-3,-5,"end");
   var line=I("A")+"("+nf(a,1)+") = "+MINUS+"("+nf(a,1)+")² + 3·"+nf(a,1)+" + 5/3 ≈ "+nf(A,2);
   var head="Area under the curve from "+I("x")+" = "+nf(a,1)+" to "+I("x")+" = "+nf(a+1,1)+":<br>";
   if(dA===0)return {box:"a = 1.5: area 47/12 ≈ 3.92, the largest",
     html:head+line+".<br><b>"+I("A")+"′(1.5) = "+MINUS+"2·1.5 + 3 = 0: the largest area, 47/12 ≈ 3.92</b>. The strip from 1.5 to 2.5 is centred under the top of the curve, at "+I("x")+" = 2."};
   var end=(a===0||a===3)?"<br><b>End value: "+I("A")+" = 5/3 ≈ 1.67, the smallest area</b> ("+I("A")+"(0) = "+I("A")+"(3))." :"";
   return {box:"a = "+nf(a,1)+": area from "+nf(a,1)+" to "+nf(a+1,1)+" ≈ "+nf(A,2)+((a===0||a===3)?", the smallest":""),
     html:head+line+".<br>"+I("A")+"′("+nf(a,1)+") = "+MINUS+"2·"+nf(a,1)+" + 3 = "+nf(dA,1)+" "+signWord(dA)+": the area "+(dA>0?"increases":"decreases")+" as the strip moves right."+end};}}
};

/* ---------- static figures for the problems ---------- */
var FIGS={
 q8:function(host){var svg=el("svg",{role:"img","aria-label":"the part of the parabola y = 9 - x squared in the first quadrant, with the tangent at a point P; the tangent and the two axes enclose a shaded triangle"},host);
   var F=new Frame(svg,{xmin:-0.5,xmax:7,ymin:-1,ymax:13,xlab:1,ylab:2,box:false});var a=1.6,yi=a*a+9,xi=yi/(2*a);
   poly(F,[[0,0],[xi,0],[0,yi]],"g-shadeA");
   F.path(function(x){return 9-x*x;},"g-curve",0,3);
   F.line(0,yi,xi,0,"g-tan");
   F.dot(a,9-a*a,"g-dot2",3.8);F.label(a,9-a*a,"P(a, 9 − a²)","g-readB",7,-4);},
 q10:function(host){var svg=el("svg",{role:"img","aria-label":"the arch of y = sin x from 0 to pi, with the area under it between x = a and x = a + pi/2 shaded"},host);
   var F=new Frame(svg,{xmin:-0.2,xmax:3.5,ymin:-0.15,ymax:1.25,xstep:Math.PI/4,xlab:100,ystep:.5,ylab:.5,box:false});var a=0.5,b=a+Math.PI/2;
   var pts=[[a,0]];for(var i=0;i<=60;i++){var t=a+(b-a)*i/60;pts.push([t,Math.sin(t)]);}pts.push([b,0]);poly(F,pts,"g-shadeA");
   F.path(function(x){return Math.sin(x);},"g-curve",0,Math.PI);
   [["π/4",1],["π/2",2],["3π/4",3],["π",4]].forEach(function(p){el("text",{"class":"g-lbl",x:F.sx(p[1]*Math.PI/4),y:F.sy(0)+12,"text-anchor":"middle"},svg,p[0]);});
   F.label(a,0,"a","g-readA",3,-5);F.label(b,0,"a + π/2","g-readA",-3,-5,"end");},
 q11:function(host){var svg=el("svg",{role:"img","aria-label":"the parabola y = 4 - x squared above the x-axis, with a rectangle whose base is on the x-axis and whose top corners M and M prime are on the parabola"},host);
   var F=new Frame(svg,{xmin:-2.5,xmax:2.5,ymin:-0.5,ymax:4.6,xlab:1,ylab:1,box:false});var m=0.8,hh=4-m*m;
   poly(F,[[-m,0],[m,0],[m,hh],[-m,hh]],"g-shadeA");
   F.path(function(x){return 4-x*x;},"g-curve",-2,2);
   F.dot(m,hh,"g-dot2",3.6);F.label(m,hh,"M(x, 4 − x²)","g-readB",6,-5);
   F.dot(-m,hh,"g-dot2",3.6);F.label(-m,hh,"M′(−x, 4 − x²)","g-readB",-6,-5,"end");}
};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_f8" */
  var mark='[data-s67="s7_m5_f8"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
