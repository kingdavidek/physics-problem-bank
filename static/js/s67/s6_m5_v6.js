/* s6_m5_v6: the graphs of S6_M5_V6, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- the explorers (Vectors 6: projection and distances) ---------- */
/* Running example of Part 1: the line d: 2x + y = 2 (normal vector n = (2, 1), direction vector u = (1, -2)) and P(3, 1), so H(1, 0). */
/* Equal units on both axes (294/9 = 32.7 px, 190/5.8 = 32.8 px), so right angles look right. */
var FR={xmin:-3,xmax:6,ymin:-2.9,ymax:2.9,xlab:1,ylab:1};
function q2(v){return Math.round(v*4)/4;}
function h2(v){return Math.round(v*2)/2;}
function cl(v,a,b){return Math.max(a,Math.min(b,v));}
function pt(x,y){return "("+num(x)+", "+num(y)+")";}
function par(v){return v<0?"("+num(v)+")":num(v);}
function inWin(x,y){return x>=FR.xmin-1e-9&&x<=FR.xmax+1e-9&&y>=FR.ymin-1e-9&&y<=FR.ymax+1e-9;}
function lineD(F,cls){F.path(function(x){return 2-2*x;},cls||"g-curve");}
/* right-angle mark at (hx, hy) between the unit directions (ax, ay) and (bx, by) */
function rightMark(F,hx,hy,ax,ay,bx,by){var e=.22,d="";var p=[[hx+e*ax,hy+e*ay],[hx+e*ax+e*bx,hy+e*ay+e*by],[hx+e*bx,hy+e*by]];
 p.forEach(function(q,i){d+=(i?" L":"M")+F.sx(q[0]).toFixed(1)+","+F.sy(q[1]).toFixed(1);});el("path",{"class":"g-line",d:d},F.dyn);}
/* arrow from (x1, y1) to (x2, y2) */
function arrow(F,x1,y1,x2,y2,cls,fill){F.line(x1,y1,x2,y2,cls);var X1=F.sx(x1),Y1=F.sy(y1),X2=F.sx(x2),Y2=F.sy(y2),L=Math.hypot(X2-X1,Y2-Y1),ux=(X2-X1)/L,uy=(Y2-Y1)/L,s=7;
 el("path",{"class":fill,d:"M"+X2.toFixed(1)+","+Y2.toFixed(1)+" L"+(X2-s*ux-s*.45*uy).toFixed(1)+","+(Y2-s*uy+s*.45*ux).toFixed(1)+" L"+(X2-s*ux+s*.45*uy).toFixed(1)+","+(Y2-s*uy-s*.45*ux).toFixed(1)+" Z"},F.dyn);}
/* the part of the window where 2x + y - c > 0, as a polygon */
function shadeSide(F,c,cls){var o=F.o,pts=[[o.xmin,o.ymin],[o.xmax,o.ymin],[o.xmax,o.ymax],[o.xmin,o.ymax]],out=[],f=function(p){return 2*p[0]+p[1]-c;};
 for(var i=0;i<4;i++){var A=pts[i],B=pts[(i+1)%4],fa=f(A),fb=f(B);if(fa>0)out.push(A);if((fa>0)!==(fb>0)){var t=fa/(fa-fb);out.push([A[0]+t*(B[0]-A[0]),A[1]+t*(B[1]-A[1])]);}}
 if(out.length<3)return;el("polygon",{"class":cls,points:out.map(function(p){return F.sx(p[0]).toFixed(1)+","+F.sy(p[1]).toFixed(1);}).join(" ")},F.dyn);}
