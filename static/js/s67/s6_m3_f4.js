/* s6_m3_f4: the graphs of S6_M3_F4, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- helpers for the rates-of-change explorers (F4) ---------- */
/* exact rational n/d printed to dp decimals; ex = true when the printed value is exact */
/* decimals (3 to 6) for printing f(a), f(b) so that the printed difference ÷ w rounds to the printed rate */
function dpFor(nA,nB,D,w,rateS){for(var dp=3;dp<6;dp++){var A=+qv(nA,D,dp).s.replace(MINUS,"-"),B=+qv(nB,D,dp).s.replace(MINUS,"-");if(num((B-A)/w,2)===rateS)return dp;}return 6;}
function qv(n,d,dp){var p=Math.pow(10,dp);return {s:num(n/d,dp),ex:Math.abs(Math.round(n*p)%d)===0,v:n/d};}
function rel(ex){return ex?" = ":" ≈ ";}
function par(v,d){var s=num(v,d);return v<0?"("+s+")":s;}
/* "y = 2x − 4" from slope m and intercept c */
function lineEq(m,c,v,dp){v=v||"x";dp=dp==null?3:dp;var s;
  if(Math.abs(m)<1e-12)return I("y")+" = "+num(c,dp);
  s=(Math.abs(m-1)<1e-12?"":Math.abs(m+1)<1e-12?MINUS:num(m,dp))+I(v);
  if(Math.abs(c)>1e-12)s+=(c<0?" "+MINUS+" ":" + ")+num(Math.abs(c),dp);
  return I("y")+" = "+s;}
/* "y = 2(x − 4) + 4" */
function ptSlope(m,a,fa,dp){dp=dp==null?3:dp;var s=I("y")+" = "+(Math.abs(m-1)<1e-12?"":Math.abs(m+1)<1e-12?MINUS:num(m,dp))+xm(a);
  if(Math.abs(fa)>1e-12)s+=(fa<0?" "+MINUS+" ":" + ")+num(Math.abs(fa),dp);return s;}
/* car: s(t) = 3t² − t³/3 at t = k/10 is (90k² − k³)/3000 */
function carN(k){return 90*k*k-k*k*k;}
/* ball: h(t) = 30t − 5t² at t = k/10 is (60k − k²)/20 */
function ballN(k){return 60*k-k*k;}
/* significant-figure print for small gaps */
function sig(v,n){if(v===0)return "0";var d=Math.max(0,n-1-Math.floor(Math.log10(Math.abs(v))));return num(v,Math.min(d,10));}

