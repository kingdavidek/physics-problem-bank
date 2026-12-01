/* 5p_lines_3d: the graphs of a lesson written without a sheet (Phase 5, plan section 20). The engine (frame,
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
/* ---------- 3D drawing for the geometry-in-space lessons (Phase 5): a turnable oblique view on a canvas frame ---------- */
function add3(a,b){return [a[0]+b[0],a[1]+b[1],a[2]+b[2]];}
function sub3(a,b){return [a[0]-b[0],a[1]-b[1],a[2]-b[2]];}
function mul3(k,a){return [k*a[0],k*a[1],k*a[2]];}
function dot3(a,b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
function cross3(a,b){return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];}
function len3(a){return Math.sqrt(dot3(a,a));}
function unit3(a){var l=len3(a)||1;return mul3(1/l,a);}
function r3(v,d){return num(v,d==null?2:d);}
function v3s(a,d){return "("+a.map(function(x){return r3(x,d);}).join(", ")+")";}
/* the view: turn phi about the z-axis, then look from a fixed height; scale k pixels per unit, origin at (cx, cy) */
function View3(F,phi,k,cx,cy){var c=Math.cos(phi),s=Math.sin(phi),ce=Math.cos(.36),se=Math.sin(.36);this.F=F;
  this.pt=function(P){var xr=P[0]*c-P[1]*s,yr=P[0]*s+P[1]*c;return [cx+k*xr,cy-k*(P[2]*ce+yr*se)];};}
function seg3(V,A,B,cls){var a=V.pt(A),b=V.pt(B);return el("line",{"class":cls,x1:a[0].toFixed(1),y1:a[1].toFixed(1),x2:b[0].toFixed(1),y2:b[1].toFixed(1)},V.F.dyn);}
function pt3(V,A,cls,r){var a=V.pt(A);return el("circle",{"class":cls||"g-dot",cx:a[0].toFixed(1),cy:a[1].toFixed(1),r:r||3.4},V.F.top);}
function lab3(V,A,t,cls,dx,dy){var a=V.pt(A);return el("text",{"class":(cls||"g-txt")+" g-halo",x:(a[0]+(dx==null?5:dx)).toFixed(1),y:(a[1]+(dy==null?-5:dy)).toFixed(1)},V.F.top,t);}
function arr3(V,A,B,cls,acls){var a=V.pt(A),b=V.pt(B),dx=b[0]-a[0],dy=b[1]-a[1],L=Math.sqrt(dx*dx+dy*dy);if(L<1)return null;
  var ux=dx/L,uy=dy/L,hl=Math.min(9,L*.6),hw=hl*.45,bx=b[0]-ux*hl,by=b[1]-uy*hl;
  el("line",{"class":cls,x1:a[0].toFixed(1),y1:a[1].toFixed(1),x2:(b[0]-ux*hl*.6).toFixed(1),y2:(b[1]-uy*hl*.6).toFixed(1)},V.F.dyn);
  el("path",{"class":acls,d:"M"+b[0].toFixed(1)+","+b[1].toFixed(1)+" L"+(bx-uy*hw).toFixed(1)+","+(by+ux*hw).toFixed(1)+" L"+(bx+uy*hw).toFixed(1)+","+(by-ux*hw).toFixed(1)+" Z"},V.F.dyn);return true;}
function poly3(V,pts,cls){if(!pts||pts.length<3)return null;return el("path",{"class":cls,d:"M"+pts.map(function(P){var a=V.pt(P);return a[0].toFixed(1)+","+a[1].toFixed(1);}).join(" L")+" Z"},V.F.dyn);}
function axes3(V,L){[[L,0,0,"x"],[0,L,0,"y"],[0,0,L,"z"]].forEach(function(e){seg3(V,[0,0,0],mul3(-.35,e.slice(0,3)),"g-grid");arr3(V,[0,0,0],e.slice(0,3),"g-axis","g-arrK");lab3(V,mul3(1.1,e.slice(0,3)),e[3],"g-name",-3,4);});}
/* the part of the line A + t u inside the cube |x|, |y|, |z| <= L */
function lineIn(A,u,L){var lo=-1e9,hi=1e9;for(var i=0;i<3;i++){if(Math.abs(u[i])<1e-12){if(Math.abs(A[i])>L)return null;continue;}
  var t1=(-L-A[i])/u[i],t2=(L-A[i])/u[i];lo=Math.max(lo,Math.min(t1,t2));hi=Math.min(hi,Math.max(t1,t2));}
  return lo<hi?[add3(A,mul3(lo,u)),add3(A,mul3(hi,u))]:null;}
