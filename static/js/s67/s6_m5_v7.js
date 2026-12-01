/* s6_m5_v7: the graphs of S6_M5_V7, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
    function step(ts){if(t0==null)t0=ts;var k=keys[seg],dur=k.ms||1400,u=Math.min(1,(ts-t0)/dur),e=k.lin?u:(u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2);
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
/* ---------- V7 helpers ---------- */
function rnd(v,d){var p=Math.pow(10,d),r=(v<0?-1:1)*Math.round(Math.abs(v)*p+1e-7)/p;return r===0?0:r;}
function nf(v,d){if(d==null)d=2;if(!isFinite(v))return "?";return String(rnd(v,d)).replace("-",MINUS);}
function isEx(v,d){return Math.abs(v-rnd(v,d))<1e-9;}
function eqs(v,d){return (isEx(v,d)?"= ":"≈ ")+nf(v,d);}
function par(v,d){return v<0?"("+nf(v,d)+")":nf(v,d);}
function pt(x,y,d){return "("+nf(x,d==null?2:d)+", "+nf(y,d==null?2:d)+")";}
function clamp(v,a,b){return Math.max(a,Math.min(b,v));}
/* length √(n) written exactly when n is a perfect square, otherwise with ≈ */
function rootTxt(n,d){n=rnd(n,4);var r=Math.sqrt(n);if(isEx(r,4))return "√"+nf(n,4)+" = "+nf(r,4);return "√"+nf(n,4)+" ≈ "+nf(r,d==null?2:d);}
/* an arrow from (x1,y1) to (x2,y2) in graph units */
function arrow(F,x1,y1,x2,y2,cls,head){var X1=F.sx(x1),Y1=F.sy(y1),X2=F.sx(x2),Y2=F.sy(y2),dx=X2-X1,dy=Y2-Y1,L=Math.sqrt(dx*dx+dy*dy);
  if(L<1)return;var ux=dx/L,uy=dy/L,a=8,w=3.6,bx=X2-ux*a,by=Y2-uy*a;
  el("line",{"class":cls,x1:X1,y1:Y1,x2:bx,y2:by},F.dyn);
  el("path",{"class":head,d:"M"+X2.toFixed(1)+","+Y2.toFixed(1)+" L"+(bx-uy*w).toFixed(1)+","+(by+ux*w).toFixed(1)+" L"+(bx+uy*w).toFixed(1)+","+(by-ux*w).toFixed(1)+" Z"},F.dyn);}
function ring(F,x,y,cls,r){if(x<F.o.xmin-.01||x>F.o.xmax+.01||y<F.o.ymin-.01||y>F.o.ymax+.01)return;el("circle",{"class":cls||"g-open",cx:F.sx(x),cy:F.sy(y),r:r||3.4},F.top);}