/* ---------- the explorers ---------- */
var EXPLORERS={
 avgRate:{aria:"interactive graph of a secant on a distance-time graph",frame:{xmin:0,xmax:6.5,ymin:0,ymax:50,xstep:.5,xlab:1,ystep:5,ylab:10,xname:"t",yname:"s"},
  sliders:[{id:"a",min:0,max:5.9,step:.1,value:1.5,dec:1},{id:"b",min:.1,max:6,step:.1,value:3,dec:1}],
  choice:{id:"fn",label:"function",options:["car: distance s(t)","ball: height h(t)"],value:"car: distance s(t)"},
  fix:function(P,set){var a=Math.round(P.a*10)/10,b=Math.round(P.b*10)/10;a=Math.max(0,Math.min(5.9,a));b=Math.max(.1,Math.min(6,b));
   if(b<=a+1e-9)b=Math.round(a*10+1)/10;set("a",a);set("b",b);},
  tour:function(){return [{to:{a:0,b:1.5},ms:600},{to:{a:4.5,b:6},ms:4500},{to:{a:1.5,b:3},ms:1600}];},
  draw:function(F,P){var car=P.fn.charAt(0)==="c",ka=Math.round(P.a*10),kb=Math.round(P.b*10),a=ka/10,b=kb/10,d=kb-ka;
   var nm=car?"s":"h",N=car?carN:ballN,D=car?3000:20,f=function(x){return car?3*x*x-x*x*x/3:30*x-5*x*x;};
   var names=F.svg.querySelectorAll("text.g-name");if(names[1])names[1].textContent=nm;
   var rate=qv((N(kb)-N(ka))*10,D*d,2),run=num(d/10,1),dq=dpFor(N(ka),N(kb),D,d/10,rate.s),fa=qv(N(ka),D,dq),fb=qv(N(kb),D,dq),rise=qv(N(kb)-N(ka),D,dq);
   F.path(f,"g-curve",0,6);
   var m=rate.v,ya=fa.v;F.line(0,ya-m*a,6.5,ya+m*(6.5-a),"g-sec");
   F.line(a,ya,b,ya,"g-run");F.line(b,ya,b,fb.v,"g-run");
   F.dot(a,fa.v,"g-dot",4);F.dot(b,fb.v,"g-dot",4);
   if(d>=6){F.label((a+b)/2,ya,"run "+run,"g-readB",0,fb.v>=ya?12:-5,"middle");
     if(Math.abs(fb.v-ya)>1e-9)F.label(b,(ya+fb.v)/2,"rise "+rise.s,"g-readB",b>5?-5:5,4,b>5?"end":"start");}
   var exAll=fa.ex&&fb.ex&&rate.ex,what=car?"average speed":"average rate of change of the height";
   var line1="On ["+num(a,1)+", "+num(b,1)+"]: "+what+rel(rate.ex)+"<b>"+rate.s+" m/s</b>.";
   var line2="("+I(nm)+"("+num(b,1)+") "+MINUS+" "+I(nm)+"("+num(a,1)+")) ÷ ("+num(b,1)+" "+MINUS+" "+num(a,1)+")"+rel(fa.ex&&fb.ex)+"("+fb.s+" "+MINUS+" "+fa.s+") ÷ "+run+rel(exAll)+rate.s;
   var line3;
   if(Math.abs(rate.v)<1e-12)line3="The rate is <b>0</b>: the height is the same at both ends, but the ball went up and came down in between.";
   else if(rate.v<0)line3="The rate is <b>negative</b>: on average the height decreased, so the ball is coming down.";
   else line3=car?"The rate is <b>positive</b>: the distance increased.":"The rate is <b>positive</b>: on average the height increased.";
   return {box:"secant slope = rise ÷ run"+rel(rise.ex)+rise.s+" ÷ "+run+rel(exAll)+rate.s,
    html:line1+"<br>"+line2+"<br>"+line3};}},

 secTan:{aria:"interactive graph of a secant PQ on the parabola y = x squared, with Q sliding towards P",frame:{xmin:-2.5,xmax:3.5,ymin:-1,ymax:8,xlab:1,ylab:1},
  sliders:[{id:"a",min:-1.5,max:2,step:.5,value:1,dec:1},{id:"h",min:-2,max:2,step:.01,value:1,dec:2}],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);set("h",Math.round(P.h*100)/100);},
  tour:function(){return [{to:{h:2},ms:500},{to:{h:.01},ms:4200},{to:{h:-2},ms:500},{to:{h:-.01},ms:4200}];},
  draw:function(F,P){var A=Math.round(P.a*100),H=Math.round(P.h*100),a=A/100,h=H/100,f=function(x){return x*x;};
   var fa=num(a*a,4),tan=2*a;
   F.path(f,"g-curve");
   F.line(-2.5,a*a+tan*(-2.5-a),3.5,a*a+tan*(3.5-a),"g-tandash");
   F.dot(a,a*a,"g-dot",4);
   var tanTxt="the slope of the tangent at P, "+I("f")+"′("+num(a,1)+") = <b>"+num(tan,1)+"</b>";
   if(H===0){F.label(a,a*a,"P","g-readA",-7,-6,"end");
     return {box:"h = 0: Q = P, so there is no secant",
      html:I("h")+" = 0: Q is the same point as P("+num(a,1)+", "+fa+"), so there is no secant and no slope of PQ. Move "+I("h")+" a little away from 0.<br>The dashed line is the tangent at P: its slope is "+I("f")+"′("+num(a,1)+") = <b>"+num(tan,1)+"</b>."};}
   var q=(A+H)/100,fq=num(q*q,4),sl=(2*A+H)/100,off=q<-2.5||q>3.5||q*q>8;
   F.line(-2.5,a*a+sl*(-2.5-a),3.5,a*a+sl*(3.5-a),"g-sec");
   F.dot(q,q*q,"g-dot2",4);
   F.label(a,a*a,"P","g-readA",h>0?-7:7,-6,h>0?"end":"start");
   if(!off)F.label(q,q*q,"Q","g-readB",h>0?7:-7,Math.abs(h)<.3?16:12,h>0?"start":"end");
   var hs=par(h,2);
   var html="P = ("+num(a,1)+", "+fa+"), Q = ("+num(q,2)+", "+fq+")"+(off?" (Q is off the graph)":"")+".<br>"+
    "Slope of PQ = ("+I("f")+"("+num(q,2)+") "+MINUS+" "+I("f")+"("+num(a,1)+")) ÷ "+hs+" = ("+fq+" "+MINUS+" "+fa+") ÷ "+hs+" = <b>"+num(sl,2)+"</b>.<br>"+
    (Math.abs(h)<=.1?"Q is very close to P, so the slope of PQ is close to "+tanTxt+".":"Make "+I("h")+" smaller, from either side: the slope of PQ gets close to "+tanTxt+".");
   return {box:"h = "+num(h,2)+": slope of PQ = "+num(sl,2)+", tangent f′("+num(a,1)+") = "+num(tan,1),html:html};}},

 zoomTan:{aria:"interactive zoom on a point P of a curve and its tangent",frame:{canvas:true,height:268},
  sliders:[{id:"n",label:"zoom <i>n</i>",min:0,max:3,step:1,value:0,dec:0}],
  choice:{id:"fn",label:"curve",options:["y = x³ − 2x + 1","y = x²"],value:"y = x³ − 2x + 1"},
  fix:function(P,set){set("n",Math.max(0,Math.min(3,Math.round(P.n))));},
  tour:function(){return [{to:{n:0},ms:300},{to:{n:1},ms:1500},{to:{n:2},ms:1500},{to:{n:3},ms:1500}];},
  draw:function(F,P){var n=Math.round(P.n),z=Math.pow(10,n),cub=P.fn.indexOf("³")>0;
   var f=cub?function(x){return x*x*x-2*x+1;}:function(x){return x*x;},a=1,fa=cub?0:1,m=cub?1:2,tg=function(x){return fa+m*(x-a);};
   var X0=34,X1=326,Y0=8,Y1=212,W=4.5/z,Hh=W*(Y1-Y0)/(X1-X0),x0=a-W,x1=a+W,y0=fa-Hh,y1=fa+Hh;
   var sx=function(x){return X0+(x-x0)/(x1-x0)*(X1-X0);},sy=function(y){return Y1-(y-y0)/(y1-y0)*(Y1-Y0);};
   var id=F.clipId||(F.clipId="zc"+Math.random().toString(36).slice(2,8));
   var defs=el("defs",{},F.dyn),cp=el("clipPath",{id:id},defs);el("rect",{x:X0,y:Y0,width:X1-X0,height:Y1-Y0},cp);
   var g=el("g",{"clip-path":"url(#"+id+")"},F.dyn);
   if(x0<0&&x1>0)el("line",{"class":"g-axis",x1:sx(0),y1:Y0,x2:sx(0),y2:Y1},g);
   if(y0<0&&y1>0)el("line",{"class":"g-axis",x1:X0,y1:sy(0),x2:X1,y2:sy(0)},g);
   var dd="",span=y1-y0;for(var i=0;i<=320;i++){var xx=x0+(x1-x0)*i/320,yy=Math.max(y0-span,Math.min(y1+span,f(xx)));dd+=(i?" L":"M")+sx(xx).toFixed(2)+","+sy(yy).toFixed(2);}
   el("path",{"class":"g-curve",d:dd},g);
   el("line",{"class":"g-tandash",x1:sx(x0),y1:sy(tg(x0)),x2:sx(x1),y2:sy(tg(x1))},g);
   el("rect",{"class":"g-frame",x:X0,y:Y0,width:X1-X0,height:Y1-Y0},F.dyn);
   F.circ(sx(a),sy(fa),4,"g-dot");F.text(sx(a)-7,sy(fa)-7,"P","g-readA","end");
   var lo=num(x0,4),hi=num(x1,4);
   F.text(X0,Y1+13,"x = "+lo,"g-lbl","start");F.text(X1,Y1+13,"x = "+hi,"g-lbl","end");
   if(cub&&n===0){F.circ(sx(-2),sy(-3),4,"g-dot2");F.text(sx(-2)+16,sy(-3)+2,"cuts the curve again","g-readB","start");}
   var gap=Math.abs(f(x1)-tg(x1)),pct=gap/(y1-y0)*100,dp=Math.max(3,Math.ceil(-Math.log10(gap))+2);
   var look=pct<2?"the curve and the tangent look the same":pct<15?"the curve looks almost straight":"the curve is clearly curved";
   var eq=cub?I("y")+" = "+I("x")+" "+MINUS+" 1":I("y")+" = 2"+I("x")+" "+MINUS+" 1";
   var tv=num(tg(x1),6),fx=f(x1),fex=false;for(var q=dp;q<=8;q++){if(Math.abs(fx-Math.round(fx*Math.pow(10,q))/Math.pow(10,q))<1e-12){dp=q;fex=true;break;}}var fv=num(fx,dp);
   var html="<b>Zoom ×"+z+"</b> ("+I("n")+" = "+n+"): "+I("x")+" from "+lo+" to "+hi+". Tangent at P("+a+", "+fa+"): <b>"+eq+"</b>.<br>"+
    "At "+I("x")+" = "+hi+" the tangent gives "+tv+" and the curve gives "+I("f")+"("+hi+")"+rel(fex)+fv+". The gap is about "+sig(gap,2)+(pct>100?", more than the whole window height: ":", "+(pct>=10?num(pct,0):num(pct,1))+" % of the window height: ")+look+"."+
    (cub&&n===0?"<br>Far from P the tangent cuts the curve again, at (−2, −3).":"");
   return {box:"zoom ×"+z+": gap "+(pct>100?"more than the window":(pct>=10?num(pct,0):num(pct,1))+" % of the window")+": "+(pct<2?"looks straight":pct<15?"almost straight":"curved"),html:html};}},

 tanRead:{aria:"interactive graph: tilt a line through P until it is the tangent, and read its slope as rise over run",frame:{xmin:-1,xmax:7,ymin:-2,ymax:11,xlab:1,ystep:1,ylab:2},
  sliders:[{id:"a",min:0,max:6,step:.5,value:4,dec:1},{id:"m",min:-3,max:4,step:.25,value:1,dec:2},{id:"run",label:"run",min:1,max:4,step:1,value:2,dec:0}],
  choice:{id:"mode",label:"line",options:["your line","true tangent"],value:"your line"},
  fix:function(P,set){set("a",Math.round(P.a*2)/2);set("m",Math.round(P.m*4)/4);set("run",Math.max(1,Math.min(4,Math.round(P.run))));},
  tour:function(){return [{to:{a:4,m:-1,run:2},ms:500},{to:{m:3.5},ms:2600},{to:{m:2},ms:1400},{to:{a:1,m:-1},ms:2200},{to:{a:4,m:1},ms:1400}];},
  draw:function(F,P){var a=Math.round(P.a*2)/2,f=function(x){return .5*x*x-2*x+4;},fa=f(a),ft=a-2,run=Math.round(P.run);
   var tm=P.mode.charAt(0)==="t",m=tm?ft:Math.round(P.m*4)/4,isT=Math.abs(m-ft)<1e-9;
   F.path(f,"g-curve");
   F.line(-1,fa+m*(-1-a),7,fa+m*(7-a),isT?"g-tan":"g-sec");
   var xL=a-run,yL=fa-m*run,rise=m*run,offT=xL<-1||yL<-2||yL>11;
   F.line(xL,yL,a,yL,"g-run");F.line(a,yL,a,fa,"g-run");
   F.dot(xL,yL,"g-dot2",3.6);F.dot(a,fa,"g-dot",4);
   F.label(a,fa,"P","g-readA",-7,m>=0?-7:14,"end");
   var cL="("+num(xL,3)+", "+num(yL,3)+")";
   F.label(xL,yL,cL,"g-readB",-5,m>=0?-6:14,"end");
   F.label((xL+a)/2,yL,"run "+run,"g-readB",0,(Math.abs(yL)<1.2||rise<0)?-5:13,"middle");
   if(Math.abs(rise)>1e-9)F.label(a,(yL+fa)/2,"rise "+num(rise,3),"g-readB",a>5.5?-5:5,4,a>5.5?"end":"start");
   var Pn="P("+num(a,1)+", "+num(fa,3)+")",sl=num(m,2);
   var tri="From "+cL+" to "+Pn.slice(1)+": rise "+num(rise,3)+(rise<0?" (the line goes down)":"")+", run "+run+", slope = "+num(rise,3)+" ÷ "+run+" = <b>"+sl+"</b>"+(offT?" (that point is off the graph: make the run smaller)":"")+".";
   var html;
   if(isT){html=(tm?"<b>True tangent</b> at ":"<b>Your line is the tangent</b> at ")+Pn+".<br>"+tri+"<br>";
     if(Math.abs(m)<1e-9)html+="Rise 0: the tangent is <b>horizontal</b>, slope 0, so "+I("f")+"′("+num(a,1)+") = 0. Equation: "+lineEq(0,fa)+".";
     else html+="So "+I("f")+"′("+num(a,1)+") = "+sl+". Equation: "+(a===0?"<b>"+lineEq(m,fa)+"</b>.":ptSlope(m,a,fa)+", so <b>"+lineEq(m,fa-m*a)+"</b>.");}
   else{var x2=2*m+4-a;
     html="<b>Your line</b> through "+Pn+" has slope "+I("m")+" = "+sl+".<br>"+tri+"<br>It cuts the curve again at "+I("x")+" = "+num(x2,2)+(x2<-1||x2>7?" (off the graph)":"")+", so it is <b>not the tangent</b>. Make "+I("m")+" "+(m<ft?"bigger":"smaller")+" until it only touches the curve at P.";}
   return {box:"rise ÷ run = "+num(rise,3)+" ÷ "+run+" = "+sl+(isT?": the tangent":": not the tangent"),html:html};}},

 speedTan:{aria:"interactive graph: a tangent slides along the distance-time graph of a car, and its slope is the speed",frame:{xmin:0,xmax:6.5,ymin:0,ymax:40,xstep:.5,xlab:1,ystep:5,ylab:10,xname:"t",yname:"s"},
  sliders:[{id:"t",min:0,max:6,step:.1,value:3,dec:1}],
  choice:{id:"mode",label:"method",options:["tangent","estimate, h = 0.5"],value:"tangent"},
  fix:function(P,set){set("t",Math.max(0,Math.min(6,Math.round(P.t*10)/10)));},
  tour:function(){return [{to:{t:0},ms:600},{to:{t:6},ms:6000},{to:{t:3},ms:1600}];},
  draw:function(F,P){var k=Math.round(P.t*10),t=k/10,f=function(x){return 3*x*x-x*x*x/3;},st=qv(carN(k),3000,3),v=(60*k-k*k)/100,est=P.mode.charAt(0)==="e";
   F.path(f,"g-curve",0,6);
   F.line(0,st.v-v*t,6.5,st.v+v*(6.5-t),est?"g-tandash":"g-tan");
   F.line(t,0,t,st.v,"g-cursor");
   var vs=num(v,2),html,box,gv=v;
   var tt=I("t")+" = "+num(t,1)+" s";
   if(!est){
     html=tt+": the slope of the tangent is "+vs+", so the <b>speed is "+vs+" m/s</b>.<br>";
     if(k===0)html+="The tangent is <b>horizontal</b> (slope 0): the car is at rest, just starting.";
     else if(k===60)html+="The tangent is <b>horizontal</b> (slope 0): the car has stopped.";
     else if(k===30)html+="This is where the graph is steepest: the car’s <b>top speed</b>.";
     else if(k<30)html+="The tangent gets steeper as "+I("t")+" grows: the car is speeding up.";
     else html+="The tangent gets flatter as "+I("t")+" grows: the car is slowing down.";
     box="t = "+num(t,1)+" s: slope of the tangent = speed = "+vs+" m/s";}
   else{var kl=k-5,kr=k+5,one="";
     if(kl<0){kl=k;one="before the start (t = 0)";}else if(kr>60){kr=k;one="after the end (t = 6)";}
     var w=(kr-kl)/10,e=qv((carN(kr)-carN(kl))*10,3000*(kr-kl),2),dq=dpFor(carN(kl),carN(kr),3000,w,e.s),sl=qv(carN(kl),3000,dq),sr=qv(carN(kr),3000,dq);gv=e.v;
     F.line(0,sl.v-e.v*kl/10,6.5,sl.v+e.v*(6.5-kl/10),"g-sec");F.dot(kl/10,sl.v,"g-dot2",3.6);F.dot(kr/10,sr.v,"g-dot2",3.6);
     var form="("+I("s")+"("+num(kr/10,1)+") "+MINUS+" "+I("s")+"("+num(kl/10,1)+")) ÷ "+num(w,1)+rel(sl.ex&&sr.ex)+"("+sr.s+" "+MINUS+" "+sl.s+") ÷ "+num(w,1)+rel(sl.ex&&sr.ex&&e.ex)+"<b>"+e.s+" m/s</b>";
     html=(one?tt+": one side of "+I("t")+" is "+one+", so use only the other side, ["+num(kl/10,1)+", "+num(kr/10,1)+"]. This one-sided estimate is less accurate.<br>":tt+", estimate from both sides with "+I("h")+" = 0.5:<br>")+
       "speed"+rel(false)+form+".<br>The tangent gives "+vs+" m/s.";
     box=(one?"one-sided":"both sides")+": estimate "+rel(e.ex).trim()+" "+e.s+" m/s, tangent "+vs+" m/s";}
   F.dot(t,st.v,"g-dot",4);
   /* speed gauge above the plot: 0 to 10 m/s */
   var G0=150,G1=320,gy=15,gx=G0+(G1-G0)*Math.max(0,Math.min(10,gv))/10;
   el("text",{"class":"g-lbl",x:G0-6,y:gy+3.5,"text-anchor":"end"},F.top,"speed (m/s)");
   el("line",{"class":"g-grid",x1:G0,y1:gy,x2:G1,y2:gy,"stroke-width":6},F.top);
   if(gv>1e-9)el("line",{"class":"g-barA",x1:G0,y1:gy,x2:gx,y2:gy},F.top);
   [0,5,10].forEach(function(s){el("text",{"class":"g-lbl",x:G0+(G1-G0)*s/10,y:gy+15,"text-anchor":"middle"},F.top,String(s));});
   return {box:box,html:html};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_f4" */
  var mark='[data-s67="s6_m3_f4"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
