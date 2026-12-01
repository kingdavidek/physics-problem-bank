/* s6_m3_f7: the graphs of S6_M3_F7, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
  var tickG=o.xticks?el("g",{},null):null;
  if(o.xticks)o.xticks.forEach(function(t){el("text",{"class":"g-lbl g-halo",x:self.sx(t[0]),y:ax+12,"text-anchor":"middle"},tickG,t[1]);});
  else for(x=Math.ceil(o.xmin/xl)*xl;x<=o.xmax+eps;x+=xl){if(Math.abs(x)<eps&&o.xmin<0)continue;el("text",{"class":"g-lbl",x:this.sx(x),y:ax+12,"text-anchor":"middle"},g,num(x));}
  for(y=Math.ceil(o.ymin/yl)*yl;y<=o.ymax+eps;y+=yl){if(Math.abs(y)<eps)continue;el("text",{"class":"g-lbl",x:ay-4,y:this.sy(y)+3.3,"text-anchor":"end"},g,num(y));}
  if(o.xmin<0&&o.ymin<0)el("text",{"class":"g-lbl",x:ay-4,y:ax+12,"text-anchor":"end"},g,"0");
  var id="clip"+Math.random().toString(36).slice(2,8);
  var d=el("defs",{},svg);var cp=el("clipPath",{id:id},d);el("rect",{x:L,y:T,width:R-L,height:B-T},cp);
  this.dyn=el("g",{"clip-path":"url(#"+id+")"},svg);
  this.top=el("g",{},svg);
  if(tickG)svg.insertBefore(tickG,this.top); /* pi tick labels above the curves */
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
    (def.sliders||[]).forEach(function(s){outs[s.id].textContent=s.fmt?s.fmt(P[s.id]):num(P[s.id],s.dec==null?2:s.dec);});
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
/* ---------- helpers for the periodic-model explorers ---------- */
var PI=Math.PI,TWO_PI=2*Math.PI;
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a||1;}
/* n·π/den as text, simplified: "0", "π", "−π/2", "5π/12", "2π" */
function pif(n,den){if(n===0)return "0";var g=gcd(n,den),p=n/g,q=den/g,m=Math.abs(p);return (p<0?MINUS:"")+(m===1?"":m)+"π"+(q===1?"":"/"+q);}
/* decimals with "≈" only when the value is not exact */
function approx(v,d){var r=num(v,d);return (Math.abs(+r.replace(MINUS,"-")-v)<1e-9?"= ":"≈ ")+r;}
function piTicks(lo,hi,den){var t=[];for(var k=Math.ceil(lo*den-1e-9);k<=hi*den+1e-9;k++){if(k===0)continue;t.push([k*PI/den,pif(k,den)]);}return t;}
function nb(s){return "<span style='white-space:nowrap'>"+s+"</span>";}
function waveword(n){if(n===0.5)return "half a wave";if(n===1)return "1 full wave";return Number.isInteger(n)?n+" full waves":num(n,2)+" waves";}

