/* s6_m5_v5: the graphs of S6_M5_V5, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- V5 helpers ---------- */
var ASP=294/190; /* plot width / height in SVG units: equal scales on both axes, so right angles look right */
function fr(ymin,ymax,xc,o){var hx=(ymax-ymin)*ASP/2;return Object.assign({xmin:xc-hx,xmax:xc+hx,ymin:ymin,ymax:ymax,xlab:1,ylab:1},o||{});}
function n2(v){return num(v,2);}
function br(v){return v<0?"("+n2(v)+")":n2(v);}
function vv(x,y){return "("+n2(x)+", "+n2(y)+")";}
function rt(n){var r=Math.round(Math.sqrt(n));return r*r===n?String(r):"√"+n;}
function isq(n){var r=Math.round(Math.sqrt(n));return r*r===n;}
function deg(t){var r=Math.round(t*10)/10;return (Math.abs(t-r)<1e-7?"= ":"≈ ")+num(r,1)+"°";}
function dec3(c){var r=Math.round(c*1000)/1000;return (Math.abs(c-r)<1e-9?"= ":"≈ ")+num(r,3);}
function inF(F,x,y){var o=F.o;return x>=o.xmin&&x<=o.xmax&&y>=o.ymin&&y<=o.ymax;}
/* a x + b y = c as text; it=true gives italic html */
function leq(a,b,c,it){var X=it?I("x"):"x",Y=it?I("y"):"y",s="";
  function co(k,v){var m=Math.abs(k);return (m===1?"":n2(m))+v;}
  if(a!==0)s=(a<0?MINUS:"")+co(a,X);
  if(b!==0)s+=(s?(b<0?" "+MINUS+" ":" + "):(b<0?MINUS:""))+co(b,Y);
  return s+" = "+n2(c);}
function arrow(F,x1,y1,x2,y2,cls,hcls){var X1=F.sx(x1),Y1=F.sy(y1),X2=F.sx(x2),Y2=F.sy(y2),dx=X2-X1,dy=Y2-Y1,L=Math.sqrt(dx*dx+dy*dy);
  if(L<1e-6)return;var ux=dx/L,uy=dy/L,hs=Math.min(8,L*.6),bx=X2-ux*hs,by=Y2-uy*hs;
  el("line",{"class":cls,x1:X1.toFixed(1),y1:Y1.toFixed(1),x2:(bx+ux).toFixed(1),y2:(by+uy).toFixed(1)},F.dyn);
  el("path",{"class":hcls,d:"M"+X2.toFixed(1)+","+Y2.toFixed(1)+" L"+(bx-uy*4).toFixed(1)+","+(by+ux*4).toFixed(1)+" L"+(bx+uy*4).toFixed(1)+","+(by-ux*4).toFixed(1)+" Z"},F.dyn);}
/* arc at (x,y) from math angle p1 to p2 (degrees, counterclockwise, p2>p1), radius r px */
function arc(F,x,y,p1,p2,r,cls){var cx=F.sx(x),cy=F.sy(y),a1=p1*Math.PI/180,a2=p2*Math.PI/180;
  var d="M"+(cx+r*Math.cos(a1)).toFixed(1)+","+(cy-r*Math.sin(a1)).toFixed(1)+" A"+r+","+r+" 0 "+((p2-p1)>180?1:0)+" 0 "+(cx+r*Math.cos(a2)).toFixed(1)+","+(cy-r*Math.sin(a2)).toFixed(1);
  el("path",{"class":cls,d:d},F.dyn);}
function arcLbl(F,x,y,p1,p2,r,t,cls){var m=(p1+p2)/2*Math.PI/180;var X=F.sx(x)+r*Math.cos(m),Y=F.sy(y)-r*Math.sin(m)+4;
  el("text",{"class":(cls||"g-txt")+" g-halo",x:X.toFixed(1),y:Y.toFixed(1),"text-anchor":"middle"},F.top,t);}
/* right-angle mark at (x,y) between math directions d1 and d2 */
function rmark(F,x,y,d1,d2){var X=F.sx(x),Y=F.sy(y),l1=Math.sqrt(d1[0]*d1[0]+d1[1]*d1[1]),l2=Math.sqrt(d2[0]*d2[0]+d2[1]*d2[1]);if(!l1||!l2)return;
  var a=[d1[0]/l1*8,-d1[1]/l1*8],b=[d2[0]/l2*8,-d2[1]/l2*8];
  el("path",{"class":"g-line",d:"M"+(X+a[0]).toFixed(1)+","+(Y+a[1]).toFixed(1)+" L"+(X+a[0]+b[0]).toFixed(1)+","+(Y+a[1]+b[1]).toFixed(1)+" L"+(X+b[0]).toFixed(1)+","+(Y+b[1]).toFixed(1)},F.dyn);}
