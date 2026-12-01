/* s7_m3_f2: the graphs of S7_M3_F2, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- helpers for the S7 F2 explorers ---------- */
var NNBSP=" ";
function g3(v,d){ /* number to d decimals (trailing zeros dropped), U+2212 minus, U+202F grouping from 10 000 */
  if(!isFinite(v))return "?";var p=Math.pow(10,d),r=(v<0?-1:1)*Math.round(Math.abs(v)*p+1e-9)/p;if(Math.abs(r)<1e-12)r=0;
  var neg=r<0,s=String(Math.abs(r)),parts=s.split("."),ip=parts[0];
  if(ip.length>=5)ip=ip.replace(/\B(?=(\d{3})+(?!\d))/g,NNBSP);
  return (neg?MINUS:"")+ip+(parts[1]?"."+parts[1]:"");}
function gf(v,d){ /* fixed d decimals, rounded half up on the absolute value */
  if(!isFinite(v))return "?";var p=Math.pow(10,d),r=Math.round(Math.abs(v)*p+1e-9)/p,s=r.toFixed(d);return (v<0&&r!==0?MINUS:"")+s;}
function rnd(v,d){var p=Math.pow(10,d);return (v<0?-1:1)*Math.round(Math.abs(v)*p+1e-9)/p;}
function eqs(v,d){return Math.abs(rnd(v,d)-v)<1e-9?"=":"≈";}
function snap(v,st){return Math.round(v/st)*st;}
function sup(e){return "<sup>"+e+"</sup>";}
function par(v,d){return v<0?"("+g3(v,d)+")":g3(v,d);}
/* "3e^(0.5x)" as HTML (sup) or as plain box text; K, a numbers; v the variable */
function kexpH(K,a,b,v){v=v||"x";var ks=K===1?"":K===-1?MINUS:g3(K,2);if(a===0&&!b)return g3(K,2);
  var ex=(a===0?"":(a===1?"":a===-1?MINUS:g3(a,2))+I(v))+(b?(a===0?g3(b,2):(b<0?" "+MINUS+" ":" + ")+g3(Math.abs(b),2)):"");
  return ks+"e"+sup(ex);}
function kexpT(K,a,b,v){v=v||"x";var ks=K===1?"":K===-1?MINUS:g3(K,2);if(a===0&&!b)return g3(K,2);
  var ex=(a===0?"":(a===1?"":a===-1?MINUS:g3(a,2))+v)+(b?(a===0?g3(b,2):(b<0?" "+MINUS+" ":" + ")+g3(Math.abs(b),2)):"");
  return ks+(ex===v?"e^"+v:"e^("+ex+")");}

