/* s6_m3_f5: the graphs of S6_M3_F5, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- derivative helpers (F5) ---------- */
function R(v){var r=Math.round(v*1e6)/1e6;return Math.abs(r)<1e-12?0:r;}
function par(v,d){return v<0?"("+num(v,d)+")":num(v,d);}
var SUPD={"0":"⁰","1":"¹","2":"²","3":"³","4":"⁴","5":"⁵","6":"⁶","7":"⁷","8":"⁸","9":"⁹"};
function sup(e){return String(e).split("").map(function(c){return SUPD[c]||c;}).join("");}
function plain(s){return s.replace(/<[^>]+>/g,"");}
/* one term c·v^e (no 1x, no x¹, no x⁰); abs: drop the sign */
function term(c,e,v,abs){v=v||"x";var m=abs?Math.abs(c):c;if(e===0)return num(m,3);
  var cs=m===1?"":m===-1?MINUS:num(m,3);return cs+I(v)+(e===1?"":sup(e));}
function poly(terms,v){var out="";terms.forEach(function(t){if(R(t[0])===0)return;
  if(!out)out=term(t[0],t[1],v);else out+=(t[0]<0?" "+MINUS+" ":" + ")+term(t[0],t[1],v,true);});return out||"0";}
/* y = mx + c */
function lin(m,c){var s=poly([[m,1],[c,0]]);return I("y")+" = "+s;}
function exact(v,d){return Math.abs(v*Math.pow(10,d)-Math.round(v*Math.pow(10,d)))<1e-7;}
function fq(v){return exact(v,3)?"= "+num(v,3):"≈ "+num(v,2);}   /* "= 1.25" or "≈ 1.33" */

