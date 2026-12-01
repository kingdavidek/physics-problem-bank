/* s7_m5_f6: the graphs of S7_M5_F6, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* "= v" when the shown value is exact, "≈ v" when it is rounded */
function eqv(v,d){var p=Math.pow(10,d),r=Math.round(v*p)/p;if(Math.abs(v-r)<1e-9)return "= "+num(v,d);var t=Math.abs(r)<1e-12?(0).toFixed(d):r.toFixed(d);return "≈ "+t.replace("-",MINUS);}
var EXPLORERS={
 /* Key idea 1: vertical asymptote of (x + 3)/(x - 1); hole of (x^2 - x)/(x - 1) */
 vasym:{aria:"interactive graph of a vertical asymptote at x = 1",frame:{xmin:-3,xmax:5,ymin:-10,ymax:10,xstep:1,xlab:1,ystep:2,ylab:2},
  sliders:[{id:"x",min:-2,max:4,step:.05,value:0,dec:2}],
  choice:{id:"f",label:"function",options:["(x + 3)/(x − 1)","(x² − x)/(x − 1)"],value:"(x + 3)/(x − 1)"},
  fix:function(P,set){set("x",Math.round(P.x*20)/20);},
  tour:function(){return [{to:{x:0},ms:600},{to:{x:.9},ms:2000},{to:{x:.95},ms:900},{to:{x:3},ms:1400},{to:{x:1.1},ms:2000},{to:{x:1.05},ms:900}];},
  draw:function(F,P){var x=Math.round(P.x*100)/100,hole=P.f.charAt(2)==="²",e=1e-3,o=F.o;
   if(hole){
    F.path(function(t){return t;},"g-curve",o.xmin,1-e);F.path(function(t){return t;},"g-curve",1+e,o.xmax);
    F.dot(1,1,"g-open",4);F.label(1,1,"hole (1, 1)","g-read",8,14);
    if(x===1)return {box:"x = 1: f(1) is not defined; f(x) → 1: a hole",
     html:"<b>"+I("x")+" = 1</b>: the top and the bottom are both 0, so "+I("f")+"(1) is not defined.<br>The bracket ("+I("x")+" "+MINUS+" 1) cancels: "+I("f")+"("+I("x")+") = "+I("x")+" for "+I("x")+" ≠ 1, so "+I("f")+"("+I("x")+") → 1 as "+I("x")+" → 1.<br>There is a <b>hole</b> at (1, 1), not an asymptote."};
    F.dot(x,x,"g-dot2",4.2);
    return {box:"x = "+num(x,2)+": f(x) = "+num(x,2)+"; hole at (1, 1), no asymptote",
     html:"<b>"+I("x")+" = "+num(x,2)+"</b> ("+(x<1?"left":"right")+" of 1): "+I("f")+"("+I("x")+") = "+I("x")+"("+I("x")+" "+MINUS+" 1)/("+I("x")+" "+MINUS+" 1) = "+I("x")+" = <b>"+num(x,2)+"</b>.<br>As "+I("x")+" → 1 from either side, "+I("f")+"("+I("x")+") → 1: a <b>hole</b> at (1, 1), not an asymptote."};}
   var f=function(t){return (t+3)/(t-1);};
   F.line(1,o.ymin,1,o.ymax,"g-dash");F.line(o.xmin,1,o.xmax,1,"g-dash");
   F.label(1,-9,"x = 1","g-lbl",4,0);F.label(-2.9,1,"y = 1","g-lbl",0,-5);
   F.path(f,"g-curve",o.xmin,1-e);F.path(f,"g-curve",1+e,o.xmax);
   if(x===1)return {box:"x = 1: f is not defined (the bottom is 0)",
    html:"<b>"+I("x")+" = 1</b>: the bottom is 0 and the top is 4, so "+I("f")+"(1) is not defined.<br>From the left "+I("f")+"("+I("x")+") → "+MINUS+"∞, from the right "+I("f")+"("+I("x")+") → +∞: the line "+I("x")+" = 1 is a <b>vertical asymptote</b>."};
   var top=Math.round((x+3)*100)/100,bot=Math.round((x-1)*100)/100,v=top/bot,left=x<1;
   F.dot(x,v,"g-dot2",4.2);
   var where=v>o.ymax?" (above the window)":v<o.ymin?" (below the window)":"";
   return {box:"x = "+num(x,2)+": f(x) "+eqv(v,2)+(left?"; f(x) → −∞ as x → 1⁻":"; f(x) → +∞ as x → 1⁺"),
    html:"<b>"+I("x")+" = "+num(x,2)+"</b> ("+(left?"left":"right")+" of 1): top = "+num(top,2)+", bottom = "+num(bot,2)+" ("+(bot<0?"negative":"positive")+").<br>"+I("f")+"("+I("x")+") = "+num(top,2)+"/"+(bot<0?"("+num(bot,2)+")":num(bot,2))+" "+eqv(v,2)+where+".<br>"+
     (left?"As "+I("x")+" → 1<sup>"+MINUS+"</sup>, the top tends to 4 and the bottom tends to 0<sup>"+MINUS+"</sup>, so "+I("f")+"("+I("x")+") → <b>"+MINUS+"∞</b>."
          :"As "+I("x")+" → 1<sup>+</sup>, the top tends to 4 and the bottom tends to 0<sup>+</sup>, so "+I("f")+"("+I("x")+") → <b>+∞</b>.")};}},

 /* Key idea 2: horizontal asymptote and the sign of f(x) - L */
 hasym:{aria:"interactive graph of a horizontal asymptote and the gap f(x) minus L",frame:{xmin:-15,xmax:15,ymin:-2.5,ymax:3.5,xstep:5,xlab:5,ystep:.5,ylab:1},
  sliders:[{id:"x",min:-15,max:15,step:.25,value:6,dec:2}],
  choice:{id:"f",label:"function",options:["(x² + 4x)/(x² + 1)","(2x² − 3)/(x² + 2)"],value:"(x² + 4x)/(x² + 1)"},
  fix:function(P,set){set("x",Math.round(P.x*4)/4);},
  tour:function(){return [{to:{x:.25},ms:1800},{to:{x:.25},ms:700},{to:{x:15},ms:2600},{to:{x:-15},ms:3800},{to:{x:6},ms:2200}];},
  draw:function(F,P){var x=Math.round(P.x*100)/100,first=P.f.indexOf("4x")>0,o=F.o,L,f,n,d,ft,lt;
   if(first){L=1;f=function(t){return (t*t+4*t)/(t*t+1);};n=Math.round((4*x-1)*100)/100;d=Math.round((x*x+1)*10000)/10000;ft="(4"+I("x")+" "+MINUS+" 1)/("+I("x")+"² + 1)";}
   else {L=2;f=function(t){return (2*t*t-3)/(t*t+2);};n=-7;d=Math.round((x*x+2)*10000)/10000;ft=MINUS+"7/("+I("x")+"² + 2)";}
   var g=n/d,y=L+g;
   F.line(o.xmin,L,o.xmax,L,"g-dash");F.label(-14.6,L,"y = "+L,"g-lbl",0,first?-5:12);
   F.path(f,"g-curve");
   if(first){F.dot(.25,1,"g-dot",3);}
   if(Math.abs(g)>1e-12)F.line(x,L,x,y,g>0?"g-up":"g-down");
   F.dot(x,y,"g-dot2",4.2);
   var pos=Math.abs(g)<1e-12?"= 0: the curve <b>crosses</b> "+I("y")+" = 1 here, at (¼, 1)."
     :(g>0?"&gt; 0: the curve is <b>above</b> "+I("y")+" = "+L+".":"&lt; 0: the curve is <b>below</b> "+I("y")+" = "+L+".");
   return {box:"x = "+num(x,2)+": f(x) − "+L+" "+eqv(g,3)+(Math.abs(g)<1e-12?": crosses y = 1":g>0?": above y = "+L:": below y = "+L),
    html:"<b>"+I("x")+" = "+num(x,2)+"</b>: "+I("f")+"("+I("x")+") "+MINUS+" "+L+" = "+ft+" = "+num(n,2)+"/"+num(d,4)+" "+(Math.abs(g)<1e-12?"":eqv(g,3)+" ")+pos+
     "<br>As "+I("x")+" → +∞ or "+I("x")+" → "+MINUS+"∞ the gap tends to 0: "+I("y")+" = "+L+" is the horizontal asymptote at both ends."};}},

 /* Key idea 3: oblique asymptote of a fraction, written as ax + b + r/(x - c) */
 oblique:{aria:"interactive graph of an oblique asymptote and the gap between the curve and the line",frame:{xmin:-6,xmax:8,ymin:-20,ymax:16,xstep:1,xlab:2,ystep:4,ylab:4},
  sliders:[{id:"x",min:-6,max:8,step:.25,value:3,dec:2}],
  choice:{id:"f",label:"function",options:["(2x² − 3x + 1)/(x + 1)","(x² − x + 2)/(x − 2)"],value:"(2x² − 3x + 1)/(x + 1)"},
  fix:function(P,set){set("x",Math.round(P.x*4)/4);},
  tour:function(){return [{to:{x:3},ms:500},{to:{x:8},ms:2200},{to:{x:-.5},ms:2600},{to:{x:-6},ms:2600},{to:{x:3},ms:2600}];},
  draw:function(F,P){var x=Math.round(P.x*100)/100,A=P.f.charAt(1)==="2",o=F.o,e=1e-3;
   var a=A?2:1,b=A?-5:1,r=A?6:4,c=A?-1:2,lt=A?"2"+I("x")+" "+MINUS+" 5":I("x")+" + 1",ltp=A?"2x − 5":"x + 1",gt=A?"6/("+I("x")+" + 1)":"4/("+I("x")+" "+MINUS+" 2)",gtp=A?"6/(x + 1)":"4/(x − 2)";
   var f=function(t){return a*t+b+r/(t-c);};
   F.line(c,o.ymin,c,o.ymax,"g-dash");F.line(o.xmin,a*o.xmin+b,o.xmax,a*o.xmax+b,"g-dash");
   F.label(c,15,"x = "+num(c),"g-lbl",-4,4,"end");F.label(5,a*5+b,"y = "+ltp,"g-lbl",0,16);
   F.path(f,"g-curve",o.xmin,c-e);F.path(f,"g-curve",c+e,o.xmax);
   if(x===c)return {box:"x = "+num(c)+": f is not defined (the bottom is 0)",
    html:"<b>"+I("x")+" = "+num(c)+"</b>: the bottom is 0 and the top is not, so "+I("f")+" is not defined here. The line "+I("x")+" = "+num(c)+" is a <b>vertical asymptote</b>.<br>"+I("f")+"("+I("x")+") = "+lt+" + "+gt+": the oblique asymptote is <b>"+I("y")+" = "+lt+"</b>."};
   var l=Math.round((a*x+b)*100)/100,dx=Math.round((x-c)*100)/100,g=r/dx,y=l+g;
   F.line(x,l,x,y,g>0?"g-up":"g-down");F.dot(x,y,"g-dot2",4.2);
   var where=y>o.ymax?" (above the window)":y<o.ymin?" (below the window)":"";
   return {box:"f(x) = "+ltp+" + "+gtp+"; gap at x = "+num(x,2)+": "+eqv(g,3).replace("= ",""),
    html:I("f")+"("+I("x")+") = "+lt+" + "+gt+".<br><b>"+I("x")+" = "+num(x,2)+"</b>: the line gives "+lt+" = "+num(l,2)+"; the gap is "+gt+" = "+r+"/"+(dx<0?"("+num(dx,2)+")":num(dx,2))+" "+eqv(g,3)+", so "+I("f")+"("+I("x")+") "+eqv(y,3)+where+".<br>"+
     (g>0?"The gap is positive: the curve is <b>above</b> the line.":"The gap is negative: the curve is <b>below</b> the line.")+" As "+I("x")+" → ±∞ the gap tends to 0: "+I("y")+" = "+lt+" is the oblique asymptote."};}},

 /* Key idea 4: a = lim f(x)/x, b = lim (f(x) - ax) */
 general:{aria:"interactive graph comparing a curve with the line y = x",frame:{xmin:0,xmax:12,ymin:-4,ymax:14,xstep:1,xlab:2,ystep:2,ylab:2},
  sliders:[{id:"x",min:.5,max:12,step:.5,value:4,dec:1}],
  choice:{id:"f",label:"function",options:["x + (ln x)/x","x − 2 ln x"],value:"x + (ln x)/x"},
  fix:function(P,set){set("x",Math.round(P.x*2)/2);},
  tour:function(){return [{to:{x:.5},ms:1400},{to:{x:1},ms:900},{to:{x:12},ms:4000},{to:{x:4},ms:1800}];},
  draw:function(F,P){var x=Math.round(P.x*10)/10,A=P.f.indexOf("/")>0,o=F.o;
   var f=A?function(t){return t+Math.log(t)/t;}:function(t){return t-2*Math.log(t);};
   F.line(0,0,12,12,"g-dash");F.label(11.8,11.8,"y = x","g-lbl",0,14,"end");
   F.path(f,"g-curve",.02,12);
   var q,g,lx=Math.log(x);
   if(A){q=1+lx/(x*x);g=lx/x;}else{q=1-2*lx/x;g=-2*lx;}
   var y=x+g;
   if(Math.abs(g)>1e-12)F.line(x,x,x,y,g>0?"g-up":"g-down");
   F.dot(x,y,"g-dot2",4.2);
   var X=num(x,1);
   if(A){
    var pos=Math.abs(g)<1e-12?"The gap is 0: the curve meets the line at (1, 1).":g>0?"The gap is positive here: the curve is <b>above</b> the line.":"The gap is negative here: the curve is <b>below</b> the line.";
    return {box:"x = "+X+": f(x) − x = (ln x)/x "+eqv(g,3)+", tends to 0",
     html:"<b>"+I("x")+" = "+X+"</b>: "+I("f")+"("+I("x")+")/"+I("x")+" = 1 + (ln "+I("x")+")/"+I("x")+"² "+eqv(q,3)+". As "+I("x")+" → +∞ this tends to 1, so <b>"+I("a")+" = 1</b>.<br>"+
      I("f")+"("+I("x")+") "+MINUS+" "+I("x")+" = (ln "+I("x")+")/"+I("x")+" "+eqv(g,3)+". As "+I("x")+" → +∞ this tends to 0, so <b>"+I("b")+" = 0</b>: the asymptote is <b>"+I("y")+" = "+I("x")+"</b>.<br>"+pos};}
   return {box:"x = "+X+": f(x) − x = −2 ln x "+eqv(g,3)+", tends to −∞",
    html:"<b>"+I("x")+" = "+X+"</b>: "+I("f")+"("+I("x")+")/"+I("x")+" = 1 "+MINUS+" (2 ln "+I("x")+")/"+I("x")+" "+eqv(q,3)+". As "+I("x")+" → +∞ this tends to 1, so <b>"+I("a")+" = 1</b>.<br>"+
     I("f")+"("+I("x")+") "+MINUS+" "+I("x")+" = "+MINUS+"2 ln "+I("x")+" "+eqv(g,3)+". As "+I("x")+" → +∞ this tends to "+MINUS+"∞, so there is no number "+I("b")+": <b>no oblique asymptote</b>."};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_f6" */
  var mark='[data-s67="s7_m5_f6"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