var EXPLORERS={
 /* Key idea 1: unit circle and the sine graph (canvas) */
 unitCircle:{aria:"interactive picture: a point on a circle of radius 1 and the sine graph drawn by its height",frame:{canvas:true,height:194},
  sliders:[{id:"x",label:"angle <i>x</i>",min:0,max:24,step:1,value:2,fmt:function(k){return pif(Math.round(k),12);}}],
  fix:function(P,set){set("x",Math.max(0,Math.min(24,Math.round(P.x))));},
  tour:function(){return [{to:{x:0},ms:500},{to:{x:24},ms:7000},{to:{x:2},ms:1500}];},
  draw:function(F,P){var k=P.x,x=k*PI/12,s=Math.sin(x),deg=15*k;
   var cx=62,cy=84,r=46,g0=128,g1=318,gx=function(t){return g0+t/TWO_PI*(g1-g0);},gy=function(v){return cy-r*v;};
   /* circle and its axes */
   F.seg(cx-r-8,cy,cx+r+8,cy,"g-grid");F.seg(cx,cy-r-8,cx,cy+r+8,"g-grid");
   F.circ(cx,cy,r,"g-line");
   /* graph: grid, axes, tick labels */
   for(var j=1;j<=4;j++){F.seg(gx(j*PI/2),cy-r-4,gx(j*PI/2),cy+r+4,"g-grid");F.text(gx(j*PI/2),cy+r+17,pif(j,2),"g-lbl");}
   F.seg(g0,gy(1),g1+4,gy(1),"g-grid");F.seg(g0,gy(-1),g1+4,gy(-1),"g-grid");
   F.seg(g0,cy,g1+10,cy,"g-axis");el("path",{"class":"g-axis",d:"M"+(g1+5)+","+(cy-3)+" L"+(g1+10)+","+cy+" L"+(g1+5)+","+(cy+3),fill:"none"},F.dyn);
   F.seg(g0,cy+r+6,g0,cy-r-12,"g-axis");el("path",{"class":"g-axis",d:"M"+(g0-3)+","+(cy-r-7)+" L"+g0+","+(cy-r-12)+" L"+(g0+3)+","+(cy-r-7),fill:"none"},F.dyn);
   F.text(g0-4,gy(1)+3.3,"1","g-lbl","end");F.text(g0-4,gy(-1)+3.3,MINUS+"1","g-lbl","end");
   F.text(g1+10,cy-6,"x","g-name","end");F.text(g0+6,cy-r-10,"y","g-name","start");
   var d0="",d1="";for(var i=0;i<=120;i++){var t=TWO_PI*i/120;d0+=(i?" L":"M")+gx(t).toFixed(1)+","+gy(Math.sin(t)).toFixed(1);}
   el("path",{"class":"g-curve2",d:d0},F.dyn);
   var n=Math.max(1,Math.round(120*x/TWO_PI));if(k>0){for(i=0;i<=n;i++){t=x*i/n;d1+=(i?" L":"M")+gx(t).toFixed(1)+","+gy(Math.sin(t)).toFixed(1);}el("path",{"class":"g-curve",d:d1},F.dyn);}
   /* the point, its angle and its height */
   var px=cx+r*Math.cos(x),py=cy-r*s;
   if(k>0){var big=x>PI?1:0,ar=13;if(k<24)el("path",{"class":"g-brA",d:"M"+(cx+ar)+","+cy+" A"+ar+","+ar+" 0 "+big+" 0 "+(cx+ar*Math.cos(x)).toFixed(1)+","+(cy-ar*Math.sin(x)).toFixed(1)},F.dyn);
     else F.circ(cx,cy,ar,"g-brA");
     var la=x/2;F.text(cx+24*Math.cos(la),cy-24*Math.sin(la)+4,"x","g-name");}
   F.seg(cx,cy,px,py,"g-line");
   if(Math.abs(s)>1e-9){F.seg(px,cy,px,py,"g-sec");F.seg(gx(x),cy,gx(x),py,"g-sec");}
   F.seg(px,py,gx(x),py,"g-dash");
   F.circ(px,py,3.8,"g-dot");F.circ(gx(x),py,3.8,"g-dot2");
   var exact={0:"0",2:"1/2",6:"1",10:"1/2",12:"0",14:MINUS+"1/2",18:MINUS+"1",22:MINUS+"1/2",24:"0"};
   var sv=exact[k]!=null?"= "+exact[k]+(exact[k].indexOf("/")>0?" = "+num(s,1):""):"≈ "+num(s,3);
   var key={0:"sin 0 = 0",2:"sin(π/6) = 1/2",6:"sin(π/2) = 1",12:"sin π = 0",18:"sin(3π/2) = "+MINUS+"1",24:"sin 2π = 0"}[k];
   var where=Math.abs(s)<1e-9?"The point is level with the centre, so its height is 0.":s>0?"The point is above the centre, so sin "+I("x")+" is positive.":"The point is below the centre, so sin "+I("x")+" is negative.";
   return {box:"x = "+pif(k,12)+" rad = "+deg+"°; sin x "+sv,
    html:"<b>"+I("x")+" = "+pif(k,12)+" rad = "+deg+"°</b>"+(k?" ("+I("x")+" ≈ "+num(x,2)+")":"")+". The height of the point is <b>sin "+I("x")+" "+sv+"</b>.<br>"+where+(key?"<br>Key value: <b>"+key+"</b>.":"")+(k===24?"<br>One full turn: the graph has drawn one period, 2π.":"")};}},

 /* Key idea 2: y = a sin x + d */
 ampMid:{aria:"interactive graph of y = a sin x + d",frame:{xmin:0,xmax:TWO_PI,ymin:-5,ymax:5,xstep:PI/2,xticks:piTicks(0,TWO_PI,2),ystep:1,ylab:1},
  sliders:[{id:"a",min:-3,max:3,step:.5,value:2,dec:1},{id:"d",min:-2,max:2,step:.5,value:1.5,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);set("d",Math.round(P.d*2)/2);},
  tour:function(){return [{to:{a:1,d:0}},{to:{a:3}},{to:{a:-2},ms:1800},{to:{d:1.5}},{to:{a:2,d:1.5}}];},
  draw:function(F,P){var a=P.a,d=P.d,A=Math.abs(a),f=function(x){return a*Math.sin(x)+d;};
   F.path(Math.sin,"g-curve2");
   var dt=d?signed(d):"",eq;
   if(a===0){F.line(0,d,TWO_PI,d,"g-curve");F.label(0.1,d,"y = "+num(d,1),"g-readB",0,-6);
     return {box:"a = 0: y = "+num(d,1)+" is a horizontal line, no wave",html:"<b>"+I("y")+" = "+num(d,1)+"</b>: with "+I("a")+" = 0 there is no wave. The graph is a horizontal line and the amplitude is 0."};}
   eq=(a===1?"":a===-1?MINUS:num(a,1)+" ")+"sin "+I("x")+dt;
   F.line(0,d+A,TWO_PI,d+A,"g-dash");F.line(0,d-A,TWO_PI,d-A,"g-dash");F.line(0,d,TWO_PI,d,"g-run");
   F.path(f,"g-curve");
   F.line(PI/2,d,PI/2,d+a,"g-brB");F.dot(PI/2,d+a,"g-dot2");
   F.label(PI/2,d+a/2,"|a| = "+num(A,1),"g-readB",6,4);
   F.label(TWO_PI,d+A,"max "+num(d+A,1),"g-read",-3,-4,"end");
   F.label(TWO_PI,d-A,"min "+num(d-A,1),"g-read",-3,11,"end");
   F.label(3*PI/2,d,"midline y = "+num(d,1),"g-readB",0,a>0?-5:13,"middle");
   var mx=num(d,1)+" + "+num(A,1)+" = "+num(d+A,1),mn=num(d,1)+" "+MINUS+" "+num(A,1)+" = "+num(d-A,1);
   return {box:"y = "+eq.replace(/<\/?i>/g,"")+": amplitude "+num(A,1)+", midline y = "+num(d,1),
    html:"<b>"+I("y")+" = "+eq+"</b><br>Amplitude "+(a<0?"|"+num(a,1)+"| = ":"")+num(A,1)+", midline "+I("y")+" = "+num(d,1)+(d===0?" (the "+I("x")+"-axis)":"")+".<br>Maximum "+nb(mx)+", minimum "+nb(mn)+", so the range is <b>"+nb("["+num(d-A,1)+", "+num(d+A,1)+"]")+"</b>."+(a<0?"<br>"+I("a")+" is negative, so the wave is flipped: it starts by going <b>down</b> from the midline.":"")};}},

 /* Key idea 3: y = sin(bx) */
 period:{aria:"interactive graph of y = sin(b x) with one period marked",frame:{xmin:0,xmax:4*PI,ymin:-1.5,ymax:1.5,xstep:PI/2,xticks:piTicks(0,4*PI,1),ystep:.5,ylab:1},
  sliders:[{id:"b",min:.25,max:4,step:.25,value:2,dec:2}],
  fix:function(P,set){set("b",Math.max(.25,Math.min(4,Math.round(P.b*4)/4)));},
  tour:function(){return [{to:{b:1}},{to:{b:2}},{to:{b:4},ms:1800},{to:{b:.5},ms:2400},{to:{b:2}}];},
  draw:function(F,P){var b=P.b,m=Math.round(b*4),p=TWO_PI/b,waves=2*b;
   F.path(Math.sin,"g-curve2");F.path(function(x){return Math.sin(b*x);},"g-curve");
   var end=Math.min(p,4*PI);F.line(0,1.25,end,1.25,"g-brB");F.line(0,1.15,0,1.35,"g-brB");
   if(p<=4*PI+1e-9){F.line(p,1.15,p,1.35,"g-brB");F.dot(p,0,"g-dot2");}
   F.label(end/2,1.25,p<=4*PI+1e-9?"p":"p goes on past 4π","g-readB",0,-5,"middle");
   var ps=pif(8,m),bs=b===1?"":num(b,2);
   var eq="sin("+bs+I("x")+")";if(b===1)eq="sin "+I("x");
   var how=b>1?I("b")+" &gt; 1: the wave is squeezed, so the period is shorter than 2π.":b<1?"0 &lt; "+I("b")+" &lt; 1: the wave is stretched, so the period is longer than 2π.":I("b")+" = 1: this is "+I("y")+" = sin "+I("x")+", with period 2π.";
   var calc="2π/"+num(b,2)+(("2π/"+num(b,2))===ps?"":" = "+ps);
   return {box:"y = "+eq.replace(/<\/?i>/g,"")+": period p = "+calc+" ≈ "+num(p,2),
    html:"<b>"+I("y")+" = "+eq+"</b><br>Period "+I("p")+" = 2π/"+I("b")+" = "+nb(calc+" <b>≈ "+num(p,2)+"</b>")+".<br>"+how+"<br>Between 0 and 4π there "+(waves===1||waves===0.5?"is ":"are ")+waveword(waves)+"."+(p>4*PI+1e-9?" The period is longer than the window.":"")};}},

 /* Key idea 4: y = sin(b(x - c)) */
 phase:{aria:"interactive graph of y = sin(b(x - c)) showing the phase shift",frame:{xmin:-PI,xmax:TWO_PI,ymin:-1.5,ymax:1.5,xstep:PI/2,xticks:piTicks(-PI,TWO_PI,2),ystep:.5,ylab:1},
  sliders:[{id:"c",min:-12,max:12,step:1,value:4,fmt:function(k){return pif(Math.round(k),12);}}],
  choice:{id:"b",label:"value of b",options:["b = 1","b = 2"],value:"b = 1"},
  fix:function(P,set){set("c",Math.max(-12,Math.min(12,Math.round(P.c))));},
  tour:function(){return [{to:{c:0}},{to:{c:4}},{to:{c:-3},ms:2000},{to:{c:4},ms:1600}];},
  draw:function(F,P){var k=P.c,c=k*PI/12,b=P.b==="b = 2"?2:1,p=TWO_PI/b,q=b===1?6:3,mk=k+q,xm=c+p/4;
   F.path(function(x){return Math.sin(b*x);},"g-curve2");
   F.path(function(x){return Math.sin(b*(x-c));},"g-curve");
   if(k!==0){F.line(0,1.3,c,1.3,"g-brB");F.line(c,1.2,c,1.4,"g-brB");F.label(c/2,1.3,"c","g-readB",0,-5,"middle");}
   F.line(c,0,c,1.3,"g-dash");
   F.dot(c,0,"g-dot2",4.2);F.dot(xm,1,"g-dot",4.2);F.label(xm,1,"max","g-readA",0,-7,"middle");
   var cs=pif(k,12),inner;
   if(k===0)inner=b===1?I("x"):"2"+I("x");
   else{var br="("+I("x")+(k>0?" "+MINUS+" ":" + ")+pif(Math.abs(k),12)+")";inner=b===1?I("x")+(k>0?" "+MINUS+" ":" + ")+pif(Math.abs(k),12):"2"+br;}
   var eq="sin("+inner+")";if(k===0&&b===1)eq="sin "+I("x");
   var exp=(b===2&&k!==0)?" = sin(2"+I("x")+(k>0?" "+MINUS+" ":" + ")+pif(2*Math.abs(k),12)+")":"";
   var mv=k===0?"no shift":"moved "+pif(Math.abs(k),12)+" ≈ "+num(Math.abs(c),2)+" to the <b>"+(k>0?"right":"left")+"</b>"+(b===2?" (not "+pif(2*Math.abs(k),12)+": factorise first)":"");
   var cross="It crosses the midline going up at "+nb(I("x")+" = "+cs+(k?" ≈ "+num(c,2):""))+".";
   var mxs="Its maximum is a quarter of a period later: "+nb(I("x")+" = "+(k?cs+" + "+pif(q,12)+" = ":"")+pif(mk,12)+(mk?" ≈ "+num(xm,2):""))+".";
   return {box:"c = "+cs+": "+(k===0?"no shift":"moved "+pif(Math.abs(k),12)+(k>0?" right":" left"))+"; maximum at x = "+pif(mk,12),
    html:"<b>"+I("y")+" = "+eq+exp+"</b>: "+mv+".<br>Period "+(b===1?"2π":"π")+". "+cross+"<br>"+mxs};}},

 /* Key idea 5: fit a model to tide data (measured every hour) */
 fitModel:{aria:"interactive graph: fit D(t) = a sin(b(t - c)) + d to measured harbour depths",frame:{xmin:0,xmax:24,ymin:0,ymax:7,xstep:2,xlab:4,ystep:1,ylab:1,xname:"t (h)",yname:"D (m)"},
  sliders:[{id:"a",min:0,max:3,step:.1,value:1,dec:1},{id:"d",min:2,max:5,step:.1,value:3,dec:1},{id:"p",min:8,max:16,step:.5,value:10,dec:1},{id:"c",min:-4,max:6,step:.5,value:1,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*10)/10);set("d",Math.round(P.d*10)/10);set("p",Math.round(P.p*2)/2);set("c",Math.round(P.c*2)/2);},
  tour:function(){return [{to:{a:1,d:3,p:10,c:1},ms:600},{to:{a:2.1,d:3.5},ms:1800},{to:{p:12},ms:1600},{to:{c:-1},ms:1600}];},
  data:[4.60,5.24,5.60,5.38,4.50,3.58,2.39,1.72,1.40,1.75,2.41,3.43,4.60,5.29,5.60,5.36,4.48,3.56,2.48,1.63,1.40,1.74,2.41,3.57,4.49],
  draw:function(F,P){var a=P.a,d=P.d,p=P.p,c=P.c,b=TWO_PI/p,f=function(t){return a*Math.sin(b*(t-c))+d;},D=EXPLORERS.fitModel.data;
   F.line(0,d+a,24,d+a,"g-dash");F.line(0,d-a,24,d-a,"g-dash");F.line(0,d,24,d,"g-run");
   if(a>0)F.path(f,"g-curve");else F.line(0,d,24,d,"g-curve");
   var gap=0,gt=0,above=0,below=0;
   D.forEach(function(v,t){F.dot(t,v,"g-dot2",3);var e=Math.abs(f(t)-v);if(e>gap+1e-9){gap=e;gt=t;}if(v>d+a+.05)above++;if(v<d-a-.05)below++;});
   var ex=(p%2===0),bs=ex?pif(2,p):num(b,3),bt=ex?"2π/"+num(p,1)+" = "+pif(2,p):"2π/"+num(p,1)+" ≈ "+num(b,3);
   var br=c===0?I("t"):"("+I("t")+(c>0?" "+MINUS+" ":" + ")+num(Math.abs(c),1)+")";
   var eq=a===0?num(d,1):(a===1?"":num(a,1)+" ")+"sin("+bs+(c===0?" ":" ")+br+") + "+num(d,1);
   var ok=function(v){return v?"<span class='okc'>✓</span>":"<span class='noc'>✗</span>";};
   var mA=Math.abs(a-2.1)<1e-9,mD=Math.abs(d-3.5)<1e-9,mP=p===12,mC=c===-1;
   var hint=[];if(above)hint.push(above+" data point"+(above>1?"s lie":" lies")+" above the maximum line");if(below)hint.push(below+" data point"+(below>1?"s lie":" lies")+" below the minimum line");
   var fit=mA&&mD&&mP&&mC;
   return {box:"D(t) = "+eq.replace(/<\/?i>/g,"").replace(/<[^>]+>/g,"")+"; gap "+num(gap,2)+" m",
    html:"<b>"+I("D")+"("+I("t")+") = "+eq+"</b>"+(a===0?": with "+I("a")+" = 0 this is a straight line, not a wave.":"")+"<br>"+I("b")+" = 2π/"+I("p")+" = "+nb(bt)+". Maximum "+num(d+a,1)+" m, minimum "+num(d-a,1)+" m.<br>Matches the data: "+I("a")+" "+ok(mA)+", "+I("d")+" "+ok(mD)+", "+I("p")+" "+ok(mP)+", "+I("c")+" "+ok(mC)+". Largest gap to a data point: "+num(gap,2)+" m at "+I("t")+" = "+gt+" h."+(hint.length?"<br>"+hint.join("; ")+".":"")+(fit?"<br><b class='okc'>This is the model from the example.</b>":"")};}},

 /* Key idea 6: day length, time above a level k */
 levelK:{aria:"interactive graph of the day length L(t) with a level k and the days above it shaded",frame:{xmin:0,xmax:365,ymin:4,ymax:20,xstep:30,xlab:60,ystep:2,ylab:2,xname:"day t",yname:"hours"},
  sliders:[{id:"k",label:"level <i>k</i>",min:5,max:20,step:.5,value:16,dec:1},{id:"t",label:"day <i>t</i>",min:1,max:365,step:1,value:172,dec:0}],
  fix:function(P,set){set("k",Math.round(P.k*2)/2);set("t",Math.max(1,Math.min(365,Math.round(P.t))));},
  tour:function(){return [{to:{k:16,t:1},ms:600},{to:{t:365},ms:5000},{to:{k:18.5},ms:1400},{to:{k:12.5},ms:1600},{to:{k:16,t:172},ms:1400}];},
  draw:function(F,P){var A=6,Dm=12.5,w=TWO_PI/365,k=P.k,t=P.t,L=function(x){return A*Math.sin(w*(x-80))+Dm;};
   var mx=Dm+A,mn=Dm-A,tmax=80+365/4,tmin=80+3*365/4,html,box,t1=null,t2=null;
   if(k>mn&&k<mx){var th=Math.asin((k-Dm)/A);t1=80+th/w;t2=80+(PI-th)/w;}
   if(t1!=null){var dd="M"+F.sx(t1).toFixed(1)+","+F.sy(k).toFixed(1);for(var i=0;i<=120;i++){var x=t1+(t2-t1)*i/120;dd+=" L"+F.sx(x).toFixed(1)+","+F.sy(L(x)).toFixed(1);}dd+=" Z";el("path",{"class":"g-shadeA",d:dd},F.dyn);}
   else if(k<mn){el("path",{"class":"g-shadeA",d:"M"+F.sx(0)+","+F.sy(k)+" "+(function(){var s="";for(var i=0;i<=120;i++){var x=365*i/120;s+=" L"+F.sx(x).toFixed(1)+","+F.sy(L(x)).toFixed(1);}return s;})()+" L"+F.sx(365)+","+F.sy(k)+" Z"},F.dyn);}
   F.line(0,k,365,k,"g-sec");F.label(4,k,"L = "+num(k,1),"g-readB",0,k>16?13:-5);
   F.path(L,"g-curve");
   var Lt=L(t);F.line(t,4,t,Lt,"g-cursor");F.dot(t,Lt,"g-dot2",4.4);
   if(t1!=null){F.dot(t1,k,"g-dot",3.6);F.dot(t2,k,"g-dot",3.6);}
   var r1=t1!=null?Math.round(t1*10)/10:0,r2=t2!=null?Math.round(t2*10)/10:0,days=Math.round((r2-r1)*10)/10;
   var ks=num(k,1);
   if(t1!=null){
     html=nb("<b>"+I("L")+"("+I("t")+") = "+ks+"</b>")+" at "+nb(I("t")+" "+approx(t1,1))+" (going up) and "+nb(I("t")+" "+approx(t2,1))+" (going down).<br>More than "+ks+" h of daylight for "+nb(num(r2,1)+" "+MINUS+" "+num(r1,1)+" = <b>"+num(days,1)+" days</b>")+(Math.abs(k-Dm)<1e-9?", half the year (this is the midline).":", about "+Math.round(days)+" days.");
     box="L = "+ks+" at t "+approx(t1,1)+" and "+num(r2,1)+": "+num(days,1)+" days";}
   else if(Math.abs(k-mx)<1e-9){html="<b>"+I("L")+"("+I("t")+") = "+ks+"</b> only at the maximum, "+nb(I("t")+" = 171.25")+": one solution in each period. The day is never longer than "+ks+" h.";box="L = "+ks+" only at the maximum, day 171.25";}
   else if(Math.abs(k-mn)<1e-9){html="<b>"+I("L")+"("+I("t")+") = "+ks+"</b> only at the minimum, "+nb(I("t")+" = 353.75")+": one solution in each period. Every other day is longer than "+ks+" h.";box="L = "+ks+" only at the minimum, day 353.75";}
   else if(k>mx){html="The day is never "+ks+" h long: the maximum is "+num(mx,1)+" h, so "+nb(I("L")+"("+I("t")+") = "+ks)+" has no solution.";box="k = "+ks+" is above the maximum: no solution";}
   else{html="Every day is longer than "+ks+" h: the minimum is "+num(mn,1)+" h, so "+nb(I("L")+"("+I("t")+") = "+ks)+" has no solution.";box="k = "+ks+" is below the minimum: every day is longer";}
   var cmp=Math.abs(Lt-k)<1e-9?"the same as "+I("k"):Math.abs(Lt-k)<0.005?"the same as "+ks+" h to 2 decimal places":Lt>k?"more than "+ks+" h":"less than "+ks+" h";
   html+="<br>Day "+t+": "+nb(I("L")+" "+approx(Lt,2)+" h")+", "+cmp+".";
   return {box:box,html:html};}}
};

/* ---------- static figures for problems and solutions ---------- */
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_f7" */
  var mark='[data-s67="s6_m3_f7"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