var EXPLORERS={
 /* ---- Key idea 1: y = A^x, growth or decay ---- */
 expoA:{aria:"interactive graph of y = A to the power x",frame:{xmin:-3,xmax:3,ymin:-.5,ymax:6,xstep:1,xlab:1,ystep:1,ylab:1},
  sliders:[{id:"A",label:"<i>A</i>",min:.1,max:3,step:.05,value:1.5,dec:2}],
  fix:function(P,set){var A=Math.round(P.A*20)/20;if(A<.1)A=.1;set("A",A);},
  tour:function(){return [{to:{A:.4},ms:1400},{to:{A:1},ms:1800},{to:{A:1},ms:700},{to:{A:2.5},ms:2200},{to:{A:1.5},ms:1200}];},
  draw:function(F,P){var A=P.A,f=function(x){return Math.pow(A,x);};
   F.path(f,"g-curve");
   F.line(0,1,1,1,"g-run");if(A!==1)F.line(1,1,1,A,"g-sec");
   F.dot(0,1,"g-dot2",4);F.label(0,1,"(0, 1)","g-readB",-5,A>=1?-6:14,"end");
   if(A<=6){F.dot(1,A,"g-dot",4);F.label(1,A,"(1, "+g3(A,2)+")","g-readA",-6,A>=1?-9:16,"end");}
   if(A!==1)F.label(1,(1+Math.min(A,6))/2,"×"+g3(A,2),"g-readB",5,4,"start");
   var As=g3(A,2),pct=Math.round((A-1)*100),ps=(pct>0?"+":pct<0?MINUS:"")+Math.abs(pct)+"\u00A0%";
   var kind,box;
   if(A===1){kind="<b>"+I("A")+" = 1</b>: "+I("y")+" = 1"+sup(I("x"))+" = 1 for every "+I("x")+". The graph is a horizontal line: neither growth nor decay (0\u00A0% per step).";box="y = 1ˣ = 1   constant: 0\u00A0% per step";}
   else if(A>1){kind=I("A")+" = "+As+" is more than 1, so <b>"+I("y")+" grows</b> (growth). Each step of 1 in "+I("x")+" multiplies "+I("y")+" by "+As+": a change of ("+As+" "+MINUS+" 1) × 100\u00A0% = <b>"+ps+"</b> per step.";box="y = "+As+"ˣ   growth: "+ps+" per step";}
   else{kind=I("A")+" = "+As+" is between 0 and 1, so <b>"+I("y")+" decreases</b> (decay). Each step of 1 in "+I("x")+" multiplies "+I("y")+" by "+As+": a change of ("+As+" "+MINUS+" 1) × 100\u00A0% = <b>"+ps+"</b> per step.";box="y = "+As+"ˣ   decay: "+ps+" per step";}
   return {box:box,html:"<b>"+I("y")+" = "+As+sup(I("x"))+"</b><br>"+kind+"<br>The graph passes through (0, 1) and (1, "+As+")"+(A>6?" (off the graph)":"")+", and it stays above the "+I("x")+"-axis."};}},

 /* ---- Key idea 2: y = e^x, slope = height ---- */
 eslope:{aria:"interactive graph of y = e to the power x with the tangent at a point",frame:{xmin:-3,xmax:2.2,ymin:-.5,ymax:8,xstep:1,xlab:1,ystep:1,ylab:1},
  sliders:[{id:"x",label:"<i>x</i>",min:-3,max:2,step:.1,value:.5,dec:1}],
  fix:function(P,set){set("x",Math.round(P.x*10)/10);},
  tour:function(){return [{to:{x:-3},ms:1400},{to:{x:0},ms:2400},{to:{x:0},ms:700},{to:{x:2},ms:2400},{to:{x:.5},ms:1400}];},
  draw:function(F,P){var x=P.x,h=Math.exp(x),f=function(t){return Math.exp(t);},tl=function(t){return h*(t-x)+h;};
   F.path(f,"g-curve");F.path(tl,"g-tan");
   F.line(x-1,0,x,0,"g-run");F.line(x,0,x,h,"g-sec");
   F.dot(x,h,"g-dot",4.2);
   if(x-1>=-3)F.label(x-.5,0,"1","g-readB",0,13,"middle");
   F.label(x,h/2,"height","g-readB",5,4,"start");
   var xs=g3(x,1),hs=gf(h,2),exact=(x===0||x===1);
   var hv=x===0?"e"+sup("0")+" = <b>1</b>":x===1?"e"+sup("1")+" = e ≈ <b>2.72</b>":"e"+sup(xs)+" ≈ <b>"+hs+"</b>";
   var sv=x===0?"<b>1</b>":x===1?"e ≈ <b>2.72</b>":"e"+sup(xs)+" ≈ <b>"+hs+"</b>";
   var bx=x===0?"x = 0: height = slope = e^0 = 1":x===1?"x = 1: height = slope = e ≈ 2.72":"x = "+xs+": height = slope = e^"+xs+" ≈ "+hs;
   var extra=x<=-2?"<br>For very negative "+I("x")+", e"+sup(I("x"))+" is close to 0 but never 0: the graph stays above the "+I("x")+"-axis.":"";
   return {box:bx,html:"At "+I("x")+" = "+xs+": the height is "+hv+".<br>The slope of the tangent is also "+sv+": on "+I("y")+" = e"+sup(I("x"))+" the slope equals the height. The orange triangle has run 1 and rise equal to the height."+extra};}},

 /* ---- Key idea 3: y = K e^(ax), slope = a x height ---- */
 kexp:{aria:"interactive graph of y = K e to the power a x with the tangent at a point",frame:{xmin:-4,xmax:3,ymin:-.5,ymax:12,xstep:1,xlab:1,ystep:1,ylab:2},
  sliders:[{id:"K",label:"<i>K</i>",min:.5,max:4,step:.5,value:3,dec:1},{id:"a",label:"<i>a</i>",min:-1,max:1,step:.1,value:.5,dec:1},{id:"x",label:"<i>x</i>",min:-4,max:3,step:.1,value:1,dec:1}],
  fix:function(P,set){set("K",Math.max(.5,snap(P.K,.5)));set("a",rnd(P.a,1));set("x",rnd(P.x,1));},
  tour:function(){return [{to:{K:3,a:.5,x:-3}},{to:{x:2},ms:2600},{to:{a:0},ms:1400},{to:{a:0},ms:600},{to:{a:-.8},ms:1400},{to:{x:-3},ms:2000},{to:{K:3,a:.5,x:1},ms:1400}];},
  draw:function(F,P){var K=P.K,a=P.a,x=P.x,f=function(t){return K*Math.exp(a*t);},h=f(x),s=a*h;
   F.path(f,"g-curve");
   var on=h<=12;
   if(on){F.path(function(t){return s*(t-x)+h;},"g-tan",Math.max(-4,x-1.6),Math.min(3,x+1.6));F.line(x,0,x,h,"g-sec");F.dot(x,h,"g-dot",4.2);F.label(x,h/2,"height","g-readB",5,4,"start");}
   var xs=g3(x,1),as=g3(a,1),Ks=g3(K,1),hs=gf(h,2),hr=rnd(h,2);
   var prod=Math.round(a*10)*Math.round(hr*100)/1000; /* a (1 dp) times the shown height (2 dp), exact */
   var fH=kexpH(K,a,0),fT=kexpT(K,a,0);
   var kpre=K===1?"":Ks;
   var hl="At "+I("x")+" = "+xs+": height = "+(a===0?"<b>"+Ks+"</b>":kpre+"e"+sup(as+" × "+par(x,1))+" "+eqs(h,2)+" <b>"+hs+"</b>")+(on?"":" (the point is above the visible graph)")+".";
   var sl,dl,bx;
   if(a===0){sl="<b>"+I("a")+" = 0</b>: "+I("y")+" = "+Ks+" is constant, so the slope is <b>0</b>.";dl="Derivative: "+I("y")+"′ = 0.";bx="y = "+Ks+"   constant: slope 0";}
   else{sl="Slope of the tangent = "+I("a")+" × height "+eqs(h,2)+" "+as+" × "+hs+" = <b>"+g3(prod,3)+"</b>"+(a<0?": negative, because "+I("a")+" is negative (the graph decreases).":".");
     var ak=rnd(a*K,2);
     dl="Derivative: "+I("y")+"′ = "+as+" × "+fH+" = "+kexpH(ak,a,0)+".";
     bx=fT+"   at x = "+xs+": slope "+eqs(h,2)+" "+g3(prod,3);}
   return {box:bx,html:"<b>"+I("y")+" = "+fH+"</b><br>"+hl+"<br>"+sl+"<br>"+dl};}},

 /* ---- Key idea 4: K e^(ax+b) = C A^x ---- */
 convert:{aria:"interactive graph of y = K e to the power a x + b with bars at x = 0 to 5",frame:{xmin:-.8,xmax:5.6,ymin:0,ymax:20,xstep:1,xlab:1,ystep:2,ylab:4},
  sliders:[{id:"K",label:"<i>K</i>",min:1,max:5,step:.5,value:2,dec:1},{id:"a",label:"<i>a</i>",min:-.5,max:.5,step:.05,value:.4,dec:2},{id:"b",label:"<i>b</i>",min:-1,max:1,step:.5,value:0,dec:1}],
  fix:function(P,set){set("K",Math.max(1,snap(P.K,.5)));set("a",rnd(Math.round(P.a*20)/20,2));set("b",rnd(snap(P.b,.5),1));},
  tour:function(){return [{to:{K:2,a:.4,b:0}},{to:{b:.5},ms:1200},{to:{a:0},ms:1600},{to:{a:0},ms:600},{to:{a:-.3},ms:1400},{to:{K:5},ms:1000},{to:{K:2,a:.4,b:0},ms:1400}];},
  draw:function(F,P){var K=P.K,a=P.a,b=P.b,f=function(t){return K*Math.exp(a*t+b);};
   var A=Math.exp(a),C=K*Math.exp(b),A3=rnd(A,3),C2=rnd(C,2),offs=false,vals=[];
   for(var i=0;i<=5;i++){var v=f(i);vals.push(v);var top=Math.min(v,20.4);
     el("rect",{"class":"g-fillA",x:F.sx(i-.17),y:F.sy(top),width:F.sx(.34)-F.sx(0),height:F.sy(0)-F.sy(top)},F.dyn);
     if(v<=20)F.label(i,v,g3(v,2),"g-lbl",0,-3,"middle");else{offs=true;el("text",{"class":"g-readW g-halo",x:F.sx(i),y:F.T+10,"text-anchor":"middle"},F.top,"↑");}}
   F.path(f,"g-curve2");
   if(a!==0&&vals[1]<=19)F.label(.5,Math.max(vals[0],vals[1]),"×"+gf(A3,3),"g-readB",0,-24,"middle");
   var Ks=g3(K,1),as=g3(a,2),bs=g3(b,1);
   var form=kexpH(K,a,b);
   var line1,cl,al,pl,bx;
   var Atxt=a===0?"e"+sup("0")+" = 1":"e"+sup(as)+" ≈ "+gf(A3,3);
   var Ctxt=b===0?Ks:(K===1?"":Ks)+"e"+sup(bs)+" ≈ "+gf(C2,2);
   var Cshow=b===0?Ks:gf(C2,2),Ashow=a===0?"1":gf(A3,3);
   if(a===0)line1=I("y")+" = "+form+(b===0?"":" ≈ "+Cshow)+": no "+I("x")+" in the exponent.";
   else line1=I("y")+" = "+form+" = "+(b===0?(K===1?"":Ks):(K===1?"":Ks)+"e"+sup(bs)+"·")+"(e"+sup(as)+")"+sup(I("x"))+" "+(b===0&&a===0?"=":"≈")+" <b>"+(Cshow==="1"?"":Cshow+"·")+Ashow+sup(I("x"))+"</b>.";
   cl=I("C")+" = "+(b===0?I("K")+" = "+Ks:I("K")+"e"+sup(I("b"))+" = "+Ctxt)+": the starting value (at "+I("x")+" = 0).";
   var pct=rnd((A3-1)*100,1),ps=(pct>0?"+":pct<0?MINUS:"")+gf(Math.abs(pct),1)+"\u00A0%";
   if(a===0){al=I("A")+" = e"+sup("0")+" = 1: the value is <b>constant</b>, a change of 0\u00A0% per unit.";bx="y = "+Cshow+"·1ˣ = "+Cshow+"   constant: 0\u00A0% per unit";}
   else{al=I("A")+" = "+Atxt+": the growth factor. Each bar is "+gf(A3,3)+" times the one before.";
     pl="Percentage change per unit = ("+gf(A3,3)+" "+MINUS+" 1) × 100\u00A0% = <b>"+ps+"</b>"+(a>0?" (growth).":" (decay).");
     bx="y ≈ "+(Cshow==="1"?"":Cshow+"·")+gf(A3,3)+"ˣ   "+ps+" per unit";}
   return {box:bx,html:line1+"<br>"+cl+"<br>"+al+(pl?"<br>"+pl:"")+(offs?"<br>(↑ = a bar above 20, off the graph.)":"")};}},

 /* ---- Key idea 5: solving K e^(at) = c with the GDC (intersect) ---- */
 solveG:{aria:"interactive graph of y = K e to the power a t and the line y = c, with their intersection",frame:{xmin:0,xmax:15,ymin:0,ymax:600,xstep:1,xlab:3,ystep:50,ylab:100,xname:"t",yname:"y"},
  sliders:[{id:"K",label:"starting value <i>K</i>",min:10,max:100,step:10,value:50,dec:0},{id:"a",label:"<i>a</i>",min:-.5,max:.5,step:.05,value:.2,dec:2},{id:"c",label:"target <i>c</i>",min:10,max:500,step:10,value:400,dec:0}],
  fix:function(P,set){set("K",Math.max(10,snap(P.K,10)));set("a",rnd(Math.round(P.a*20)/20,2));set("c",Math.max(10,snap(P.c,10)));},
  tour:function(){return [{to:{K:50,a:.2,c:100}},{to:{c:500},ms:2200},{to:{a:.35},ms:1200},{to:{a:-.2,c:20},ms:1600},{to:{c:80},ms:1200},{to:{K:50,a:.2,c:400},ms:1400}];},
  draw:function(F,P){var K=P.K,a=P.a,c=P.c,f=function(t){return K*Math.exp(a*t);};
   F.line(0,c,15,c,"g-sec");F.path(f,"g-curve");F.dot(0,K,"g-dot2",3.6);
   F.label(14.8,c,"y = "+g3(c,0),"g-readB",0,c>540?14:-5,"end");
   var Ks=g3(K,0),as=g3(a,2),cs=g3(c,0),model=kexpH(K,a,0,"t"),modelT=kexpT(K,a,0,"t");
   var res,bx,t=null;
   if(a===0&&c===K){res="<b>"+I("a")+" = 0</b>: "+I("y")+" = "+Ks+" for every "+I("t")+", so <b>every</b> "+I("t")+" is a solution.";bx="y = "+Ks+"   equal to "+cs+" for every t";}
   else if(c===K){t=0;res="At "+I("t")+" = 0 the value is already "+cs+" (the starting value), so <b>"+I("t")+" = 0</b>.";bx=modelT+" = "+cs+"   t = 0";}
   else if(a===0){res="<b>"+I("a")+" = 0</b>: "+I("y")+" = "+Ks+" for every "+I("t")+". The line "+I("y")+" = "+cs+" is never met: <b>no solution</b>.";bx="y = "+Ks+"   never "+cs+": no solution";}
   else if((a>0&&c<K)||(a<0&&c>K)){res="The starting value is "+Ks+" and the model "+(a>0?"increases":"decreases")+", so for "+I("t")+" ≥ 0 it never reaches "+cs+": <b>no solution</b> with "+I("t")+" ≥ 0.";bx=modelT+" = "+cs+"   no solution for t ≥ 0";}
   else{t=Math.log(c/K)/a;var ts=gf(t,2);
     if(t<=15){F.line(t,0,t,c,"g-cursor");F.dot(t,c,"g-dot",4.4);F.label(t,0,"t ≈ "+ts,"g-readA",t>11?-4:4,-6,t>11?"end":"start");}
     var tr=rnd(t,2),chk=f(tr);
     res="Intersect: the curve meets the line "+I("y")+" = "+cs+" at <b>"+I("t")+" ≈ "+ts+"</b>"+(t>15?" (off the graph)":"")+".<br>Check: "+(K===1?"":Ks)+"e"+sup(as+" × "+ts)+" "+eqs(chk,1)+" "+g3(chk,1)+", close to "+cs+".";
     bx=modelT+" = "+cs+"   t ≈ "+ts;}
   return {box:bx,html:"Y1 = "+model.replace(I("t"),I("x"))+", Y2 = "+cs+" (the GDC uses "+I("x")+" for "+I("t")+").<br>"+res};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m3_f2" */
  var mark='[data-s67="s7_m3_f2"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
