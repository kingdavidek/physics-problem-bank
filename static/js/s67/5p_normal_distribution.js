/* 5p_normal_distribution: the graphs of a lesson written without a sheet (Phase 5, plan section 20). The engine (frame,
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
/* ---------- 5p_normal_distribution ---------- */
function erf(x){var s=x<0?-1:1;x=Math.abs(x);var t=1/(1+.3275911*x),y=1-(((((1.061405429*t-1.453152027)*t)+1.421413741)*t-.284496736)*t+.254829592)*t*Math.exp(-x*x);return s*y;}
function Phi(z){return .5*(1+erf(z/Math.SQRT2));}
function invPhi(p){var lo=-8,hi=8;for(var i=0;i<70;i++){var m=(lo+hi)/2;if(Phi(m)<p)lo=m;else hi=m;}return (lo+hi)/2;}
function npdf(x,m,s){var z=(x-m)/s;return Math.exp(-z*z/2)/(s*Math.sqrt(2*Math.PI));}
function shade(F,f,a,b,cls){if(b<=a)return null;var n=160,d="M"+F.sx(a).toFixed(1)+","+F.sy(0).toFixed(1);
  for(var i=0;i<=n;i++){var x=a+(b-a)*i/n;d+=" L"+F.sx(x).toFixed(1)+","+F.sy(f(x)).toFixed(1);}
  d+=" L"+F.sx(b).toFixed(1)+","+F.sy(0).toFixed(1)+" Z";return el("path",{"class":cls||"g-shadeA",d:d},F.dyn);}
