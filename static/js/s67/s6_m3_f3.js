/* s6_m3_f3: the graphs of S6_M3_F3, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- helpers for the F3 explorers ---------- */
var NNBSP=" ";
function g3(v,d){ /* number to d decimals, U+2212 minus, U+202F grouping from 10 000 */
  if(!isFinite(v))return "?";var p=Math.pow(10,d),r=(v<0?-1:1)*Math.round(Math.abs(v)*p+1e-9)/p;if(Math.abs(r)<1e-12)r=0;
  var neg=r<0,s=String(Math.abs(r)),parts=s.split("."),ip=parts[0];
  if(ip.length>=5)ip=ip.replace(/\B(?=(\d{3})+(?!\d))/g,NNBSP);
  return (neg?MINUS:"")+ip+(parts[1]?"."+parts[1]:"");}
function eqs(v,d){var p=Math.pow(10,d);return Math.abs(Math.round(v*p)/p-v)<1e-9?"=":"≈";}
function m2(v){return eqs(v,2)+" "+(eqs(v,2)==="="?g3(v,2):g3f(v,2));}
function hrs(n){return n+" whole hour"+(n===1?"":"s");}
function g3f(v,d){var s=Math.abs(v).toFixed(d);return (v<0&&+s!==0?MINUS:"")+s;}
function bv(v){return (v>0&&v<0.005)?String(Number(v.toPrecision(2))):g3(v,2);}
function snap(v,st){return Math.round(v/st)*st;}
function par(v,d){return v<0?"("+g3(v,d)+")":g3(v,d);}
function sup(e){return "<sup>"+e+"</sup>";}
var SUPD={"0":"⁰","1":"¹","2":"²","3":"³","4":"⁴","5":"⁵","6":"⁶","7":"⁷","8":"⁸","9":"⁹"};
function lin(m,p,v){ /* "2x + 5", "−x + 5", "2x − 3", "5" */
  v=v||I("x");var s="";
  if(m!==0)s=(m===1?"":m===-1?MINUS:g3(m,1))+v;
  if(p!==0||m===0)s+=(s?(p<0?" "+MINUS+" ":" + ")+g3(Math.abs(p),1):g3(p,1));
  return s;}

