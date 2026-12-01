/* s7_m5_q2: the graphs of S7_M5_Q2, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
  var F=def.frameFor?null:new Frame(svg,def.frame),fkey=null; /* Q2: frameFor(P) rebuilds the axes when the scale must change */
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
    if(def.frameFor){var fo=def.frameFor(P),key=JSON.stringify(fo);if(key!==fkey){svg.textContent="";F=new Frame(svg,fo);fkey=key;}}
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
/* ---------- Q2 helpers ---------- */
var SUBD={"0":"₀","1":"₁","2":"₂","3":"₃","4":"₄","5":"₅","6":"₆","7":"₇","8":"₈","9":"₉","−":"₋"};
function subs(s){return String(s).split("").map(function(c){return SUBD[c]||c;}).join("");}
function Sh(n){return I("S")+"<sub>"+n+"</sub>";}              /* S_n in html */
function Ss(n){return "S"+subs(n);}                              /* S_n in svg text */
function sg(v){return nm(v,0);}                                  /* whole number, grouped, with − */
function plusTerm(v){return v<0?" "+MINUS+" "+sg(-v):" + "+sg(v);}
function par(v){return v<0?"("+sg(v)+")":sg(v);}
function money(v){return (isEx(v,2)?"= ":"≈ ")+fx(v,2)+" €";}
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a||1;}
function niceStep(span,target){var raw=span/(target||5),e=Math.pow(10,Math.floor(Math.log10(raw))),f=raw/e,m=f<=1?1:f<=2?2:f<=5?5:10;return m*e;}
function niceFrame(lo,hi,base){lo=Math.min(0,lo);hi=Math.max(0,hi);if(hi-lo<1e-9){lo=-1;hi=1;}
  var st=niceStep(hi-lo,5),o={};for(var k in base)o[k]=base[k];
  o.ymin=Math.floor(lo/st+1e-9)*st;o.ymax=Math.ceil(hi/st+1e-9)*st;if(o.ymax-hi<st*0.15)o.ymax+=st;if(lo<0&&lo-o.ymin<st*0.15)o.ymin-=st;
  o.ystep=st;o.ylab=st;return o;}
function cl(v,a,b){return Math.min(b,Math.max(a,v));}

