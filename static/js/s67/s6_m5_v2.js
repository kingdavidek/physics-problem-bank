/* s6_m5_v2: the graphs of S6_M5_V2, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* V2 helpers: exact fractions, equations of lines, arrows */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var r=a%b;a=b;b=r;}return a||1;}
function fr(n,d){if(d<0){n=-n;d=-d;}var g=gcd(n,d);n/=g;d/=g;var s=n<0?MINUS:"";n=Math.abs(n);return d===1?s+n:s+n+"/"+d;}
function Q(n,d){if(d==null)d=1;if(d<0){n=-n;d=-d;}var g=gcd(n,d);return {n:n/g,d:d/g};}
function qadd(a,b){return Q(a.n*b.d+b.n*a.d,a.d*b.d);}
function qmul(k,a){return Q(k*a.n,a.d);}
function qs(a){return fr(a.n,a.d);}
function qv(a){return a.n/a.d;}
function par(s){return (s.charAt(0)===MINUS||s.indexOf("/")>=0)?"("+s+")":s;}
function pt(x,y){return "("+x+", "+y+")";}
/* "x − 3y = 5" (it: italic letters) */
function lin(a,b,c,it){var X=it?I("x"):"x",Y=it?I("y"):"y",s="";
 if(a){s=(a===1?"":a===-1?MINUS:num(a))+X;}
 if(b){var m=Math.abs(b);if(s)s+=(b<0?" "+MINUS+" ":" + ")+(m===1?"":num(m))+Y;else s=(b===1?"":b===-1?MINUS:num(b))+Y;}
 return s+" = "+num(c);}
/* "y = 0.5x + 1" */
function slopeEq(m,p,it){var X=it?I("x"):"x",Y=it?I("y"):"y",s="";
 if(m)s=(m===1?"":m===-1?MINUS:num(m))+X;
 if(p){if(s)s+=(p<0?" "+MINUS+" ":" + ")+num(Math.abs(p));else s=num(p);}
 return Y+" = "+(s||"0");}
/* "a·X + b·Y" with the actual numbers */
function lhs(a,b,X,Y){var s="";if(a)s=(a===1?"":a===-1?MINUS:num(a)+"·")+par(X);if(b){var m=Math.abs(b),t=(m===1?"":num(m)+"·")+par(Y);s=s?s+(b<0?" "+MINUS+" ":" + ")+t:(b<0?MINUS:"")+t;}return s;}
function arrow(F,x1,y1,x2,y2,cls,hcls){var X1=F.sx(x1),Y1=F.sy(y1),X2=F.sx(x2),Y2=F.sy(y2),dx=X2-X1,dy=Y2-Y1,L=Math.sqrt(dx*dx+dy*dy);if(L<2)return;
 var ux=dx/L,uy=dy/L,hl=Math.min(8,L*0.6),bx=X2-ux*hl,by=Y2-uy*hl;
 el("line",{"class":cls,x1:X1,y1:Y1,x2:bx+ux*1,y2:by+uy*1},F.dyn);
 el("path",{"class":hcls,d:"M"+X2.toFixed(1)+","+Y2.toFixed(1)+" L"+(bx-uy*3.6).toFixed(1)+","+(by+ux*3.6).toFixed(1)+" L"+(bx+uy*3.6).toFixed(1)+","+(by-ux*3.6).toFixed(1)+" Z"},F.dyn);}
/* label beside a point of a line with direction (dx, dy): side 1 = below/right of the line, -1 = above/left */
function sideLabel(F,x,y,txt,cls,dx,dy,side,dist){var nx=dy,ny=dx;if(ny<0||(ny===0&&nx<0)){nx=-nx;ny=-ny;}var L=Math.sqrt(nx*nx+ny*ny)||1;nx=nx/L*side;ny=ny/L*side;dist=dist||13;
 var anc=nx>.35?"start":nx<-.35?"end":"middle";return F.label(x,y,txt,cls,nx*dist,ny*dist+(ny>0?4:ny<-.2?0:4),anc);}
function inView(F,x,y){var o=F.o;return x>=o.xmin-1e-9&&x<=o.xmax+1e-9&&y>=o.ymin-1e-9&&y<=o.ymax+1e-9;}
function longLine(F,x0,y0,dx,dy,cls){F.line(x0-60*dx,y0-60*dy,x0+60*dx,y0+60*dy,cls);}
/* "−1 + 2t" */
function affine(a,u,v){var s=num(a);if(!u)return s;var m=Math.abs(u),T=(m===1?"":num(m))+I(v||"t");if(a===0)return (u<0?MINUS:"")+T;return s+(u<0?" "+MINUS+" ":" + ")+T;}

