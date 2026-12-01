/* s7_m3_s4: the graphs of S7_M3_S4, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
var EXPLORERS=(function(){
 function I(s){return "<i>"+s+"</i>";}
 function combF(n,k){if(k<0||k>n)return 0;if(k>n-k)k=n-k;var r=1;for(var i=1;i<=k;i++)r=r*(n-k+i)/i;return r;}
 function pmf(n,p,k){if(k<0||k>n)return 0;return combF(n,k)*Math.pow(p,k)*Math.pow(1-p,n-k);}
 function cdf(n,p,k){if(k<0)return 0;if(k>=n)return 1;var s=0;for(var i=0;i<=k;i++)s+=pmf(n,p,i);return Math.min(1,s);}
 /* smallest c with P(X >= c) <= level under B(n, p0); null if none */
 function crit(n,p0,lev){for(var c=0;c<=n;c++){if(1-cdf(n,p0,c-1)<=lev+1e-12)return c;}return null;}
 /* 3 significant figures, with the sign of the approximation */
 function s3(v){if(v<0.0001)return "< 0.0001";if(v>0.9995)return "> 0.999";return v.toPrecision(3);}
 function ap3(v){var s=s3(v);return (s.charAt(0)==="<"||s.charAt(0)===">")?s:"≈ "+s;}
 function pdec(v){return (Math.round(v*100)/100).toFixed(2);}
 /* normal distribution (erfc after Numerical Recipes, relative error below 1.2e-7) */
 function erfc(x){var z=Math.abs(x),t=1/(1+0.5*z),r=t*Math.exp(-z*z-1.26551223+t*(1.00002368+t*(0.37409196+t*(0.09678418+t*(-0.18628806+t*(0.27886807+t*(-1.13520398+t*(1.48851587+t*(-0.82215223+t*0.17087277)))))))));return x>=0?r:2-r;}
 function ncdf(x,mu,s){return 0.5*erfc(-(x-mu)/(s*Math.SQRT2));}
 function npdf(x,mu,s){var z=(x-mu)/s;return Math.exp(-z*z/2)/(s*Math.sqrt(2*Math.PI));}
 var Z05=1.6448536269514722,Z025=1.959963984540054;
 function f4(v){if(v<0.00005)return "< 0.0001";if(v>0.99995)return "> 0.9999";return v.toFixed(4);}
 function eq4(v){var s=f4(v);return (s.charAt(0)==="<"||s.charAt(0)===">")?s:"≈ "+s;}

 /* two bar charts: H0 on top, the true p below (mirrored), critical line between c-1 and c */
 var X0=24,X1=330,TOP=32,YA=116,YB=136,BOT=220;
 function chart(F,n,p,c){
  var a=[],b=[],m=0,k;
  for(k=0;k<=n;k++){a.push(pmf(n,0.5,k));b.push(pmf(n,p,k));m=Math.max(m,a[k],b[k]);}
  var w=(X1-X0)/(n+1),bw=Math.max(1.2,w*0.74),hA=YA-TOP,hB=BOT-YB;
  function cx(k){return X0+w*(k+0.5);}
  F.seg(X0-2,YA,X1+2,YA,"g-axis");F.seg(X0-2,YB,X1+2,YB,"g-axis");
  var every=n<=20?5:(n<=50?10:20);
  for(k=0;k<=n;k++){
   var t1=c!=null&&k>=c,t2=c!=null&&k<c&&p!==0.5;
   var ha=a[k]/m*hA,hb=b[k]/m*hB;
   if(ha>0.05)F.rect(cx(k)-bw/2,YA-ha,bw,ha,t1?"g-bT1":"g-bOff",0.01);
   if(hb>0.05)F.rect(cx(k)-bw/2,YB,bw,hb,t2?"g-bT2":"g-bOff",0.01);
   if(k%every===0)F.text(cx(k),YA+13,String(k),"g-lbl","middle");}
  if(c!=null){var xl=X0+w*c;F.seg(xl,TOP-6,xl,BOT+2,"g-cursor");
   F.text(xl+4,23,"reject H₀ →","g-lbl g-halo","start");F.text(xl-4,23,"← accept H₀","g-lbl g-halo","end");}
  F.text(X0,23,"H₀: p = 0.5","g-txt g-halo","start");
  F.text(X0,BOT+14,"true p = "+pdec(p),"g-txt g-halo","start");
  F.text(X1,BOT+14,"X","g-name","end");
  return {cx:cx,xl:c!=null?X0+w*c:null};
 }
 function errState(n,p,lev){
  var c=crit(n,0.5,lev),r={n:n,p:p,c:c};
  if(c==null)return r;
  r.t1=1-cdf(n,0.5,c-1);r.acc=cdf(n,p,c-1);return r;
 }
 function errHtml(S,levTxt){
  if(S.c==null)return {box:"no critical region at this level",html:"With "+I("n")+" = "+S.n+" there is <b>no critical region</b> at the "+levTxt+" level: even X = "+S.n+" is not unlikely enough."};
  var ps=pdec(S.p),cs=S.c,h="Critical region at the "+levTxt+" level: <b>"+I("X")+" ≥ "+cs+"</b>.<br>"+
   "Type 1 error (top, shaded): with "+I("X")+" ∼ B("+S.n+", 0.5), P("+I("X")+" ≥ "+cs+") <b>"+ap3(S.t1)+"</b>, the actual significance level.<br>";
  if(S.p===0.5){h+="p = 0.50: H₀ is true, so a type 2 error is not possible. The test accepts H₀ with probability P("+I("X")+" ≤ "+(cs-1)+") "+ap3(S.acc)+".";
   return {box:"P(type 1) "+ap3(S.t1)+" · p = 0.5: no type 2 error",html:h};}
  h+="Type 2 error (bottom, shaded): with "+I("X")+" ∼ B("+S.n+", "+ps+"), P("+I("X")+" ≤ "+(cs-1)+") <b>"+ap3(S.acc)+"</b>.";
  return {box:"X ≥ "+cs+": P(type 1) "+ap3(S.t1)+", P(type 2) "+ap3(S.acc),html:h};
 }
 function labels(F,S,G){
  if(S.c==null)return;
  F.text(X1,TOP+16,"P(type 1) "+ap3(S.t1),"g-readA g-halo","end");
  if(S.p!==0.5)F.text(X0+2,YB+16,"P(type 2) "+ap3(S.acc),"g-readB g-halo","start");
  else F.text(X0+2,YB+16,"p = 0.5: H₀ is true","g-readB g-halo","start");
 }
 return {
 /* ---------- Key idea 1 ---------- */
 errors_binom:{aria:"interactive bar charts of B(20, 0.5) and B(20, p) with the critical region X ≥ 15; the type 1 and type 2 errors are shaded",
  frame:{canvas:true,height:268},
  sliders:[{id:"p",label:"true <i>p</i>",min:.5,max:.95,step:.05,value:.7,dec:2}],
  fix:function(P,set){set("p",Math.max(50,Math.min(95,Math.round(P.p*20)*5))/100);},
  tour:function(){return [{to:{p:.5},ms:1200},{to:{p:.95},ms:3000},{to:{p:.7},ms:1600}];},
  draw:function(F,P){var S=errState(20,P.p,0.05);chart(F,20,P.p,S.c);labels(F,S);return errHtml(S,"5 %");}},

 /* ---------- Key idea 2 ---------- */
 level_size:{aria:"interactive bar charts of B(n, 0.5) and B(n, p) with the critical region at the chosen level; the type 1 and type 2 errors are shaded",
  frame:{canvas:true,height:268},
  sliders:[{id:"n",label:"tosses <i>n</i>",min:10,max:100,step:5,value:50,dec:0},{id:"p",label:"true <i>p</i>",min:.55,max:.95,step:.05,value:.7,dec:2}],
  choice:{id:"lev",label:"significance level",options:["5 % level","1 % level"],value:"5 % level"},
  fix:function(P,set){set("n",Math.max(10,Math.min(100,Math.round(P.n/5)*5)));set("p",Math.max(55,Math.min(95,Math.round(P.p*20)*5))/100);},
  tour:function(){return [{to:{n:20,p:.7},ms:1800},{to:{n:100},ms:3000},{to:{n:50,p:.7},ms:1600}];},
  draw:function(F,P){var lev=P.lev==="1 % level"?0.01:0.05,lt=lev===0.01?"1 %":"5 %",ot=lev===0.01?"5 %":"1 %";
   var S=errState(P.n,P.p,lev),O=errState(P.n,P.p,lev===0.01?0.05:0.01);chart(F,P.n,P.p,S.c);labels(F,S);
   var r=errHtml(S,lt);
   if(S.c!=null&&O.c!=null)r.html+="<br>At the "+ot+" level instead: "+I("X")+" ≥ "+O.c+", P(type 1 error) "+ap3(O.t1)+", P(type 2 error) "+ap3(O.acc)+".";
   if(S.c!=null)r.box="n = "+P.n+", "+lt+": X ≥ "+S.c+", type 1 "+ap3(S.t1)+", type 2 "+ap3(S.acc);
   return r;}},

 /* ---------- Key idea 3 ---------- */
 mean_test:{aria:"interactive normal curve for the sample mean M under H0, with mean 500 and the chosen standard deviation; the p-value is shaded",
  frame:{xmin:494,xmax:506,ymin:0,ymax:0.85,xstep:1,xlab:2,ystep:0.2,ylab:10,xname:"m",yname:" "},
  sliders:[{id:"m",label:"observed mean <i>m</i>",min:494,max:506,step:.1,value:497.8,dec:1},{id:"s",label:"standard deviation <i>σ</i>",min:.5,max:2,step:.1,value:1,dec:1}],
  choice:{id:"h1",label:"alternative hypothesis",options:["H₁: μ < 500","H₁: μ > 500","H₁: μ ≠ 500"],value:"H₁: μ < 500"},
  fix:function(P,set){set("m",Math.max(494,Math.min(506,Math.round(P.m*10)/10)));set("s",Math.max(.5,Math.min(2,Math.round(P.s*10)/10)));},
  tour:function(){return [{to:{m:500.6},ms:1200},{to:{m:497.3},ms:2600},{to:{m:497.8},ms:900}];},
  draw:function(F,P){var mu=500,s=P.s,m=P.m,ms=m.toFixed(1).replace(/\.0$/,""),ss=String(s);
   var mode=P.h1.indexOf("<")>=0?"lo":(P.h1.indexOf(">")>=0?"hi":"two");
   var f=function(x){return npdf(x,mu,s);};
   function shade(a,b){a=Math.max(a,F.o.xmin);b=Math.min(b,F.o.xmax);if(b<=a)return;var d="M"+F.sx(a).toFixed(1)+","+F.sy(0).toFixed(1),N=120;
    for(var i=0;i<=N;i++){var x=a+(b-a)*i/N;d+=" L"+F.sx(x).toFixed(1)+","+F.sy(Math.min(f(x),0.85)).toFixed(1);}
    d+=" L"+F.sx(b).toFixed(1)+","+F.sy(0).toFixed(1)+" Z";el("path",{"class":"g-shadeA",d:d},F.dyn);}
   var lo=ncdf(m,mu,s),hi=1-lo,pv,ptxt,boxp,cs=[];
   var mm=Math.round((2*mu-m)*10)/10;
   if(mode==="lo"){shade(F.o.xmin,m);pv=lo;ptxt="P("+I("M")+" ≤ "+ms+") "+eq4(pv);boxp="P(M ≤ "+ms+") "+eq4(pv);cs=[mu-Z05*s];}
   else if(mode==="hi"){shade(m,F.o.xmax);pv=hi;ptxt="P("+I("M")+" ≥ "+ms+") "+eq4(pv);boxp="P(M ≥ "+ms+") "+eq4(pv);cs=[mu+Z05*s];}
   else{var t=Math.min(lo,hi),t5=Math.round(t*1e5)/1e5,side=m<=mu?"≤":"≥";
    shade(F.o.xmin,Math.min(m,mm));shade(Math.max(m,mm),F.o.xmax);
    pv=2*t5;cs=[mu-Z025*s,mu+Z025*s];
    if(m===mu){ptxt="2 × P("+I("M")+" ≤ 500) = 2 × 0.5 = 1";boxp="2 × 0.5 = 1";pv=1;}
    else if(t5<0.00001){ptxt="2 × P("+I("M")+" "+side+" "+ms+") &lt; 0.0001";boxp="2 × P(M "+side+" "+ms+") < 0.0001";pv=0;}
    else{var t5s=t5.toFixed(5);ptxt="2 × P("+I("M")+" "+side+" "+ms+") ≈ 2 × "+t5s+" "+eq4(pv);boxp="2 × "+t5s+" "+eq4(pv);}}
   if(mode==="lo"&&m===mu){ptxt="P("+I("M")+" ≤ 500) = 0.5";boxp="P(M ≤ 500) = 0.5";}
   if(mode==="hi"&&m===mu){ptxt="P("+I("M")+" ≥ 500) = 0.5";boxp="P(M ≥ 500) = 0.5";}
   F.path(f,"g-curve");
   cs.forEach(function(c,i){F.line(c,0,c,0.8,"g-dash");F.label(c,0.76,"c ≈ "+c.toFixed(2),"g-readB",c<mu?-3:3,0,c<mu?"end":"start");});
   F.line(m,0,m,Math.min(f(m),0.85),"g-cursor");F.dot(m,0,"g-dot2",4);
   var rej=pv<=0.05;
   var dec=rej?"<b class='noc'>p-value ≤ 0.05: reject H₀</b> at the 5 % level.":"<b class='okc'>p-value &gt; 0.05: accept H₀</b>: not enough evidence at the 5 % level.";
   var cr;
   if(mode==="two")cr="Critical values "+I("c")+" ≈ "+cs[0].toFixed(2)+" and "+cs[1].toFixed(2)+" (2.5 % in each tail): "+I("m")+" is "+(rej?"outside":"between")+" them.";
   else cr="Critical value "+I("c")+" ≈ "+cs[0].toFixed(2)+": "+I("m")+(rej?(mode==="lo"?" ≤ ":" ≥ ")+I("c")+", in the critical region.":(mode==="lo"?" &gt; ":" &lt; ")+I("c")+", outside the critical region.");
   var wrong=(mode==="lo"&&m>mu)?"<br>The sample mean is above 500, so it gives no evidence that μ &lt; 500.":(mode==="hi"&&m<mu)?"<br>The sample mean is below 500, so it gives no evidence that μ &gt; 500.":"";
   return {box:"p-value = "+boxp+(rej?": reject H₀":": accept H₀"),
    html:"Under H₀: "+I("M")+" ∼ N(500, "+ss+"²). Observed sample mean "+I("m")+" = "+ms+".<br>"+P.h1.replace("<","&lt;").replace(">","&gt;")+", so p-value = "+ptxt+".<br>"+dec+"<br>"+cr+wrong};}}
 };
})();

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m3_s4" */
  var mark='[data-s67="s7_m3_s4"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