var EXPLORERS={
 /* Key idea 1: sigma notation */
 sigma:{aria:"the terms of a sum written in sigma notation",frame:{canvas:true,height:190},
  choice:{id:"f",label:"formula for the terms",options:["uₖ = 2k + 1","uₖ = k²","uₖ = 2ᵏ"],value:"uₖ = k²"},
  sliders:[{id:"p",label:"<i>p</i>",min:0,max:10,step:1,value:3,dec:0},{id:"m",label:"<i>m</i>",min:0,max:12,step:1,value:6,dec:0}],
  fix:function(P,set){set("p",cl(Math.round(P.p),0,10));set("m",cl(Math.round(P.m),0,12));if(P.m<P.p)set("m",P.p);},
  tour:function(){return [{to:{p:3,m:6},ms:400},{to:{m:9},ms:1400},{to:{m:12},ms:1400},{to:{p:6},ms:1400},{to:{m:6},ms:1400},{to:{p:3,m:6},ms:1400}];},
  draw:function(F,P){var p=P.p,m=P.m,f=P.f,u,fh,fs,k;
   if(f.indexOf("2k")>=0){u=function(k){return 2*k+1;};fh="2"+I("k")+" + 1";fs="2k + 1";}
   else if(f.indexOf("k²")>=0){u=function(k){return k*k;};fh=I("k")+"²";fs="k²";}
   else{u=function(k){return Math.pow(2,k);};fh="2<sup>"+I("k")+"</sup>";fs="2ᵏ";}
   var cnt=m-p+1,ks=[];for(k=p;k<=m;k++)ks.push(k);
   var show=cnt<=7?ks.map(function(k){return {k:k};}):[{k:ks[0]},{k:ks[1]},{k:ks[2]},{dots:true},{k:ks[cnt-3]},{k:ks[cnt-2]},{k:ks[cnt-1]}];
   var W=40,G=5,n=show.length,x0=170-(n*W+(n-1)*G)/2,total=0;ks.forEach(function(k){total+=u(k);});
   F.text(170,20,"Σ from k = "+p+" to k = "+m+" of "+fs,"g-txt");
   show.forEach(function(s,i){var x=x0+i*(W+G);
     if(s.dots){F.text(x+W/2,66,"⋯","g-txt");return;}
     F.text(x+W/2,42,"k = "+s.k,"g-lbl");F.rect(x,48,W,28,"g-rule",4);F.text(x+W/2,67,sg(u(s.k)),"g-readA");});
   var xa=x0,xb=x0+n*W+(n-1)*G;F.seg(xa,88,xa,94,"g-line");F.seg(xb,88,xb,94,"g-line");F.seg(xa,94,xb,94,"g-line");
   F.text(170,112,"number of terms: "+m+" − "+p+" + 1 = "+cnt,"g-txt");
   F.text(170,140,"sum = "+sg(total),"g-readA");
   var terms;
   if(cnt<=6)terms=ks.map(function(k){return sg(u(k));}).join(" + ");
   else terms=[ks[0],ks[1],ks[2]].map(function(k){return sg(u(k));}).join(" + ")+" + ⋯ + "+sg(u(ks[cnt-2]))+" + "+sg(u(ks[cnt-1]));
   var html="The sum from "+I("k")+" = "+p+" to "+I("k")+" = "+m+" of "+fh+":<br>";
   if(cnt===1)html+="<b>one term only</b> ("+I("p")+" = "+I("m")+"): the sum is just "+I("u")+"<sub>"+m+"</sub> = <b>"+sg(total)+"</b>.";
   else html+=terms+" = <b>"+sg(total)+"</b>.";
   html+="<br>Number of terms: "+I("m")+" "+MINUS+" "+I("p")+" + 1 = "+m+" "+MINUS+" "+p+" + 1 = <b>"+cnt+"</b>"+(cnt>1?", not "+(cnt-1):"")+".";
   return {box:"k = "+p+" to "+m+": "+cnt+(cnt===1?" term":" terms")+", sum "+sg(total),html:html};}},

 /* Key idea 2: arithmetic sum, with the copy upside down */
 arsum:{aria:"bars for the terms of an arithmetic sum",frame:{canvas:true,height:236},
  choice:{id:"v",label:"view",options:["the terms","add the copy upside down"],value:"the terms"},
  sliders:[{id:"a",label:"<i>u</i><sub>1</sub>",min:1,max:10,step:1,value:4,dec:0},{id:"d",label:"<i>d</i>",min:-3,max:4,step:1,value:3,dec:0},{id:"n",label:"<i>n</i>",min:1,max:12,step:1,value:8,dec:0}],
  fix:function(P,set){set("a",cl(Math.round(P.a),1,10));set("d",cl(Math.round(P.d),-3,4));set("n",cl(Math.round(P.n),1,12));},
  tour:function(){return [{to:{a:4,d:3,n:8},ms:400},{to:{n:12},ms:1500},{to:{d:0},ms:1500},{to:{d:-2},ms:1500},{to:{n:5},ms:1400},{to:{a:4,d:3,n:8},ms:1500}];},
  draw:function(F,P){var a=P.a,d=P.d,n=P.n,copy=P.v.indexOf("copy")>=0,k,v=[];
   for(k=0;k<n;k++)v.push(a+k*d);
   var last=v[n-1],FL=a+last,S=n*FL/2,lo=Math.min(0,Math.min.apply(null,v),copy?FL:0),hi=Math.max(0,Math.max.apply(null,v),copy?FL:0);
   if(hi-lo<1)hi=lo+1;
   var top=24,bot=178,sy=function(y){return bot-(y-lo)/(hi-lo)*(bot-top);},L=34,R=326,cw=(R-L)/n,bw=Math.min(22,cw*0.7);
   F.seg(L-4,sy(0),R,sy(0),"g-line");F.text(L-8,sy(0)+4,"0","g-lbl","end");
   for(k=0;k<n;k++){var cx=L+cw*(k+0.5),y0=sy(0),y1=sy(v[k]);
     F.rect(cx-bw/2,Math.min(y0,y1),bw,Math.max(1,Math.abs(y1-y0)),"g-fillA",2);
     if(copy){var w=v[n-1-k],y2=sy(v[k]+w);F.rect(cx-bw/2,Math.min(y1,y2),bw,Math.max(1,Math.abs(y2-y1)),"g-fillB",2);}
     if(n<=10&&!copy)F.text(cx,(v[k]>=0?y1-4:y1+11),sg(v[k]),"g-lbl");
     F.text(cx,201,String(k+1),"g-lbl");}
   if(copy){F.seg(L,sy(FL),R,sy(FL),"g-dash");F.text(R,sy(FL)+(FL>=0?-5:13),"first + last = "+sg(FL),"g-readB","end");}
   var terms;
   if(n===1)terms=sg(a);else if(n<=4)terms=sg(a)+v.slice(1).map(plusTerm).join("");
   else terms=sg(a)+plusTerm(v[1])+" + ⋯ + "+par(last);
   var lastStr=n===1?"":", last term "+sg(a)+" + "+(n-1)+" × "+par(d)+" = "+sg(last);
   var avg=FL/2,avgS=nm(avg,1),flS=sg(a)+(last<0?" "+MINUS+" "+sg(-last):" + "+sg(last));
   var html="<b>"+terms+"</b>: "+n+(n===1?" term":" terms")+", first term "+sg(a)+lastStr+".";
   if(d===0&&n>1)html+=" Every term is "+sg(a)+" because "+I("d")+" = 0.";
   if(n===1)html+="<br>One term only: <b>"+I("S")+" = "+sg(a)+"</b>.";
   else html+="<br>"+I("S")+" = "+n+" × ("+flS+")/2 = "+n+" × "+(avg<0?"("+avgS+")":avgS)+" = <b>"+sg(S)+"</b>.";
   if(S===0&&n>1)html+=" The positive and negative terms cancel.";
   if(copy&&n>1)html+="<br>The copy upside down (red) makes every column first + last = "+sg(FL)+". So twice the sum is "+n+" × "+par(FL)+" = "+sg(2*S)+", and "+I("S")+" = "+sg(S)+".";
   return {box:n===1?"one term: S = "+sg(a):"S = "+n+" × ("+flS.replace(/<[^>]+>/g,"")+")/2 = "+sg(S),html:html};}},

 /* Key idea 3: geometric sums and the number of terms needed to pass a target */
 geosum:{aria:"the sums of a geometric sequence and a target line",
  frameFor:function(P){return {xmin:0,xmax:21,ymin:0,ymax:2*P.L,xstep:1,xlab:5,ystep:P.L/2,ylab:P.L/2,xname:"n",yname:"Sₙ"};},
  sliders:[{id:"a",label:"<i>u</i><sub>1</sub>",min:1,max:10,step:1,value:5,dec:0},{id:"q",label:"<i>q</i>",min:.5,max:3,step:.1,value:1.5,dec:1},{id:"L",label:"target",min:100,max:5000,step:100,value:1000,dec:0}],
  fix:function(P,set){set("a",cl(Math.round(P.a),1,10));set("q",cl(Math.round(P.q*10)/10,.5,3));set("L",cl(Math.round(P.L/100)*100,100,5000));},
  tour:function(){return [{to:{a:5,q:1.5,L:1000},ms:400},{to:{q:2},ms:1500},{to:{L:4000},ms:1500},{to:{q:1},ms:1600},{to:{q:1},ms:900},{to:{q:.8},ms:1400},{to:{a:5,q:1.5,L:1000},ms:1500}];},
  draw:function(F,P){var a=P.a,q=P.q,L=P.L,qs=num(q,1),k,S=[0],one=Math.abs(q-1)<1e-9;
   var Sf=function(n){return one?n*a:a*(Math.pow(q,n)-1)/(q-1);};
   for(k=1;k<=20;k++)S.push(Sf(k));
   var lim=q<1?a/(1-q):Infinity,never=q<1&&L>=lim-1e-9,ns=null;
   if(!never){for(k=1;k<100000;k++){if(Sf(k)>L*(1+1e-12)){ns=k;break;}}}
   F.line(0,L,21,L,"g-dash");F.label(0.5,L,"target "+L,"g-read",0,-5);
   if(q<1)F.line(0,lim,21,lim,"g-curve2");
   for(k=1;k<=20;k++)F.dot(k,S[k],(ns!==null&&k===ns)?"g-dot2":"g-dot",(ns!==null&&k===ns)?5:3);
   var html="<b>"+Sh(I("n"))+" = "+sg(a)+" × ",box;
   if(one)html="<b>"+I("q")+" = 1</b>: every term is "+a+", so "+Sh(I("n"))+" = "+I("n")+" × "+a+".";
   else if(q>1)html+="("+qs+"<sup>"+I("n")+"</sup> "+MINUS+" 1)/("+qs+" "+MINUS+" 1)</b>.";
   else html+="(1 "+MINUS+" "+qs+"<sup>"+I("n")+"</sup>)/(1 "+MINUS+" "+qs+")</b>.";
   if(never){html+="<br>"+I("q")+" = "+qs+" is less than 1: the sums stay below "+a+"/(1 "+MINUS+" "+qs+") "+eqs(lim,2)+" (Key idea 4), so they <b>never pass "+L+"</b>.";box="the sums never pass "+L;}
   else{
     if(one)html+="<br>"+I("n")+" × "+a+" &gt; "+L+" gives "+I("n")+" &gt; "+nm(L/a,2)+".";
     else if(q>1){var c=1+L*(q-1)/a;html+="<br>"+Sh(I("n"))+" &gt; "+L+" gives "+qs+"<sup>"+I("n")+"</sup> &gt; 1 + "+L+" × "+num(q-1,1)+"/"+a+" "+eqs(c,2)+", so "+I("n")+" &gt; ln("+nm(c,2)+")/ln "+qs+" "+eqs(Math.log(c)/Math.log(q),2)+".";}
     else{var c2=1-L*(1-q)/a;html+="<br>"+Sh(I("n"))+" &gt; "+L+" gives "+qs+"<sup>"+I("n")+"</sup> &lt; "+nm(c2,4)+"; ln "+qs+" is negative, so "+I("n")+" &gt; "+nm(Math.log(c2)/Math.log(q),2)+".";}
     html+=" The first whole number: <b>"+ns+" terms</b>.";
     html+="<br>Check: "+(ns>1?Sh(ns-1)+" "+eqs(Sf(ns-1),2)+" ≤ "+L+" and ":"")+Sh(ns)+" "+eqs(Sf(ns),2)+" &gt; "+L+"."+(ns>20?" (Off the graph.)":"");
     box="first passes "+L+" at n = "+ns+(ns>20?" (off the graph)":"");}
   return {box:box,html:html};}},

 /* Key idea 4: the limit of the sums */
 geolim:{aria:"the sums of a geometric sequence and their limit",
  frameFor:function(P){var a=P.a,q=P.q,lo=0,hi=0,s=0,t=a,K=Math.abs(q)<1?30:P.n;for(var k=1;k<=K;k++){s+=t;t*=q;lo=Math.min(lo,s);hi=Math.max(hi,s);}
    if(Math.abs(q)<1&&a!==0){var l=a/(1-q);lo=Math.min(lo,l);hi=Math.max(hi,l);}
    return niceFrame(lo,hi,{xmin:0,xmax:31,xstep:1,xlab:5,xname:"n",yname:"Sₙ"});},
  sliders:[{id:"a",label:"<i>u</i><sub>1</sub>",min:-5,max:5,step:1,value:3,dec:0},{id:"q",label:"<i>q</i>",min:-1.5,max:1.5,step:.1,value:.4,dec:1},{id:"n",label:"<i>n</i>",min:1,max:30,step:1,value:10,dec:0}],
  fix:function(P,set){set("a",cl(Math.round(P.a),-5,5));set("q",cl(Math.round(P.q*10)/10,-1.5,1.5));set("n",cl(Math.round(P.n),1,30));},
  tour:function(){return [{to:{a:3,q:.4,n:1},ms:500},{to:{n:30},ms:2500},{to:{q:-.6},ms:1600},{to:{q:1},ms:1800},{to:{q:1},ms:900},{to:{q:-1},ms:1800},{to:{q:-1},ms:900},{to:{a:3,q:.4,n:10},ms:1600}];},
  draw:function(F,P){var a=P.a,q=P.q,n=P.n,qs=num(q,1),q10=Math.round(q*10),k,s=0,t=a,S=[0];
   for(k=1;k<=30;k++){s+=t;t*=q;S.push(s);}
   var inside=Math.abs(q10)<10,lim=inside?a/(1-q):null;
   if(inside&&a!==0){F.line(0,lim,31,lim,"g-dash");}
   for(k=1;k<n;k++)F.line(k,S[k],k+1,S[k+1],"g-sec");
   for(k=1;k<=n;k++)F.dot(k,S[k],k===n?"g-dot2":"g-dot",k===n?5:2.8);
   var dec=Math.abs(S[n])>=1000?2:4,Sn=Sh(n)+" "+eqs(S[n],dec),html,box;
   if(a===0)return {box:"u₁ = 0: every sum is 0",html:"Every term is 0, so every sum "+Sh(I("n"))+" is 0. Choose a first term that is not 0."};
   var form=q10===10?"":Sh(I("n"))+" = "+sg(a)+" × (1 "+MINUS+" "+(q<0?"("+qs+")":qs)+"<sup>"+I("n")+"</sup>)/(1 "+MINUS+" "+(q<0?"("+qs+")":qs)+"). ";
   if(inside){
     var num10=10*a,den10=10-q10,g=gcd(num10,den10),fn=num10/g,fd=den10/g;
     var lstr=fd===1?sg(fn):sg(fn)+"/"+fd+" "+eqs(lim,4);
     if(q10===0){html="<b>"+I("q")+" = 0</b>: every term after the first is 0, so "+Sh(I("n"))+" = "+sg(a)+" for every "+I("n")+".<br>The limit of the sums is "+sg(a)+" = "+sg(a)+"/(1 "+MINUS+" 0).";box="q = 0: every sum is "+sg(a);}
     else{html=form+Sn+".<br>"+I("q")+" = "+qs+" is between "+MINUS+"1 and 1, so "+(q<0?"("+qs+")":qs)+"<sup>"+I("n")+"</sup> tends to 0 and the sums tend to "+sg(a)+"/(1 "+MINUS+" "+(q<0?"("+qs+")":qs)+") = "+sg(a)+"/"+num(1-q,1)+" = <b>"+lstr+"</b>. This is the limit of the sums.";
       if(q<0)html+=" Because "+I("q")+" is negative, the sums are above and below the limit in turn.";
       box="limit of the sums: "+(fd===1?sg(fn):sg(fn)+"/"+fd).replace(/<[^>]+>/g,"");}
   }else if(q10===10){html="<b>"+I("q")+" = 1</b>: every term is "+sg(a)+", so "+Sh(I("n"))+" = "+I("n")+" × "+par(a)+". "+Sh(n)+" = "+sg(n*a)+".<br>The sums tend to "+(a>0?"+∞":MINUS+"∞")+": they have no finite limit.";box="q = 1: no finite limit";}
   else if(q10===-10){html=form+Sn+".<br><b>"+I("q")+" = "+MINUS+"1</b>: the sums are "+sg(a)+", 0, "+sg(a)+", 0, …: they have <b>no limit</b>.";box="q = −1: the sums jump between "+sg(a)+" and 0";}
   else if(q>1){html=form+Sn+".<br>"+I("q")+" = "+qs+" is greater than 1: the sums tend to "+(a>0?"+∞":MINUS+"∞")+". They have no finite limit.";box="q > 1: no finite limit";}
   else{html=form+Sn+".<br>"+I("q")+" = "+qs+" is less than "+MINUS+"1: the sums jump up and down further and further. They have <b>no limit</b>.";box="q < −1: no limit";}
   return {box:box,html:html};}},

 /* Key idea 5: a savings plan */
 savings:{aria:"one bar for each deposit of a savings plan with its interest",
  frameFor:function(P){var q=1+P.t/100,top=P.P*Math.pow(q,P.n);return niceFrame(0,top*1.12,{xmin:0,xmax:21,xstep:1,xlab:5,xname:"deposit",yname:"€"});},
  sliders:[{id:"P",label:"<i>P</i> (€)",min:100,max:2000,step:100,value:500,dec:0},{id:"t",label:"<i>t</i> (%)",min:0,max:8,step:.5,value:3,dec:1},{id:"n",label:"<i>n</i> (years)",min:1,max:20,step:1,value:8,dec:0}],
  fix:function(P,set){set("P",cl(Math.round(P.P/100)*100,100,2000));set("t",cl(Math.round(P.t*2)/2,0,8));set("n",cl(Math.round(P.n),1,20));},
  tour:function(){return [{to:{P:500,t:3,n:1},ms:500},{to:{n:20},ms:3000},{to:{t:8},ms:1600},{to:{t:0},ms:1800},{to:{t:0},ms:900},{to:{P:500,t:3,n:8},ms:1600}];},
  draw:function(F,P){var Pd=P.P,t=P.t,n=P.n,q=1+t/100,qs=num(q,3),ts=num(t,1),k;
   for(k=1;k<=n;k++){var v=Pd*Math.pow(q,n-k+1);F.line(k,0,k,v,"g-barA");}
   F.line(0,Pd,21,Pd,"g-dash");
   var first=Pd*Math.pow(q,n),lastv=Pd*q,S=t===0?n*Pd:lastv*(Math.pow(q,n)-1)/(q-1),html,box;
   if(t===0){html="<b>No interest</b> ("+I("t")+" = 0, so "+I("q")+" = 1): every deposit stays at "+sg(Pd)+" €.<br>Total "+I("S")+" = "+n+" × "+sg(Pd)+" = <b>"+fx(S,2)+" €</b>.";box="no interest: S = "+n+" × "+Pd+" = "+fx(S,2)+" €";}
   else if(n===1){html=I("q")+" = 1 + "+ts+"/100 = "+qs+". One deposit only: after 1 year it is worth "+sg(Pd)+" × "+qs+" <b>"+money(lastv)+"</b>.";box="one deposit, worth "+fx(lastv,2)+" €";}
   else{html=I("q")+" = 1 + "+ts+"/100 = "+qs+". After "+n+" years the first deposit is worth "+sg(Pd)+" × "+qs+"<sup>"+n+"</sup> "+money(first)+", the last "+sg(Pd)+" × "+qs+" "+money(lastv)+".";
     html+="<br>Geometric sum: first term "+fx(lastv,2)+", "+I("q")+" = "+qs+", "+n+" terms.<br>"+Sh(n)+" = "+fx(lastv,2)+" × ("+qs+"<sup>"+n+"</sup> "+MINUS+" 1)/("+qs+" "+MINUS+" 1) <b>"+money(S)+"</b>.";
     box="after "+n+" years: total "+money(S);}
   html+=" (Dashed line: the deposit "+sg(Pd)+" €.)";
   return {box:box,html:html};}}
};


/* ---------- static figures for problems and solutions ---------- */
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_q2" */
  var mark='[data-s67="s7_m5_q2"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
