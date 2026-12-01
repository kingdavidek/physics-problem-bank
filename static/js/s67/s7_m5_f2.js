/* s7_m5_f2: the graphs of S7_M5_F2, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
  var W=340,L=30,R=324,T=34,B=224;
  if(o.square)B=T+Math.round((o.ymax-o.ymin)*(R-L)/(o.xmax-o.xmin)); /* F2: equal scale on both axes (reflections in y = x) */
  var H=o.box===false?B+16:B+44;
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
  if(o.box!==false){el("rect",{"class":"g-box",x:8,y:B+18,width:324,height:17,rx:3},svg);this.boxText=el("text",{"class":"g-read",x:12,y:B+30},svg);}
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
var EXPLORERS=(function(){
 /* ---- helpers for this lesson (composite and inverse functions) ---- */
 function q1(v){return Math.round(v*10)/10;}               /* snap to the 0.1 step */
 function q2(v){return Math.round(v*2)/2;}                 /* snap to the 0.5 step */
 function r2(v){return Math.round(v*100)/100;}
 function exact(v){return Math.abs(r2(v)-v)<1e-9;}
 function eqv(v,d){return (exact(v)?" = ":" ≈ ")+num(v,d==null?2:d);}  /* "= 3" or "≈ 2.12" */
 function par(v){return v<0?"("+num(v,2)+")":num(v,2);}  /* negative numbers in brackets when substituted */
 var X=I("x");
 function nw(t){return "<span style=\"white-space:nowrap\">"+t+"</span>";}
 function arrow(F,x1,x2,y){F.seg(x1,y,x2-4,y,"g-line");el("path",{"class":"g-arrow",d:"M"+(x2-6)+","+(y-4)+" L"+x2+","+y+" L"+(x2-6)+","+(y+4)+" Z"},F.dyn);}
 function token(F,x,y,t,cls){var w=Math.max(26,t.length*6.5+10);F.rect(x-w/2,y-11,w,22,cls||"g-token",11);F.text(x,y+4,t,"g-tokentxt");}
 function machine(F,x,y,w,hh,name,rule,formula){F.rect(x,y,w,hh,"g-machine",7);F.text(x+w/2,y+17,name,"g-readA");F.text(x+w/2,y+32,rule,"g-txt");F.text(x+w/2,y+46,formula,"g-lbl");}

 /* Key idea 1: f(x) = x², g(x) = x + 2 */
 var FN={f:{name:"f",rule:"square",formula:"x²",ev:function(v){return v*v;},show:function(v){return par(v)+"²";}},
         g:{name:"g",rule:"add 2",formula:"x + 2",ev:function(v){return v+2;},show:function(v){return num(v,0)+" + 2";}}};
 var FORM={"f∘g":"("+I("f")+"∘"+I("g")+")("+X+") = "+I("f")+"("+X+" + 2) = ("+X+" + 2)²",
           "g∘f":"("+I("g")+"∘"+I("f")+")("+X+") = "+I("g")+"("+X+"²) = "+X+"² + 2",
           "f∘f":"("+I("f")+"∘"+I("f")+")("+X+") = "+I("f")+"("+X+"²) = ("+X+"²)² = "+X+"⁴"};

 return {

 /* ---------- Key idea 1: composition, two machines ---------- */
 compose:{aria:"two function machines: a number goes through the inner function first, then the outer function",
  frame:{canvas:true,height:190},
  sliders:[{id:"n",label:"input <i>x</i>",min:-4,max:3,step:1,value:1,dec:0}],
  choice:{id:"op",label:"order",options:["f∘g","g∘f","f∘f"],value:"f∘g"},
  fix:function(P,set){set("n",Math.round(P.n));},
  tour:function(){return [{to:{n:-4},ms:900},{to:{n:3},ms:4200},{to:{n:1},ms:900}];},
  draw:function(F,P){var n=P.n,op=P.op,outer=FN[op.charAt(0)],inner=FN[op.charAt(2)];
   var m=inner.ev(n),r=outer.ev(m),io=I(outer.name),ii=I(inner.name),ns=num(n,0),ms=num(m,0),rs=num(r,0);
   F.text(170,20,"("+op+")("+ns+") = "+outer.name+"("+inner.name+"("+ns+"))","g-read");
   F.text(100,52,"1st: inner function","g-lbl");F.text(250,52,"2nd: outer function","g-lbl");
   var y=95;token(F,24,y,ns);arrow(F,45,60,y);
   machine(F,60,y-28,80,56,inner.name,inner.rule,inner.formula);arrow(F,140,156,y);token(F,176,y,ms);arrow(F,196,210,y);
   machine(F,210,y-28,80,56,outer.name,outer.rule,outer.formula);arrow(F,290,298,y);token(F,318,y,rs);
   var html="<b>("+io+"∘"+ii+")("+ns+") = "+io+"("+ii+"("+ns+"))</b><br>"+ii+" is the inner function: it acts first. "+nw(ii+"("+ns+") = "+inner.show(n)+" = "+ms+".")+"<br>"+
     "Then the outer function "+io+": "+nw(io+"("+ms+") = "+outer.show(m)+" = <b>"+rs+"</b>.")+"<br>Formula: "+FORM[op]+".";
   if(op!=="f∘f"){var other=op==="f∘g"?"g∘f":"f∘g",oo=FN[other.charAt(0)],oi=FN[other.charAt(2)],om=oi.ev(n),or=oo.ev(om);
     html+="<br>Other order: "+nw("("+I(other.charAt(0))+"∘"+I(other.charAt(2))+")("+ns+") = "+I(other.charAt(0))+"("+num(om,0)+") = "+num(or,0)+".")+" "+(or===r?"The same value at this "+X+".":"<b class='noc'>A different value</b>: the order matters.");}
   else html+="<br>"+I("f")+" is composed with itself: square, then square again.";
   return {box:"("+op+")("+ns+") = "+outer.name+"("+ms+") = "+rs,html:html};}},

 /* ---------- Key idea 2: the domain of a composite ---------- */
 domain:{aria:"interactive graph of the inner function with the domain of the composite shown on the x-axis",
  frame:{xmin:-3,xmax:5,ymin:-2,ymax:4,xlab:1,ylab:1},
  sliders:[{id:"x",min:-3,max:5,step:.1,value:2,dec:1}],
  choice:{id:"fn",label:"function",options:["ln(x² − 1)","(√(x − 2))²"],value:"ln(x² − 1)"},
  fix:function(P,set){set("x",q1(P.x));},
  tour:function(){return [{to:{x:2},ms:600},{to:{x:1.2},ms:1400},{to:{x:1},ms:900},{to:{x:-1},ms:2200},{to:{x:-1.5},ms:900},{to:{x:-3},ms:1400},{to:{x:2},ms:2400}];},
  draw:function(F,P){var x=P.x,xs=num(x,1),o=F.o,html,box;
   if(P.fn==="ln(x² − 1)"){
     var u=r2(x*x-1),us=num(u,2);
     F.path(function(t){return t*t-1;},"g-curve");F.label(2.25,3.3,"y = x² − 1","g-readA",0,0,"start");
     F.line(o.xmin,0,-1,0,"g-okbar");F.line(1,0,o.xmax,0,"g-okbar");F.line(-1,0,1,0,"g-nobar");
     F.dot(-1,0,"g-open",4);F.dot(1,0,"g-open",4);
     F.line(x,0,x,Math.max(o.ymin,Math.min(o.ymax,u)),"g-cursor");F.dot(x,u,u>0?"g-dot":"g-dot2",4.2);
     var calc=nw(X+"² "+MINUS+" 1 = "+par(x)+"² "+MINUS+" 1 = "+us);
     if(u>0){html="At "+X+" = "+xs+": "+calc+", which is positive. "+nw("ln "+us+" ≈ "+num(Math.log(u),2))+", so <b class='okc'>"+xs+" is in the domain</b>."+(u>o.ymax?" (The point is above the graph window.)":"");
       box="x = "+xs+": x² − 1 = "+us+" > 0, in the domain";}
     else if(u===0){html="At "+X+" = "+xs+": "+calc+". ln 0 is not defined, so <b class='noc'>"+xs+" is not in the domain</b> (open dot).";
       box="x = "+xs+": x² − 1 = 0, ln 0 is not defined";}
     else{html="At "+X+" = "+xs+": "+calc+". ln needs a positive number, so <b class='noc'>"+xs+" is not in the domain</b>.";
       box="x = "+xs+": x² − 1 = "+us+" < 0, not in the domain";}
     html="<b>"+I("h")+"("+X+") = ln("+X+"² "+MINUS+" 1)</b>: inner function "+X+"² "+MINUS+" 1, outer function ln.<br>"+html+"<br>Domain: "+X+"² "+MINUS+" 1 &gt; 0, so <b>]"+MINUS+"∞, "+MINUS+"1[ ∪ ]1, +∞[</b>.";
   }else{
     var d=q1(x-2),ds=num(d,1);
     F.path(function(t){return t-2;},"g-dash",o.xmin,2);F.label(1,-1.6,"y = x − 2 (simplified)","g-lbl",0,0,"start");
     F.path(function(t){return t-2;},"g-curve",2,o.xmax);F.label(2.3,3.4,"y = (√(x − 2))²","g-readA",0,0,"start");
     F.line(o.xmin,0,2,0,"g-nobar");F.line(2,0,o.xmax,0,"g-okbar");F.dot(2,0,"g-dot",4);
     F.line(x,0,x,d,"g-cursor");F.dot(x,d,d>=0?"g-dot":"g-dot2",4.2);
     var rt="√("+xs+" "+MINUS+" 2) = √"+(d<0?"("+ds+")":ds);
     if(d<0){html="At "+X+" = "+xs+": "+nw(rt)+" is not defined, so <b class='noc'>"+xs+" is not in the domain</b>, even though the simplified formula gives "+nw(xs+" "+MINUS+" 2 = "+ds+".");
       box="x = "+xs+": √("+ds+") is not defined";}
     else if(d===0){html="At "+X+" = 2: "+nw("√(2 "+MINUS+" 2) = √0 = 0")+", then 0² = 0. <b class='okc'>2 is in the domain</b> (filled dot).";
       box="x = 2: √0 = 0, then 0² = 0, in the domain";}
     else{var sq=Math.sqrt(d);html="At "+X+" = "+xs+": "+nw(rt+eqv(sq)+",")+" then "+nw("(√"+ds+")² = "+ds+" = "+xs+" "+MINUS+" 2.")+" <b class='okc'>"+xs+" is in the domain</b>.";
       box="x = "+xs+": √("+ds+")"+(exact(sq)?" = ":" ≈ ")+num(sq,2)+", in the domain";}
     html="<b>("+nw("√("+X+" "+MINUS+" 2)")+")²</b>: inner function √("+X+" "+MINUS+" 2), outer function: square.<br>"+html+"<br>Domain: <b>[2, +∞[</b>, not ℝ. Find the domain before you simplify.";
   }
   return {box:box,html:html};}},

 /* ---------- Key idea 3: the chain rule, with the tangent ---------- */
 chain:{aria:"interactive graph of a composite function with its tangent, and the chain rule worked out at x",
  frame:{xmin:-1,xmax:4,ymin:-1.5,ymax:3.5,xlab:1,ylab:1},
  sliders:[{id:"x",min:-1,max:4,step:.1,value:1,dec:1}],
  choice:{id:"fn",label:"function",options:["√(3x − 1)","cos³x","e^(sin x)"],value:"√(3x − 1)"},
  fix:function(P,set){set("x",q1(P.x));},
  tour:function(){return [{to:{x:1},ms:600},{to:{x:3},ms:1800},{to:{x:.4},ms:1800},{to:{x:0},ms:1200},{to:{x:-1},ms:900},{to:{x:1},ms:1600}];},
  draw:function(F,P){var x=P.x,xs=num(x,1),k=P.fn,hf,hv,dv,head,steps,box,o=F.o;
   function tangent(){F.line(x-1.4,hv-1.4*dv,x+1.4,hv+1.4*dv,"g-tan");F.dot(x,hv,"g-dot",4.2);}
   function slope(v){return Math.abs(v)<1e-12?"= 0":(Math.abs(v)<0.05&&!exact(v)?"≈ "+num(v,3):eqv(v,2).replace(" = ","= ").replace(" ≈ ","≈ "));}
   if(k==="√(3x − 1)"){
     hf=function(t){return 3*t-1>=0?Math.sqrt(3*t-1):NaN;};F.path(hf,"g-curve",1/3,o.xmax);F.dot(1/3,0,"g-dot2",3);
     F.label(3.9,2.3,"y = √(3x − 1)","g-readA",0,0,"end");
     head="<b>"+I("h")+"("+X+") = √(3"+X+" "+MINUS+" 1)</b><br>";
     var g=q1(3*x-1),gs=num(g,1);
     if(g<0)return {box:"x = "+xs+": 3x − 1 = "+gs+" < 0, h is not defined",
       html:head+"At "+X+" = "+xs+": "+nw("3·"+par(x)+" "+MINUS+" 1 = "+gs)+", and the square root of a negative number is not defined. So "+I("h")+" and "+I("h")+"′ are not defined here (the domain is "+X+" ≥ 1/3)."};
     hv=Math.sqrt(g);dv=3/(2*hv);tangent();
     steps="Step 1: inner function 3"+X+" "+MINUS+" 1 = "+nw("3·"+par(x)+" "+MINUS+" 1 = "+gs)+", its derivative is 3.<br>"+
       "Step 2: outer function √"+I("u")+", its derivative is 1/(2√"+I("u")+"): "+nw("1/(2√"+gs+")")+".<br>"+
       "Step 3: multiply by 3: "+nw("<b>"+I("h")+"′("+xs+") = 3/(2√"+gs+") "+slope(dv)+"</b>")+", the slope of the tangent.";
     box="h′("+xs+") = 3/(2√"+gs+") "+slope(dv)+": slope of the tangent";
   }else if(k==="cos³x"){
     hf=function(t){var c=Math.cos(t);return c*c*c;};F.path(hf,"g-curve");F.label(3.9,1.6,"y = cos³x","g-readA",0,0,"end");
     head="<b>"+I("h")+"("+X+") = cos³"+X+" = (cos "+X+")³</b><br>";
     var c=Math.cos(x),s=Math.sin(x);hv=c*c*c;dv=-3*c*c*s;tangent();
     if(x===0){steps="Step 1: inner function cos "+X+", its derivative is "+MINUS+"sin "+X+": "+nw(MINUS+"sin 0 = 0.")+"<br>Step 2: outer function "+I("u")+"³, its derivative is 3"+I("u")+"²: 3cos²0 = 3.<br>"+
       "Step 3: multiply: "+nw("<b>"+I("h")+"′(0) = 3·1·0 = 0</b>")+". The slope is 0: the tangent is horizontal.";
       box="h′(0) = 3 · 1 · 0 = 0: horizontal tangent";}
     else{steps="Step 1: inner function cos "+X+", its derivative is "+MINUS+"sin "+X+".<br>Step 2: outer function "+I("u")+"³, its derivative is 3"+I("u")+"²: 3cos²"+X+".<br>"+
       "Step 3: multiply: "+nw(I("h")+"′("+X+") = "+MINUS+"3cos²"+X+" sin "+X+",")+" so "+nw("<b>"+I("h")+"′("+xs+") "+slope(dv)+"</b>")+", the slope of the tangent.";
       box="h′("+xs+") = −3cos²("+xs+") sin("+xs+") "+slope(dv);}
   }else{
     hf=function(t){return Math.exp(Math.sin(t));};F.path(hf,"g-curve");F.label(0.15,3.1,"y = e^(sin x)","g-readA",0,0,"start");
     head="<b>"+I("h")+"("+X+") = e<sup>sin "+X+"</sup></b><br>";
     var s2=Math.sin(x),c2=Math.cos(x);hv=Math.exp(s2);dv=c2*hv;tangent();
     if(x===0){steps="Step 1: inner function sin "+X+", its derivative is cos "+X+": cos 0 = 1.<br>Step 2: outer function e<sup>"+I("u")+"</sup>, its derivative is e<sup>"+I("u")+"</sup>: e<sup>sin 0</sup> = e<sup>0</sup> = 1.<br>"+
       "Step 3: multiply: "+nw("<b>"+I("h")+"′(0) = 1·1 = 1</b>")+", the slope of the tangent.";box="h′(0) = cos 0 · e^(sin 0) = 1";}
     else{steps="Step 1: inner function sin "+X+", its derivative is cos "+X+".<br>Step 2: outer function e<sup>"+I("u")+"</sup>, its derivative is e<sup>"+I("u")+"</sup>: e<sup>sin "+X+"</sup>.<br>"+
       "Step 3: multiply: "+nw(I("h")+"′("+X+") = cos "+X+" · e<sup>sin "+X+"</sup>,")+" so "+nw("<b>"+I("h")+"′("+xs+") "+slope(dv)+"</b>")+", the slope of the tangent.";
       box="h′("+xs+") = cos("+xs+") · e^(sin "+xs+") "+slope(dv);}
   }
   return {box:box,html:head+"At "+X+" = "+xs+":<br>"+steps};}},

 /* ---------- Key idea 4: the graph of the inverse, reflection in y = x ---------- */
 reflect:{aria:"interactive graph of a function and its inverse, reflected in the line y = x, with a point and its mirror image",
  frame:{xmin:-2,xmax:5,ymin:-2,ymax:5,square:true,xlab:1,ylab:1},
  sliders:[{id:"a",min:-2,max:2.2,step:.1,value:1,dec:1}],
  choice:{id:"fn",label:"function",options:["eˣ","x², x ≥ 0","2x + 1"],value:"eˣ"},
  fix:function(P,set){var a=q1(P.a);
   if(P.fn==="eˣ")a=Math.min(a,1.6);else if(P.fn==="x², x ≥ 0")a=Math.max(0,a);else a=Math.max(-1.5,Math.min(2,a));
   set("a",q1(a));},
  tour:function(){return [{to:{a:1},ms:600},{to:{a:0},ms:1400},{to:{a:-2},ms:1600},{to:{a:1.6},ms:2400},{to:{a:1},ms:1200}];},
  draw:function(F,P){var a=P.a,as=num(a,1),k=P.fn,o=F.o,b,bs,calc,inv,html,dr;
   F.line(-2,-2,5,5,"g-tandash");F.label(4.9,4.55,"y = x","g-lbl",0,0,"end");
   if(k==="eˣ"){F.path(Math.exp,"g-curve");F.path(Math.log,"g-sec",0.0005,o.xmax);
     F.label(1.15,4.6,"f(x) = eˣ","g-readA",0,0,"end");F.label(4.9,1.9,"f⁻¹(x) = ln x","g-readB",0,0,"end");
     b=Math.exp(a);bs=num(b,2);calc=nw("e"+(a===0?"⁰ = 1":"<sup>"+as+"</sup>"+eqv(b)));
     inv="ln("+(a===0?"1":"e<sup>"+as+"</sup>")+") = "+as;
     dr="The range of e<sup>"+X+"</sup>, ]0, +∞[, is the domain of ln "+X+".";
     html="<b>"+I("f")+"("+X+") = e<sup>"+X+"</sup></b> and <b>"+I("f")+"⁻¹("+X+") = ln "+X+"</b><br>";}
   else if(k==="x², x ≥ 0"){F.path(function(t){return t*t;},"g-curve",0,o.xmax);F.path(Math.sqrt,"g-sec",0,o.xmax);
     F.label(2.05,4.6,"f(x) = x²","g-readA",0,0,"end");F.label(4.9,2.45,"f⁻¹(x) = √x","g-readB",0,0,"end");
     b=r2(a*a);bs=num(b,2);calc=nw(as+"² = "+bs);inv="√"+bs+" = "+as;
     dr="The range of "+I("f")+", [0, +∞[, is the domain of √"+X+".";
     html="<b>"+I("f")+"("+X+") = "+X+"² for "+X+" ≥ 0</b> and <b>"+I("f")+"⁻¹("+X+") = √"+X+"</b><br>";}
   else{F.path(function(t){return 2*t+1;},"g-curve");F.path(function(t){return (t-1)/2;},"g-sec");
     F.label(1.5,4.6,"f(x) = 2x + 1","g-readA",0,0,"end");F.label(4.95,0.55,"f⁻¹(x) = (x − 1)/2","g-readB",0,0,"end");
     b=r2(2*a+1);bs=num(b,2);calc=nw("2·"+par(a)+" + 1 = "+bs);inv="("+bs+" "+MINUS+" 1)/2 = "+as;
     dr="The domain and the range of both functions are ℝ.";
     html="<b>"+I("f")+"("+X+") = 2"+X+" + 1</b> and <b>"+I("f")+"⁻¹("+X+") = ("+X+" "+MINUS+" 1)/2</b><br>";}
   var near="";
   if(Math.abs(b-a)<1e-9){F.dot(a,b,"g-dot",4.4);F.label(a,b,"P = P′","g-readA",8,-6);
     return {box:"P("+as+", "+bs+") is on y = x: its own mirror image",
       html:html+I("f")+"("+as+") = "+calc+", so the point P("+as+", "+bs+") is on the line "+I("y")+" = "+X+". It is its own mirror image, so it is on both graphs.<br>"+dr};}
   F.line(a,b,b,a,"g-cursor");F.dot(a,b,"g-dot",4.2);F.dot(b,a,"g-dot2",4.2);
   F.label(a,b,"P","g-readA",a<b?-9:7,a<b?-3:12,a<b?"end":"start");F.label(b,a,"P′","g-readB",a<b?7:-9,a<b?12:-3,a<b?"start":"end");
   html+=I("f")+"("+as+") = "+calc+", so <b>P("+as+", "+near+bs+")</b> is on the graph of "+I("f")+".<br>"+
     "Its mirror image in "+I("y")+" = "+X+" is <b>P′("+near+bs+", "+as+")</b>, on the graph of "+I("f")+"⁻¹: the coordinates swap, and "+nw(inv+".")+"<br>"+dr;
   return {box:"P("+as+", "+near+bs+") on f  →  P′("+near+bs+", "+as+") on f⁻¹",html:html};}},

 /* ---------- Key idea 5: restricting the domain, horizontal line test ---------- */
 restrict:{aria:"interactive graph of f(x) = x squared - 4x + 1 with a horizontal line, the restricted domain and the inverse",
  frame:{xmin:-4,xmax:7,ymin:-4,ymax:7,square:true,xlab:1,ylab:1},
  sliders:[{id:"k",label:"line <i>y</i> = <i>k</i>",min:-4,max:6.5,step:.5,value:1,dec:1}],
  choice:{id:"d",label:"domain",options:["all x","x ≥ 2","x ≤ 2"],value:"all x"},
  fix:function(P,set){set("k",q2(P.k));},
  tour:function(){return [{to:{k:1},ms:600},{to:{k:6},ms:1600},{to:{k:-3},ms:2000},{to:{k:-3},ms:700},{to:{k:-4},ms:900},{to:{k:1},ms:1600}];},
  draw:function(F,P){var k=P.k,ks=num(k,1),d=P.d,o=F.o,f=function(t){return t*t-4*t+1;},html,box;
   var head="<b>"+I("f")+"("+X+") = "+X+"² "+MINUS+" 4"+X+" + 1 = ("+X+" "+MINUS+" 2)² "+MINUS+" 3</b>, "+(d==="all x"?"all "+X:X+(d==="x ≥ 2"?" ≥ 2":" ≤ 2"))+"<br>";
   if(d==="all x")F.path(f,"g-curve");
   else{var up=d==="x ≥ 2",sg=up?1:-1;
     F.line(-4,-4,7,7,"g-tandash");F.label(6.9,6.3,"y = x","g-lbl",0,0,"end");
     F.path(f,"g-curve2",up?o.xmin:2,up?2:o.xmax);F.path(f,"g-curve",up?2:o.xmin,up?o.xmax:2);
     F.path(function(t){return 2+sg*Math.sqrt(t+3);},"g-sec",-3,o.xmax);F.dot(-3,2,"g-dot2",3);
     F.label(-3.1,up?3.1:0.6,"f⁻¹","g-readB",0,0,"end");
     if(up){var m=(5+Math.sqrt(21))/2;F.dot(m,m,"g-dot",3.6);}}
   if(d==="x ≤ 2")F.label(-1.45,6.4,"f","g-readA",0,0,"end");else F.label(5.45,6.4,"f","g-readA",0,0,"start");
   F.line(o.xmin,k,o.xmax,k,"g-cursor");
   var t=k+3,ts=num(t,1),s=Math.sqrt(Math.max(t,0)),ss=num(s,2),ex=exact(s),eq=ex?" = ":" ≈ ";
   if(t<0){box="y = "+ks+" does not meet the graph";
     html="The line "+I("y")+" = "+ks+" does not meet the graph: "+ks+" is not in the range [−3, +∞[ of "+I("f")+".";
     if(d!=="all x")html+=" So "+I("f")+"⁻¹("+ks+") does not exist: the domain of "+I("f")+"⁻¹ is [−3, +∞[.";
     return {box:box,html:head+html};}
   if(t===0){F.dot(2,-3,"g-dot",4.2);
     if(d==="all x"){box="y = −3 touches the graph only at the vertex";
       html="The line "+I("y")+" = "+MINUS+"3 touches the graph only at the vertex (2, "+MINUS+"3). But every higher line meets it twice, so <b class='noc'>"+I("f")+" has no inverse</b> on ℝ.";}
     else{F.dot(-3,2,"g-dot2",4.2);box="y = −3 meets the graph once: f⁻¹(−3) = 2";
       html="The line "+I("y")+" = "+MINUS+"3 meets the graph once, at the vertex "+X+" = 2. So "+nw(I("f")+"⁻¹("+MINUS+"3) = 2")+": the point ("+MINUS+"3, 2) is on the graph of "+I("f")+"⁻¹.";}
     return {box:box,html:head+html};}
   var x1=2-s,x2=2+s,x1s=num(x1,2),x2s=num(x2,2);
   var solve="("+X+" "+MINUS+" 2)² "+MINUS+" 3 = "+ks+", so "+nw("("+X+" "+MINUS+" 2)² = "+ts)+" and "+nw(X+" = 2 ± √"+ts+eq+"2 ± "+ss);
   if(d==="all x"){F.dot(x1,k,"g-dot",4.2);F.dot(x2,k,"g-dot",4.2);
     box="all x: y = "+ks+" meets the graph twice, so no inverse";
     html="The line "+I("y")+" = "+ks+" meets the parabola twice: "+solve+", so "+nw(X+eq+x1s)+" and "+nw(X+eq+x2s+".")+"<br>Two "+X+"-values give the same "+I("y")+"-value, so <b class='noc'>"+I("f")+" has no inverse</b> on ℝ.";}
   else{var up2=d==="x ≥ 2",xx=up2?x2:x1,xxs=up2?x2s:x1s;
     F.dot(xx,k,"g-dot",4.2);F.dot(k,xx,"g-dot2",4.2);F.line(xx,k,k,xx,"g-run");
     box=(up2?"x ≥ 2":"x ≤ 2")+": one crossing, f⁻¹("+ks+")"+eq+xxs;
     html="The line "+I("y")+" = "+ks+" meets the graph once: "+solve+", and only "+nw(X+eq+xxs)+" is "+(up2?"≥":"≤")+" 2. So <b class='okc'>"+I("f")+" has an inverse</b> here, and "+nw(I("f")+"⁻¹("+ks+")"+eq+xxs+".")+"<br>"+
       I("f")+"⁻¹("+X+") = 2 "+(up2?"+":MINUS)+" √("+X+" + 3): "+(up2?"take +√ because "+X+" ≥ 2":"take "+MINUS+"√ because "+X+" ≤ 2")+". Domain of "+I("f")+"⁻¹ = range of "+I("f")+" = [−3, +∞[."+
       (up2?"<br>"+I("f")+" is strictly increasing here, so the graphs of "+I("f")+" and "+I("f")+"⁻¹ meet only on "+I("y")+" = "+X+", at about (4.79, 4.79).":"");}
   return {box:box,html:head+html};}}
 };
})();

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_f2" */
  var mark='[data-s67="s7_m5_f2"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