var EXPLORERS={
 /* ---- Key idea 1: y = mx + p ---- */
 linear:{aria:"interactive graph of the straight line y = m x + p",frame:{xmin:-1,xmax:10,ymin:-10,ymax:30,xstep:1,xlab:1,ystep:2,ylab:4},
  sliders:[{id:"m",label:"slope <i>m</i>",min:-3,max:3,step:.5,value:2,dec:1},{id:"p",label:"<i>y</i>-intercept <i>p</i>",min:-5,max:10,step:1,value:5,dec:0},{id:"x",label:"<i>x</i>",min:0,max:10,step:.5,value:7,dec:1}],
  fix:function(P,set){set("m",snap(P.m,.5));set("p",Math.round(P.p));set("x",snap(P.x,.5));},
  tour:function(){return [{to:{m:2,p:5,x:0}},{to:{x:10},ms:3000},{to:{m:-1},ms:1600},{to:{m:0},ms:1200},{to:{m:2,p:5,x:7},ms:1400}];},
  draw:function(F,P){var m=P.m,p=P.p,x=P.x,f=function(t){return m*t+p;},y=f(x);
   F.path(f,"g-curve");
   var n=Math.floor(x+1e-9);
   for(var i=0;i<n;i++){F.line(i,f(i),i+1,f(i),"g-run");if(m!==0)F.line(i+1,f(i),i+1,f(i+1),"g-sec");}
   if(n>=1){F.label(.5,f(0),"+1","g-readB",0,m<0?-5:12,"middle");if(m!==0)F.label(1,(f(0)+f(1))/2,(m>0?"+":MINUS)+g3(Math.abs(m),1),"g-readB",4,m>0?12:-3,"start");}
   F.dot(0,p,"g-dot2",4);F.label(0,p,"p = "+g3(p,0),"g-readB",-5,m>=0?-6:13,"end");
   var on=y>=-10&&y<=30;
   if(on){F.line(x,0,x,y,"g-dash");F.dot(x,y,"g-dot",4.2);if(x<2)F.label(x,y,"("+g3(x,1)+", "+g3(y,2)+")","g-readA",7,m>=0?13:-7,"start");else F.label(x,y,"("+g3(x,1)+", "+g3(y,2)+")","g-readA",-7,m>=0?-7:13,"end");}
   var eq=I("y")+" = "+lin(m,p),sub=g3(m,1)+"·"+g3(x,1)+(p===0?"":(p<0?" "+MINUS+" ":" + ")+g3(Math.abs(p),0));
   var off=on?"":" (off the graph)";
   var l1,l3;
   if(m===0){l1="Slope "+I("m")+" = 0: each step of 1 in "+I("x")+" adds 0, so "+I("y")+" stays "+g3(p,0)+". The line is horizontal (constant).";
     l3="At "+I("x")+" = "+g3(x,1)+": "+I("y")+" = <b>"+g3(p,0)+"</b>, as for every "+I("x")+".";}
   else{l1="Slope "+I("m")+" = "+g3(m,1)+": each step of 1 in "+I("x")+(m>0?" adds "+g3(m,1)+" (increasing).":" subtracts "+g3(-m,1)+" (decreasing).");
     l3="At "+I("x")+" = "+g3(x,1)+": "+I("y")+" = "+sub+" = <b>"+g3(y,2)+"</b>"+off+".";}
   return {box:"y = "+lin(m,p,"x")+"    at x = "+g3(x,1)+": y = "+g3(y,2),
    html:"<b>"+eq+"</b><br>"+l1+"<br>"+I("y")+"-intercept "+I("p")+" = "+g3(p,0)+": the line crosses the "+I("y")+"-axis at (0, "+g3(p,0)+").<br>"+l3};}},

 /* ---- Key idea 2: y = k/x ---- */
 inverse:{aria:"interactive graph of the hyperbola y = k over x with the rectangle under a point",frame:{xmin:-13,xmax:13,ymin:-13,ymax:13,xstep:1,xlab:4,ystep:1,ylab:4},
  sliders:[{id:"k",label:"<i>k</i>",min:-24,max:24,step:1,value:12,dec:0},{id:"x",label:"<i>x</i>",min:-12,max:12,step:.5,value:3,dec:1}],
  fix:function(P,set){var k=Math.round(P.k);if(k===0)k=1;set("k",k);var x=snap(P.x,.5);if(Math.abs(x)<1e-9)x=.5;set("x",x);},
  tour:function(){return [{to:{k:12,x:.5}},{to:{x:12},ms:3200},{to:{x:-.5},ms:400},{to:{x:-12},ms:3200},{to:{x:3},ms:1400}];},
  draw:function(F,P){var k=P.k,x=P.x,f=function(t){return k/t;},y=k/x;
   F.path(f,"g-curve",-13,-.04);F.path(f,"g-curve",.04,13);
   var yc=Math.max(-13.5,Math.min(13.5,y));
   el("rect",{"class":"g-shadeA",x:Math.min(F.sx(0),F.sx(x)),y:Math.min(F.sy(0),F.sy(yc)),width:Math.abs(F.sx(x)-F.sx(0)),height:Math.abs(F.sy(yc)-F.sy(0))},F.dyn);
   var on=Math.abs(y)<=13;
   F.dot(x,y,"g-dot",4.2);
   if(on)F.label(x,y,"("+g3(x,1)+", "+g3(y,2)+")","g-readA",x>0?6:-6,y>0?-6:14,x>0?"start":"end");
   var x2=2*x,y2=k/x2,on2=Math.abs(x2)<=13&&Math.abs(y2)<=13;
   if(on2){F.dot(x2,y2,"g-open",3.6);F.label(x2,y2,"2x","g-readB",0,y2>0?-7:15,"middle");}
   var kx=g3(k,0)+"/"+par(x,1),ys=g3(y,2),e=eqs(y,2);
   var prod=e==="="?par(x,1)+" × "+par(y,2):par(x,1)+" × "+g3(k,0)+"/"+par(x,1);
   var l2=I("y")+" = "+kx+" "+e+" <b>"+ys+"</b>"+(on?"":" (off the graph)")+", and "+I("x")+"·"+I("y")+" = "+prod+" = <b>"+g3(k,0)+"</b>.";
   var y2s=g3(y2,2),l3="Double "+I("x")+" to "+g3(x2,1)+": "+I("y")+" = "+g3(k,0)+"/"+par(x2,1)+" "+eqs(y2,2)+" "+y2s+", half as much"+(on2?".":" (off the graph).");
   var q=k>0?"The two parts of the curve are top right and bottom left (k &gt; 0).":"The two parts of the curve are top left and bottom right (k &lt; 0).";
   return {box:"y = "+g3(k,0)+"/x    at x = "+g3(x,1)+": y "+e+" "+ys+", x·y = "+g3(k,0),
    html:"<b>"+I("y")+" = "+g3(k,0)+"/"+I("x")+"</b>. "+q+"<br>At "+I("x")+" = "+g3(x,1)+": "+l2+"<br>"+l3};}},

 /* ---- Key idea 3: y = a·b^x ---- */
 expo:{aria:"interactive graph of y = a times b to the power x with bars at x = 0 to 6",frame:{xmin:-.5,xmax:6.5,ymin:0,ymax:30,xstep:1,xlab:1,ystep:2,ylab:4},
  sliders:[{id:"a",label:"<i>a</i>",min:1,max:30,step:1,value:2,dec:0},{id:"b",label:"<i>b</i>",min:.2,max:2,step:.05,value:1.5,dec:2},{id:"x",label:"<i>x</i>",min:0,max:6,step:.1,value:4,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a));set("b",Math.round(P.b*20)/20);set("x",Math.round(P.x*10)/10);},
  tour:function(){return [{to:{a:2,b:1.5,x:0}},{to:{x:6},ms:3000},{to:{a:24,b:.7,x:0},ms:1200},{to:{x:6},ms:3000},{to:{a:2,b:1.5,x:4},ms:1400}];},
  draw:function(F,P){var a=P.a,b=P.b,x=P.x,f=function(t){return a*Math.pow(b,t);},y=f(x);
   var vals=[],offs=false;
   for(var i=0;i<=6;i++){var v=f(i);vals.push(v);var top=Math.min(v,30.5);
     el("rect",{"class":"g-fillA",x:F.sx(i),y:F.sy(top),width:F.sx(.32)-F.sx(0),height:F.sy(0)-F.sy(top)},F.dyn);
     if(v<=30){if(b>1&&i>0)F.label(i-.04,v,bv(v),"g-lbl",0,-2,"end");else if(b<1)F.label(i+.36,v,bv(v),"g-lbl",0,-2,"start");else F.label(i+.16,v,bv(v),"g-lbl",0,-3,"middle");}else{offs=true;el("text",{"class":"g-readW g-halo",x:F.sx(i+.16),y:F.T+10,"text-anchor":"middle"},F.top,"↑");}}
   F.path(f,"g-curve");
   var on=y<=30;
   if(on){F.line(x,0,x,y,"g-dash");F.dot(x,y,"g-dot",4.2);}
   var pct=Math.round((b-1)*100),bs=g3(b,2),as=a===1?"":g3(a,0)+"·";
   var kind=pct===0?"<b>b = 1</b>: "+I("y")+" = "+g3(a,0)+" for every "+I("x")+": constant, neither growth nor decay."
     :pct>0?"b = "+bs+" &gt; 1: <b>growth</b> of "+pct+" % per step. Each bar is "+bs+" times the one before."
     :"0 &lt; b = "+bs+" &lt; 1: <b>decay</b> of "+(-pct)+" % per step. Each bar is "+bs+" times the one before.";
   var xs=g3(x,1),ysv=bv(y);
   var at="At "+I("x")+" = "+xs+": "+I("y")+" = "+as+bs+sup(xs)+" "+(ysv===g3(y,2)?eqs(y,2):"≈")+" <b>"+ysv+"</b>"+(on?"":" (off the graph)")+".";
   var bars="Bars at "+I("x")+" = 0, 1, …, 6: "+vals.map(function(v){return bv(v);}).join(", ")+(vals.some(function(v){return bv(v)!==String(v)&&Math.abs(Number(bv(v))-v)>1e-9;})?" (rounded)":"")+(offs?" (↑ = above 30, off the graph)":"")+".";
   return {box:"y = "+(a===1?"":g3(a,0)+"·")+bs+"ˣ    "+(pct===0?"constant":pct>0?"growth +"+pct+" % per step":"decay "+MINUS+(-pct)+" % per step"),
    html:"<b>"+I("y")+" = "+as+bs+sup(I("x"))+"</b>. "+I("a")+" = "+g3(a,0)+" is the starting value (at "+I("x")+" = 0).<br>"+kind+"<br>"+at+"<br>"+bars};}},

 /* ---- Key idea 4: linear against exponential ---- */
 race:{aria:"interactive graph comparing linear growth 100 + d t with exponential growth 100 times (1 + r/100) to the power t",frame:{xmin:0,xmax:20,ymin:0,ymax:800,xstep:1,xlab:2,ystep:50,ylab:100,xname:"t",yname:"y"},
  sliders:[{id:"d",label:"linear: + <i>d</i> per year",min:0,max:50,step:5,value:20,dec:0},{id:"r",label:"exponential: + <i>r</i> % per year",min:1,max:30,step:1,value:15,dec:0},{id:"t",label:"<i>t</i> (years)",min:0,max:20,step:.5,value:10,dec:1}],
  fix:function(P,set){set("d",snap(P.d,5));set("r",Math.round(P.r));set("t",snap(P.t,.5));},
  tour:function(){return [{to:{d:20,r:15,t:0}},{to:{t:20},ms:3600},{to:{d:50},ms:1800},{to:{d:20,r:15,t:10},ms:1400}];},
  draw:function(F,P){var d=P.d,r=P.r,t=P.t,b=1+r/100,L=function(s){return 100+d*s;},E=function(s){return 100*Math.pow(b,s);};
   /* the crossing for t > 0 */
   var cross=null;
   if(d>100*Math.log(b)+1e-12){var lo=1e-6,hi=1;while(E(hi)-L(hi)<=0)hi*=2;lo=hi/2;if(lo<1e-6)lo=1e-6;
     if(E(lo)-L(lo)>0)lo=1e-6;for(var i=0;i<200;i++){var mid=(lo+hi)/2;if(E(mid)-L(mid)<=0)lo=mid;else hi=mid;}cross=(lo+hi)/2;}
   F.path(L,"g-sec");F.path(E,"g-curve");
   if(cross!==null&&cross<=20){F.line(cross,0,cross,L(cross),"g-dash");F.dot(cross,L(cross),"g-open",3.6);F.label(cross,0,"t ≈ "+g3f(cross,2),"g-read",4,-6,"start");}
   var Lv=L(t),Ev=E(t);
   F.line(t,0,t,Math.min(800,Math.max(Lv,Ev)),"g-cursor");
   F.dot(t,Lv,"g-dot2",4);F.dot(t,Ev,"g-dot",4);
   F.label(1,770,"linear 100 + "+g3(d,0)+"t","g-readB",0,0,"start");F.label(1,705,"exponential 100·"+g3(b,2)+"ᵗ","g-readA",0,0,"start");
   var ts=g3(t,1),bs=g3(b,2),bsN=String(b);
   var lin="linear 100 + "+g3(d,0)+"·"+ts+" = <b>"+g3(Lv,1)+"</b>"+(Lv>800?" (off the graph)":"");
   var ex="exponential 100·"+bs+sup(ts)+" "+eqs(Ev,1)+" <b>"+g3(Ev,1)+"</b>"+(Ev>800?" (off the graph)":"");
   var who;
   if(Math.abs(Lv-Ev)<1e-9)who="<b class='okc'>They are equal here.</b>";
   else if(g3(Lv,1)===g3(Ev,1))who="They are almost equal here: the "+(Ev>Lv?"exponential":"linear")+" model is ahead by less than 0.05.";
   else who="The <b>"+(Ev>Lv?"exponential":"linear")+"</b> model is ahead.";
   var meet;
   if(cross===null)meet="The exponential is ahead for every "+I("t")+" &gt; 0: they are equal only at "+I("t")+" = 0.";
   else meet="They are equal at "+I("t")+" = 0 and again at "+I("t")+" ≈ <b>"+g3f(cross,2)+"</b>"+(cross>20?" (off the graph)":"")+"; after that the exponential is ahead.";
   return {box:"t = "+ts+":  linear "+g3(Lv,1)+",  exponential "+eqs(Ev,1)+" "+g3(Ev,1),
    html:I("t")+" = "+ts+": "+lin+"; "+ex+". "+who+"<br>"+meet};}},

 /* ---- Key idea 5: solving 100·b^t = T ---- */
 solveExp:{aria:"interactive graph of M = 100 times b to the power t and the target line M = T",frame:{xmin:0,xmax:12,ymin:0,ymax:110,xstep:1,xlab:1,ystep:10,ylab:20,xname:"t",yname:"M"},
  sliders:[{id:"b",label:"<i>b</i>",min:.5,max:.95,step:.05,value:.8,dec:2},{id:"T",label:"target",min:5,max:95,step:5,value:30,dec:0},{id:"t",label:"<i>t</i>",min:0,max:12,step:.1,value:5,dec:1}],
  choice:{id:"mode",label:"how to search",options:["whole hours","0.1 steps","intersect"],value:"whole hours"},
  fix:function(P,set){set("b",Math.round(P.b*20)/20);set("T",snap(P.T,5));set("t",P.mode==="whole hours"?Math.round(P.t):Math.round(P.t*10)/10);},
  tour:function(){var k=[{to:{b:.8,T:30,t:0}}];for(var i=1;i<=6;i++){k.push({to:{t:i},ms:500});k.push({to:{t:i},ms:450});}k.push({to:{t:5},ms:900});return k;},
  draw:function(F,P){var b=P.b,T=P.T,t=P.t,M=function(s){return 100*Math.pow(b,s);},mode=P.mode;
   var ts=Math.log(T/100)/Math.log(b); /* exact solution */
   F.line(0,T,12,T,"g-sec");F.path(M,"g-curve");
   for(var i=0;i<=12;i++)F.dot(i,M(i),"g-dot2",2.4);
   var Mt=M(t),rel=Math.abs(Mt-T)<1e-9?"equal to":Mt<T?"below":"above";
   F.line(t,0,t,Mt,"g-cursor");F.dot(t,Mt,"g-dot",4.2);
   F.label(11.9,T,"M = "+g3(T,0),"g-readB",0,-5,"end");
   /* first whole hour below */
   var n=0;while(n<500&&!(M(n)<T-1e-9))n++;
   var bs=g3(b,2),tsS=g3(t,1);
   var l1=I("t")+" = "+tsS+": "+I("M")+" = 100·"+bs+sup(tsS)+" "+eqs(Mt,2)+" <b>"+(eqs(Mt,2)==="="?g3(Mt,2):g3f(Mt,2))+"</b>, "+rel+" "+g3(T,0)+(rel==="equal to"?" (not yet below)":"")+".";
   var l2,boxEnd;
   if(T>=100){l2="The target is not below the start value 100: "+I("M")+" is already at or below it at "+I("t")+" = 0.";boxEnd="";}
   else{
    var exact=Math.abs(M(Math.round(ts))-T)<1e-9&&Math.abs(ts-Math.round(ts))<1e-6;
    var tsTxt=exact?"= "+g3(Math.round(ts),0):"≈ "+g3f(ts,2);
    boxEnd="   t "+tsTxt;
    if(mode==="whole hours"){
      l2="Whole hours: "+I("M")+"("+(n-1)+") "+m2(M(n-1))+(Math.abs(M(n-1)-T)<1e-9?", equal to "+g3(T,0)+" (not below)":" &gt; "+g3(T,0))+" and "+I("M")+"("+n+") "+m2(M(n))+" &lt; "+g3(T,0)+", so it is first below "+g3(T,0)+" after <b>"+hrs(n)+"</b>"+(n>12?" (off the graph)":"")+".";}
    else if(mode==="0.1 steps"){
      var k=Math.floor(ts*10+1e-9),lo=k/10,hi=(k+1)/10;
      if(exact){l2="0.1 steps: "+I("M")+" = "+g3(T,0)+" exactly at "+I("t")+" = "+g3(Math.round(ts),0)+".";}
      else l2="0.1 steps: "+I("M")+"("+g3(lo,1)+") "+m2(M(lo))+" and "+I("M")+"("+g3(hi,1)+") "+m2(M(hi))+", so "+I("t")+" is between <b>"+g3(lo,1)+"</b> and <b>"+g3(hi,1)+"</b>"+(hi>12?" (off the graph)":"")+".";}
    else{
      if(ts<=12){F.dot(ts,T,"g-open",4.4);F.label(ts,T,"t "+tsTxt,"g-readA",5,-8,"start");}
      l2="Intersect: the curve meets the line "+I("M")+" = "+g3(T,0)+" at <b>"+I("t")+" "+tsTxt+"</b>"+(ts>12?" (off the graph)":"")+". First below "+g3(T,0)+" after "+hrs(n)+".";}
   }
   return {box:"M = 100·"+bs+"ᵗ   target "+g3(T,0)+boxEnd,html:l1+"<br>"+l2};}},

 /* ---- Key idea 6: which model fits a table? ---- */
 tables:{aria:"table tests: differences, second differences, ratios and products for four tables",frame:{canvas:true,height:206,box:true},
  sliders:[{id:"n",label:"table",min:1,max:4,step:1,value:1,dec:0}],
  choice:{id:"test",label:"test",options:["differences","2nd differences","ratios","products"],value:"differences"},
  fix:function(P,set){set("n",Math.max(1,Math.min(4,Math.round(P.n))));},
  tour:function(){return [{to:{n:1}},{to:{n:2},ms:1500},{to:{n:3},ms:1500},{to:{n:4},ms:1500},{to:{n:1},ms:1200}];},
  draw:function(F,P){
   var T=[{x:[0,1,2,3,4],y:[10,7,4,1,-2],model:"linear",formula:"y = 10 − 3x"},
          {x:[0,1,2,3,4],y:[3,4,7,12,19],model:"quadratic",formula:"y = x² + 3"},
          {x:[0,1,2,3,4],y:[5,10,20,40,80],model:"exponential",formula:"y = 5·2ˣ"},
          {x:[1,2,4,5,10],y:[20,10,5,4,2],model:"inverse",formula:"y = 20/x"}][P.n-1];
   var test=P.test,X=T.x,Y=T.y,cw=52,x0=88,i;
   var steps=[];for(i=1;i<X.length;i++)steps.push(X[i]-X[i-1]);
   var equal=steps.every(function(s){return s===steps[0];});
   F.text(10,22,"Table "+P.n,"g-readA","start");
   F.rect(8,32,324,60,"g-rule",4);
   F.text(20,55,"x","g-var","start");F.text(20,82,"y","g-var","start");
   for(i=0;i<X.length;i++){F.text(x0+i*cw,55,g3(X[i],0),"g-num");F.text(x0+i*cw,82,g3(Y[i],0),"g-num");}
   var row=[],name="",ok=false,applies=true;
   if(test==="products"){name="x·y";for(i=0;i<X.length;i++)row.push({v:X[i]*Y[i],at:x0+i*cw});}
   else if(!equal){applies=false;}
   else if(test==="differences"){name="difference";for(i=1;i<X.length;i++)row.push({v:Y[i]-Y[i-1],at:x0+(i-.5)*cw});}
   else if(test==="2nd differences"){name="2nd diff.";var d1=[];for(i=1;i<Y.length;i++)d1.push(Y[i]-Y[i-1]);for(i=1;i<d1.length;i++)row.push({v:d1[i]-d1[i-1],at:x0+i*cw});}
   else{name="ratio";for(i=1;i<X.length;i++)row.push({v:Y[i]/Y[i-1],at:x0+(i-.5)*cw});}
   var res;
   if(!applies){F.text(170,128,"The steps in x are "+steps.join(", ")+": not equal.","g-readW");F.text(170,148,"This test needs equal steps in x.","g-readW");
     res="The steps in "+I("x")+" are "+steps.join(", ")+", so they are not equal: the "+test.replace("2nd","second")+" test does not apply. Try the products.";}
   else{
     ok=row.every(function(c){return Math.abs(c.v-row[0].v)<1e-9;});
     F.text(14,136,name,"g-txt","start");
     row.forEach(function(c){F.text(c.at,136,g3(c.v,2),ok?"g-readG":"g-readW");});
     var vals=row.map(function(c){return g3(c.v,2);}).join(", ");
     var approx=row.some(function(c){return Math.abs(Math.round(c.v*100)/100-c.v)>1e-9;})?" (rounded)":"";
     var what={"differences":"differences","2nd differences":"second differences","ratios":"ratios","products":"products "+I("x")+"·"+I("y")}[test];
     var gives={"differences":"linear","2nd differences":"quadratic","ratios":"exponential","products":"inverse"}[test];
     var fm=T.formula.replace(/x/g,"<i>x</i>").replace(/y/,"<i>y</i>");
     if(ok&&test==="2nd differences"&&Math.abs(row[0].v)<1e-9){F.text(170,162,"all 0: the differences are constant","g-readG");
       res="The second differences are all 0, because the differences are already constant: the model is <b>linear</b>, "+fm+", not quadratic.";}
     else if(ok){F.text(170,162,"constant: "+gives,"g-readG");
       res="The "+what+" are "+vals+": <b class='okc'>constant</b>, so the model is <b>"+gives+"</b>: "+fm+".";}
     else{F.text(170,162,"not constant","g-readW");res="The "+what+" are "+vals+approx+": <b class='noc'>not constant</b>, so the model is not "+gives+". Try another test.";}
   }
   var zero=ok&&test==="2nd differences"&&Math.abs(row[0].v)<1e-9;
   return {box:"Table "+P.n+": "+test+(applies?(zero?" all 0: linear":ok?" constant":" not constant"):": steps in x not equal"),html:res};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_f3" */
  var mark='[data-s67="s6_m3_f3"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
