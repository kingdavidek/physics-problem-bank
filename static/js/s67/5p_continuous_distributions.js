/* 5p_continuous_distributions: the graphs of a lesson written without a sheet (Phase 5, plan section 20). The engine (frame,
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
/* ---------- 5p_continuous_distributions ---------- */
/* the lesson's density: f(x) = 3x^2/8 on [0, 2], F(x) = x^3/8 */
function f0(x){return x<0||x>2?0:3*x*x/8;}
function F0(x){return x<=0?0:x>=2?1:x*x*x/8;}
function shade(F,f,a,b,cls){if(b<=a)return null;var n=120,d="M"+F.sx(a).toFixed(1)+","+F.sy(0).toFixed(1);
  for(var i=0;i<=n;i++){var x=a+(b-a)*i/n;d+=" L"+F.sx(x).toFixed(1)+","+F.sy(f(x)).toFixed(1);}
  d+=" L"+F.sx(b).toFixed(1)+","+F.sy(0).toFixed(1)+" Z";return el("path",{"class":cls||"g-shadeA",d:d},F.dyn);}
function curveOn(F,f,a,b,cls){return F.path(f,cls||"g-curve",a,b);}
var D2={xmin:0,xmax:2.2,ymin:0,ymax:1.6,xstep:.5,xlab:.5,ystep:.25,ylab:.5};
var EXPLORERS={
 /* Key idea 1: a histogram with areas as probabilities, and the density curve */
 histo:{aria:"interactive histogram of a continuous random variable with a number of classes you choose, approaching the density curve",
  frame:D2,
  sliders:[{id:"n",label:"number of classes",min:2,max:40,step:2,value:4,dec:0}],
  fix:function(P,set){set("n",Math.round(P.n/2)*2);},
  tour:function(){return [{to:{n:40},ms:3000},{to:{n:4},ms:1800}];},
  draw:function(F,P){var n=P.n,w=2/n,i;
   for(i=0;i<n;i++){var a=i*w,b=a+w,h=(F0(b)-F0(a))/w;el("rect",{"class":i===n-1?"g-shadeAlt":"g-shadeA",x:F.sx(a),y:F.sy(h),width:F.sx(b)-F.sx(a),height:F.sy(0)-F.sy(h)},F.dyn);}
   curveOn(F,f0,0,2,"g-curve");
   var last=1-F0(2-w);
   var html=n+" classes of width "+num(w,3)+": the area of each bar is the probability of its class. The last bar (teal) has area <b>P("+num(2-w,3)+" ≤ "+I("X")+" ≤ 2) "+eqs(last,4)+"</b>."+
    "<br>As the classes get narrower, the tops of the bars approach the density curve "+I("f")+"("+I("x")+") = 3"+I("x")+"²/8. A single value has no width: "+I("P")+"("+I("X")+" = 1) = 0.";
   return {box:"last bar: area "+eqs(last,4),html:html};}},

 /* Key idea 2: f(x) = k x (2 - x) is a density only when the area is 1 */
 density:{aria:"interactive graph of f(x) = k x (2 - x) on [0, 2] and the area under it, which must be 1 for a density",
  frame:D2,
  sliders:[{id:"k",label:"k",min:.25,max:1.5,step:.05,value:1,dec:2}],
  fix:function(P,set){set("k",Math.round(P.k*20)/20);},
  tour:function(){return [{to:{k:.25},ms:1400},{to:{k:1.5},ms:2600},{to:{k:.75},ms:1400}];},
  draw:function(F,P){var k=P.k,f=function(x){return x<0||x>2?0:k*x*(2-x);},A=4*k/3,ok=Math.abs(A-1)<1e-9;
   shade(F,f,0,2,ok?"g-shadeG":"g-shadeA");curveOn(F,f,0,2,"g-curve");
   var html=I("f")+"("+I("x")+") = "+(Math.abs(k-1)<1e-9?"":num(k,2))+I("x")+"(2 − "+I("x")+"): area = "+num(k,2)+" × ∫<sub>0</sub><sup>2</sup> (2"+I("x")+" − "+I("x")+"²) d"+I("x")+" = "+num(k,2)+" × 4/3 "+eqs(A,3)+"."+
    "<br>"+(ok?"<b class='okc'>The area is 1, and f(x) ≥ 0 on [0, 2]: f is a density.</b>":"<b>Not a density</b>: the total area must be 1. Set "+I("k")+" = 0.75.");
   return {box:"area "+eqs(A,3)+(ok?"   a density":""),html:html};}},

 /* Key idea 3: P(a <= X <= b) as an area */
 prob:{aria:"interactive graph of the density 3x squared over 8 on [0, 2] with the area between two values a and b shaded",
  frame:D2,
  sliders:[{id:"a",label:"a",min:0,max:2,step:.1,value:1,dec:1},{id:"b",label:"b",min:0,max:2,step:.1,value:2,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*10)/10);set("b",Math.round(P.b*10)/10);},
  tour:function(){return [{to:{a:0,b:1},ms:1800},{to:{a:.5,b:1.5},ms:1600},{to:{a:1,b:2},ms:1600}];},
  draw:function(F,P){var a=Math.min(P.a,P.b),b=Math.max(P.a,P.b),p=F0(b)-F0(a);
   shade(F,f0,a,b,"g-shadeA");curveOn(F,f0,0,2,"g-curve");F.line(a,0,a,f0(a),"g-cursor");F.line(b,0,b,f0(b),"g-cursor");
   var html="<b>"+I("P")+"("+num(a,1)+" ≤ "+I("X")+" ≤ "+num(b,1)+") = ∫ 3"+I("x")+"²/8 d"+I("x")+" = ["+I("x")+"³/8] = ("+num(b,1)+"³ − "+num(a,1)+"³)/8 "+eqs(p,4)+"</b>."+
    (a===b?"<br>With "+I("a")+" = "+I("b")+" the area is 0: a single value has probability 0.":"");
   return {box:"P("+num(a,1)+" ≤ X ≤ "+num(b,1)+") "+eqs(p,4),html:html};}},

 /* Key idea 4: the cumulative distribution function F(x) = x^3/8 */
 cdf:{aria:"interactive graph of the density and of its cumulative distribution function F, with F(x) equal to the area under the density up to x",
  frame:{xmin:0,xmax:2.2,ymin:0,ymax:1.6,xstep:.5,xlab:.5,ystep:.25,ylab:.5},
  sliders:[{id:"x",label:"x",min:0,max:2,step:.05,value:1,dec:2}],
  fix:function(P,set){set("x",Math.round(P.x*20)/20);},
  tour:function(){return [{to:{x:0},ms:1000},{to:{x:2},ms:3000},{to:{x:1.6},ms:1400}];},
  draw:function(F,P){var x=P.x,Fx=F0(x);
   shade(F,f0,0,x,"g-shadeA");curveOn(F,f0,0,2,"g-curve");F.path(F0,"g-sec",0,2.2);F.line(0,.5,2.2,.5,"g-dash");
   F.dot(x,Fx,"g-dot2",4.4);F.label(2,1,"F","g-readB",6,4);F.label(1.9,f0(1.9),"f","g-readA",-14,-4);
   var html="Area under "+I("f")+" up to "+num(x,2)+": <b>"+I("F")+"("+num(x,2)+") = "+num(x,2)+"³/8 "+eqs(Fx,4)+"</b>, the height of the teal curve."+
    "<br>"+I("F")+" rises from 0 to 1. The median "+I("m")+" = ∛4 ≈ 1.587 is where "+I("F")+" = 0.5 (dashed)"+(Math.abs(x-1.6)<.03?": here "+I("F")+" is just above 0.5.":".");
   return {box:"F("+num(x,2)+") "+eqs(Fx,4),html:html};}},

 /* Key idea 5: E(X) is the balance point; the family f(x) = (a+1) x^a / 2^(a+1) on [0, 2] */
 balance:{aria:"interactive graph of a family of densities on [0, 2] and the expected value, the point where the region under the curve balances",
  frame:{xmin:0,xmax:2.2,ymin:0,ymax:2.6,xstep:.5,xlab:.5,ystep:.5,ylab:.5},
  sliders:[{id:"a",label:"<i>a</i> in the family",min:0,max:4,step:.5,value:2,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);},
  tour:function(){return [{to:{a:0},ms:1400},{to:{a:4},ms:2800},{to:{a:2},ms:1400}];},
  draw:function(F,P){var a=P.a,f=function(x){return x<0||x>2?0:(a+1)*Math.pow(x,a)/Math.pow(2,a+1);},E=2*(a+1)/(a+2),X=F.sx(E),Y=F.sy(0);
   shade(F,f,0,2,"g-shadeA");curveOn(F,f,0,2,"g-curve");el("path",{"class":"g-tokenA",d:"M"+X+","+Y+" L"+(X-8)+","+(Y+12)+" L"+(X+8)+","+(Y+12)+" Z"},F.top);F.line(E,0,E,2.6,"g-cursor");
   var html=(a===0?"The uniform density "+I("f")+"("+I("x")+") = ½":a===2?"The lesson’s density "+I("f")+"("+I("x")+") = 3"+I("x")+"²/8":I("f")+"("+I("x")+") = "+(a===Math.round(a)?(function(){var p=a+1,q=Math.pow(2,a+1),g=(function(m,n){while(n){var r=m%n;m=n;n=r;}return m;})(p,q);p/=g;q/=g;return (p===1?"":p)+I("x")+(a===1?"":"<sup>"+a+"</sup>")+"/"+q;})():num(a+1,1)+I("x")+"<sup>"+num(a,1)+"</sup>/2<sup>"+num(a+1,1)+"</sup>"))+
    ": <b>"+I("E")+"("+I("X")+") = ∫ "+I("x f")+"("+I("x")+") d"+I("x")+" "+eqs(E,4)+"</b>."+
    "<br>The region under the curve balances on the triangle at "+I("x")+" = "+num(E,3)+": "+I("E")+"("+I("X")+") is the "+I("x")+"-coordinate of its centre of gravity.";
   return {box:"E(X) "+eqs(E,4),html:html};}},

 /* Key idea 6: the spread: mu - sigma to mu + sigma */
 spread:{aria:"interactive graph of the family of densities with the mean and the interval from one standard deviation below to one above it",
  frame:{xmin:0,xmax:2.2,ymin:0,ymax:2.6,xstep:.5,xlab:.5,ystep:.5,ylab:.5},
  sliders:[{id:"a",label:"<i>a</i> in the family",min:0,max:4,step:.5,value:2,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);},
  tour:function(){return [{to:{a:0},ms:1400},{to:{a:4},ms:2800},{to:{a:2},ms:1400}];},
  draw:function(F,P){var a=P.a,f=function(x){return x<0||x>2?0:(a+1)*Math.pow(x,a)/Math.pow(2,a+1);},E=2*(a+1)/(a+2),E2=4*(a+1)/(a+3),V=E2-E*E,s=Math.sqrt(V);
   shade(F,f,Math.max(0,E-s),Math.min(2,E+s),"g-shadeAlt");curveOn(F,f,0,2,"g-curve");F.line(E,0,E,2.6,"g-cursor");F.line(E-s,.1,E+s,.1,"g-brB");
   var html=I("E")+"("+I("X")+") "+eqs(E,4)+", "+I("E")+"("+I("X")+"²) = ∫ "+I("x")+"²"+I("f")+"("+I("x")+") d"+I("x")+" "+eqs(E2,4)+"."+
    "<br><b>Var("+I("X")+") = "+I("E")+"("+I("X")+"²) − "+I("E")+"("+I("X")+")² "+eqs(V,4)+", σ "+eqs(s,3)+"</b>. The teal band is μ ± σ: the taller and narrower the peak, the smaller σ.";
   return {box:"Var(X) "+eqs(V,4)+", σ "+eqs(s,3),html:html};}}
};
var FIGS={};

function init(){
  var mark='[data-s67="5p_continuous_distributions"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