function ang(x,y){var t=Math.atan2(y,x)*180/Math.PI;return t<0?t+360:t;}
/* the counterclockwise arc from direction a to direction b (both from the same point) that is at most 180° */
function shortArc(F,x,y,a,b,r,cls){var d=(b-a+360)%360;if(d<=180)arc(F,x,y,a,a+d,r,cls);else arc(F,x,y,b,b+360-d,r,cls);return d<=180?[a,a+d]:[b,b+360-d];}
/* whole line a x + b y = c across the frame */
function wline(F,a,b,c,cls){var o=F.o;if(b!==0){F.line(o.xmin-1,(c-a*(o.xmin-1))/b,o.xmax+1,(c-a*(o.xmax+1))/b,cls);}else if(a!==0){F.line(c/a,o.ymin-1,c/a,o.ymax+1,cls);}}
function snap(P,set,k,st){set(k,Math.round(P[k]/st)*st);}
var U="<i>u</i>",Vv="<i>v</i>";

var EXPLORERS={
 /* Key idea 1: the scalar product and its sign */
 dotSign:{aria:"interactive graph: the scalar product of u = (3, 1) and a vector v you choose",frame:fr(-3,3,0),
  sliders:[{id:"v1",label:"<i>v</i>₁",min:-3,max:3,step:.5,value:1,dec:1},{id:"v2",label:"<i>v</i>₂",min:-3,max:3,step:.5,value:2,dec:1}],
  fix:function(P,set){snap(P,set,"v1",.5);snap(P,set,"v2",.5);},
  tour:function(){return [{to:{v1:2,v2:2}},{to:{v1:-1,v2:3}},{to:{v1:-1,v2:3},ms:900},{to:{v1:-2.5,v2:1}},{to:{v1:-3,v2:-1}},{to:{v1:-3,v2:-1},ms:900},{to:{v1:1,v2:2}}];},
  draw:function(F,P){var a=P.v1,b=P.v2,S=3*a+1*b,cr=3*b-1*a;
   F.line(-6,-2,6,2,"g-dash");
   arrow(F,0,0,3,1,"g-vecA","g-arrA");F.label(3,1,"u","g-readA",4,-6);
   var line="u·v = 3·"+br(a)+" + 1·"+br(b)+" = "+n2(S);
   var html="<b>"+U+"·"+Vv+" = 3·"+br(a)+" + 1·"+br(b)+" = "+n2(S)+"</b><br>";
   if(a===0&&b===0){F.dot(0,0,"g-dot2");return {box:line+"; no angle",html:html+Vv+" is the zero vector: the scalar product is 0, but there is no angle."};}
   arrow(F,0,0,a,b,"g-vecB","g-arrB");F.label(a,b,"v","g-readB",a>=0?5:-12,b>=0?-5:12);
   var t=Math.acos(Math.max(-1,Math.min(1,S/Math.sqrt(10*(a*a+b*b)))))*180/Math.PI;
   if(cr!==0){var pa=shortArc(F,0,0,ang(3,1),ang(a,b),20,"g-sec");if(S===0)rmark(F,0,0,[3,1],[a,b]);else arcLbl(F,0,0,pa[0],pa[1],32,"θ","g-readB");}
   if(cr===0&&S>0)return {box:line+"; angle 0°",html:html+"Positive, and "+Vv+" points the same way as "+U+": the angle between them is 0°."};
   if(cr===0&&S<0)return {box:line+"; angle 180°",html:html+"Negative, and "+Vv+" points the opposite way to "+U+": the angle between them is 180°."};
   if(S===0)return {box:line+"; perpendicular",html:html+"<span class='okc'><b>0: "+U+" and "+Vv+" are perpendicular</b></span> (the angle is 90°)."};
   if(S>0)return {box:line+"; acute",html:html+"Positive: the angle between "+U+" and "+Vv+" is <b>acute</b> (θ "+deg(t)+")."};
   return {box:line+"; obtuse",html:html+"Negative: the angle between "+U+" and "+Vv+" is <b>obtuse</b> (θ "+deg(t)+")."};}},

 /* Key idea 2: the normal vector of a line */
 normalLine:{aria:"interactive graph: the line through A(1, 2) with normal vector n = (a, b), and a point P on it",frame:fr(-2,6,1),
  sliders:[{id:"a",min:-3,max:3,step:1,value:2,dec:0},{id:"b",min:-3,max:3,step:1,value:1,dec:0},{id:"s",min:-2,max:2,step:.25,value:1,dec:2}],
  fix:function(P,set){snap(P,set,"a",1);snap(P,set,"b",1);snap(P,set,"s",.25);},
  tour:function(){return [{to:{a:2,b:1,s:1}},{to:{s:-1.5},ms:1800},{to:{s:1.5},ms:1800},{to:{a:1,b:-2}},{to:{s:-1},ms:1600},{to:{a:0,b:1}},{to:{a:2,b:1,s:1}}];},
  draw:function(F,P){var a=P.a,b=P.b,s=P.s,c=a*1+b*2;
   F.dot(1,2,"g-dot");F.label(1,2,"A","g-read",-12,-6);
   if(a===0&&b===0)return {box:"n = (0, 0): choose a or b not 0",html:"<b>"+I("n")+" = (0, 0)</b> cannot be a normal vector: it has no direction. Choose "+I("a")+" or "+I("b")+" not 0."};
   wline(F,a,b,c,"g-curve");
   arrow(F,1,2,1+a,2+b,"g-vecB","g-arrB");F.label(1+a,2+b,"n","g-readB",5,-4);
   var px=1-s*b,py=2+s*a,apx=-s*b,apy=s*a;
   var eq=leq(a,b,c,true),eqb=leq(a,b,c,false);
   var extra=b===0?" (a vertical line: "+I("x")+" = 1)":a===0?" (a horizontal line: "+I("y")+" = 2)":"";
   var t1=a===0?"":n2(a)+"("+I("x")+" "+MINUS+" 1)",t2=b===0?"":(t1?(b<0?" "+MINUS+" ":" + ")+n2(Math.abs(b)):n2(b))+"("+I("y")+" "+MINUS+" 2)";
   var html="<b>"+I("n")+" = ("+n2(a)+", "+n2(b)+")</b>. Line through A: "+t1+t2+" = 0, that is <b>"+eq+"</b>"+extra+".<br>";
   if(s===0){return {box:eqb+"; P = A",html:html+"P = A, so AP is the zero vector. Move "+I("s")+" to move P along the line."};}
   arrow(F,1,2,px,py,"g-vecG","g-arrG");rmark(F,1,2,[a,b],[apx,apy]);
   var off=inF(F,px,py)?"":" (off the visible graph)";
   if(!off){F.dot(px,py,"g-dot2");F.label(px,py,"P","g-readB",6,12);}
   var p1=a*apx,p2=b*apy;
   return {box:"n·AP = "+br(a)+"·"+br(apx)+" + "+br(b)+"·"+br(apy)+" = 0",
    html:html+"P = "+vv(px,py)+off+", AP = "+vv(apx,apy)+".<br>"+I("n")+"·AP = "+br(a)+"·"+br(apx)+" + "+br(b)+"·"+br(apy)+" = "+n2(p1)+" + "+br(p2)+" = <b>0</b>: AP is perpendicular to "+I("n")+"."};}},

 /* Key idea 3: the angle between two vectors */
 angleVec:{aria:"interactive graph: the angle between two vectors u and v",frame:fr(-5,5,0,{xlab:2,ylab:2}),
  sliders:[{id:"u1",label:"<i>u</i>₁",min:-4,max:4,step:1,value:4,dec:0},{id:"u2",label:"<i>u</i>₂",min:-4,max:4,step:1,value:1,dec:0},{id:"v1",label:"<i>v</i>₁",min:-4,max:4,step:1,value:1,dec:0},{id:"v2",label:"<i>v</i>₂",min:-4,max:4,step:1,value:3,dec:0}],
  fix:function(P,set){["u1","u2","v1","v2"].forEach(function(k){snap(P,set,k,1);});},
  tour:function(){return [{to:{u1:4,u2:1,v1:1,v2:3}},{to:{v1:-1,v2:4}},{to:{v1:-3,v2:2}},{to:{v1:-4,v2:-1}},{to:{v1:-4,v2:-1},ms:900},{to:{v1:1,v2:3}}];},
  draw:function(F,P){var a=P.u1,b=P.u2,c=P.v1,d=P.v2,S=a*c+b*d,UU=a*a+b*b,VV=c*c+d*d,cr=a*d-b*c;
   if(UU>0){arrow(F,0,0,a,b,"g-vecA","g-arrA");F.label(a,b,"u","g-readA",a>=0?5:-12,b>=0?-5:12);}
   if(VV>0){arrow(F,0,0,c,d,"g-vecB","g-arrB");F.label(c,d,"v","g-readB",c>=0?5:-12,d>=0?-5:12);}
   var dl="u·v = "+br(a)+"·"+br(c)+" + "+br(b)+"·"+br(d)+" = "+n2(S);
   var html="<b>"+U+"·"+Vv+" = "+br(a)+"·"+br(c)+" + "+br(b)+"·"+br(d)+" = "+n2(S)+"</b>";
   if(UU===0||VV===0){F.dot(0,0,"g-dot2");return {box:"a zero vector: no angle",html:html+"<br>"+(UU===0?U:Vv)+" is the zero vector. A zero vector has no direction, so there is no angle."};}
   var lu=rt(UU),lv=rt(VV),den=(isq(UU)&&isq(VV))?String(Math.round(Math.sqrt(UU*VV))):"("+lu+" · "+lv+")";
   html+=", |"+U+"| = "+lu+", |"+Vv+"| = "+lv+".<br>";
   var cs=S/Math.sqrt(UU*VV),t=Math.acos(Math.max(-1,Math.min(1,cs)))*180/Math.PI;
   if(cr===0){var same=S>0;
     return {box:dl+"; θ = "+(same?"0°":"180°"),html:html+"cos θ = "+n2(S)+" / "+den+" = "+(same?"1":MINUS+"1")+", so <b>θ = "+(same?"0°":"180°")+"</b>: "+U+" and "+Vv+" point "+(same?"the same way.":"in opposite directions.")};}
   var pa=shortArc(F,0,0,ang(a,b),ang(c,d),22,"g-sec");
   if(S===0){rmark(F,0,0,[a,b],[c,d]);return {box:dl+"; θ = 90°",html:html+"cos θ = 0 / "+den+" = 0, so <b>θ = 90°</b>: the vectors are perpendicular."};}
   arcLbl(F,0,0,pa[0],pa[1],36,"θ","g-readB");
   return {box:dl+"; θ "+deg(t),html:html+"cos θ = "+n2(S)+" / "+den+" "+dec3(cs)+", so <b>θ "+deg(t)+"</b>"+(S<0?": obtuse, because "+U+"·"+Vv+" is negative.":".")};}},

 /* Key idea 4: the angle between two lines */
 lineAngle:{aria:"interactive graph: the angle between the line x + y = 2 and a line through (1, 1) with normal vector (a, b)",frame:fr(-3,5,1),
  sliders:[{id:"a",min:-3,max:3,step:1,value:1,dec:0},{id:"b",min:-3,max:3,step:1,value:-3,dec:0}],
  fix:function(P,set){snap(P,set,"a",1);snap(P,set,"b",1);},
  tour:function(){return [{to:{a:1,b:-3}},{to:{a:3,b:-1}},{to:{a:1,b:-1}},{to:{a:1,b:-1},ms:900},{to:{a:1,b:0}},{to:{a:2,b:3}},{to:{a:1,b:-3}}];},
  draw:function(F,P){var a=P.a,b=P.b;
   wline(F,1,1,2,"g-line");F.label(-2.2,4.2,"L₁","g-read",8,0);
   arrow(F,1,1,2,2,"g-vecK","g-arrK");
   if(a===0&&b===0){F.dot(1,1,"g-dot");return {box:"(0, 0) is not a normal vector",html:"<b>(0, 0)</b> cannot be a normal vector. Choose "+I("a")+" or "+I("b")+" not 0."};}
   var c=a+b,eq=leq(a,b,c,true),eqb=leq(a,b,c,false);
   wline(F,a,b,c,"g-curve");arrow(F,1,1,1+a,1+b,"g-vecB","g-arrB");F.dot(1,1,"g-dot");
   var S=a+b,N2=a*a+b*b,k=Math.abs(S);
   var html="L₂: <b>"+eq+"</b>. Normal vectors (1, 1) and "+vv(a,b)+".<br>";
   if(a===b)return {box:"L₂: "+eqb+"; the same line: angle 0°",html:html+"The normal vectors are multiples of each other, and here L₂ is the same line as L₁: the angle is 0°."};
   var p1=135,p2=ang(-b,a),dd=((p2-p1)%180+180)%180,cs=k/Math.sqrt(2*N2),t=Math.acos(Math.min(1,cs))*180/Math.PI;
   var A1=dd<=90?[p1,p1+dd]:[p1+dd,p1+180],A2=dd<=90?[p1+dd,p1+180]:[p1,p1+dd];
   if(S===0){rmark(F,1,1,[-1,1],[-b,a]);
     return {box:"L₂: "+eqb+"; perpendicular: θ = 90°",html:html+"|1·"+br(a)+" + 1·"+br(b)+"| = 0, so cos θ = 0 and <b>θ = 90°</b>: the lines are perpendicular, and both angles are 90°."};}
   arc(F,1,1,A1[0],A1[1],22,"g-sec");arcLbl(F,1,1,A1[0],A1[1],36,"θ","g-readB");
   arc(F,1,1,A2[0],A2[1],14,"g-dash");
   var den=isq(2*N2)?String(Math.round(Math.sqrt(2*N2))):"√2 · "+rt(N2);
   return {box:"L₂: "+eqb+"; θ "+deg(t)+", other "+deg(180-t),
    html:html+"|1·"+br(a)+" + 1·"+br(b)+"| = "+k+", so cos θ = "+k+" / ("+den+") "+dec3(cs)+" and <b>θ "+deg(t)+"</b>.<br>The other angle is 180° "+MINUS+" θ "+deg(180-t)+"; the angle between the lines is θ, the one that is at most 90°."};}},

 /* Key idea 5: parallel and perpendicular lines through a point */
 parPerp:{aria:"interactive graph: the line through P parallel or perpendicular to d: x - 2y = 2",frame:fr(-3,5,1.5),
  sliders:[{id:"p1",label:"<i>p</i>₁",min:-2,max:5,step:1,value:1,dec:0},{id:"p2",label:"<i>p</i>₂",min:-2,max:4,step:1,value:3,dec:0}],
  choice:{id:"m",label:"line through P",options:["parallel","perpendicular"],value:"parallel"},
  fix:function(P,set){snap(P,set,"p1",1);snap(P,set,"p2",1);},
  tour:function(){return [{to:{p1:1,p2:3}},{to:{p1:4,p2:3}},{to:{p1:4,p2:1}},{to:{p1:4,p2:1},ms:900},{to:{p1:-2,p2:-1}},{to:{p1:1,p2:3}}];},
  draw:function(F,P){var x=P.p1,y=P.p2,on=(x-2*y===2);
   wline(F,1,-2,2,"g-line");F.label(5.4,1.7,"d","g-read",-4,-7);
   var Pt="P("+n2(x)+", "+n2(y)+")";
   if(P.m==="parallel"){var c=x-2*y;wline(F,1,-2,c,"g-curve");F.dot(x,y,"g-dot2");F.label(x,y,"P","g-readB",-12,-6);
     var calc=n2(x)+" "+MINUS+" 2·"+br(y)+" = "+n2(c);
     if(on)return {box:"P is on d: the parallel is d itself",html:"Put "+Pt+" into "+I("x")+" "+MINUS+" 2"+I("y")+": "+calc+". <b>P is on d</b>, so the parallel through P is d itself."};
     return {box:"parallel: "+leq(1,-2,c,false),html:"The parallel keeps "+I("x")+" "+MINUS+" 2"+I("y")+" (the same normal vector (1, "+MINUS+"2), slope ½).<br>Put in "+Pt+": "+calc+". The line is <b>"+leq(1,-2,c,true)+"</b>."};}
   var c2=2*x+y,t=(x-2*y-2)/5,hx=x-t,hy=y+2*t;wline(F,2,1,c2,"g-curve");F.dot(x,y,"g-dot2");F.label(x,y,"P","g-readB",-12,-6);
   var calc2="2·"+br(x)+" + "+br(y)+" = "+n2(c2);
   var head="The perpendicular has normal vector (2, 1), a direction vector of d. Slopes: ½ and "+MINUS+"2, and ½·("+MINUS+"2) = "+MINUS+"1.<br>Put in "+Pt+": "+calc2+". The line is <b>"+leq(2,1,c2,true)+"</b>.<br>";
   rmark(F,hx,hy,[2,1],[1,-2]);
   if(on)return {box:"perpendicular: "+leq(2,1,c2,false),html:head+"P is on d, so the perpendicular meets d at P itself."};
   var off=inF(F,hx,hy)?"":" (off the visible graph)";if(!off){F.dot(hx,hy,"g-dot");F.label(hx,hy,"H","g-readA",6,12);}
   return {box:"perpendicular: "+leq(2,1,c2,false),html:head+"It meets d at H"+vv(hx,hy)+off+"."};}},

 /* Key idea 6: right angles and altitudes in a triangle */
 rightAlt:{aria:"interactive graph: triangle ABC with A(-1, -1), B(1, 0) and a point C you move; the scalar product BA·BC and the altitude from C",frame:fr(-3,5,1),
  sliders:[{id:"c1",label:"<i>c</i>₁",min:-3,max:4,step:1,value:2,dec:0},{id:"c2",label:"<i>c</i>₂",min:-3,max:5,step:1,value:4,dec:0}],
  fix:function(P,set){snap(P,set,"c1",1);snap(P,set,"c2",1);},
  tour:function(){return [{to:{c1:2,c2:4}},{to:{c1:-1,c2:4}},{to:{c1:-1,c2:4},ms:900},{to:{c1:3,c2:1}},{to:{c1:2,c2:-2}},{to:{c1:2,c2:-2},ms:900},{to:{c1:2,c2:4}}];},
  draw:function(F,P){var x=P.c1,y=P.c2,ax=-1,ay=-1,bx=1,by=0;
   F.line(-9,-5,11,5,"g-dash");
   F.dot(ax,ay,"g-dot");F.label(ax,ay,"A","g-read",-12,12);F.dot(bx,by,"g-dot");F.label(bx,by,"B","g-read",4,14);
   var cr=2*(y+1)-1*(x+1);
   if(cr===0){F.dot(x,y,"g-dot2");F.label(x,y,"C","g-readB",-12,-6);return {box:"A, B and C are on one line: no triangle",html:"A, B and C(" +n2(x)+", "+n2(y)+") are on one line, so there is no triangle. Move C."};}
   F.line(ax,ay,bx,by,"g-line");F.line(bx,by,x,y,"g-line");F.line(x,y,ax,ay,"g-line");
   F.dot(x,y,"g-dot2");F.label(x,y,"C","g-readB",-12,-6);
   var BCx=x-1,BCy=y,S=-2*BCx-1*BCy;
   var t=((x-ax)*2+(y-ay)*1)/5,hx=ax+2*t,hy=ay+t;
   F.line(x,y,hx,hy,"g-curve");rmark(F,hx,hy,[2,1],[x-hx,y-hy]);
   var off=inF(F,hx,hy)?"":" (off the visible graph)";if(!off){F.dot(hx,hy,"g-dot");F.label(hx,hy,"H","g-readA",6,14);}
   var k=2*x+y;
   var l1="BA = ("+MINUS+"2, "+MINUS+"1), BC = "+vv(BCx,BCy)+". BA·BC = ("+MINUS+"2)·"+br(BCx)+" + ("+MINUS+"1)·"+br(BCy)+" = "+n2(S);
   var alt="Altitude from C: normal vector AB = (2, 1), through C: 2"+I("x")+" + "+I("y")+" = 2·"+br(x)+" + "+br(y)+" = "+n2(k)+", that is <b>"+leq(2,1,k,true)+"</b>. It meets the line AB at H"+vv(hx,hy)+off+".";
   if(S===0){rmark(F,bx,by,[-2,-1],[BCx,BCy]);var bc2=BCx*BCx+BCy*BCy,ar=Math.sqrt(5*bc2)/2;
     return {box:"BA·BC = 0: right angle at B   area = "+n2(ar),html:l1+": <span class='okc'><b>right angle at B</b></span>.<br>Area = ½ · BA · BC = ½ · √5 · "+rt(bc2)+" = <b>"+n2(ar)+"</b>.<br>"+alt};}
   return {box:"BA·BC = "+n2(S)+": no right angle at B",html:l1+" ≠ 0: the angle at B is not a right angle.<br>"+alt};}}
};

var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_v5" */
  var mark='[data-s67="s6_m5_v5"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
