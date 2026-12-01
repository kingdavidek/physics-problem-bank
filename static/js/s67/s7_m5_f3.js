/* s7_m5_f3: the graphs of S7_M5_F3, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
    (def.sliders||[]).forEach(function(s){outs[s.id].textContent=s.fmt?s.fmt(P[s.id],P):num(P[s.id],s.dec==null?2:s.dec);});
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

/* ---------- trigonometry helpers (F3) ---------- */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a||1;}
/* n·π/d in lowest terms, as plain text: "0", "π", "−π/3", "5π/12" */
function pf(n,d){if(n===0)return "0";var g=gcd(n,d);n/=g;d/=g;var s=n<0?MINUS:"",m=Math.abs(n);return s+(m===1?"":m)+"π"+(d===1?"":"/"+d);}
/* multiple of 2kπ etc.: "2kπ", "kπ", "4kπ/3" */
function pk(n,d){var g=gcd(n,d);n/=g;d/=g;return (n===1?"":n)+"kπ"+(d===1?"":"/"+d);}
var REF={0:{s:"0",c:"1",t:"0"},2:{s:"1/2",c:"√3/2",t:"√3/3"},3:{s:"√2/2",c:"√2/2",t:"1"},4:{s:"√3/2",c:"1/2",t:"√3"},6:{s:"1",c:"0",t:null}};
var EXACTDEC={"0":1,"1":1,"1/2":1};
function sgn(str,neg){return (str==="0"||!neg)?str:MINUS+str;}
/* exact values at θ = nπ/12 (any integer n); null when θ is not an angle of the table */
function exact(n){var r=((n%24)+24)%24,ref,form,ss,cs;
  if(r<=6){ref=r;form=null;ss=1;cs=1;}
  else if(r<=12){ref=12-r;form="π "+MINUS+" "+pf(ref,12);ss=1;cs=-1;}
  else if(r<=18){ref=r-12;form="π + "+pf(ref,12);ss=-1;cs=-1;}
  else {ref=24-r;form="2π "+MINUS+" "+pf(ref,12);ss=-1;cs=1;}
  if(!REF[ref])return null;var b=REF[ref];
  if(ref===0&&r===12)form="π";
  return {ref:ref,form:form,s:sgn(b.s,ss<0),c:sgn(b.c,cs<0),t:b.t===null?null:sgn(b.t,ss*cs<0),ss:ss,cs:cs};}
function eqd(str,v){return str+(EXACTDEC[str.replace(MINUS,"")]?"":" ≈ "+num(v,2));}
function eqdFull(str,v){var plain=str.replace(MINUS,"");if(plain==="0"||plain==="1")return str;return str+(EXACTDEC[plain]?" = ":" ≈ ")+num(v,2);}
/* π tick labels along the bottom edge of an axis frame (multiples of π/2 between x0 and x1) */
function piTicks(F,x0,x1,step){step=step||2;var o=F.o;for(var k=Math.ceil(x0*2/Math.PI);k<=Math.floor(x1*2/Math.PI)+1e-9;k++){if(k===0||((k%step)!==0&&step!==1))continue;var x=k*Math.PI/2;F.label(x,o.ymin,pf(k,2),"g-lbl",0,11,"middle");}}
function branchesTan(F,cls){var o=F.o,eps=0.02;for(var k=-3;k<=4;k++){var lo=-Math.PI/2+k*Math.PI+eps,hi=Math.PI/2+k*Math.PI-eps;lo=Math.max(lo,o.xmin);hi=Math.min(hi,o.xmax);if(hi>lo)F.path(Math.tan,cls,lo,hi);}}