/* ---------- the explorers ---------- */
var EXPLORERS={
 /* Key idea 1: position at time t, r(t) = (1, 1) + t(3, 2) */
 boatPos:{aria:"interactive graph: the position of a boat r(t) = (1, 1) + t(3, 2) at time t",frame:{xmin:-1,xmax:10,ymin:-1,ymax:7,xlab:1,ylab:1,xname:"x (km)",yname:"y (km)"},
  sliders:[{id:"t",min:0,max:2.5,step:.1,value:.5,dec:1}],
  fix:function(P,set){set("t",clamp(rnd(P.t,1),0,2.5));},
  tour:function(){return [{to:{t:0},ms:1},{to:{t:2.5},ms:10000,lin:true}];},
  draw:function(F,P){var t=P.t,x=rnd(1+3*t,2),y=rnd(1+2*t,2),html,box;
   F.line(1,1,1+3*2.9,1+2*2.9,"g-dash");
   arrow(F,1,1,4,3,"g-vecB","g-arrB");F.label(2.4,2.1,"v","g-readB",-4,-6,"end");
   for(var k=0.5;k<=t+1e-9;k+=0.5){var px=1+3*k,py=1+2*k;ring(F,px,py,"g-open",3.4);F.label(px,py,nf(k,1)+" h","g-lbl",7,11);}
   F.dot(1,1,"g-dot",3.2);F.label(1,1,"r₀","g-read",-6,14,"end");
   F.dot(x,y,"g-dot2",5);
   if(t===0){html="At the start, "+I("t")+" = 0: "+I("r")+" = "+I("r")+"₀ = <b>(1, 1)</b>. The boat is at (1, 1) km.";box="t = 0 h: at the start, r = r₀ = (1, 1)";}
   else{html="After "+nf(t,1)+" h: "+I("r")+" = (1, 1) + "+nf(t,1)+"·(3, 2) = (1 + "+nf(3*t,1)+", 1 + "+nf(2*t,1)+") = <b>"+pt(x,y,2)+"</b>.<br>The boat is at "+pt(x,y,2)+" km.";
     if(isEx(2*t,0))html+=" This is a half-hour mark: in each half hour the boat moves by ½"+I("v")+" = (1.5, 1).";
     box="t = "+nf(t,1)+" h: r = "+pt(x,y,2);}
   return {box:box,html:html};}},

 /* Key idea 2: speed and the angle with the x-axis */
 speedDir:{aria:"interactive graph: a velocity vector, its speed and its angle with the x-axis",frame:{xmin:-6,xmax:6,ymin:-6,ymax:6,xlab:1,ylab:1},
  sliders:[{id:"v1",label:I("v")+"₁",min:-5,max:5,step:1,value:4,dec:0},{id:"v2",label:I("v")+"₂",min:-5,max:5,step:1,value:3,dec:0}],
  fix:function(P,set){set("v1",clamp(Math.round(P.v1),-5,5));set("v2",clamp(Math.round(P.v2),-5,5));},
  tour:function(){return [{to:{v1:4,v2:3},ms:500},{to:{v1:0,v2:5},ms:1400},{to:{v1:-4,v2:3},ms:1400},{to:{v1:-5,v2:0},ms:1400},{to:{v1:-3,v2:-4},ms:1400},{to:{v1:4,v2:-3},ms:1400},{to:{v1:4,v2:3},ms:1400}];},
  draw:function(F,P){var a=P.v1,b=P.v2,n=a*a+b*b,html,box,sp;
   if(n===0){F.dot(0,0,"g-dot2",4.5);
     return {box:"v = (0, 0): at rest, speed 0",html:I("v")+" = (0, 0): the object is <b>at rest</b>. Its speed is 0 km/h, and it has no direction."};}
   if(a!==0)F.line(0,0,a,0,"g-dash");
   if(b!==0)F.line(a,0,a,b,"g-dash");
   if(a!==0)F.label(a/2,0,"v₁ = "+nf(a,0),"g-lbl",0,b>=0?23:-5,"middle");
   if(b!==0)F.label(a,b/2,"v₂ = "+nf(b,0),"g-lbl",a>=0?5:-5,3,a>=0?"start":"end");
   arrow(F,0,0,a,b,"g-vecA","g-arrA");
   var th=Math.atan2(b,a),deg=th*180/Math.PI,R=20,cx=F.sx(0),cy=F.sy(0);
   if(Math.abs(th)>1e-9){var ex=cx+R*Math.cos(th),ey=cy-R*Math.sin(th),large=Math.abs(th)>Math.PI?1:0,sw=th>0?0:1;
     el("path",{"class":"g-sec",d:"M"+(cx+R)+","+cy+" A"+R+","+R+" 0 "+large+" "+sw+" "+ex.toFixed(1)+","+ey.toFixed(1)},F.top);}
   sp=Math.sqrt(n);
   var spTxt="speed = |"+I("v")+"| = √("+par(a,0)+"² + "+par(b,0)+"²) = "+rootTxt(n,2)+" km/h";
   var A=Math.abs(deg),side=b>0?"above":"below",ang;
   if(b===0)ang=a>0?I("v")+" points along the positive "+I("x")+"-axis: the angle with the "+I("x")+"-axis is 0°.":I("v")+" points along the negative "+I("x")+"-axis, to the left: the angle with the positive "+I("x")+"-axis is 180°.";
   else if(a===0)ang=I("v")+" points straight "+(b>0?"up":"down")+": the angle with the positive "+I("x")+"-axis is 90° ("+side+").";
   else{var c=Math.atan(b/a)*180/Math.PI,cr=rnd(c,1);
     ang="tan⁻¹("+par(b,0)+"/"+par(a,0)+") "+eqs(c,1)+"°. ";
     if(a>0)ang+=I("v")+" points to the right, so the angle with the positive "+I("x")+"-axis is <b>"+nf(Math.abs(cr),1)+"°</b> ("+side+" it).";
     else ang+="But "+I("v")+" points to the left, so the angle with the positive "+I("x")+"-axis is 180° minus the size of that angle: 180° "+MINUS+" "+nf(Math.abs(cr),1)+"° = <b>"+nf(180-Math.abs(cr),1)+"°</b> ("+side+" it).";
     A=a>0?Math.abs(cr):180-Math.abs(cr);}
   html="<b>"+spTxt+"</b>.<br>"+ang;
   box="|v| = √("+par(a,0)+"² + "+par(b,0)+"²) "+(isEx(sp,4)?"= "+nf(sp,4):"≈ "+nf(sp,2))+" km/h";
   return {box:box,html:html};}},

 /* Key idea 3: the path r(t) = (−4, −1) + t(2, 1), x − 2y = −2 */
 pathTime:{aria:"interactive graph: an object on the path r(t) = (-4, -1) + t(2, 1), with the times when it crosses the axes",frame:{xmin:-6,xmax:5,ymin:-2,ymax:4,xlab:1,ylab:1},
  sliders:[{id:"t",min:-0.5,max:4,step:.1,value:0,dec:1}],
  fix:function(P,set){set("t",clamp(rnd(P.t,1),-0.5,4));},
  tour:function(){return [{to:{t:-0.5},ms:1},{to:{t:4},ms:9000,lin:true}];},
  draw:function(F,P){var t=P.t,x=rnd(-4+2*t,2),y=rnd(-1+t,2),html,box,where="";
   F.line(-4-2*1.5,-1-1.5,-4,-1,"g-dash");
   F.line(-4,-1,-4+2*5,-1+5,"g-curve");
   ring(F,-2,0,"g-open",3.6);F.label(-2,0,"t = 1","g-lbl",-5,-7,"end");
   ring(F,0,1,"g-open",3.6);F.label(0,1,"t = 2","g-lbl",6,-7);
   F.dot(-4,-1,"g-dot",3.2);F.label(-4,-1,"start, t = 0","g-lbl",6,12);
   F.label(4.8,1.9,"x − 2y = −2","g-readA",0,0,"end");
   F.dot(x,y,"g-dot2",5);
   var co=I("x")+" = "+MINUS+"4 + 2·"+par(t,1)+" = "+nf(x,2)+", "+I("y")+" = "+MINUS+"1 + "+par(t,1)+" = "+nf(y,2);
   if(y===0)where=" <b>On the "+I("x")+"-axis</b> (here "+I("y")+" = 0).";
   else if(x===0)where=" <b>On the "+I("y")+"-axis</b> (here "+I("x")+" = 0).";
   html=I("t")+" = "+nf(t,1)+": "+co+". The object is at <b>"+pt(x,y,2)+"</b>."+where+"<br>Check with the path: "+nf(x,2)+" "+MINUS+" 2·"+par(y,2)+" = "+nf(rnd(x-2*y,2),2)+" ✓";
   if(t<0)html+="<br><b class='noc'>"+I("t")+" = "+nf(t,1)+" is before the start</b>: the object was not there yet. Only "+I("t")+" ≥ 0 makes sense.";
   box="t = "+nf(t,1)+": (x, y) = "+pt(x,y,2)+(y===0?", on the x-axis":x===0?", on the y-axis":t<0?", before the start":"");
   return {box:box,html:html};}},

 /* Key idea 4: collision or crossing paths. A(t) = (0, 1) + t(2, 1) */
 twoShips:{aria:"interactive graph: two ships A and B at the same time t, with the crossing point of their paths",frame:{xmin:-1,xmax:9,ymin:-3,ymax:8,xlab:1,ylab:1,xname:"x (km)",yname:"y (km)"},
  sliders:[{id:"t",min:0,max:4,step:.1,value:0,dec:1}],
  choice:{id:"ship",label:"ship B",options:["example ships","ships that collide"],value:"example ships"},
  fix:function(P,set){set("t",clamp(rnd(P.t,1),0,4));},
  tour:function(){return [{to:{t:0},ms:1},{to:{t:4},ms:12000,lin:true}];},
  draw:function(F,P){var t=P.t,col=P.ship==="ships that collide",w2=col?2.5:2;
   var ax=rnd(2*t,2),ay=rnd(1+t,2),bx=rnd(6-t,2),by=rnd(-2+w2*t,2),dx=rnd(bx-ax,2),dy=rnd(by-ay,2),n=rnd(dx*dx+dy*dy,4);
   F.line(0,1,8.6,1+4.3,"g-dash");F.line(6,-2,6-4.2,-2+w2*4.2,"g-dash");
   var cx=col?4:3.6,cy=col?3:2.8;ring(F,cx,cy,"g-open",4);
   F.label(cx,cy,pt(cx,cy,1),"g-lbl",7,-6);
   F.dot(0,1,"g-dot",2.6);F.dot(6,-2,"g-dot2",2.6);
   if(n>0)F.line(ax,ay,bx,by,"g-run");
   F.dot(ax,ay,"g-dot",5);F.dot(bx,by,"g-dot2",5);
   F.label(ax,ay,"A","g-readA",5,-8);F.label(bx,by,"B","g-readB",7,4);
   var head=I("t")+" = "+nf(t,1)+" h: A = "+pt(ax,ay,2)+", B = "+pt(bx,by,2)+".",html,box;
   var dist="Distance AB = √("+par(dx,2)+"² + "+par(dy,2)+"²) = "+rootTxt(n,2)+" km.";
   if(col&&t===2){html=head+"<br><b class='okc'>A = B = (4, 3): the same place at the same time, so the ships collide.</b> The distance is 0 km.";box="t = 2 h: A = B = (4, 3), collision";}
   else if(!col&&t===1.8){html=head+"<br><b>A is at the crossing point (3.6, 2.8)</b>, but B reaches it only at "+I("t")+" = 2.4 h. "+dist;box="t = 1.8 h: A at the crossing, B not there yet";}
   else if(!col&&t===2.4){html=head+"<br><b>B is at the crossing point (3.6, 2.8)</b>, but A passed it at "+I("t")+" = 1.8 h. "+dist+" <b class='noc'>No collision.</b>";box="t = 2.4 h: B at the crossing, A has passed it";}
   else{html=head+"<br>"+dist+(col?" B now moves with (−1, 2.5): both ships reach (4, 3) at "+I("t")+" = 2 h.":" The paths cross at (3.6, 2.8), but A is there at "+I("t")+" = 1.8 h and B at "+I("t")+" = 2.4 h.");
     box="t = "+nf(t,1)+" h: AB "+(isEx(Math.sqrt(n),2)?"= ":"≈ ")+nf(Math.sqrt(n),2)+" km";}
   return {box:box,html:html};}},

 /* Key idea 5: closest approach, d(t)² = 10t² − 42t + 45 */
 closest:{aria:"interactive graph: the distance d(t) between the ships of Key idea 4, smallest at t = 2.1 h",frame:{xmin:0,xmax:4,ymin:0,ymax:8,xlab:1,ylab:1,xstep:.5,xname:"t (h)",yname:"d (km)"},
  sliders:[{id:"t",min:0,max:4,step:.1,value:1,dec:1}],
  fix:function(P,set){set("t",clamp(rnd(P.t,1),0,4));},
  tour:function(){return [{to:{t:0},ms:1},{to:{t:4},ms:10000,lin:true}];},
  draw:function(F,P){var t=P.t,f=function(u){return Math.sqrt(10*u*u-42*u+45);};
   F.path(f,"g-curve");
   F.line(2.1,0,2.1,f(2.1),"g-dash");ring(F,2.1,f(2.1),"g-open",3.6);F.label(2.1,f(2.1),"closest: t = 2.1","g-lbl",8,14);
   var a=rnd(10*t*t,2),b=rnd(42*t,2),d2=rnd(a-b+45,2),d=Math.sqrt(d2),html,box;
   F.line(t,0,t,d,"g-cursor");F.dot(t,d,"g-dot2",4.6);
   var calc=I("d")+"² = 10·"+par(t,1)+"² "+MINUS+" 42·"+par(t,1)+" + 45 = "+nf(a,2)+" "+MINUS+" "+nf(b,2)+" + 45 = <b>"+nf(d2,2)+"</b>";
   var dd=I("d")+" = "+rootTxt(d2,2)+" km";
   if(t===2.1){html=calc+", so <b>"+dd+"</b>.<br><b class='okc'>This is the smallest distance</b>: "+I("t")+" = 2.1 h is the vertex of the parabola, "+I("t")+" = 42/20. The ships are closest after 2 h 6 min, about 950 m apart.";box="t = 2.1 h: closest, d² = 0.9, d ≈ 0.95 km";}
   else{html=calc+", so "+dd+".<br>"+(t===0?"At the start the ships are "+rootTxt(45,2)+" km apart. ":"")+(t<2.1?"The distance is getting smaller.":"The ships are moving apart: the distance is getting larger.");
     box="t = "+nf(t,1)+" h: d² = "+nf(d2,2)+", d "+(isEx(d,2)?"= ":"≈ ")+nf(d,2)+" km";}
   return {box:box,html:html};}}
};

var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_v7" */
  var mark='[data-s67="s6_m5_v7"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