/* |v| / sqrt5, exact when v is a multiple of 5 */
function overR5(v){var a=Math.abs(v),k=a/5;if(a<1e-9)return "0";if(Math.abs(k-Math.round(k))<1e-9){k=Math.round(k);return (k===1?"":k)+"√5";}return "≈ "+num(a/Math.sqrt(5));}
var NU="<i>u</i>",NN="<i>n</i>",VPQ="PQ";
var EXPLORERS={
 projSlide:{aria:"interactive graph: a point Q slides along the line 2x + y = 2; the distance from P(3, 1) to Q is smallest at the projection H(1, 0)",frame:FR,
  sliders:[{id:"xq",label:"<i>x</i> of Q",min:-.25,max:2.25,step:.25,value:2,dec:2}],
  fix:function(P,set){set("xq",q2(P.xq));},
  tour:function(){return [{to:{xq:2.25},ms:600},{to:{xq:-.25},ms:3000},{to:{xq:1},ms:2000}];},
  draw:function(F,P){var xq=P.xq,yq=2-2*xq,dx=xq-3,dy=yq-1,sp=dx*1+dy*(-2),pq=Math.sqrt(dx*dx+dy*dy),atH=Math.abs(sp)<1e-9;
   lineD(F);F.label(2.35,-2.75,"d: 2x + y = 2","g-readA",6,0);
   F.line(3,1,xq,yq,atH?"g-up":"g-sec");
   if(atH)rightMark(F,1,0,-1/Math.sqrt(5),2/Math.sqrt(5),2/Math.sqrt(5),1/Math.sqrt(5));
   else{F.dot(1,0,"g-open",3.4);F.label(1,0,"H","g-read",-9,-5,"end");}
   F.dot(3,1,"g-dot",4);F.label(3,1,"P(3, 1)","g-read",7,-6);
   F.dot(xq,yq,atH?"g-dot":"g-dot2",4);F.label(xq,yq,atH?"Q = H(1, 0)":"Q"+pt(xq,yq),atH?"g-readG":"g-readB",-8,xq>1.6?-4:4,"end");
   var head="Q"+pt(xq,yq)+" is on "+I("d")+". The vector PQ = "+pt(dx,dy)+" and the direction vector is "+NU+" = (1, "+MINUS+"2).<br>Scalar product: "+par(dx)+"·1 + "+par(dy)+"·("+MINUS+"2) = <b>"+num(sp)+"</b>";
   if(atH)return {box:"Q = H(1, 0): PQ · u = 0, PQ = √5 ≈ 2.24 (smallest)",
    html:head+": <b class='okc'>PQ is perpendicular to "+I("d")+"</b>.<br>Q is the projection <b>H(1, 0)</b>, and PQ = PH = √5 ≈ 2.24 is the smallest distance from P to "+I("d")+"."};
   var ex=Math.abs(pq*100-Math.round(pq*100))<1e-9,rel=ex?"= ":"≈ ";
   return {box:"Q"+pt(xq,yq)+":  PQ · u = "+num(sp)+",  PQ "+rel+num(pq),
    html:head+", not 0: PQ is not perpendicular to "+I("d")+".<br>PQ "+rel+num(pq)+", more than PH = √5 ≈ 2.24."};}},

 sideDist:{aria:"interactive graph: a point P and the line 2x + y = 2; the sign of 2x + y - 2 gives the side and its size divided by root 5 gives the distance",frame:FR,
  sliders:[{id:"xp",label:"<i>x</i><sub>P</sub>",min:-2.5,max:5.5,step:.5,value:3,dec:1},{id:"yp",label:"<i>y</i><sub>P</sub>",min:-2.5,max:2.5,step:.5,value:1,dec:1}],
  fix:function(P,set){set("xp",h2(P.xp));set("yp",h2(P.yp));},
  tour:function(){return [{to:{xp:3,yp:1},ms:500},{to:{xp:-1,yp:1},ms:2600},{to:{xp:.5,yp:1},ms:1400},{to:{xp:.5,yp:1},ms:900},{to:{xp:-1.5,yp:-2},ms:1800},{to:{xp:3,yp:1},ms:2200}];},
  draw:function(F,P){var x=P.xp,y=P.yp,v=2*x+y-2,t=-v/5,hx=x+2*t,hy=y+t;
   shadeSide(F,2,"g-shadeG");lineD(F);F.label(2.35,-2.75,"2x + y = 2","g-readA",6,0);
   arrow(F,1.6,-1.2,2.6,-.7,"g-vecG","g-arrG");F.label(2.6,-.7,"n","g-readG",4,10);
   F.label(4.4,2.4,"2x + y − 2 > 0","g-readG",0,0,"middle");F.label(-1.6,-2.4,"2x + y − 2 < 0","g-read",0,0,"middle");
   if(Math.abs(v)>1e-9){F.line(x,y,hx,hy,"g-up");F.dot(hx,hy,"g-open",3.4);}
   F.dot(x,y,"g-dot",4);F.label(x,y,"P"+pt(x,y),"g-read",x>3.5?-7:7,y>2?14:-6,x>3.5?"end":"start");
   var sub="2·"+par(x)+" + "+par(y)+" "+MINUS+" 2 = <b>"+num(v)+"</b>";
   if(Math.abs(v)<1e-9)return {box:"2x + y − 2 = 0: P is on the line, distance 0",
    html:"At P: "+sub+".<br><b class='okc'>0: P is on the line</b>, so the distance from P to the line is 0."};
   var side=v>0?"<b class='okc'>"+num(v)+" &gt; 0</b>: P is on the side the normal vector "+NN+" = (2, 1) points to (shaded).":"<b class='noc'>"+num(v)+" &lt; 0</b>: P is on the other side (not shaded).";
   var d=overR5(v),dtxt=d.charAt(0)==="≈"?num(Math.abs(v))+"/√5 "+d:num(Math.abs(v))+"/√5 = "+d+" ≈ "+num(Math.abs(v)/Math.sqrt(5));
   return {box:"2x + y − 2 = "+num(v)+(v>0?" > 0":" < 0")+"   distance = "+dtxt.replace(/<[^>]+>/g,""),
    html:"At P: "+sub+".<br>"+side+"<br>Distance from P to the line = |"+num(v)+"| / √(2² + 1²) = "+dtxt+"."};}},

 parallelGap:{aria:"interactive graph: the parallel lines 2x + y = 2 and 2x + y = c with the perpendicular gap between them",frame:FR,
  sliders:[{id:"c",label:"<i>c</i>",min:-6,max:10,step:1,value:7,dec:0},{id:"xa",label:"<i>x</i> of A",min:0,max:2.25,step:.25,value:.75,dec:2}],
  choice:{id:"form",label:"how the second line is written",options:["2x + y = c","4x + 2y = 2c"],value:"2x + y = c"},
  fix:function(P,set){var c=Math.round(P.c);set("c",c);var t=(c-2)/5,ok=[];
   for(var a=0;a<=2.25+1e-9;a+=.25){var ya=2-2*a,xb=a+2*t,yb=ya+t;if(inWin(a,ya)&&xb>=FR.xmin+.05&&xb<=FR.xmax-.05&&yb>=FR.ymin+.05&&yb<=FR.ymax-.05)ok.push(a);}
   var xa=q2(P.xa);if(ok.length){xa=cl(xa,ok[0],ok[ok.length-1]);}set("xa",xa);},
  tour:function(){return [{to:{c:7,xa:.75},ms:500},{to:{xa:2},ms:1800},{to:{xa:.5},ms:1800},{to:{c:-3},ms:2200},{to:{c:7,xa:.75},ms:2000}];},
  draw:function(F,P){var c=P.c,a=P.xa,ya=2-2*a,t=(c-2)/5,xb=a+2*t,yb=ya+t,dbl=P.form!=="2x + y = c",same=c===2;
   lineD(F);F.label(2.35,-2.75,"2x + y = 2","g-readA",6,0);
   var lab=dbl?"4x + 2y = "+num(2*c):"2x + y = "+num(c);
   if(!same){F.path(function(x){return c-2*x;},"g-sec");var lx=(c-2.75)/2;if(lx>FR.xmax-.3){lx=FR.xmax-.3;}F.label(lx,c-2*lx,lab,"g-readB",6,4);}
   F.dot(a,ya,"g-dot",4);F.label(a,ya,"A","g-read",-10,-4,"end");
   if(!same){F.line(a,ya,xb,yb,"g-up");rightMark(F,a,ya,-1/Math.sqrt(5),2/Math.sqrt(5),2*Math.sign(t)/Math.sqrt(5),Math.sign(t)/Math.sqrt(5));F.dot(xb,yb,"g-dot2",4);F.label(xb,yb,"B","g-readB",8,12);}
   var k=Math.abs(c-2),d=overR5(c-2),dt=d.charAt(0)==="≈"?num(k)+"/√5 "+d:num(k)+"/√5 = "+d+" ≈ "+num(k/Math.sqrt(5));
   var first=dbl?"The second line is 4"+I("x")+" + 2"+I("y")+" = "+num(2*c)+". Step 1: divide it by 2 to get 2"+I("x")+" + "+I("y")+" = "+num(c)+", with the same "+I("a")+" and "+I("b")+" as the first line.<br>":"Both lines have "+I("a")+" = 2 and "+I("b")+" = 1.<br>";
   if(same)return {box:(dbl?"4x + 2y = 4 is 2x + y = 2: the same line, distance 0":"c = 2: the same line, distance 0"),
    html:first+"<b class='okc'>"+I("c")+" = 2: the two equations give the same line</b>, so the distance is 0."};
   return {box:"distance = |"+num(c)+" − 2| / √5 = "+dt.replace(/<[^>]+>/g,""),
    html:first+(dbl?"Step 2: ":"")+"distance = |"+num(c)+" "+MINUS+" 2| / √(2² + 1²) = <b>"+dt+"</b>.<br>The green gap AB is perpendicular to both lines and has this length wherever A is on the first line."};}},

 reflect:{aria:"interactive graph: a point P, its projection H on the line 2x + y = 2 and its reflection P prime = 2H - P",frame:FR,
  sliders:[{id:"xp",label:"<i>x</i><sub>P</sub>",min:-2.5,max:5.5,step:.5,value:3,dec:1},{id:"yp",label:"<i>y</i><sub>P</sub>",min:-2.5,max:2.5,step:.5,value:1,dec:1}],
  fix:function(P,set){set("xp",h2(P.xp));set("yp",h2(P.yp));},
  tour:function(){return [{to:{xp:3,yp:1},ms:500},{to:{xp:4,yp:2},ms:1600},{to:{xp:-1,yp:-1},ms:2600},{to:{xp:1,yp:0},ms:1600},{to:{xp:1,yp:0},ms:900},{to:{xp:3,yp:1},ms:1800}];},
  draw:function(F,P){var x=P.xp,y=P.yp,k=2*x+y,t=(2-k)/5,hx=x+2*t,hy=y+t,rx=2*hx-x,ry=2*hy-y,on=Math.abs(t)<1e-9;
   lineD(F);F.label(2.35,-2.75,"2x + y = 2","g-readA",6,0);
   if(on){F.dot(x,y,"g-dot",4);F.label(x,y,"P = H = P′","g-readG",7,-6);
    return {box:"P is on the line: H = P and P′ = P",html:"At P: 2·"+par(x)+" + "+par(y)+" = 2, so <b class='okc'>P is on the line</b>.<br>Then H = P, and the reflection is P′ = P"+pt(x,y)+"."};}
   F.line(x,y,rx,ry,"g-dash");F.line(x,y,hx,hy,"g-up");
   var nx=2/Math.sqrt(5),ny=1/Math.sqrt(5),s=t>0?1:-1;rightMark(F,hx,hy,-1/Math.sqrt(5),2/Math.sqrt(5),-s*nx,-s*ny);
   F.dot(hx,hy,"g-open",3.6);F.label(hx,hy,"H"+pt(hx,hy),"g-readG",8,12);
   F.dot(x,y,"g-dot",4);F.label(x,y,"P","g-read",7,-6);
   var vis=inWin(rx,ry);F.dot(rx,ry,"g-dot2",4);F.label(rx,ry,"P′","g-readB",7,-6);
   var lin=function(p0,c){var tt=(c===1?"":c)+I("t");return p0===0?tt:num(p0)+" + "+tt;},hvis=inWin(hx,hy);
   var html="Step 1: the perpendicular from P is "+I("x")+" = "+lin(x,2)+", "+I("y")+" = "+lin(y,1)+". Put it into 2"+I("x")+" + "+I("y")+" = 2: "+(k===0?"":num(k)+" + ")+"5"+I("t")+" = 2, so "+I("t")+" = "+num(t)+" and <b>H"+pt(hx,hy)+"</b>"+(hvis?"":" (off the visible graph)")+".<br>Step 2: P′ = 2H "+MINUS+" P = (2·"+par(hx)+" "+MINUS+" "+par(x)+", 2·"+par(hy)+" "+MINUS+" "+par(y)+") = <b>"+pt(rx,ry)+"</b>"+(vis?".":" (off the visible graph).");
   return {box:"H"+pt(hx,hy)+"   P′ = 2H − P = "+pt(rx,ry)+(vis&&hvis?"":" (off graph)"),html:html};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_v6" */
  var mark='[data-s67="s6_m5_v6"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
