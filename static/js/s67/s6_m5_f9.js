/* s6_m5_f9: the graphs of S6_M5_F9, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- F9 helpers ---------- */
function grp(s){return s.replace(/^(−?)(\d+)/,function(m,sg,d){return d.length>4?sg+d.replace(/\B(?=(\d{3})+(?!\d))/g," "):m;});}
function cl(v){return Math.round(v*1e9)/1e9;}
function nm(v,d){if(d==null)d=2;var p=Math.pow(10,d);if(Math.round(Math.abs(v)*p)===0)return "0";return grp(v<0?MINUS+num(-v,d):num(v,d));} /* rounds halves away from 0 */
function isEx(v,d){var p=Math.pow(10,d);return Math.abs(v-Math.round(v*p)/p)<1e-9;}
function eqs(v,d){return (isEx(v,d)?"= ":"≈ ")+nm(v,d);}
function snap(v,st){return cl(Math.round(v/st)*st);}
/* number in brackets when negative, for substitutions such as 1.5·(−1)² */
function pn(v,d){var s=nm(v,d);return v<0?"("+s+")":s;}
/* (x − a) with the sign written out */
function xma(a,d){a=cl(a);return a===0?I("x"):"("+I("x")+(a>0?" − ":" + ")+num(Math.abs(a),d)+")";}
/* y = mx + p, printed as it should be written */
function lin(m,p,d){m=cl(m);p=cl(p);var s;
  if(m===0)return I("y")+" = "+nm(p,d);
  s=I("y")+" = "+(m===1?"":m===-1?MINUS:nm(m,d))+I("x");
  if(p!==0)s+=(p>0?" + ":" − ")+nm(Math.abs(p),d);
  return s;}
function plain(s){return s.replace(/<\/?[^>]+>/g,"");}