function line3(V,A,u,L,cls){var s=lineIn(A,u,L);if(s)seg3(V,s[0],s[1],cls);return s;}
/* the part of the plane n.x = d inside the cube: a polygon */
function planeIn(n,d,L){var pts=[],cs=[-L,L],i;
  for(i=0;i<3;i++){var j=(i+1)%3,k=(i+2)%3;if(Math.abs(n[i])<1e-12)continue;
    cs.forEach(function(a){cs.forEach(function(b){var t=(d-n[j]*a-n[k]*b)/n[i];if(t>=-L-1e-9&&t<=L+1e-9){var P=[0,0,0];P[i]=t;P[j]=a;P[k]=b;pts.push(P);}});});}
  if(pts.length<3)return null;var C=[0,0,0];pts.forEach(function(P){C=add3(C,P);});C=mul3(1/pts.length,C);
  var e1=unit3(cross3(n,Math.abs(n[0])<.9*len3(n)?[1,0,0]:[0,1,0])),e2=unit3(cross3(n,e1));
  pts.sort(function(P,Q){return Math.atan2(dot3(sub3(P,C),e2),dot3(sub3(P,C),e1))-Math.atan2(dot3(sub3(Q,C),e2),dot3(sub3(Q,C),e1));});
  return pts;}
function plane3(V,n,d,L,cls){var p=planeIn(n,d,L);poly3(V,p,cls||"g-planeA");return p;}
/* a box from O to P along x, then y, then z (dashed), to read the coordinates */
function boxPath(V,P){seg3(V,[0,0,0],[P[0],0,0],"g-dotted");seg3(V,[P[0],0,0],[P[0],P[1],0],"g-dotted");seg3(V,[P[0],P[1],0],P,"g-dotted");}
var TURN={id:"turn",label:"turn the view",min:-.9,max:.9,step:.05,value:0,dec:2};
var PHI0=-2.3;
function frac(v){var s=[1,2,3,4,5,6,8,9,10,12];for(var i=0;i<s.length;i++){var p=v*s[i];if(Math.abs(p-Math.round(p))<1e-9)return s[i]===1?num(Math.round(p),0):(p<0?MINUS:"")+Math.abs(Math.round(p))+"/"+s[i];}return num(v,3);}
/* ---------- 5p_lines_3d ---------- */
function turnTour(){return [{to:{turn:.9},ms:1600},{to:{turn:-.9},ms:3000},{to:{turn:0},ms:1400}];}
/* signs in readouts: a negative number in a product or a square gets brackets; a later term carries its own sign */
function brk(v,d){return v<0?"("+r3(v,d)+")":r3(v,d);}
function sterm(v,d){return (v<0?" "+MINUS+" ":" + ")+r3(Math.abs(v),d);}
function ijk(a,d){var n=["i","j","k"],out="";a.forEach(function(c,i){if(Math.abs(c)<1e-12)return;var m=Math.abs(c),b=(Math.abs(m-1)<1e-12?"":r3(m,d))+I(n[i]);out+=out?(c<0?" "+MINUS+" ":" + ")+b:(c<0?MINUS:"")+b;});return out||"0";}
var EXPLORERS={
 /* Key idea 1: a point P(x, y, z), its vector OP and its distance from O */
 coords:{aria:"interactive three-dimensional axes with a point P, the path from O along x, y and z, and the vector OP",
  frame:{canvas:true},
  sliders:[{id:"x",label:"<i>x</i>",min:-3,max:3,step:.5,value:2,dec:1},{id:"y",label:"<i>y</i>",min:-3,max:3,step:.5,value:3,dec:1},{id:"z",label:"<i>z</i>",min:-2,max:3,step:.5,value:2,dec:1},TURN],
  fix:function(P,set){["x","y","z"].forEach(function(k){set(k,Math.round(P[k]*2)/2);});},
  tour:turnTour,
  draw:function(F,P){var V=new View3(F,PHI0+P.turn,28,170,140),A=[P.x,P.y,P.z];axes3(V,3.6);boxPath(V,A);arr3(V,[0,0,0],A,"g-vecA","g-arrA");pt3(V,A,"g-dot",4);lab3(V,A,"P");
   var L=len3(A);
   var html="<b>P"+v3s(A,1)+"</b>: go "+r3(P.x,1)+" along "+I("x")+", "+r3(P.y,1)+" along "+I("y")+", "+r3(P.z,1)+" along "+I("z")+" (dotted)."+
    "<br>The vector "+I("OP")+" = "+ijk(A,1)+"; its length OP = √("+brk(P.x,1)+"² + "+brk(P.y,1)+"² + "+brk(P.z,1)+"²) "+eqs(L,3)+".";
   return {box:"P"+v3s(A,1)+": OP ≈ "+fx(L,3),html:html};}},

 /* Key idea 2: the line A + t u, with the point M(t) */
 line3:{aria:"interactive three-dimensional view of a line through A with direction u, and the point M for a value of t",
  frame:{canvas:true},
  sliders:[{id:"t",label:"<i>t</i>",min:-2,max:2,step:.25,value:1,dec:2},TURN],
  fix:function(P,set){set("t",Math.round(P.t*4)/4);},
  tour:function(){return [{to:{t:-2},ms:900},{to:{t:2},ms:3400},{to:{t:1},ms:1000}];},
  draw:function(F,P){var V=new View3(F,PHI0+P.turn,26,170,140),A=[1,-1,2],u=[1,2,-1],M=add3(A,mul3(P.t,u));axes3(V,3.6);
   line3(V,A,u,3.6,"g-curve");arr3(V,A,add3(A,u),"g-vecB","g-arrB");pt3(V,A,"g-dot2",3.6);lab3(V,A,"A");lab3(V,add3(A,u),"u","g-readB");pt3(V,M,"g-dot",4);lab3(V,M,"M","g-readA",5,12);
   var html="<b>"+I("r")+" = (1, −1, 2) + "+I("t")+"(1, 2, −1)</b>: "+I("x")+" = 1 + "+I("t")+", "+I("y")+" = −1 + 2"+I("t")+", "+I("z")+" = 2 − "+I("t")+"."+
    "<br>"+I("t")+" = "+r3(P.t,2)+" gives M"+v3s(M,2)+". Each value of "+I("t")+" gives one point; "+I("t")+" = 0 gives A.";
   return {box:"t = "+r3(P.t,2)+": M"+v3s(M,2),html:html};}},

 /* Key idea 3: is P on the line? the three ratios */
 ratios:{aria:"interactive three-dimensional view of a line and a point P, with the three ratios of its Cartesian equations",
  frame:{canvas:true},
  sliders:[{id:"t",label:"position along the line",min:-1.5,max:1.5,step:.25,value:.5,dec:2},{id:"off",label:"move off the line",min:-1,max:1,step:.25,value:0,dec:2},TURN],
  fix:function(P,set){set("t",Math.round(P.t*4)/4);set("off",Math.round(P.off*4)/4);},
  tour:function(){return [{to:{off:1},ms:1200},{to:{off:-1},ms:1600},{to:{off:0},ms:900},{to:{t:-1.5},ms:1400},{to:{t:.5},ms:1400}];},
  draw:function(F,P){var V=new View3(F,PHI0+P.turn,26,170,140),A=[1,-1,2],u=[2,1,-2],Q=add3(add3(A,mul3(P.t,u)),mul3(P.off,[1,0,1]));axes3(V,3.6);
   line3(V,A,u,3.6,"g-curve");pt3(V,Q,P.off===0?"g-dot":"g-dot2",4);lab3(V,Q,"P");
   var q=[(Q[0]-1)/2,(Q[1]+1)/1,(Q[2]-2)/(-2)],same=Math.abs(q[0]-q[1])<1e-9&&Math.abs(q[1]-q[2])<1e-9;
   var html="<b>("+I("x")+" − 1)/2 = ("+I("y")+" + 1)/1 = ("+I("z")+" − 2)/(−2)</b>. P"+v3s(Q,2)+" gives the ratios "+q.map(function(v){return fx(v,2);}).join(", ")+"."+
    "<br>"+(same?"<b class='okc'>All three are equal (to "+fx(q[0],2)+"): P is on the line</b>, with "+I("t")+" = "+fx(q[0],2)+".":"<b class='noc'>They are not all equal: P is not on the line.</b>");
   return {box:"ratios "+q.map(function(v){return fx(v,2);}).join(", "),html:html};}},

 /* Key idea 4: parallel lines: v = (2, 4, k) against u = (1, 2, 2) */
 parallel:{aria:"interactive three-dimensional view of two lines, parallel only when their direction vectors are multiples of each other",
  frame:{canvas:true},
  sliders:[{id:"k",label:"<i>k</i> in <i>v</i> = (2, 4, <i>k</i>)",min:-2,max:6,step:.5,value:2,dec:1},TURN],
  fix:function(P,set){set("k",Math.round(P.k*2)/2);},
  tour:function(){return [{to:{k:-2},ms:900},{to:{k:6},ms:3600},{to:{k:4},ms:1000}];},
  draw:function(F,P){var V=new View3(F,PHI0+P.turn,26,170,140),u=[1,2,2],v=[2,4,P.k],A=[0,-1,0],B=[1,0,-1];axes3(V,3.6);
   line3(V,A,u,3.6,"g-curve");line3(V,B,v,3.6,"g-curve2");arr3(V,A,add3(A,u),"g-vecA","g-arrA");arr3(V,B,add3(B,mul3(.5,v)),"g-vecB","g-arrB");
   var par=Math.abs(P.k-4)<1e-9;
   var html=I("u")+" = (1, 2, 2) and "+I("v")+" = (2, 4, "+r3(P.k,1)+"). Ratios 2/1, 4/2, "+r3(P.k,1)+"/2 = 2, 2, "+r3(P.k/2,2)+"."+
    "<br>"+(par?"<b class='okc'>"+I("v")+" = 2"+I("u")+": the lines are parallel</b> (B is not on the first line, so they are not the same line).":"The ratios are not all equal, so "+I("v")+" is not a multiple of "+I("u")+": the lines are not parallel. Set "+I("k")+" = 4.");
   return {box:par?"v = 2u: parallel":"v is not a multiple of u",html:html};}},

 /* Key idea 5: the scalar product in space and perpendicular vectors */
 perp:{aria:"interactive three-dimensional view of two vectors from the same point, with their scalar product and angle",
  frame:{canvas:true},
  sliders:[{id:"a",label:"<i>v</i>₂",min:-3,max:3,step:.5,value:2,dec:1},{id:"b",label:"<i>v</i>₃",min:-3,max:3,step:.5,value:1,dec:1},TURN],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);set("b",Math.round(P.b*2)/2);},
  tour:function(){return [{to:{a:-3},ms:900},{to:{a:3},ms:2600},{to:{b:-3},ms:1400},{to:{a:2,b:1},ms:1200}];},
  draw:function(F,P){var V=new View3(F,PHI0+P.turn,27,170,125),u=[2,1,-2],v=[1,P.a,P.b];axes3(V,3);
   arr3(V,[0,0,0],u,"g-vecA","g-arrA");arr3(V,[0,0,0],v,"g-vecB","g-arrB");lab3(V,u,"u","g-readA");lab3(V,v,"v","g-readB");
   var d=dot3(u,v),c=d/(len3(u)*len3(v)),th=Math.acos(Math.max(-1,Math.min(1,c)))*180/Math.PI;
   var html=I("u")+" = (2, 1, −2), "+I("v")+" = (1, "+r3(P.a,1)+", "+r3(P.b,1)+"). <b>"+I("u")+"·"+I("v")+" = 2"+sterm(P.a,1)+" − 2 × "+brk(P.b,1)+" = "+r3(d,2)+"</b>."+
    "<br>cos θ = "+r3(d,2)+"/("+fx(len3(u),3)+" × "+fx(len3(v),3)+") ≈ "+fx(c,3)+", θ ≈ "+fx(th,1)+"°."+(Math.abs(d)<1e-9?" <b class='okc'>The scalar product is 0: the vectors are perpendicular.</b>":"");
   return {box:"u·v = "+r3(d,2)+", θ ≈ "+fx(th,1)+"°",html:html};}}
};
var FIGS={};

function init(){
  var mark='[data-s67="5p_lines_3d"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