/* ---------- the explorers ---------- */
var EXPLORERS={
 circle:{aria:"interactive unit circle: a point at angle theta and the sine graph traced up to theta",frame:{canvas:true,height:184},
  sliders:[{id:"n",label:"θ",min:0,max:24,step:1,value:8,fmt:function(v){return pf(Math.round(v),12);}}],
  fix:function(P,set){set("n",Math.max(0,Math.min(24,Math.round(P.n))));},
  tour:function(){return [{to:{n:0},ms:600},{to:{n:6},ms:2200},{to:{n:12},ms:2200},{to:{n:18},ms:2200},{to:{n:24},ms:2200},{to:{n:8},ms:1600}];},
  draw:function(F,P){var n=P.n,th=n*Math.PI/12,cx=60,cy=76,R=46,gx0=128,gx1=326,sx=function(t){return gx0+(gx1-gx0)*t/(2*Math.PI);},sy=function(v){return cy-R*v;};
   var s=Math.sin(th),c=Math.cos(th);if(Math.abs(s)<1e-12)s=0;if(Math.abs(c)<1e-12)c=0;
   /* circle and its axes */
   F.seg(cx-R-8,cy,cx+R+10,cy,"g-axis");F.seg(cx,cy+R+8,cx,cy-R-10,"g-axis");
   F.el("circle",{"class":"g-line",cx:cx,cy:cy,r:R,fill:"none"},F.dyn);
   F.text(cx+R+2,cy+12,"1","g-lbl","start");F.text(cx-4,cy+12,"O","g-lbl","end");
   /* angle arc */
   if(n>0&&n<24){var ar=13,d="M"+(cx+ar)+","+cy;for(var i=1;i<=30;i++){var a=th*i/30;d+=" L"+(cx+ar*Math.cos(a)).toFixed(1)+","+(cy-ar*Math.sin(a)).toFixed(1);}F.el("path",{"class":"g-sec",d:d},F.dyn);}
   var px=cx+R*c,py=cy-R*s;
   F.seg(cx,cy,px,py,"g-line");
   F.seg(cx,cy,px,cy,"g-brA");F.seg(px,cy,px,py,"g-brB");
   /* graph axes */
   F.seg(gx0,cy,gx1+6,cy,"g-axis");F.seg(gx0,sy(-1)-0,gx0,sy(1)-10,"g-axis");
   [[1,"1"],[-1,MINUS+"1"]].forEach(function(q){F.seg(gx0-3,sy(q[0]),gx0+3,sy(q[0]),"g-tick");F.text(gx0-5,sy(q[0])+3,q[1],"g-lbl","end");});
   for(var k=1;k<=4;k++){var X=sx(k*Math.PI/2);F.seg(X,cy-3,X,cy+3,"g-tick");F.text(X,sy(-1)+16,pf(k,2),"g-lbl","middle");}
   F.text(gx1+8,cy-5,"θ","g-name","end");
   var dg="M"+sx(0)+","+sy(0),dc=dg;for(i=1;i<=120;i++){var t=2*Math.PI*i/120;dg+=" L"+sx(t).toFixed(1)+","+sy(Math.sin(t)).toFixed(1);}
   F.el("path",{"class":"g-ghost",d:dg},F.dyn);
   for(i=1;i<=120;i++){t=th*i/120;dc+=" L"+sx(t).toFixed(1)+","+sy(Math.sin(t)).toFixed(1);}
   if(n>0)F.el("path",{"class":"g-curve",d:dc},F.dyn);
   F.seg(px,py,sx(th),py,"g-cursor");F.seg(sx(th),cy,sx(th),py,"g-brB");
   F.circ(px,py,4,"g-dot");F.circ(sx(th),py,4,"g-dot");
   F.text(cx-22,cy+R+24,"cos θ","g-readA","middle");F.text(cx+22,cy+R+24,"sin θ","g-readB","middle");
   var E=exact(n),T=pf(n,12),deg=n*15,html="<b>θ = "+T+" = "+deg+"°</b><br>",tdef=Math.abs(c)>1e-12;
   if(n===24)html+="A full turn: the same point as θ = 0.<br>";
   var side=E&&E.form&&E.ref!==0&&E.ref!==6;
   if(E){html+=(side?T+" = "+E.form+". ":"")+"sin θ = "+eqdFull(E.s,s)+", cos θ = "+eqdFull(E.c,c)+", "+(E.t===null?"tan θ is <b>not defined</b> (cos θ = 0).":"tan θ = "+eqdFull(E.t,s/c)+".");
     if(side)html+="<br>The point is "+(E.cs<0?"left":"right")+" of O and "+(E.ss<0?"below":"above")+" O, so cos θ is "+(E.cs<0?"negative":"positive")+" and sin θ is "+(E.ss<0?"negative":"positive")+".";}
   else html+="Not an angle of the table: sin θ ≈ "+num(s,2)+", cos θ ≈ "+num(c,2)+", tan θ ≈ "+num(s/c,2)+".";
   var ex2=E&&EXACTDEC[E.s.replace(MINUS,"")]&&EXACTDEC[E.c.replace(MINUS,"")];
   return {box:"θ = "+T+": point (cos θ, sin θ) "+(ex2?"=":"≈")+" ("+num(c,2)+", "+num(s,2)+")",html:html};}},

 wave:{aria:"interactive graph of y = lambda sin(ax + b) + c",frame:{xmin:-Math.PI,xmax:2*Math.PI,ymin:-5,ymax:5,xstep:Math.PI/2,xlab:100,ystep:1,ylab:1},
  sliders:[{id:"lam",label:"λ",min:-3,max:3,step:.5,value:2,dec:1},{id:"a",min:.5,max:3,step:.5,value:2,dec:1},{id:"m",label:"<i>b</i>",min:-6,max:6,step:1,value:-2,fmt:function(v){return pf(Math.round(v),6);}},{id:"c",min:-2,max:2,step:.5,value:1,dec:1}],
  choice:{id:"fn",label:"function",options:["sin","cos"],value:"sin"},
  fix:function(P,set){var l=Math.round(P.lam*2)/2;if(l===0)l=P.lam<0?-.5:.5;set("lam",l);set("a",Math.max(.5,Math.round(P.a*2)/2));set("m",Math.round(P.m));set("c",Math.round(P.c*2)/2);},
  tour:function(){return [{to:{lam:2,a:1,m:0,c:0},ms:900},{to:{lam:3},ms:1400},{to:{lam:-2},ms:1600},{to:{lam:2,a:2},ms:1600},{to:{m:-2},ms:1600},{to:{c:1},ms:1400}];},
  draw:function(F,P){var L=P.lam,a=P.a,m=P.m,c=P.c,p=Math.round(2*a),b=m*Math.PI/6,isS=P.fn==="sin",base=isS?Math.sin:Math.cos,f=function(x){return L*base(a*x+b)+c;};
   F.path(base,"g-curve2");F.line(-Math.PI,c,2*Math.PI,c,"g-cursor");
   F.path(f,"g-curve");piTicks(F,-Math.PI,2*Math.PI,1);
   var tgt=isS?(L>0?3:-3):(L>0?0:6); /* the bracket where f is largest, in units of π/6 */
   var per=4*Math.PI/p;
   var x0n=(((tgt-m)%12)+12)%12,x0d=3*p; /* largest at x = (tgt − m)π/(3p) + k·period */
   var x0=x0n*Math.PI/x0d;for(var j=-6;j<=6;j++){var xx=x0+j*per;F.dot(xx,c+Math.abs(L),"g-dot",3.6);}
   F.label(-Math.PI,c,"midline y = "+num(c,1),"g-readB",4,-5,"start");
   var A=Math.abs(L),fn=isS?"sin":"cos",lamS=L===1?"":L===-1?MINUS:num(L,1),inS=(a===1?"":num(a,1))+I("x")+(m===0?"":(m>0?" + ":" "+MINUS+" ")+pf(Math.abs(m),6));
   var eq=I("y")+" = "+lamS+(lamS&&lamS!==MINUS?" ":"")+fn+"("+inS+")"+(c===0?"":(c>0?" + ":" "+MINUS+" ")+num(Math.abs(c),1));
   var P2=pf(4,p),perTxt=a===1?"2π":(("2π/"+num(a,1))===P2?P2:"2π/"+num(a,1)+" = "+P2);
   var shift,dir=m>0?"left":"right";
   if(m===0)shift="no shift (<i>b</i> = 0).";
   else if(a===1)shift="the graph moves "+pf(Math.abs(m),6)+" to the "+dir+".";
   else shift=inS+" = "+num(a,1)+"("+I("x")+" "+(m>0?"+":MINUS)+" "+pf(Math.abs(m),3*p)+"), so the graph moves "+pf(Math.abs(m),3*p)+" to the "+dir+".";
   var tgtS=tgt===0?"2kπ":tgt===6?"π + 2kπ":(tgt>0?"π/2 + 2kπ":MINUS+"π/2 + 2kπ");
   var xs=(x0n===0?"":pf(x0n,x0d)+" + ")+pk(4,p);
   var html="<b>"+eq+"</b><br>Amplitude |λ| = "+(L<0?"|"+num(L,1)+"| = ":"")+num(A,1)+(L<0?" (λ &lt; 0: the graph is turned upside down)":"")+", period "+perTxt+", midline "+I("y")+" = "+num(c,1)+", range ["+num(c,1)+" "+MINUS+" "+num(A,1)+", "+num(c,1)+" + "+num(A,1)+"] = <b>["+num(c-A,1)+", "+num(c+A,1)+"]</b>.<br>Shift: "+shift+"<br>Largest value <b>"+num(c+A,1)+"</b> where the "+(isS?"sine":"cosine")+" is "+(L>0?"1":MINUS+"1")+": "+inS+" = "+tgtS+", so "+I("x")+" = "+xs+".";
   return {box:"amplitude "+num(A,1)+", period "+P2+", range ["+num(c-A,1)+", "+num(c+A,1)+"]",html:html};}},

 tangent:{aria:"interactive graph of y = tan x with y = sin x and y = cos x",frame:{xmin:-Math.PI,xmax:2*Math.PI,ymin:-4,ymax:4,xstep:Math.PI/2,xlab:100,ystep:1,ylab:2},
  sliders:[{id:"j",label:"<i>x</i>",min:-24,max:48,step:1,value:8,fmt:function(v){return pf(Math.round(v),24);}}],
  fix:function(P,set){set("j",Math.round(P.j));},
  tour:function(){return [{to:{j:0},ms:900},{to:{j:11},ms:2200},{to:{j:12},ms:700},{to:{j:13},ms:700},{to:{j:30},ms:2000},{to:{j:8},ms:1600}];},
  draw:function(F,P){var j=P.j,x=j*Math.PI/24,s=Math.sin(x),c=Math.cos(x);if(Math.abs(s)<1e-12)s=0;if(Math.abs(c)<1e-12)c=0;
   [-1,1,3].forEach(function(k){F.line(k*Math.PI/2,-4,k*Math.PI/2,4,"g-dash");});
   F.path(Math.sin,"g-sec");F.path(Math.cos,"g-run");branchesTan(F,"g-curve");piTicks(F,-Math.PI,2*Math.PI,1);
   F.label(Math.PI,-1,"cos","g-readB",0,14,"middle");F.label(1.5*Math.PI,-1,"sin","g-readB",0,14,"middle");F.label(-2.35,3.2,"tan","g-readA",0,0,"start");
   F.line(x,-4,x,4,"g-cursor");F.dot(x,s,"g-dot2",3.4);F.dot(x,c,"g-dot2",3.4);
   var X=pf(j,24),html,box,asym=(((j%24)+24)%24)===12,xint=(((j%24)+24)%24)===0;
   var head="<b>"+I("x")+" = "+X+(j===0?"":" ≈ "+num(x,2))+"</b><br>";
   if(asym){html=head+"sin "+I("x")+" = "+num(s,0)+", cos "+I("x")+" = 0, so tan "+I("x")+" is <b>not defined</b>: vertical asymptote "+I("x")+" = "+X+".";box="x = "+X+": tan x is not defined (cos x = 0)";}
   else{var t=s/c;F.dot(x,t,"g-dot",4.2);var E=(j%2===0)?exact(j/2):null,tS;
     if(xint){html=head+"sin "+I("x")+" = 0 and cos "+I("x")+" = "+num(c,0)+", so tan "+I("x")+" = 0: an <b>"+I("x")+"-intercept</b>.";box="x = "+X+": tan x = 0 (x-intercept)";}
     else if(E){tS=eqdFull(E.t,t);html=head+"sin "+I("x")+" = "+eqdFull(E.s,s)+", cos "+I("x")+" = "+eqdFull(E.c,c)+", so <b>tan "+I("x")+" = "+tS+"</b>.";box="x = "+X+": tan x = "+tS;}
     else{html=head+"sin "+I("x")+" ≈ "+num(s,2)+", cos "+I("x")+" ≈ "+num(c,2)+", so <b>tan "+I("x")+" ≈ "+num(t,2)+"</b>.";box="x = "+X+": tan x ≈ "+num(t,2);}
     if(Math.abs(t)>4){html+=" This is "+(t>0?"above the top":"below the bottom")+" of the window.";box+=(t>0?" (above the window)":" (below the window)");}
     if(Math.abs(c)<0.2)html+="<br>cos "+I("x")+" is close to 0, so tan "+I("x")+" is very large ("+(t>0?"positive":"negative")+").";}
   return {box:box,html:html};}},

 solve:{aria:"interactive graph: solutions of sin x = m, cos x = m or tan x = m in the interval from 0 to 2 pi",frame:{xmin:-Math.PI,xmax:3*Math.PI,ymin:-2.5,ymax:2.5,xstep:Math.PI/2,xlab:100,ystep:.5,ylab:1},
  sliders:[{id:"i",label:"<i>m</i>",min:0,max:10,step:1,value:6,fmt:function(v,P){return SOLV[P.fn==="tan"?"tan":"sc"][Math.round(v)][0];}}],
  choice:{id:"fn",label:"equation",options:["sin","cos","tan"],value:"sin"},
  fix:function(P,set){set("i",Math.max(0,Math.min(10,Math.round(P.i))));},
  tour:function(){return [{to:{i:6},ms:600},{to:{i:8},ms:1400},{to:{i:9},ms:1000},{to:{i:10},ms:1000},{to:{i:4},ms:2000},{to:{i:6},ms:1200}];},
  draw:function(F,P){var fn=P.fn,row=SOLV[fn==="tan"?"tan":"sc"][P.i],mS=row[0],m=row[1],n12=fn==="sin"?row[2]:fn==="cos"?row[3]:row[2];
   var base=fn==="sin"?Math.sin:fn==="cos"?Math.cos:Math.tan;
   F.line(0,-2.38,2*Math.PI,-2.38,"g-okbar");
   if(fn==="tan"){[-1,1,3,5].forEach(function(k){F.line(k*Math.PI/2,-2.5,k*Math.PI/2,2.5,"g-dash");});branchesTan(F,"g-curve");}else F.path(base,"g-curve");
   F.line(-Math.PI,m,3*Math.PI,m,"g-sec");piTicks(F,-Math.PI,3*Math.PI,1);
   F.label(3*Math.PI,m,"y = "+mS,"g-readB",-3,m>=0?-6:13,"end");
   var name=fn+" "+I("x")+" = "+mS,html="<b>"+name+"</b><br>",box;
   if(fn!=="tan"&&Math.abs(m)>1){html+="<b class='noc'>No solution</b>: "+fn+" "+I("x")+" is always between −1 and 1, so the line never meets the curve.";return {box:fn+" x = "+mS+": no solution",html:html};}
   var exactA=(n12!==null&&n12!==undefined),al=exactA?n12*Math.PI/12:(fn==="sin"?Math.asin(m):fn==="cos"?Math.acos(m):Math.atan(m));
   var per=fn==="tan"?Math.PI:2*Math.PI,firsts=fn==="sin"?[al,Math.PI-al]:fn==="cos"?[al,-al]:[al];
   var sols=[],copies=[];
   firsts.forEach(function(r){for(var k=-3;k<=3;k++){var v=r+k*per;if(v>-1e-9&&v<2*Math.PI+1e-9){if(!sols.some(function(w){return Math.abs(w-v)<1e-9;}))sols.push(v);}else if(v>-Math.PI-1e-9&&v<3*Math.PI+1e-9){if(!copies.some(function(w){return Math.abs(w-v)<1e-9;}))copies.push(v);}}});
   sols.sort(function(p,q){return p-q;});
   copies.forEach(function(v){F.dot(v,m,"g-dot",2.4);});
   var lab=function(v){if(!exactA)return num(v,2);return pf(Math.round(v*12/Math.PI),12);};
   sols.forEach(function(v,k){F.dot(v,m,"g-dot",4.2);F.label(v,m,lab(v),"g-readA",0,(m>=0?(k%2?16:-8):(k%2?-8:16)),"middle");});
   var aS=exactA?pf(n12,12):num(al,2);
   html+="Step 1: α "+(exactA?"= "+aS+" (from the table)":"≈ "+aS+" (calculator, in radians)")+".<br>";
   if(fn==="tan")html+="Step 2: tangent has one solution in each period.<br>Step 3: "+I("x")+" "+(exactA?"=":"≈")+" "+(aS==="0"?"":aS+" + ")+"kπ.<br>";
   else{var sec=fn==="sin"?Math.PI-al:-al,secS=exactA?pf(Math.round(sec*12/Math.PI),12):num(sec,2),same=Math.abs(((sec-al)%(2*Math.PI)+2*Math.PI)%(2*Math.PI))<1e-9||Math.abs(((sec-al)%(2*Math.PI)+2*Math.PI)%(2*Math.PI)-2*Math.PI)<1e-9;
     html+="Step 2: "+(fn==="sin"?"π "+MINUS+" α":MINUS+"α")+" = "+secS+(same?", the same point on the circle: one solution in each turn.":".")+"<br>Step 3: "+I("x")+" = "+(aS==="0"?"":aS+" + ")+"2kπ"+(same?"":" or "+I("x")+" = "+(secS==="0"?"":secS+" + ")+"2kπ")+".<br>";}
   var list=sols.map(lab).join(", ");
   html+="In [0, 2π]: <b>"+I("x")+" "+(exactA?"=":"≈")+" "+list+"</b> ("+sols.length+(sols.length===1?" solution":" solutions")+")"+((sols.length&&Math.abs(sols[sols.length-1]-2*Math.PI)<1e-9)?", the end points count.":".");
   return {box:fn+" x = "+mS+": x "+(exactA?"=":"≈")+" "+list+" in [0, 2π]",html:html};}},

 slope:{aria:"interactive graph: the tangent to y = sin x or y = cos x and its slope",frame:{xmin:-.3,xmax:2*Math.PI+.3,ymin:-1.6,ymax:1.6,xstep:Math.PI/2,xlab:100,ystep:.5,ylab:1},
  sliders:[{id:"n",label:"<i>x</i>",min:0,max:24,step:1,value:4,fmt:function(v){return pf(Math.round(v),12);}}],
  choice:{id:"fn",label:"function",options:["sin x","cos x"],value:"sin x"},
  fix:function(P,set){set("n",Math.max(0,Math.min(24,Math.round(P.n))));},
  tour:function(){return [{to:{n:0},ms:700},{to:{n:6},ms:2000},{to:{n:12},ms:2000},{to:{n:18},ms:2000},{to:{n:24},ms:2000},{to:{n:4},ms:1500}];},
  draw:function(F,P){var n=P.n,x=n*Math.PI/12,isS=P.fn==="sin x",f=isS?Math.sin:Math.cos,d=isS?Math.cos:function(t){return -Math.sin(t);};
   var y=f(x),s=d(x);if(Math.abs(s)<1e-12)s=0;if(Math.abs(y)<1e-12)y=0;
   F.path(d,"g-ghost",0,2*Math.PI);if(n>0)F.path(d,"g-run",0,x);F.path(f,"g-curve",0,2*Math.PI);piTicks(F,0,2*Math.PI,1);
   F.line(x-.9,y-.9*s,x+.9,y+.9*s,"g-tan");F.line(x,y,x,s,"g-cursor");F.dot(x,y,"g-dot",4.2);F.dot(x,s,"g-dot2",3.8);
   F.label(2*Math.PI,f(2*Math.PI),isS?"y = sin x":"y = cos x","g-readA",0,isS?-8:-8,"end");
   if(isS)F.label(Math.PI,-1,"slope: cos x","g-readB",0,14,"middle");else F.label(1.5*Math.PI,1,"slope: −sin x","g-readB",0,-8,"middle");
   var X=pf(n,12),E=exact(n),dS,sval;
   if(E){var dstr=isS?E.c:(E.s==="0"?"0":(E.s.charAt(0)===MINUS?E.s.slice(1):MINUS+E.s));dS=eqdFull(dstr,s);}else dS="≈ "+num(s,2);
   var head="<b>"+I("x")+" = "+X+"</b>: the slope of the tangent to "+I("y")+" = "+(isS?"sin":"cos")+" "+I("x")+" is "+(isS?"cos("+X+")":MINUS+"sin("+X+")")+(E?" = ":" ")+"<b>"+dS+"</b>.";
   var extra="";
   if(s===0){var top=y>0;extra="<br>Slope 0: <b>horizontal tangent</b> at a "+(top?"top":"bottom")+" of the wave ("+(top?"local maximum":"local minimum")+").";}
   else if(Math.abs(Math.abs(s)-1)<1e-9)extra="<br>The slope is "+(s>0?"1, its largest value":MINUS+"1, its smallest value")+": the curve crosses its midline here.";
   else extra="<br>The curve is "+(s>0?"increasing":"decreasing")+" here, because the slope is "+(s>0?"positive":"negative")+".";
   return {box:"x = "+X+": slope = "+(isS?"cos x":"−sin x")+" "+(E?"= ":"")+dS,html:head+extra};}},

 limit:{aria:"interactive graph of y = sin x / x near x = 0",frame:{xmin:-10,xmax:10,ymin:-.4,ymax:1.2,xstep:1,xlab:2,ystep:.2,ylab:.2},
  sliders:[{id:"k",label:"<i>x</i>",min:-11,max:11,step:1,value:-8,fmt:function(v){var r=LIMX[Math.round(v)+11];return num(r,2);}}],
  fix:function(P,set){set("k",Math.max(-11,Math.min(11,Math.round(P.k))));},
  tour:function(){return [{to:{k:-11},ms:700},{to:{k:-1},ms:2600},{to:{k:0},ms:900},{to:{k:1},ms:900},{to:{k:11},ms:2600},{to:{k:-8},ms:1400}];},
  draw:function(F,P){var x=LIMX[P.k+11],f=function(t){return Math.abs(t)<1e-9?1:Math.sin(t)/t;};
   F.line(-10,1,10,1,"g-dash");F.path(f,"g-curve");
   F.label(10,1,"y = 1","g-readB",-2,-5,"end");F.label(-9.6,-.3,"y = sin x / x","g-readA",0,0,"start");
   var html,box;
   if(x===0){el("circle",{"class":"g-open",cx:F.sx(0),cy:F.sy(1),r:4.2},F.top);
     html="<b>"+I("x")+" = 0</b>: sin 0 / 0 is 0/0, so the fraction is <b>not defined</b> at 0 (open circle). Its values get as close to 1 as you like: the limit is <b>1</b>.";box="x = 0: 0/0, not defined; the limit is 1";}
   else{var v=Math.sin(x)/x,dp=Math.abs(x)<=0.05?5:4;el("circle",{"class":"g-open",cx:F.sx(0),cy:F.sy(1),r:3.6},F.top);F.line(x,0,x,v,"g-cursor");F.dot(x,v,"g-dot",4.2);
     html="<b>"+I("x")+" = "+num(x,2)+"</b>: sin "+I("x")+" / "+I("x")+" ≈ <b>"+num(v,dp)+"</b>";
     if(Math.abs(x)<=1)html+=", close to 1.";else if(Math.abs(x)>=6)html+=", close to 0: far from 0 the limit 1 does not apply.";else html+=".";
     if(x<0)html+="<br>The same value as at "+I("x")+" = "+num(-x,2)+": sin "+I("x")+" / "+I("x")+" is even.";
     box="x = "+num(x,2)+": sin x / x ≈ "+num(v,dp);}
   return {box:box,html:html};}}
};
/* slider values for the equation explorer: [label, value, α in twelfths of π for sin/tan, α for cos] */
var R2=Math.SQRT2/2,R3=Math.sqrt(3)/2;
var SOLV={sc:[["−1.2",-1.2,null,null],["−1",-1,-6,12],["−√3/2",-R3,-4,10],["−√2/2",-R2,-3,9],["−1/2",-.5,-2,8],["0",0,0,6],["1/2",.5,2,4],["√2/2",R2,3,3],["√3/2",R3,4,2],["1",1,6,0],["1.2",1.2,null,null]],
 tan:[["−2",-2,null],["−√3",-Math.sqrt(3),-4],["−1",-1,-3],["−√3/3",-Math.sqrt(3)/3,-2],["−0.5",-.5,null],["0",0,0],["0.5",.5,null],["√3/3",Math.sqrt(3)/3,2],["1",1,3],["√3",Math.sqrt(3),4],["2",2,null]]};
SOLV.sc.forEach(function(r){r[0]=r[0].replace("−",MINUS);});SOLV.tan.forEach(function(r){r[0]=r[0].replace("−",MINUS);});
var LIMX=[-9,-6,-4,-3,-2,-1,-.5,-.2,-.1,-.05,-.01,0,.01,.05,.1,.2,.5,1,2,3,4,6,9];

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_f3" */
  var mark='[data-s67="s7_m5_f3"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