/* ---------- the explorers ---------- */
var EXPLORERS={
 /* Key idea 1: the slope of PQ tends to the derivative */
 firstp:{aria:"interactive graph: the line through P and Q on a curve, and its slope as h gets closer to 0",frame:{xmin:-1,xmax:4,ymin:-1,ymax:10,xlab:1,ylab:2},
  choice:{id:"f",label:"function",options:["y = x²","y = 1/x"],value:"y = x²"},
  sliders:[{id:"a",label:"<i>a</i>",min:.5,max:2.5,step:.5,value:2,dec:1},{id:"h",label:"<i>h</i>",min:-1.5,max:1.5,step:.01,value:1,dec:2}],
  fix:function(P,set){set("a",Math.min(2.5,Math.max(.5,snap(P.a,.5))));var h=Math.round(P.h*100)/100;
   if(P.f==="y = 1/x"&&P.a+h<.1)h=cl(.1-P.a);set("h",cl(h));},
  tour:function(){return [{to:{a:2,h:1},ms:500},{to:{h:.5}},{to:{h:.1}},{to:{h:.01}},{to:{h:-1},ms:1600},{to:{h:-.1}},{to:{h:-.01}},{to:{h:1},ms:1400}];},
  draw:function(F,P){var inv=P.f==="y = 1/x",a=P.a,h=P.h,b=cl(a+h);
   var f=inv?function(x){return 1/x;}:function(x){return x*x;};
   if(inv)F.path(f,"g-curve",.05,4);else F.path(f,"g-curve");
   var fa=f(a),d1=inv?-1/(a*a):2*a,as=num(a,1),hs=num(h,2),bs=num(b,2);
   F.path(function(x){return fa+d1*(x-a);},"g-tandash");
   F.dot(a,fa,"g-dot",4);F.label(a,fa,"P","g-readA",-12,-4);
   var lim="As "+I("h")+" gets closer to 0, the slope of PQ gets closer to the slope of the tangent, <b>"+I("f")+"′("+as+") "+eqs(d1,3)+"</b>.";
   var fn=inv?"1/"+I("x"):I("x")+"²",fas=inv?eqs(fa,3):"= "+nm(fa,2);
   var head=I("f")+"("+I("x")+") = "+fn+", "+I("a")+" = "+as+": P = ("+as+", "+(inv?nm(fa,3):nm(fa,2))+")"+(inv&&!isEx(fa,3)?" (rounded)":"")+".<br>";
   if(h===0){
    return {box:"h = 0: Q = P, no line PQ (0/0). f′("+as+") "+eqs(d1,3),
     html:head+"<b>"+I("h")+" = 0:</b> Q is the same point as P, so there is no line PQ: the fraction is 0/0. Move "+I("h")+" away from 0 (on either side).<br>"+lim};}
   var fb=f(b),m=inv?-1/(a*b):cl(2*a+h);
   F.path(function(x){return fa+m*(x-a);},"g-sec");
   var off=fb>10||fb<-1,qd=F.dot(b,fb,"g-dot2",4);if(qd)F.label(b,fb,"Q","g-readB",6,-4);
   var side=h>0?"Q to the right of P":"Q to the left of P",line2;
   if(inv){
    line2="Slope of PQ = ("+I("f")+"("+bs+") − "+I("f")+"("+as+"))/"+pn(h,2)+". Simplified first (Example 2), this is −1/("+I("a")+"("+I("a")+" + "+I("h")+")) = −1/("+as+"·"+bs+") <b>"+eqs(m,3)+"</b>."+(b===.1&&h<0?"<br>Q cannot move further left: "+I("x")+" = 0 is not in the domain of 1/"+I("x")+".":"");
   }else{
    line2="Slope of PQ = ("+I("f")+"("+bs+") − "+I("f")+"("+as+"))/"+pn(h,2)+" = ("+nm(fb,4)+" − "+nm(fa,2)+")/"+pn(h,2)+" = <b>"+nm(m,2)+"</b>. Simplified first, this is 2"+I("a")+" + "+I("h")+" = 2·"+as+" + "+pn(h,2)+".";
   }
   return {box:"h = "+hs+": slope of PQ "+eqs(m,3)+", f′("+as+") "+eqs(d1,3),
    html:head+"<b>"+I("h")+" = "+hs+"</b> ("+side+"): Q = ("+bs+", "+(inv?nm(fb,3):nm(fb,4))+")"+(inv&&!isEx(fb,3)?" (rounded)":"")+(off?", above the graph area":"")+".<br>"+line2+"<br>"+lim};}},

 /* Key idea 2: the equation of the tangent */
 tangent:{aria:"interactive graph: the tangent to a curve at x = a and its equation",frame:{xmin:-2.5,xmax:2.5,ymin:-3,ymax:4,xlab:1,ylab:1},
  choice:{id:"f",label:"curve",options:["0.5x³ − 2x + 1","−0.5x² + x + 2"],value:"0.5x³ − 2x + 1"},
  sliders:[{id:"a",label:"<i>a</i>",min:-2,max:2,step:.1,value:-1,dec:1}],
  fix:function(P,set){set("a",cl(Math.round(P.a*10)/10));},
  tour:function(){return [{to:{a:-1},ms:500},{to:{a:-2},ms:1200},{to:{a:-1.2},ms:1400},{to:{a:1},ms:2000},{to:{a:1},ms:900},{to:{a:2},ms:1200},{to:{a:-1},ms:1600}];},
  draw:function(F,P){var cub=P.f.charAt(0)==="0",a=P.a,as=num(a,1);
   var f=cub?function(x){return .5*x*x*x-2*x+1;}:function(x){return -.5*x*x+x+2;};
   var fa=cl(f(a)),m=cl(cub?1.5*a*a-2:1-a),p=cl(fa-a*m);
   F.path(f,"g-curve");F.path(function(x){return m*(x-a)+fa;},"g-tan");
   var x2=a<=1.4?a+1:a-1,dir=a<=1.4?1:-1;
   F.line(a,fa,a+dir,fa,"g-run");F.line(a+dir,fa,a+dir,fa+dir*m,"g-run");
   F.dot(a,fa,"g-dot",4);
   var fx=cub?"0.5"+I("x")+"³ − 2"+I("x")+" + 1":MINUS+"0.5"+I("x")+"² + "+I("x")+" + 2";
   var dfx=cub?"1.5"+I("x")+"² − 2":"1 − "+I("x");
   var s1=cub?"0.5·"+pn(a,1)+"³ − 2·"+pn(a,1)+" + 1":MINUS+"0.5·"+pn(a,1)+"² + "+pn(a,1)+" + 2";
   var s2=cub?"1.5·"+pn(a,1)+"² − 2":"1 − "+pn(a,1);
   var html=I("f")+"("+I("x")+") = "+fx+", "+I("a")+" = "+as+".<br>"+
    "<b>Step 1:</b> "+I("f")+"("+as+") = "+s1+" = "+nm(fa,4)+".<br>"+
    "<b>Step 2:</b> "+I("f")+"′("+I("x")+") = "+dfx+", so the slope is "+I("f")+"′("+as+") = "+s2+" = <b>"+nm(m,4)+"</b>.<br>";
   var eq=lin(m,p,4),box;
   if(m===0){
    html+="<b>Step 3:</b> "+I("f")+"′("+as+") = 0: the tangent is <b class='okc'>horizontal</b>, the line <b>"+eq+"</b>.";
    box="a = "+as+": f′(a) = 0, horizontal tangent "+plain(eq);
   }else{
    var c=(m===1?"":m===-1?MINUS:nm(m,4));
    html+="<b>Step 3:</b> "+I("y")+" = "+c+xma(a,1)+(fa===0?"":(fa>0?" + ":" − ")+nm(Math.abs(fa),4))+", so the tangent is <b>"+eq+"</b>.";
    if(cub&&Math.abs(m)<.2)html+="<br>The tangent is close to horizontal. It is exactly horizontal where "+I("f")+"′("+I("a")+") = 0, at "+I("a")+" = ±2/√3 ≈ ±1.15.";
    box="a = "+as+": tangent "+plain(eq);
   }
   return {box:box,html:html};}},

 /* Key idea 3: the graph of f′ */
 fprime:{aria:"interactive graph of f(x) = (x cubed - 12x)/8 with its tangent, and the graph of its derivative",frame:{xmin:-3,xmax:3,ymin:-2.5,ymax:2.5,xlab:1,ylab:1},
  sliders:[{id:"x",label:"<i>x</i>",min:-3,max:3,step:.1,value:-2.5,dec:1}],
  fix:function(P,set){set("x",cl(Math.round(P.x*10)/10));},
  tour:function(){return [{to:{x:-2.5},ms:500},{to:{x:-2},ms:1000},{to:{x:-2},ms:900},{to:{x:0},ms:1600},{to:{x:2},ms:1600},{to:{x:2},ms:900},{to:{x:2.8},ms:1000}];},
  draw:function(F,P){var x0=P.x,xs=num(x0,1);
   var f=function(x){return (x*x*x-12*x)/8;},d=function(x){return 3*(x*x-4)/8;};
   F.path(f,"g-up",-3,-2);F.path(f,"g-down",-2,2);F.path(f,"g-up",2,3);
   F.path(d,"g-curve2");
   var y0=f(x0),m=cl(d(x0));
   F.path(function(x){return y0+m*(x-x0);},"g-tan",x0-1,x0+1);
   F.line(x0,y0,x0,m,"g-cursor");
   F.dot(x0,y0,"g-dot",4);F.dot(x0,m,"g-dot2",4);
   F.label(.3,-1.95,"f′","g-readB",0,0);F.label(-1,1.75,"f","g-readA",0,0);
   var html=I("f")+"("+I("x")+") = ("+I("x")+"³ − 12"+I("x")+")/8 and "+I("f")+"′("+I("x")+") = 3("+I("x")+"² − 4)/8.<br>"+
    "<b>"+I("x")+" = "+xs+":</b> the slope of the tangent is "+I("f")+"′("+xs+") = 3("+pn(x0,1)+"² − 4)/8 <b>"+eqs(m,3)+"</b>.<br>",box;
   if(m===0){html+="<b class='okc'>"+I("f")+"′("+xs+") = 0:</b> the tangent is horizontal. The graph of "+I("f")+"′ crosses the "+I("x")+"-axis here, and "+I("f")+" changes from "+(x0<0?"increasing to decreasing":"decreasing to increasing")+".";box="x = "+xs+": f′(x) = 0, horizontal tangent";}
   else if(m>0){html+="The slope is positive: "+I("f")+" is <b>increasing</b> here, and the graph of "+I("f")+"′ is above the "+I("x")+"-axis.";box="x = "+xs+": f′(x) "+eqs(m,3)+" > 0, f is increasing";}
   else{html+="The slope is negative: "+I("f")+" is <b>decreasing</b> here, and the graph of "+I("f")+"′ is below the "+I("x")+"-axis.";box="x = "+xs+": f′(x) "+eqs(m,3)+" < 0, f is decreasing";}
   return {box:box,html:html};}},

 /* Key idea 4: the power rule */
 power:{aria:"interactive graph of y = x to the power n with its tangent at a point",frame:{xmin:0,xmax:4,ymin:-1,ymax:8,xlab:1,ylab:1},
  sliders:[{id:"n",label:"<i>n</i>",min:-2,max:3,step:.5,value:.5,dec:1},{id:"x",label:"<i>x</i>",min:.5,max:3.5,step:.5,value:2,dec:1}],
  fix:function(P,set){set("n",Math.min(3,Math.max(-2,snap(P.n,.5))));set("x",Math.min(3.5,Math.max(.5,snap(P.x,.5))));},
  tour:function(){return [{to:{n:.5,x:2},ms:500},{to:{n:2},ms:1400},{to:{n:3},ms:1000},{to:{n:1},ms:1400},{to:{n:0},ms:1000},{to:{n:-1},ms:1200},{to:{x:1},ms:1200},{to:{n:.5,x:2},ms:1400}];},
  draw:function(F,P){var n=P.n,x0=P.x,xs=num(x0,1),ns=num(n,1),n1=cl(n-1);
   var f=function(x){return Math.pow(x,n);};
   var tidy={"-2":"1/"+I("x")+"²","-1.5":"1/("+I("x")+"√"+I("x")+")","-1":"1/"+I("x"),"-0.5":"1/√"+I("x"),"0":"1","0.5":"√"+I("x"),"1":I("x"),"1.5":I("x")+"√"+I("x"),"2":I("x")+"²","2.5":I("x")+"²√"+I("x"),"3":I("x")+"³"};
   function pw(e){e=cl(e);if(e===1)return I("x");return I("x")+"<sup>"+num(e,1)+"</sup>";}
   F.path(f,"g-curve",.02,4);
   var y0=f(x0),m=n*Math.pow(x0,n1);
   F.path(function(x){return y0+m*(x-x0);},"g-tan");
   F.dot(x0,y0,"g-dot",4);
   var key=String(n).replace("−","-"),html,box;
   var off=(y0>8)?" The point ("+xs+", "+nm(y0,3)+") is above the graph area.":"";
   if(n===0){html=I("y")+" = "+I("x")+"<sup>0</sup> = 1, a constant: "+I("y")+"′ = 0. The tangent at every point is horizontal, slope <b>0</b>.";box="n = 0: y = 1, the derivative is 0";}
   else if(n===1){html=I("y")+" = "+I("x")+", a straight line: "+I("y")+"′ = 1·"+I("x")+"<sup>0</sup> = 1. The slope is <b>1</b> at every point.";box="n = 1: y = x, slope 1 everywhere";}
   else{
    var dtidy={"-2":"−2/"+I("x")+"³","-1.5":"−1.5/("+I("x")+"²√"+I("x")+")","-1":"−1/"+I("x")+"²","-0.5":"−1/(2"+I("x")+"√"+I("x")+")","0.5":"1/(2√"+I("x")+")","1.5":"1.5√"+I("x"),"2":"2"+I("x"),"2.5":"2.5"+I("x")+"√"+I("x"),"3":"3"+I("x")+"²"}[key];
    html=I("y")+" = "+pw(n)+(n===2||n===3?"":" = "+tidy[key])+".<br>Power rule: "+I("y")+"′ = "+ns+"·"+pw(n1)+(n===2||n===3?" = "+dtidy:" = "+dtidy)+".<br>"+
     "At "+I("x")+" = "+xs+": slope of the tangent = "+ns+"·"+xs+"<sup>"+num(n1,1)+"</sup> <b>"+eqs(m,3)+"</b>."+off;
    box="n = "+ns+", x = "+xs+": slope of the tangent "+eqs(m,3);
   }
   return {box:box,html:html};}}
};

/* ---------- static figures ---------- */
var FIGS={
 qc4:function(host){var svg=el("svg",{role:"img","aria-label":"graph of the derivative f′ for x from -1 to 4: a parabola that opens down, crossing the x-axis at x = 0 and x = 3, highest at (1.5, 2.25), with f′(-1) = -4 and f′(4) = -4"},host);
   var F=new Frame(svg,{xmin:-1.5,xmax:4.5,ymin:-4.5,ymax:3,xlab:1,ylab:1,box:false});
   F.path(function(x){return x*(3-x);},"g-curve",-1,4);F.dot(0,0,"g-dot2");F.dot(3,0,"g-dot2");F.label(3.2,1.9,"y = f′(x)","g-readA",0,0);}
};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_f9" */
  var mark='[data-s67="s6_m5_f9"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
