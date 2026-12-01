/* 5p_exp_log_methods: the graphs of a lesson written without a sheet (Phase 5, plan section 20). The engine (frame,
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
/* ---------- 5p_exp_log_methods ---------- */
function ex(v,d){return eqs(v,d==null?3:d);}
function ek(k){return k===1?"e"+"<sup>"+I("x")+"</sup>":"e<sup>"+(k===-1?MINUS:num(k,1))+I("x")+"</sup>";}
var EXPLORERS={
 /* Key idea 1: y = e^(kx) has slope k times its height; k = 1 gives e^x, equal to its own derivative */
 ownslope:{aria:"interactive graph of y = e to the power kx with the tangent at a point, comparing the slope with the height",
  frame:{xmin:-2.5,xmax:2.5,ymin:0,ymax:6,xstep:.5,xlab:1,ystep:1,ylab:1},
  sliders:[{id:"k",label:"<i>k</i>",min:-1,max:1.5,step:.1,value:1,dec:1},{id:"a",label:"point <i>x</i>",min:-2,max:1.6,step:.1,value:1,dec:1}],
  fix:function(P,set){set("k",Math.round(P.k*10)/10);set("a",Math.round(P.a*10)/10);},
  tour:function(){return [{to:{k:1,a:-2},ms:900},{to:{a:1.6},ms:3200},{to:{k:.5},ms:1400},{to:{a:-1},ms:2000},{to:{k:1,a:1},ms:1400}];},
  draw:function(F,P){var k=P.k,a=P.a,f=function(x){return Math.exp(k*x);},y=f(a),s=k*y;
   F.path(f,"g-curve");F.path(function(x){return y+s*(x-a);},"g-tan",a-1.2,a+1.2);
   F.line(a,0,a,y,"g-cursor");F.dot(a,y,"g-dot",4);
   F.label(-2.4,5.5,"y = "+(k===1?"eˣ":Math.abs(k)<1e-9?"1":k===-1?"e^(−x)":"e^("+num(k,1)+"x)"),"g-readA",0,0,"start");
   var ks=num(k,1),kc=k===1?"":k===-1?MINUS:ks,html=(Math.abs(k)<1e-9?"<b>"+I("y")+" = e<sup>0</sup> = 1</b>, so "+I("y")+"′ = 0.":"<b>"+I("y")+" = "+ek(k)+"</b>, so "+I("y")+"′ = "+(k===1?"":ks+" × ")+ek(k)+" = "+kc+I("y")+".")+
    "<br>At "+I("x")+" = "+num(a,1)+": height "+ex(y)+", slope of the tangent "+ex(s)+".";
   if(Math.abs(k)<1e-9)html+="<br>"+I("k")+" = 0: the graph is the line "+I("y")+" = 1, with slope 0.";
   else html+="<br>Slope ÷ height = "+ks+(k===1?": <b class='okc'>the slope equals the height everywhere. This is "+I("e")+"<sup>"+I("x")+"</sup>"+", with "+I("y")+"′ = "+I("y")+" and "+I("y")+"(0) = 1.</b>":
    ": the slope is always "+ks+" times the height. Set "+I("k")+" = 1 for "+I("e")+"<sup>"+I("x")+"</sup>"+".");
   return {box:"x = "+num(a,1)+": height "+ex(y)+", slope "+ex(s)+(Math.abs(k)>1e-9?", slope/height = "+ks:""),html:html};}},

 /* Key idea 2: Euler's method for y' = y, y(0) = 1, from 0 to 1 with n steps */
 euler:{aria:"interactive graph of Euler's method for y prime equals y from x = 0 to 1, with the curve y = e to the x",
  frame:{xmin:0,xmax:1.1,ymin:0,ymax:3,xstep:.1,xlab:.5,ystep:.5,ylab:1},
  sliders:[{id:"n",label:"steps <i>n</i>",min:1,max:20,step:1,value:4,dec:0}],
  fix:function(P,set){set("n",Math.round(P.n));},
  tour:function(){return [{to:{n:1},ms:600},{to:{n:20},ms:5600},{to:{n:4},ms:1400}];},
  draw:function(F,P){var n=P.n,h=1/n,x=0,y=1,pts=[[0,1]],i;
   F.path(Math.exp,"g-curve",0,1.1);
   for(i=0;i<n;i++){y=y*(1+h);x+=h;pts.push([x,y]);}
   for(i=0;i<n;i++)F.line(pts[i][0],pts[i][1],pts[i+1][0],pts[i+1][1],"g-tan");
   pts.forEach(function(p){F.dot(p[0],p[1],"g-dot2",n>10?2.4:3.4);});
   F.dot(1,Math.E,"g-dot",3.6);F.label(1.02,Math.E,"e","g-readA",0,4,"start");
   var est=Math.pow(1+h,n),err=Math.E-est;
   var html="<b>"+I("h")+" = 1/"+n+" "+eqs(h,3)+"</b>: each step multiplies "+I("y")+" by 1 + "+I("h")+" "+eqs(1+h,3)+"."+
    "<br>After "+n+" step"+(n>1?"s":"")+": "+I("y")+"(1) ≈ (1 + "+num(h,3)+")"+sup(n)+" "+eqs(est,4)+", and "+I("e")+" ≈ 2.7183."+
    "<br>Error ≈ "+fx(err,4)+". The broken line stays under the curve, because "+I("e")+"<sup>"+I("x")+"</sup>"+" is convex; more steps make the error smaller.";
   return {box:"n = "+n+": y(1) ≈ "+fx(est,4)+", error ≈ "+fx(err,4),html:html};}},

 /* Key idea 3: Newton's method on ln x + x = 0 */
 newton:{aria:"interactive graph of Newton's method on f(x) = ln x + x: each tangent meets the x-axis at the next value",
  frame:{xmin:0,xmax:2.2,ymin:-2.5,ymax:3.5,xstep:.1,xlab:.5,ystep:.5,ylab:1},
  sliders:[{id:"x0",label:"start <i>x</i>₀",min:.1,max:2.1,step:.05,value:1.5,dec:2},{id:"s",label:"steps",min:0,max:5,step:1,value:1,dec:0}],
  fix:function(P,set){set("x0",Math.round(P.x0*20)/20);set("s",Math.round(P.s));},
  tour:function(){return [{to:{x0:1.5,s:0},ms:600},{to:{s:4},ms:3600},{to:{x0:.2},ms:2200},{to:{x0:1.5,s:1},ms:1400}];},
  draw:function(F,P){var f=function(x){return Math.log(x)+x;},d=function(x){return 1/x+1;},x=P.x0,list=[x],i;
   F.path(f,"g-curve",.03,2.2);F.label(2.15,f(2.15)-.25,"y = ln x + x","g-readA",0,0,"end");
   for(i=0;i<P.s;i++){var y=f(x),xn=x-y/d(x);F.line(x,0,x,y,"g-cursor");F.line(x,y,xn,0,"g-tan");F.dot(x,y,"g-dot",3.4);x=xn;list.push(x);}
   F.dot(x,0,"g-dot2",4);
   var html="<b>"+I("x")+"ₙ₊₁ = "+I("x")+"ₙ − "+I("f")+"("+I("x")+"ₙ)/"+I("f")+"′("+I("x")+"ₙ)</b>, with "+I("f")+"′("+I("x")+") = 1/"+I("x")+" + 1.<br>"+
    list.map(function(v,j){return I("x")+"<sub>"+j+"</sub> = "+fx(v,6);}).join(", ")+".";
   html+=P.s===0?"<br>Move the steps slider: each tangent meets the "+I("x")+"-axis at the next value."
     :"<br>"+I("f")+"("+I("x")+"<sub>"+P.s+"</sub>) ≈ "+fx(f(x),6)+". The root is 0.567143 to 6 decimal places"+(Math.abs(x-.5671433)<5e-7?": <b class='okc'>reached</b>.":".");
   return {box:"x"+sub(P.s)+" = "+fx(x,6),html:html};}},

 /* Key idea 4: x^n e^(-x) rises, then the exponential wins */
 growth:{aria:"interactive graph of y = x to the power n times e to the minus x, which rises and then falls to 0",
  frame:{xmin:0,xmax:14,ymin:0,ymax:5,xstep:1,xlab:2,ystep:.5,ylab:1},
  sliders:[{id:"n",label:"power <i>n</i>",min:1,max:4,step:1,value:2,dec:0},{id:"a",label:"<i>x</i>",min:0,max:14,step:.5,value:8,dec:1}],
  fix:function(P,set){set("n",Math.round(P.n));set("a",Math.round(P.a*2)/2);},
  tour:function(){return [{to:{a:0},ms:600},{to:{a:14},ms:4200},{to:{n:4},ms:1000},{to:{a:4},ms:2400},{to:{n:2,a:8},ms:1400}];},
  draw:function(F,P){var n=P.n,f=function(x){return Math.pow(x,n)*Math.exp(-x);},a=P.a,y=f(a),top=Math.pow(n/Math.E,n);
   F.path(f,"g-curve");F.line(a,0,a,y,"g-cursor");F.dot(a,y,"g-dot",4);F.dot(n,top,"g-dot2",3.4);
   F.label(13.8,4.6,"y = x"+(n===1?"":sup(n))+"e⁻ˣ","g-readA",0,0,"end");
   var pn=n===1?"":sup(n),html="<b>"+I("y")+" = "+I("x")+pn+I("e")+"<sup>"+MINUS+I("x")+"</sup> = "+I("x")+pn+"/"+I("e")+"<sup>"+I("x")+"</sup>"+"</b>. At "+I("x")+" = "+num(a,1)+": "+I("y")+" "+eqs(y,4)+"."+
    "<br>It is largest at "+I("x")+" = "+n+" ("+I("y")+" "+eqs(top,3)+"); after that "+I("e")+"<sup>"+I("x")+"</sup>"+" grows much faster than "+I("x")+pn+", so "+I("y")+" tends to 0: "+I("y")+" = 0 is an asymptote.";
   return {box:"x = "+num(a,1)+": y "+eqs(y,4),html:html};}},

 /* Key idea 5: the full study of f(x) = ln x / x */
 study:{aria:"interactive graph of f(x) = ln x over x with its maximum, its inflection point and its two asymptotes",
  frame:{xmin:0,xmax:12,ymin:-2,ymax:.8,xstep:1,xlab:2,ystep:.2,ylab:.4},
  sliders:[{id:"a",label:"<i>x</i>",min:.3,max:12,step:.1,value:2,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*10)/10);},
  tour:function(){return [{to:{a:.4},ms:700},{to:{a:12},ms:6000},{to:{a:2},ms:1400}];},
  draw:function(F,P){var f=function(x){return Math.log(x)/x;},a=P.a,y=f(a),d1=(1-Math.log(a))/(a*a),d2=(2*Math.log(a)-3)/(a*a*a),xi=Math.exp(1.5);
   F.path(f,"g-curve",.05,12);F.line(0,-2,0,.8,"g-dash");
   F.dot(1,0,"g-dot2",3.2);F.dot(Math.E,1/Math.E,"g-dot2",3.4);F.dot(xi,f(xi),"g-dot2",3.4);
   F.label(Math.E,1/Math.E,"max","g-readB",0,-8,"middle");F.label(xi,f(xi),"inflexion","g-readB",4,-8,"start");
   F.line(a,0,a,y,"g-cursor");F.dot(a,y,"g-dot",4);
   var sg=function(v){return Math.abs(v)<1e-9?"0":v>0?"+":MINUS;};
   var html="<b>"+I("f")+"("+I("x")+") = ln "+I("x")+"/"+I("x")+"</b>, "+I("x")+" > 0. At "+I("x")+" = "+num(a,1)+": "+I("f")+" "+eqs(y,3)+", "+
    I("f")+"′ has sign "+sg(d1)+" ("+(d1>0?"increasing":d1<0?"decreasing":"stationary")+"), "+I("f")+"″ has sign "+sg(d2)+" ("+(d2>0?"convex":d2<0?"concave":"inflexion")+")."+
    "<br>Zero at "+I("x")+" = 1; maximum 1/"+I("e")+" ≈ 0.368 at "+I("x")+" = "+I("e")+"; inflexion at "+I("x")+" = "+I("e")+"<sup>1.5</sup> ≈ 4.48. Asymptotes: "+I("x")+" = 0 (the limit at 0 is −∞) and "+I("y")+" = 0 (the limit at +∞ is 0).";
   return {box:"x = "+num(a,1)+": f "+eqs(y,3)+", f′ "+sg(d1)+", f″ "+sg(d2),html:html};}},

 /* Key idea 6: a drug model C(t) = a t e^(-bt) */
 drug:{aria:"interactive graph of a drug concentration model C(t) = a t e to the minus b t, with its peak and its fastest fall",
  frame:{xmin:0,xmax:20,ymin:0,ymax:16,xstep:1,xlab:4,ystep:2,ylab:4,xname:"t",yname:"C"},
  sliders:[{id:"a",label:"<i>a</i>",min:2,max:10,step:1,value:10,dec:0},{id:"b",label:"<i>b</i>",min:.25,max:1,step:.05,value:.25,dec:2},{id:"t",label:"<i>t</i>",min:0,max:20,step:.5,value:6,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a));set("b",Math.round(P.b*20)/20);set("t",Math.round(P.t*2)/2);},
  tour:function(){return [{to:{t:0},ms:600},{to:{t:20},ms:4400},{to:{b:.5},ms:1400},{to:{b:.25,t:6},ms:1400}];},
  draw:function(F,P){var a=P.a,b=P.b,C=function(t){return a*t*Math.exp(-b*t);},t=P.t,c=C(t),tm=1/b,cm=a/(b*Math.E),ti=2/b;
   F.path(C,"g-curve");F.dot(tm,cm,"g-dot2",3.6);F.label(tm,cm,"peak","g-readB",0,-8,"middle");
   if(ti<=20){F.dot(ti,C(ti),"g-dot2",3.4);F.label(ti,C(ti),"fastest fall","g-readB",4,-6,"start");}
   F.line(t,0,t,c,"g-cursor");F.dot(t,c,"g-dot",4);
   var bc=b===1?"":num(b,2),html="<b>"+I("C")+"("+I("t")+") = "+a+I("t")+I("e")+"<sup>"+MINUS+bc+I("t")+"</sup></b> (mg/L, "+I("t")+" in hours). At "+I("t")+" = "+num(t,1)+": "+I("C")+" "+eqs(c,2)+"."+
    "<br>"+I("C")+"′("+I("t")+") = "+a+"(1 − "+bc+I("t")+")"+I("e")+"<sup>"+MINUS+bc+I("t")+"</sup> = 0 at "+I("t")+" = 1/"+I("b")+" "+eqs(tm,2)+": the peak, "+I("C")+" "+eqs(cm,2)+"."+
    "<br>"+I("C")+"″ = 0 at "+I("t")+" = 2/"+I("b")+" "+eqs(ti,2)+": the concentration falls fastest there. In the long run "+I("C")+" tends to 0.";
   return {box:"t = "+num(t,1)+": C "+eqs(c,2)+"; peak "+fx(cm,2)+" at t = "+num(tm,2),html:html};}}
};
function sub(s){var SB={"0":"₀","1":"₁","2":"₂","3":"₃","4":"₄","5":"₅","6":"₆","7":"₇","8":"₈","9":"₉"};return String(s).split("").map(function(c){return SB[c]||c;}).join("");}
var FIGS={};

function init(){
  var mark='[data-s67="5p_exp_log_methods"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