function pc(v){return num(100*v,1)+" %";}
var EXPLORERS={
 /* Key idea 1: the bell curve N(mu, sigma^2) and the 68-95-99.7 rule */
 bell:{aria:"interactive graph of a normal density with a mean and a standard deviation you choose, and the areas within one and two standard deviations of the mean",
  frame:{xmin:50,xmax:250,ymin:0,ymax:.085,xstep:25,xlab:50,ystep:.01,ylab:.02,xname:"x",yname:""},
  sliders:[{id:"m",label:"mean",min:100,max:200,step:5,value:150,dec:0},{id:"s",label:"standard deviation",min:5,max:40,step:5,value:20,dec:0}],
  fix:function(P,set){set("m",Math.round(P.m/5)*5);set("s",Math.round(P.s/5)*5);},
  tour:function(){return [{to:{m:120},ms:1400},{to:{m:180},ms:1800},{to:{m:150,s:5},ms:1600},{to:{s:40},ms:2000},{to:{s:20},ms:1400}];},
  draw:function(F,P){var m=P.m,s=P.s,f=function(x){return npdf(x,m,s);};
   shade(F,f,m-2*s,m+2*s,"g-shadeA");shade(F,f,m-s,m+s,"g-shadeAlt");F.path(f,"g-curve");F.line(m,0,m,f(m),"g-cursor");
   F.dot(m-s,f(m-s),"g-dot2",3.4);F.dot(m+s,f(m+s),"g-dot2",3.4);
   var html="<b>"+I("X")+" ~ N("+m+", "+s+"²)</b>: the curve is symmetric about μ = "+m+", and its points of inflection (dots) are at μ ± σ = "+(m-s)+" and "+(m+s)+"."+
    "<br>About <b>68 %</b> of the area lies within μ ± σ (teal), <b>95 %</b> within μ ± 2σ, and 99.7 % within μ ± 3σ. A larger σ gives a lower, wider curve; the total area stays 1.";
   return {box:"N("+m+", "+s+"²): 68 % in ["+(m-s)+", "+(m+s)+"]",html:html};}},

 /* Key idea 2: standardisation, X ~ N(150, 20^2) */
 zscore:{aria:"interactive graph of the standard normal density with the area to the left of z = (x - 150)/20 shaded, for an apple mass x you choose",
  frame:{xmin:-3.5,xmax:3.5,ymin:0,ymax:.45,xstep:.5,xlab:1,ystep:.05,ylab:.1,xname:"z",yname:""},
  sliders:[{id:"x",label:"mass x in g",min:90,max:210,step:5,value:175,dec:0}],
  fix:function(P,set){set("x",Math.round(P.x/5)*5);},
  tour:function(){return [{to:{x:90},ms:1600},{to:{x:210},ms:3000},{to:{x:175},ms:1400}];},
  draw:function(F,P){var z=(P.x-150)/20,f=function(t){return npdf(t,0,1);},p=Phi(z);
   shade(F,f,-3.5,z,"g-shadeA");F.path(f,"g-curve");F.line(z,0,z,f(z),"g-cursor");F.label(z,f(z),"z = "+num(z,2),"g-readA",4,-6);
   var html=I("X")+" ~ N(150, 20²), "+I("x")+" = "+P.x+" g: <b>"+I("z")+" = ("+P.x+" − 150) ÷ 20 = "+num(z,2)+"</b>."+
    "<br><b>"+I("P")+"("+I("X")+" ≤ "+P.x+") = "+I("P")+"("+I("Z")+" ≤ "+num(z,2)+") "+eqs(p,4)+"</b>. On the "+I("z")+"-axis, "+I("z")+" = 1 is 170 g, "+I("z")+" = −1 is 130 g.";
   return {box:"z = "+num(z,2)+", Φ(z) "+eqs(p,4),html:html};}},

 /* Key idea 3: find mu so that P(X > 60) = 0.1, with sigma = 4 */
 inverse:{aria:"interactive graph of a normal density with standard deviation 4 and a mean you move until the area beyond 60 is 0.1",
  frame:{xmin:40,xmax:72,ymin:0,ymax:.11,xstep:2,xlab:4,ystep:.01,ylab:.02,xname:"x",yname:""},
  sliders:[{id:"m",label:"mean",min:48,max:60,step:.1,value:51,dec:1}],
  fix:function(P,set){set("m",Math.round(P.m*10)/10);},
  tour:function(){return [{to:{m:48},ms:1000},{to:{m:60},ms:2600},{to:{m:54.9},ms:1600}];},
  draw:function(F,P){var m=P.m,f=function(x){return npdf(x,m,4);},q=1-Phi((60-m)/4),hit=Math.abs(q-.1)<.003;
   shade(F,f,60,72,hit?"g-shadeG":"g-shadeA");F.path(f,"g-curve");F.line(60,0,60,.11,"g-cursor");F.line(m,0,m,f(m),"g-dash");
   var html=I("X")+" ~ N("+num(m,1)+", 4²): <b>"+I("P")+"("+I("X")+" > 60) "+eqs(q,4)+"</b>"+(hit?" <b class='okc'>≈ 0.1</b>":"; the target is 0.1.")+
    "<br>Directly: "+I("P")+"("+I("Z")+" > "+I("z")+") = 0.1 gives "+I("z")+" ≈ 1.2816, so 60 = μ + 1.2816 × 4 and <b>μ ≈ 54.87</b>.";
   return {box:"P(X > 60) "+eqs(q,4),html:html};}},

 /* Key idea 4: B(n, p) and the normal approximation with continuity correction */
 binapprox:{aria:"interactive bar chart of a binomial distribution with the normal curve of the same mean and variance, and P(X at most k) both ways",
  frame:{xmin:0,xmax:100,ymin:0,ymax:.2,xstep:10,xlab:20,ystep:.02,ylab:.05,xname:"k",yname:""},
  sliders:[{id:"n",label:"n",min:10,max:100,step:5,value:100,dec:0},{id:"p",label:"p",min:.1,max:.9,step:.05,value:.4,dec:2},{id:"k",label:"k",min:0,max:100,step:1,value:35,dec:0}],
  fix:function(P,set){set("n",Math.round(P.n/5)*5);set("p",Math.round(P.p*20)/20);set("k",Math.round(P.k));},
  tour:function(){return [{to:{n:20,p:.5,k:8},ms:1800},{to:{n:100,p:.4,k:35},ms:2400},{to:{p:.1},ms:1600},{to:{p:.4},ms:1400}];},
  draw:function(F,P){var n=P.n,p=P.p,k=Math.min(P.k,n),q=1-p,mu=n*p,v=n*p*q,s=Math.sqrt(v),pm=[Math.pow(q,n)],i,ex=0;
   for(i=0;i<n;i++)pm.push(pm[i]*(n-i)/(i+1)*p/q);
   for(i=0;i<=n;i++){if(i<=k)ex+=pm[i];var h=Math.min(pm[i],.2);el("rect",{"class":i<=k?"g-barOn":"g-bOff",x:F.sx(i-.45),y:F.sy(h),width:Math.max(.8,F.sx(.9)-F.sx(0)),height:F.sy(0)-F.sy(h)},F.dyn);}
   F.path(function(x){return npdf(x,mu,s);},"g-curve");F.line(k+.5,0,k+.5,.2,"g-cursor");
   var ap=Phi((k+.5-mu)/s),ok=v>9;
   var html="<b>"+I("X")+" ~ B("+n+", "+num(p,2)+")</b>: "+I("np")+" = "+num(mu,2)+", "+I("npq")+" = "+num(v,2)+(ok?" > 9: the normal approximation N("+num(mu,2)+", "+num(v,2)+") is good.":" ≤ 9: <b class='noc'>too small</b> for the approximation.")+
    "<br>"+I("P")+"("+I("X")+" ≤ "+k+"): exact "+eqs(ex,4)+"; normal with continuity correction "+I("P")+"("+I("Y")+" ≤ "+(k+.5)+") "+eqs(ap,4)+".";
   return {box:"exact "+num(ex,4)+", normal "+num(ap,4)+(ok?"":"   npq ≤ 9"),html:html};}},

 /* Key idea 5: the exponential distribution */
 expo:{aria:"interactive graph of an exponential density with a rate you choose and the area beyond a time t",
  frame:{xmin:0,xmax:16,ymin:0,ymax:1,xstep:1,xlab:2,ystep:.1,ylab:.2,xname:"x",yname:""},
  sliders:[{id:"l",label:"rate",min:.1,max:1,step:.05,value:.25,dec:2},{id:"t",label:"t",min:0,max:15,step:.5,value:6,dec:1}],
  fix:function(P,set){set("l",Math.round(P.l*20)/20);set("t",Math.round(P.t*2)/2);},
  tour:function(){return [{to:{t:2},ms:1400},{to:{t:12},ms:2000},{to:{l:.5},ms:1400},{to:{l:.25,t:6},ms:1600}];},
  draw:function(F,P){var l=P.l,t=P.t,f=function(x){return x<0?0:l*Math.exp(-l*x);},q=Math.exp(-l*t),E=1/l;
   shade(F,f,t,16,"g-shadeA");F.path(f,"g-curve",0,16);if(E<=16){F.line(E,0,E,f(E),"g-dash");F.label(E,f(E),"E(X)","g-readB",4,-6);}
   var html="<b>"+I("f")+"("+I("x")+") = "+(Math.abs(l-1)<1e-9?"":num(l,2)+" ")+"e<sup>−"+(Math.abs(l-1)<1e-9?"":num(l,2))+I("x")+"</sup></b> for "+I("x")+" ≥ 0. <b>"+I("P")+"("+I("X")+" > "+num(t,1)+") = e<sup>−"+num(l,2)+" × "+num(t,1)+"</sup> "+eqs(q,4)+"</b>."+
    "<br>"+I("E")+"("+I("X")+") = 1/λ "+eqs(E,3)+", Var("+I("X")+") = 1/λ² "+(function(V){return eqs(V,isEx(V,4)&&!isEx(V,3)?4:3);})(Math.round(1e6/(l*l))/1e6)+", σ "+eqs(E,3)+".";
   return {box:"P(X > "+num(t,1)+") "+eqs(q,4),html:html};}},

 /* Key idea 6: fitting a normal curve to 200 reaction times */
 fitdata:{aria:"interactive histogram of 200 reaction times with a normal curve whose mean and standard deviation you choose",
  frame:{xmin:.1,xmax:.4,ymin:0,ymax:11,xstep:.02,xlab:.1,ystep:1,ylab:2,xname:"s",yname:""},
  sliders:[{id:"m",label:"mean",min:.2,max:.3,step:.005,value:.22,dec:3},{id:"s",label:"standard deviation",min:.02,max:.08,step:.005,value:.06,dec:3}],
  fix:function(P,set){set("m",Math.round(P.m*200)/200);set("s",Math.round(P.s*200)/200);},
  tour:function(){return [{to:{m:.25},ms:1800},{to:{s:.04},ms:1800}];},
  draw:function(F,P){var C=[1,3,9,18,30,39,38,30,18,9,3,2],i,m=P.m,s=P.s;
   for(i=0;i<12;i++){var a=.13+.02*i,h=C[i]/(200*.02);el("rect",{"class":"g-bOff",x:F.sx(a),y:F.sy(h),width:F.sx(a+.02)-F.sx(a),height:F.sy(0)-F.sy(h)},F.dyn);}
   F.path(function(x){return npdf(x,m,s);},"g-curve");
   var q=1-Phi((.31-m)/s),good=Math.abs(m-.25)<.003&&Math.abs(s-.04)<.003;
   var html="Your model <b>N("+num(m,3)+", "+num(s,3)+"²)</b>"+(good?" <b class='okc'>fits the histogram well</b>":"")+". The data give "+I("x̄")+" ≈ 0.250 s and "+I("s")+" ≈ 0.040 s."+
    "<br>Model: "+I("P")+"("+I("X")+" > 0.31) "+eqs(q,3)+"; in the data, 14 of the 200 times (0.07) are above 0.31 s.";
   return {box:"P(X > 0.31) "+eqs(q,3)+"   data: 0.07",html:html};}}
};
var FIGS={};

function init(){
  var mark='[data-s67="5p_normal_distribution"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