var EXPLORERS={
 /* Key idea 1: the slope of the tangent at x, plotted as the point (x, f'(x)) */
 derivFn:{aria:"interactive graph: the tangent to y = f(x) and the graph of the derivative",frame:{xmin:-3,xmax:3,ymin:-6,ymax:6,xlab:1,ylab:2},
  sliders:[{id:"x",min:-2.5,max:2.5,step:.1,value:1,dec:1}],
  choice:{id:"f",label:"function",options:["f(x) = x²","f(x) = x³"],value:"f(x) = x²"},
  fix:function(P,set){set("x",Math.round(P.x*10)/10);},
  tour:function(){return [{to:{x:-2},ms:700},{to:{x:0},ms:2600},{to:{x:0},ms:900},{to:{x:2},ms:2600}];},
  draw:function(F,P){var x=P.x,cub=P.f.indexOf("³")>=0,o=F.o;
   var f=cub?function(t){return t*t*t;}:function(t){return t*t;},fp=cub?function(t){return 3*t*t;}:function(t){return 2*t;};
   var y=R(f(x)),m=R(fp(x)),c=R(y-m*x),xs=num(x,1),ms=num(m,4),ys=num(y,4);
   F.path(fp,"g-ghost");if(x>o.xmin)F.path(fp,"g-sec",o.xmin,x);
   F.path(f,"g-curve");
   F.line(x-4,y-4*m,x+4,y+4*m,"g-tan");
   if(m!==y)F.line(x,y,x,m,"g-cursor");
   F.dot(x,y,"g-dot",4);F.dot(x,m,"g-dot2",4.2);
   F.label(2.9,-5,cub?"purple: y = f′(x) = 3x²":"purple: y = f′(x) = 2x","g-readB",0,0,"end");
   var ex=cub?"3 × "+par(x,1)+"²":"2 × "+par(x,1);
   var html="At "+I("x")+" = "+xs+", the slope of the tangent is <b>"+I("f")+"′("+xs+") = "+ex+" = "+ms+"</b>.";
   if(m===0)html+=" The tangent is <b>horizontal</b> (slope 0), so the purple point is on the "+I("x")+"-axis.";
   else if(m<0)html+=" The tangent goes down, so the slope is negative and the purple point is below the "+I("x")+"-axis.";
   else html+=" The tangent goes up, so the slope is positive and the purple point is above the "+I("x")+"-axis.";
   html+="<br>The purple point ("+xs+", "+ms+") is on the graph of the derivative, "+I("f")+"′("+I("x")+") = "+(cub?"3"+I("x")+"²":"2"+I("x"))+"."+(m>o.ymax?" Here it is off the graph, above the top.":"");
   if(Math.abs(y)>o.ymax)html+=" The point ("+xs+", "+ys+") on the curve is off the graph ("+(y>0?"above the top":"below the bottom")+").";
   html+="<br>Tangent at "+I("x")+" = "+xs+": "+lin(m,c)+".";
   return {box:"x = "+xs+": slope of the tangent f′("+xs+") = "+ms,html:html};}},

 /* Key idea 2: the power rule against a measured slope */
 powerRule:{aria:"interactive graph of y = a x to the power n with its tangent",frame:{xmin:-2.5,xmax:2.5,ymin:-10,ymax:10,xlab:1,ylab:2},
  sliders:[{id:"n",min:0,max:5,step:1,value:3,dec:0},{id:"a",min:-3,max:3,step:.5,value:1,dec:1},{id:"x",min:-2,max:2,step:.1,value:1.2,dec:1}],
  fix:function(P,set){set("n",Math.round(P.n));set("a",Math.round(P.a*2)/2);set("x",Math.round(P.x*10)/10);},
  tour:function(){return [{to:{n:3,a:1,x:-1.5},ms:900},{to:{x:1.5},ms:2600},{to:{n:2,a:2},ms:1400},{to:{x:-1.5},ms:2400},{to:{n:0,a:2.5},ms:1400},{to:{n:3,a:1,x:1.2},ms:1600}];},
  draw:function(F,P){var n=P.n,a=P.a,x=P.x,o=F.o;
   var f=function(t){return a*Math.pow(t,n);},fp=function(t){return n===0?0:a*n*Math.pow(t,n-1);};
   var y=R(f(x)),m=R(fp(x)),h=1e-3,meas=(f(x+h)-f(x-h))/(2*h),xs=num(x,1);
   F.path(f,"g-curve");F.line(x-5,y-5*m,x+5,y+5*m,"g-tan");F.dot(x,y,"g-dot",4);
   var fs=a===0?"0":term(a,n),an=R(a*n),fps=(a===0||n===0)?"0":term(an,n-1),html,box;
   var line2="";
   if(a===0||n===0){
     html="<b>"+I("f")+"("+I("x")+") = "+fs+"</b> is a constant: its graph is a horizontal line"+(a===0?" (the "+I("x")+"-axis)":"")+", so <b>"+I("f")+"′("+I("x")+") = 0</b>. The slope is 0 everywhere.";
     box="f(x) = "+plain(fs)+" is a constant: f′(x) = 0";
   } else if(n===1){
     html="<b>"+I("f")+"("+I("x")+") = "+fs+"</b> is a straight line, so <b>"+I("f")+"′("+I("x")+") = "+num(a,1)+"</b>: the slope is "+num(a,1)+" everywhere.";
     line2="At "+I("x")+" = "+xs+": slope "+num(a,1)+". Slope measured on the graph with a tiny step: ≈ "+num(meas,2)+".";
     box="f(x) = "+plain(fs)+", so f′(x) = "+num(a,1)+" everywhere";
   } else {
     html="<b>"+I("f")+"("+I("x")+") = "+fs+"</b>. Power rule: bring the "+n+" down and lower the power by 1: <b>"+I("f")+"′("+I("x")+") = "+(a===1?"":num(a,1)+" × "+n+term(1,n-1)+" = ")+fps+"</b>.";
     var pw=n-1===1?par(x,1):par(x,1)+sup(n-1);
     line2="At "+I("x")+" = "+xs+": <b>"+I("f")+"′("+xs+") = "+num(an,1)+" × "+pw+" = "+num(m,5)+"</b>. Slope measured on the graph with a tiny step: ≈ "+num(meas,2)+".";
     if(m===0)line2+=" The tangent is horizontal.";
     box="f(x) = "+plain(fs)+", f′(x) = "+plain(fps)+", f′("+xs+") = "+num(m,5);
   }
   if(line2)html+="<br>"+line2;
   if(Math.abs(y)>o.ymax)html+="<br>The point ("+xs+", "+num(y,5)+") is off the graph ("+(y>0?"above the top":"below the bottom")+").";
   return {box:box,html:html};}},

 /* Key idea 3: a quadratic and its derivative 2ax + b */
 polyDeriv:{aria:"interactive graph of a quadratic f and its derivative f prime",frame:{xmin:-2,xmax:6,ymin:-5,ymax:7,xlab:1,ylab:1},
  sliders:[{id:"a",min:-2,max:2,step:.5,value:1,dec:1},{id:"b",min:-6,max:6,step:1,value:-6,dec:0},{id:"c",min:-5,max:5,step:1,value:5,dec:0},{id:"x",min:-2,max:6,step:.1,value:.5,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);set("b",Math.round(P.b));set("c",Math.round(P.c));set("x",Math.round(P.x*10)/10);},
  tour:function(){return [{to:{a:1,b:-6,c:5,x:-.5},ms:800},{to:{x:3},ms:2400},{to:{x:3},ms:1000},{to:{x:5.5},ms:1800},{to:{a:-1,b:4,c:1,x:2},ms:1600},{to:{x:4.5},ms:1600},{to:{a:1,b:-6,c:5,x:.5},ms:1600}];},
  draw:function(F,P){var a=P.a,b=P.b,c=P.c,x=P.x,o=F.o;
   var f=function(t){return a*t*t+b*t+c;},fp=function(t){return 2*a*t+b;};
   var y=R(f(x)),m=R(fp(x)),xs=num(x,1),fs=quad(a,b,c),fps=quad(0,2*a,b),html,box,st;
   if(a!==0){var xv=R(-b/(2*a)),yv=R(f(xv));F.line(xv,o.ymin,xv,o.ymax,"g-dash");}
   F.path(fp,"g-sec");F.path(f,"g-curve");
   F.line(x-3,y-3*m,x+3,y+3*m,"g-tan");
   if(m!==y)F.line(x,y,x,m,"g-cursor");
   F.dot(x,y,"g-dot",4);F.dot(x,m,"g-dot2",4);
   F.label(5.9,6.3,"y = f′(x)","g-readB",0,0,"end");
   if(a!==0&&F.dot(xv,yv,"g-open",4))F.label(xv,yv,"vertex","g-readA",0,(a>0||yv>6.3)?15:-8,"middle");
   var sub=num(2*a,1)+" × "+par(x,1)+(b?signed(b):"");
   html="<b>"+I("f")+"("+I("x")+") = "+fs+"</b>, so <b>"+I("f")+"′("+I("x")+") = "+fps+"</b>.<br>";
   if(a===0&&b===0){
     html+="This is a constant: the graph is a horizontal line, so "+I("f")+"′("+I("x")+") = 0 everywhere and there is no vertex.";
     box="f(x) = "+plain(fs)+" is a constant: f′(x) = 0, no vertex";
   } else if(a===0){
     st=b<0?"negative, so "+I("f")+" is <b>decreasing</b> (going down)":"positive, so "+I("f")+" is <b>increasing</b> (going up)";
     html+="This is a straight line, so "+I("f")+"′("+I("x")+") = "+num(b)+" is the same everywhere: it is "+st+", and there is no vertex.";
     box="f(x) is a line: f′(x) = "+num(b)+" everywhere, no vertex";
   } else {
     if(m===0)st=" This is 0: the tangent is <b>horizontal</b>, so this is the vertex.";
     else if(m<0)st=" This is negative, so "+I("f")+" is <b>decreasing</b> (going down) here.";
     else st=" This is positive, so "+I("f")+" is <b>increasing</b> (going up) here.";
     html+="At "+I("x")+" = "+xs+": "+I("f")+"′("+xs+") = "+sub+" = <b>"+num(m,1)+"</b>."+st;
     var off=(xv<o.xmin||xv>o.xmax||yv<o.ymin||yv>o.ymax)?" (off the graph)":"";
     var vx=exact(xv,3)?num(xv,3):null,vy=exact(yv,3)?num(yv,3):null;
     html+="<br>Vertex: "+I("f")+"′("+I("x")+") = 0 when "+fps+" = 0, so "+I("x")+" "+fq(xv)+". "+
       (vx!==null?I("f")+"("+vx+") = "+(vy!==null?vy:"≈ "+num(yv,2))+", so the vertex is ("+vx+", "+(vy!==null?vy:num(yv,2))+")":"The vertex is ≈ ("+num(xv,2)+", "+num(yv,2)+")")+
       ", a <b>"+(a>0?"minimum":"maximum")+"</b>"+off+".";
     box=m===0?"f′("+xs+") = 0: horizontal tangent at the vertex":"f′("+xs+") = "+plain(sub)+" = "+num(m,1)+": f is "+(m<0?"decreasing":"increasing");
   }
   return {box:box,html:html};}},

 /* Key idea 4: from the graph of f to the graph of f' */
 fToFprime:{aria:"interactive graph: a function f, coloured where it increases and decreases, and the graph of its derivative",frame:{xmin:-2.5,xmax:2.5,ymin:-4,ymax:6,xlab:1,ylab:1},
  sliders:[{id:"x",min:-2.2,max:2.2,step:.1,value:-1.5,dec:1}],
  choice:{id:"f",label:"function",options:["½(x³ − 3x)","x² − 2x","−x³ + 3x","x³"],value:"½(x³ − 3x)"},
  fix:function(P,set){set("x",Math.round(P.x*10)/10);},
  tour:function(){return [{to:{x:-2.2},ms:600},{to:{x:-1},ms:1800},{to:{x:-1},ms:900},{to:{x:1},ms:2400},{to:{x:1},ms:900},{to:{x:2.2},ms:1600}];},
  draw:function(F,P){var x=P.x,o=F.o,k=P.f,D;
   if(k==="x² − 2x")D={f:function(t){return t*t-2*t;},fp:function(t){return 2*t-2;},fpS:"2"+I("x")+" "+MINUS+" 2",sub:function(t){return "2 × "+par(t,1)+" "+MINUS+" 2";},z:[1]};
   else if(k==="−x³ + 3x")D={f:function(t){return -t*t*t+3*t;},fp:function(t){return -3*t*t+3;},fpS:MINUS+"3"+I("x")+"² + 3",sub:function(t){return MINUS+"3 × "+par(t,1)+"² + 3";},z:[-1,1],ext:{x:0,txt:"increases most steeply here, so the graph of "+I("f")+"′ is at its <b>highest point</b>, 3"}};
   else if(k==="x³")D={f:function(t){return t*t*t;},fp:function(t){return 3*t*t;},fpS:"3"+I("x")+"²",sub:function(t){return "3 × "+par(t,1)+"²";},z:[0]};
   else D={f:function(t){return .5*(t*t*t-3*t);},fp:function(t){return 1.5*(t*t-1);},fpS:"1.5("+I("x")+"² "+MINUS+" 1)",sub:function(t){return "1.5 × ("+par(t,1)+"² "+MINUS+" 1)";},z:[-1,1],ext:{x:0,txt:"decreases most steeply here, so the graph of "+I("f")+"′ is at its <b>lowest point</b>, "+MINUS+"1.5"}};
   var y=R(D.f(x)),m=R(D.fp(x)),xs=num(x,1),ms=num(m,3);
   /* f in pieces: green where f' > 0, orange where f' < 0 */
   var cuts=[o.xmin].concat(D.z,[o.xmax]);
   for(var i=0;i<cuts.length-1;i++){var mid=(cuts[i]+cuts[i+1])/2;F.path(D.f,D.fp(mid)>0?"g-up":"g-down",cuts[i],cuts[i+1]);}
   F.path(D.fp,"g-ghost");if(x>o.xmin)F.path(D.fp,"g-sec",o.xmin,x);
   F.line(x-2,y-2*m,x+2,y+2*m,"g-tan");
   if(m!==y)F.line(x,y,x,m,"g-cursor");
   D.z.forEach(function(z){if(z<=x+1e-9)F.dot(z,0,"g-dot2",3.6);});
   F.dot(x,y,"g-dot",4);F.dot(x,m,"g-dot2",4.2);
   F.label(0.12,5.45,"purple: y = f′(x)","g-readB",0,0,"start");
   var html="<b>"+I("f")+"′("+I("x")+") = "+D.fpS+"</b>. At "+I("x")+" = "+xs+": "+I("f")+"′("+xs+") = "+D.sub(x)+" = <b>"+ms+"</b>.",box;
   if(m===0){var l=D.fp(x-.05),r=D.fp(x+.05);
     if(l>0&&r>0){html+=" This is 0, but "+I("f")+"′ is positive on both sides, so "+I("f")+" keeps increasing: "+I("x")+" = "+xs+" is <b>not a turning point</b>. The graph of "+I("f")+"′ touches the "+I("x")+"-axis here.";box="f′("+xs+") = 0, but this is not a turning point";}
     else {var mx=l>0;html+=" This is 0: "+I("f")+" has a <b>turning point</b> here, a <b>"+(mx?"maximum":"minimum")+"</b>, because "+I("f")+"′ changes from "+(mx?"positive to negative":"negative to positive")+". The graph of "+I("f")+"′ meets the "+I("x")+"-axis.";box="f′("+xs+") = 0: turning point of f (a "+(mx?"maximum":"minimum")+")";}
   } else if(m>0){html+=" This is positive, so "+I("f")+" is <b>increasing</b> (green) and the graph of "+I("f")+"′ is above the "+I("x")+"-axis.";box="f′("+xs+") = "+ms+" > 0: f is increasing";}
   else {html+=" This is negative, so "+I("f")+" is <b>decreasing</b> (orange) and the graph of "+I("f")+"′ is below the "+I("x")+"-axis.";box="f′("+xs+") = "+ms+" < 0: f is decreasing";}
   if(D.ext&&x===D.ext.x)html+=" "+I("f")+" "+D.ext.txt+".";
   if(m>o.ymax||m<o.ymin)html+=" (The purple point ("+xs+", "+ms+") is off the graph, "+(m>0?"above the top":"below the bottom")+".)";
   if(y>o.ymax||y<o.ymin)html+=" (The point on "+I("f")+" is off the graph, "+(y>0?"above the top":"below the bottom")+".)";
   return {box:box,html:html};}},

 /* Key idea 5: a particle on a line (top) and its velocity graph (bottom) */
 motion:{aria:"interactive picture of a particle moving on a line, with its velocity graph",frame:{canvas:true,height:300},
  sliders:[{id:"t",min:0,max:5,step:.1,value:1.5,dec:1}],
  choice:{id:"m",label:"motion",options:["s(t) = t³ − 9t² + 24t","s(t) = 6t − t²"],value:"s(t) = t³ − 9t² + 24t"},
  fix:function(P,set){set("t",Math.round(P.t*10)/10);},
  tour:function(){return [{to:{t:0},ms:500},{to:{t:5},ms:8000}];},
  draw:function(F,P){var t=P.t,one=P.m.indexOf("³")>=0,D;
   if(one)D={s:function(u){return u*u*u-9*u*u+24*u;},v:function(u){return 3*u*u-18*u+24;},a:function(u){return 6*u-18;},
     sS:poly([[1,3],[-9,2],[24,1]],"t"),vS:poly([[3,2],[-18,1],[24,0]],"t"),aS:poly([[6,1],[-18,0]],"t"),z:[2,4],smax:20,sstep:5,vmin:-4,vmax:24,vstep:4};
   else D={s:function(u){return 6*u-u*u;},v:function(u){return 6-2*u;},a:function(){return -2;},
     sS:poly([[6,1],[-1,2]],"t"),vS:poly([[6,0],[-2,1]],"t"),aS:MINUS+"2",z:[3],smax:10,sstep:2,vmin:-4,vmax:6,vstep:2};
   var s=R(D.s(t)),v=R(D.v(t)),a=R(D.a(t));
   /* top panel: the line of positions */
   var X0=30,X1=320,LY=46;function X(q){return X0+q/D.smax*(X1-X0);}
   F.text(X0-4,14,"position s (m)","g-lbl","start");
   F.seg(X0,LY,X1+6,LY,"g-axis");
   for(var q=0;q<=D.smax+1e-9;q+=D.sstep){F.seg(X(q),LY-3,X(q),LY+3,"g-tick");F.text(X(q),LY+14,num(q),"g-lbl");}
   /* the path so far: each leg is drawn a little higher than the last */
   var marks=[0].concat(D.z.filter(function(z){return z<t;}),[t]),leg;
   for(leg=0;leg<marks.length-1;leg++){var y0=LY-8-5*leg,d="";
     for(var j=0;j<=40;j++){var u=marks[leg]+(marks[leg+1]-marks[leg])*j/40;d+=(j?" L":"M")+X(D.s(u)).toFixed(1)+","+y0;}
     if(marks[leg+1]>marks[leg])F.el("path",{"class":"g-sec",d:d},F.dyn);}
   F.circ(X(s),LY,5.5,"g-dot2");
   /* bottom panel: velocity graph */
   var L=30,Rr=320,T=86,B=250;function TX(u){return L+u/5*(Rr-L);}function VY(w){return B-(w-D.vmin)/(D.vmax-D.vmin)*(B-T);}
   for(var g=0;g<=5;g++)F.seg(TX(g),T,TX(g),B,"g-grid");
   for(var w=D.vmin;w<=D.vmax+1e-9;w+=D.vstep){F.seg(L,VY(w),Rr,VY(w),"g-grid");if(w!==0)F.text(L-4,VY(w)+3.3,num(w),"g-lbl","end");}
   F.seg(L,VY(0),Rr+8,VY(0),"g-axis");F.seg(L,B,L,T-8,"g-axis");
   for(g=1;g<=5;g++)F.text(TX(g),VY(0)+12,String(g),"g-lbl");F.text(L-4,VY(0)+12,"0","g-lbl","end");
   F.text(Rr+8,VY(0)-5,"t (s)","g-name","end");F.text(L+6,T-2,"v (m/s)","g-name","start");
   function vpath(u0,u1,cls){var d="";for(var j=0;j<=120;j++){var u=u0+(u1-u0)*j/120;d+=(j?" L":"M")+TX(u).toFixed(1)+","+VY(D.v(u)).toFixed(1);}F.el("path",{"class":cls,d:d},F.dyn);}
   vpath(0,5,"g-curve2");if(t>0)vpath(0,t,"g-curve");
   D.z.forEach(function(z){if(z<=t+1e-9)F.circ(TX(z),VY(0),3.4,"g-dot2");});
   F.seg(TX(t),VY(0),TX(t),VY(v),"g-cursor");F.circ(TX(t),VY(v),4.2,"g-dot");
   /* distance travelled so far */
   var dist=0;for(leg=0;leg<marks.length-1;leg++)dist+=Math.abs(D.s(marks[leg+1])-D.s(marks[leg]));dist=R(dist);
   var ts=num(t,1),html="<b>"+I("s")+"("+I("t")+") = "+D.sS+"</b>, so "+I("v")+"("+I("t")+") = "+D.vS+" and "+I("a")+"("+I("t")+") = "+D.aS+".<br>"+
     "At "+I("t")+" = "+ts+" s: position <b>"+I("s")+" = "+num(s,3)+" m</b>, velocity <b>"+I("v")+" = "+num(v,3)+" m/s</b>, acceleration <b>"+I("a")+" = "+num(a,3)+" m/s²</b>.<br>";
   if(v===0)html+=I("v")+" = 0: it is <b>at rest for an instant</b>"+(t>0&&t<5?" and turns round here":"")+".";
   else {html+=(v>0?I("v")+" &gt; 0: moving in the <b>positive direction</b> (to the right)":I("v")+" &lt; 0: moving in the <b>negative direction</b> (to the left)")+", speed "+num(Math.abs(v),3)+" m/s. ";
     if(a===0)html+=I("a")+" = 0: at this instant it is neither speeding up nor slowing down.";
     else if((a>0)===(v>0))html+=I("v")+" and "+I("a")+" have the same sign: <b>speeding up</b>.";
     else html+=I("v")+" and "+I("a")+" have opposite signs: <b>slowing down</b>.";}
   html+="<br>Distance travelled so far: "+(marks.length>2?marks.slice(0,-1).map(function(u,i){return num(R(Math.abs(D.s(marks[i+1])-D.s(u))),3);}).join(" + ")+" = ":"")+"<b>"+num(dist,3)+" m</b>"+
     (Math.abs(dist-Math.abs(s))>1e-9?", although it is now "+num(s,3)+" m from the start.":".");
   F.box("t = "+ts+" s: s = "+num(s,3)+" m, v = "+num(v,3)+" m/s, a = "+num(a,3)+" m/s²");
   return {html:html};}}
};
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_f5" */
  var mark='[data-s67="s6_m3_f5"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