var EXPLORERS={
 line_param:{aria:"interactive graph of the line through A(-1, 1) with direction vector u: each value of t gives one point P",
  frame:{xmin:-5,xmax:7,ymin:-2.5,ymax:5.255,xlab:1,ylab:1},
  sliders:[{id:"t",min:-3,max:3,step:.25,value:2,dec:2},{id:"u1",label:"<i>u</i>₁",min:-3,max:3,step:1,value:2,dec:0},{id:"u2",label:"<i>u</i>₂",min:-3,max:3,step:1,value:1,dec:0}],
  choice:{id:"mode",label:"what to show",options:["move P","test (5, 4)","test (5, 2)"],value:"move P"},
  fix:function(P,set){set("t",Math.round(P.t*4)/4);set("u1",Math.round(P.u1));set("u2",Math.round(P.u2));},
  tour:function(){return [{to:{t:0},ms:1200},{to:{t:2},ms:1800},{to:{t:-1.5},ms:2400},{to:{t:2},ms:2000}];},
  draw:function(F,P){var t=P.t,u1=P.u1,u2=P.u2,ax=-1,ay=1;
   F.dot(ax,ay,"g-dot2",4);
   if(u1===0&&u2===0){F.label(ax,ay,"A(−1, 1)","g-readB",6,-7);
    return {box:"u = (0, 0) is not a direction vector: no line",html:"<b class='noc'>"+I("u")+" = (0, 0)</b> is the zero vector. It has no direction, so it does not give a line. Change "+I("u")+"₁ or "+I("u")+"₂."};}
   longLine(F,ax,ay,u1,u2,"g-curve");
   arrow(F,ax,ay,ax+u1,ay+u2,"g-vecB","g-arrB");
   var px=ax+t*u1,py=ay+t*u2,U="("+num(u1)+", "+num(u2)+")";
   var eqs=I("x")+" = "+affine(ax,u1)+", "+I("y")+" = "+affine(ay,u2);
   sideLabel(F,ax+u1/2,ay+u2/2,"u","g-readB",u1,u2,-1,11);
   if(P.mode==="move P"){
    if(t!==0)F.line(ax,ay,px,py,"g-sec");
    var shown=F.dot(px,py,"g-dot",4.4);if(shown)sideLabel(F,px,py,"P","g-readA",u1,u2,1);
    sideLabel(F,ax,ay,"A","g-readB",u1,u2,1);
    var sum=t===0?"(−1, 1) + 0·"+U:t>0?"(−1, 1) + "+num(t)+"·"+U:"(−1, 1) "+MINUS+" "+num(-t)+"·"+U;
    var side=t===0?"<i>t</i> = 0, so P = A.":t>0?"<i>t</i> &gt; 0: P is on the side of A that "+I("u")+" points to.":"<i>t</i> &lt; 0: P is on the other side of A.";
    return {box:"t = "+num(t)+":  P = "+pt(num(px),num(py))+(shown?"":"  (off the graph)"),
     html:"<b>"+eqs+"</b><br>"+I("t")+" = "+num(t)+": P = "+sum+" = <b>"+pt(num(px),num(py))+"</b>"+(shown?"":" (off the graph)")+".<br>"+side};}
   sideLabel(F,ax,ay,"A","g-readB",u1,u2,1);
   if(F.dot(px,py,"g-dot2",3.4))sideLabel(F,px,py,"P","g-readB",u1,u2,1);
   var qx=5,qy=P.mode==="test (5, 4)"?4:2;F.dot(qx,qy,"g-dot",4.4);F.label(qx,qy,"Q"+pt(qx,qy),"g-readA",-6,-8,"end");
   var lx,ly,tx=null,ty=null,ok=true;
   if(u1!==0){tx=Q(qx-ax,u1);lx=I("x")+": "+affine(ax,u1)+" = "+qx+" gives "+I("t")+" = "+qs(tx)+".";}
   else{ok=false;lx=I("x")+": the "+I("x")+"-equation is "+I("x")+" = "+num(ax)+", and 5 ≠ "+num(ax)+", so no "+I("t")+" works.";}
   if(u2!==0){ty=Q(qy-ay,u2);ly=I("y")+": "+affine(ay,u2)+" = "+qy+" gives "+I("t")+" = "+qs(ty)+".";}
   else{ok=false;ly=I("y")+": the "+I("y")+"-equation is "+I("y")+" = "+num(ay)+", and "+qy+" ≠ "+num(ay)+", so no "+I("t")+" works.";}
   var same=ok&&tx.n===ty.n&&tx.d===ty.d,concl;
   if(!ok)concl="<b class='noc'>Q is not on the line.</b>";
   else if(same)concl="<b class='okc'>The same "+I("t")+", so Q is on the line.</b>";
   else concl="<b class='noc'>Different values of "+I("t")+", so Q is not on the line.</b>";
   return {box:"Q"+pt(qx,qy)+": "+(same?"on the line":"not on the line"),
    html:"<b>"+eqs+"</b><br>"+lx+"<br>"+ly+"<br>"+concl};}},

 line_cartesian:{aria:"interactive graph of the line a x + b y = c with a point P on it and the direction vector (-b, a)",
  frame:{xmin:-3,xmax:8,ymin:-2,ymax:5.109,xlab:1,ylab:1},
  sliders:[{id:"a",min:-3,max:3,step:1,value:1,dec:0},{id:"b",min:-3,max:3,step:1,value:-3,dec:0},{id:"c",min:-6,max:6,step:1,value:5,dec:0},{id:"s",label:"move <i>P</i>",min:-3,max:3,step:1,value:1,dec:0}],
  fix:function(P,set){["a","b","c","s"].forEach(function(k){set(k,Math.round(P[k]));});},
  tour:function(){return [{to:{s:1},ms:600},{to:{s:3},ms:1800},{to:{s:-1},ms:2600},{to:{s:1},ms:1600}];},
  draw:function(F,P){var a=P.a,b=P.b,c=P.c,s=P.s;
   if(a===0&&b===0){
    return {box:c===0?"0 = 0 is true for every point: not a line":"0 = "+num(c)+" is never true: not a line",
     html:"<b class='noc'>"+I("a")+" = "+I("b")+" = 0</b>: the equation becomes 0 = "+num(c)+". "+(c===0?"Every point makes it true, so it does not describe a line.":"No point makes it true, so it does not describe a line.")+" A line needs "+I("a")+" or "+I("b")+" different from 0."};}
   /* a point with simple coordinates: integer if possible */
   var best=null;for(var xx=-8;xx<=8;xx++){var r=c-a*xx;if(b!==0&&r%b===0){var yy=r/b;if(Math.abs(yy)<=8){var sc=Math.abs(xx)+Math.abs(yy);if(!best||sc<best.sc)best={x:Q(xx),y:Q(yy),sc:sc};}}}
   if(b===0)best={x:Q(c,a),y:Q(0)};
   if(!best)best=a!==0?{x:Q(c,a),y:Q(0)}:{x:Q(0),y:Q(c,b)};
   var dx=-b,dy=a,X=qadd(best.x,Q(s*dx)),Y=qadd(best.y,Q(s*dy)),X2=qadd(X,Q(dx)),Y2=qadd(Y,Q(dy));
   longLine(F,qv(X),qv(Y),dx,dy,"g-curve");
   arrow(F,qv(X),qv(Y),qv(X2),qv(Y2),"g-vecB","g-arrB");
   var pS=F.dot(qv(X),qv(Y),"g-dot",4.4),qS=F.dot(qv(X2),qv(Y2),"g-dot2",4);
   if(pS)sideLabel(F,qv(X),qv(Y),"P","g-readA",dx,dy,1);
   if(qS)sideLabel(F,qv(X2),qv(Y2),"Q","g-readB",dx,dy,1);
   var val=function(x,y){return qadd(qmul(a,x),qmul(b,y));};
   var vP=val(X,Y),vQ=val(X2,Y2);
   var kind=b===0?"<br>"+I("b")+" = 0: a vertical line, "+I("x")+" = "+fr(c,a)+".":a===0?"<br>"+I("a")+" = 0: a horizontal line, "+I("y")+" = "+fr(c,b)+".":"";
   var D="("+num(dx)+", "+num(dy)+")";
   return {box:lin(a,b,c)+";  direction vector (−b, a) = "+D,
    html:"<b>"+lin(a,b,c,true)+"</b>"+kind+"<br>P"+pt(qs(X),qs(Y))+(pS?"":" (off the graph)")+": "+lhs(a,b,qs(X),qs(Y))+" = "+qs(vP)+", so P is on the line.<br>Direction vector (−"+I("b")+", "+I("a")+") = <b>"+D+"</b>. Q = P + "+D+" = "+pt(qs(X2),qs(Y2))+(qS?"":" (off the graph)")+": "+lhs(a,b,qs(X2),qs(Y2))+" = "+qs(vQ)+", so Q is on the line too."};}},

 line_slope:{aria:"interactive graph of the line y = m x + p with its slope triangle and intercepts",
  frame:{xmin:-4,xmax:6,ymin:-3,ymax:3.463,xlab:1,ylab:1},
  sliders:[{id:"m",min:-3,max:3,step:.25,value:.5,dec:2},{id:"p",min:-3,max:3,step:.5,value:1,dec:1}],
  fix:function(P,set){set("m",Math.round(P.m*4)/4);set("p",Math.round(P.p*2)/2);},
  tour:function(){return [{to:{m:.5,p:1},ms:600},{to:{m:2},ms:1800},{to:{m:0},ms:1800},{to:{m:0},ms:900},{to:{m:-1.5},ms:1800},{to:{p:-2},ms:1600},{to:{m:.5,p:1},ms:1800}];},
  draw:function(F,P){var m=P.m,p=P.p;
   F.path(function(x){return m*x+p;},"g-curve");
   if(m!==0){F.line(0,p,1,p,"g-run");F.line(1,p,1,p+m,"g-run");
    F.label(.5,p,"1","g-readB",0,m>0?12:-5,"middle");F.label(1,p+m/2,(m>0?"up ":"down ")+num(Math.abs(m)),"g-readB",5,4);}
   var yS=F.dot(0,p,"g-dot",4);if(yS)F.label(0,p,"(0, "+num(p)+")","g-readA",-6,m>0?-7:14,"end");
   var eq=slopeEq(m,p,true),xi;
   if(m===0){xi=p===0?"The line is the "+I("x")+"-axis itself.":"No "+I("x")+"-intercept: the line never crosses the "+I("x")+"-axis.";}
   else{var P2=Math.round(p*2),M4=Math.round(m*4),xv=-p/m,xs=fr(-2*P2,M4),xS=F.dot(xv,0,"g-dot2",4);
    if(xS&&p!==0)F.label(xv,0,"("+xs+", 0)","g-readB",m>0?-5:5,-7,m>0?"end":"start");
    xi=p===0?I("x")+"-intercept: the line passes through the origin (0, 0).":I("x")+"-intercept: "+slopeEq(m,p,true).split(" = ")[1]+" = 0 gives "+I("x")+" = "+xs+", so <b>("+xs+", 0)</b>"+(xS?"":" (off the graph)")+".";}
   var sl=m===0?"Slope <b>0</b>: the line is <b>horizontal</b>, "+I("y")+" = "+num(p)+".":"Slope <b>"+num(m)+"</b>: 1 step right, "+num(Math.abs(m))+(m>0?" up.":" down.");
   return {box:slopeEq(m,p)+";  slope "+num(m)+", y-intercept "+num(p),
    html:"<b>"+eq+"</b><br>"+sl+" Direction vector (1, "+num(m)+").<br>"+I("y")+"-intercept: (0, "+num(p)+"). "+xi};}},

 line_two_points:{aria:"interactive graph of the line through A(1, 1) and a point B that you move",
  frame:{xmin:-3,xmax:7,ymin:-2,ymax:4.463,xlab:1,ylab:1},
  sliders:[{id:"xB",label:"<i>x</i><sub>B</sub>",min:-2,max:6,step:1,value:4,dec:0},{id:"yB",label:"<i>y</i><sub>B</sub>",min:-1,max:4,step:1,value:3,dec:0}],
  choice:{id:"form",label:"form of the equation",options:["vector form","slope form","Cartesian form"],value:"slope form"},
  fix:function(P,set){set("xB",Math.round(P.xB));set("yB",Math.round(P.yB));},
  tour:function(){return [{to:{xB:4,yB:3},ms:600},{to:{xB:-2,yB:4},ms:2200},{to:{xB:1,yB:4},ms:1800},{to:{xB:1,yB:4},ms:900},{to:{xB:5,yB:1},ms:2000},{to:{xB:4,yB:3},ms:1400}];},
  draw:function(F,P){var xa=1,ya=1,xb=P.xB,yb=P.yB,dx=xb-xa,dy=yb-ya;
   var B="B("+num(xb)+", "+num(yb)+")";
   if(dx===0&&dy===0){F.dot(xa,ya,"g-dot2",4.4);F.label(xa,ya,"A = B","g-readB",6,-7);
    return {box:"A and B are the same point: no line",html:"<b class='noc'>A and B are the same point</b>, so there is no single line through them. Move B."};}
   longLine(F,xa,ya,dx,dy,"g-curve");
   if(dx!==0&&dy!==0){F.line(xa,ya,xb,ya,"g-run");F.line(xb,ya,xb,yb,"g-run");}
   arrow(F,xa,ya,xb,yb,"g-vecB","g-arrB");
   F.dot(xa,ya,"g-dot2",4.4);F.dot(xb,yb,"g-dot",4.4);
   sideLabel(F,xa,ya,"A(1, 1)","g-readB",dx,dy,1);
   sideLabel(F,xb,yb,B,"g-readA",dx,dy,-1);
   var AB="("+num(dx)+", "+num(dy)+")";
   if(P.form==="vector form"){
    return {box:"AB = "+AB+":  r = (1, 1) + t·"+AB,
     html:"Vector from A to B: "+B.slice(1)+" "+MINUS+" (1, 1) = <b>"+AB+"</b>.<br><b>"+I("r")+" = (1, 1) + "+I("t")+"·"+AB+"</b>. This form works for every B ≠ A, even when the line is vertical."};}
   if(P.form==="slope form"){
    if(dx===0)return {box:"same x-coordinate: vertical line x = 1, no slope",
     html:"A and B have the same "+I("x")+"-coordinate, so the line is <b>vertical</b>: <b>"+I("x")+" = 1</b>.<br>The slope formula would divide by "+num(xb)+" "+MINUS+" 1 = 0: a vertical line has no slope and no form "+I("y")+" = "+I("mx")+" + "+I("p")+"."};
    var mS=fr(dy,dx),M=Q(dy,dx),Pq=Q(dx-dy,dx);
    var top=num(yb)+" "+MINUS+" 1",bot=num(xb)+" "+MINUS+" 1";
    if(dy===0)return {box:"slope m = 0: horizontal line y = 1",
     html:I("m")+" = ("+top+")/("+bot+") = 0/"+par(num(dx))+" = <b>0</b>.<br>The line is <b>horizontal</b>: <b>"+I("y")+" = 1</b>."};
    var mx=M.d===1?(M.n===1?"":M.n===-1?MINUS:num(M.n))+I("x"):(M.n<0?MINUS:"")+"("+fr(Math.abs(M.n),M.d)+")"+I("x");
    var pp=Pq.n===0?"":(Pq.n<0?" "+MINUS+" ":" + ")+fr(Math.abs(Pq.n),Pq.d);
    var pf=M.d===1&&M.n===1?"("+I("x")+" "+MINUS+" 1)":M.d===1&&M.n===-1?MINUS+"("+I("x")+" "+MINUS+" 1)":mS+"·("+I("x")+" "+MINUS+" 1)";
    return {box:B+":  slope m = "+mS,
     html:I("m")+" = ("+top+")/("+bot+") = "+(Math.abs(gcd(dy,dx))===1&&dx>0?"":num(dy)+"/"+par(num(dx))+" = ")+"<b>"+mS+"</b>.<br>"+I("y")+" "+MINUS+" 1 = "+pf+", so <b>"+I("y")+" = "+mx+pp+"</b>."};}
   var a=dy,b=-dx,g=gcd(a,b);a/=g;b/=g;if(a<0||(a===0&&b<0)){a=-a;b=-b;}var c=a*xa+b*ya,chk=a*xb+b*yb;
   return {box:lin(a,b,c)+(dx===0?"  (vertical line)":dy===0?"  (horizontal line)":""),
    html:"<b>"+lin(a,b,c,true)+"</b>"+(dx===0?": a vertical line.":dy===0?": a horizontal line.":"")+"<br>Check with A: "+lhs(a,b,"1","1")+" = "+num(c)+".<br>Check with B: "+lhs(a,b,num(xb),num(yb))+" = "+num(chk)+", so B is on the line."};}}
};
/* keep coordinate pairs such as (−2, 0) on one line in the readouts */
Object.keys(EXPLORERS).forEach(function(k){var d=EXPLORERS[k].draw;EXPLORERS[k].draw=function(F,P){var r=d(F,P)||{};if(r.html)r.html=r.html.replace(/\((?:[^()<]|<\/?[ib]>){1,30}\)/g,function(m){return '<span class="nw">'+m+'</span>';});return r;};});

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_v2" */
  var mark='[data-s67="s6_m5_v2"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
