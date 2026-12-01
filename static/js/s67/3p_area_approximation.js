/* 3p_area_approximation: the graphs of a lesson written without a sheet (Phase 5, plan section 20). The engine (frame,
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
/* ---------- 3p_area_approximation ---------- */
function box4(F,x0,x1,y,cls){var X0=F.sx(x0),X1=F.sx(x1),Y=F.sy(Math.max(0,y)),Y0=F.sy(0);return el("rect",{"class":cls,x:Math.min(X0,X1),y:Math.min(Y,Y0),width:Math.abs(X1-X0),height:Math.abs(Y0-Y)},F.dyn);}
function poly(F,pts,cls){return el("path",{"class":cls,d:"M"+pts.map(function(p){return F.sx(p[0]).toFixed(1)+","+F.sy(p[1]).toFixed(1);}).join(" L")+" Z"},F.dyn);}
function under(F,f,x0,x1,cls){var pts=[[x0,0]];for(var i=0;i<=80;i++){var x=x0+(x1-x0)*i/80;pts.push([x,f(x)]);}pts.push([x1,0]);return poly(F,pts,cls);}
var AF={
 "x²/2 + 1":{f:function(x){return x*x/2+1;},A:function(a,b){return (b*b*b-a*a*a)/6+(b-a);},inc:true},
 "8/(x + 1)":{f:function(x){return 8/(x+1);},A:function(a,b){return 8*Math.log((b+1)/(a+1));},inc:false},
 "x²/2":{f:function(x){return x*x/2;},A:function(a,b){return (b*b*b-a*a*a)/6;},inc:true},
 "12 − x":{f:function(x){return 12-x;},A:function(a,b){return 12*(b-a)-(b*b-a*a)/2;},inc:false}
};
function sumsAt(f,a,h,n){var L=0,R=0,M=0;for(var i=0;i<n;i++){L+=f(a+i*h);R+=f(a+(i+1)*h);M+=f(a+(i+.5)*h);}return {L:L*h,R:R*h,M:M*h,T:(L+R)*h/2};}
var EXPLORERS={
 /* Key idea 1: distance = area under a velocity-time graph (a straight line: a trapezium) */
 vt:{aria:"interactive velocity-time graph of a steadily changing speed, with the area under it shaded",
  frame:{xmin:0,xmax:10,ymin:0,ymax:20,xstep:1,xlab:2,ystep:2,ylab:4,xname:"t (s)",yname:"v (m/s)"},
  sliders:[{id:"u",label:"start speed (m/s)",min:0,max:10,step:1,value:4,dec:0},{id:"k",label:"change per second",min:-1,max:1.5,step:.5,value:1,dec:1},{id:"T",label:"time <i>T</i> (s)",min:1,max:10,step:1,value:6,dec:0}],
  fix:function(P,set){set("u",Math.round(P.u));set("k",Math.round(P.k*2)/2);set("T",Math.round(P.T));if(P.u+P.k*P.T<0)set("T",Math.max(1,Math.floor(P.u/-P.k)));},
  tour:function(){return [{to:{T:1},ms:600},{to:{T:10},ms:3600},{to:{k:0},ms:1200},{to:{k:1,T:6},ms:1200}];},
  draw:function(F,P){var u=P.u,k=P.k,T=P.T,v=function(t){return u+k*t;},w=v(T),A=(u+w)/2*T;
   if(u===0&&k<0){F.dot(0,0,"g-dot",3.6);
    return {box:"start speed 0: the speed cannot fall",html:"The start speed is 0 m/s, so the speed cannot fall: it would become negative. Choose a start speed above 0, or a change per second of 0 or more."};}
   poly(F,[[0,0],[0,u],[T,w],[T,0]],"g-shadeA");F.path(v,"g-curve",0,10);F.dot(T,w,"g-dot",3.6);
   var shape=k===0?"a rectangle":(u===0||w===0)?"a triangle":"a trapezium";
   var html="Speed from "+u+" m/s to "+num(w,1)+" m/s in "+T+" s. The region under the graph is <b>"+shape+"</b>:<br>"+
    (k===0?"area = "+u+" × "+T:"area = ("+u+" + "+num(w,1)+")/2 × "+T)+" = <b>"+num(A,2)+"</b>, so the distance is "+num(A,2)+" m (units: m/s × s = m).";
   return {box:"distance = area = "+num(A,2)+" m",html:html};}},

 /* Key idea 2: three left rectangles of width 1 */
 left3:{aria:"interactive graph with three left rectangles of width 1 under a curve",
  frame:{xmin:0,xmax:5.5,ymin:0,ymax:14,xstep:.5,xlab:1,ystep:1,ylab:2},
  choice:{id:"f",label:"function",options:["x²/2 + 1","8/(x + 1)"],value:"x²/2 + 1"},
  sliders:[{id:"a",label:"start <i>a</i>",min:0,max:2,step:.5,value:0,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);},
  tour:function(){return [{to:{a:0},ms:500},{to:{a:2},ms:2600},{to:{a:0},ms:1400}];},
  draw:function(F,P){var M=AF[P.f],f=M.f,a=P.a,hs=[f(a),f(a+1),f(a+2)],L=hs[0]+hs[1]+hs[2],A=M.A(a,a+3),i;
   under(F,f,a,a+3,"g-shadeB");for(i=0;i<3;i++)box4(F,a+i,a+i+1,hs[i],"g-shadeA");
   F.path(f,"g-curve",0,5.5);for(i=0;i<3;i++)F.dot(a+i,hs[i],"g-dot",3.2);
   var hl=hs.map(function(v){return nm(v,2);});
   var html="Left ends "+num(a,1)+", "+num(a+1,1)+", "+num(a+2,1)+": heights "+hl.join(", ")+".<br>"+
    "<b>"+I("L")+" = "+hl.join(" + ")+" "+eqs(L,2)+"</b>. The area is "+(isEx(A,2)?nm(A,2):"about "+fx(A,2))+": "+I("f")+" is "+(M.inc?"increasing, so the left rectangles stay under the curve and "+I("L")+" is too small.":"decreasing, so the left rectangles stick out above the curve and "+I("L")+" is too big.");
   return {box:"L "+eqs(L,2)+", area "+eqs(A,2),html:html};}},

 /* Key idea 3: the width h from 0 to 6: left (filled) and right (outlined) sums */
 width:{aria:"interactive graph of the left and right rectangle sums from 0 to 6 with strips of width 6, 3, 2 or 1",
  frame:{xmin:0,xmax:6.5,ymin:0,ymax:19,xstep:1,xlab:1,ystep:1,ylab:2},
  choice:{id:"f",label:"function",options:["x²/2","12 − x"],value:"x²/2"},
  sliders:[{id:"n",label:"strips <i>n</i>",min:1,max:6,step:1,value:3,dec:0}],
  fix:function(P,set){var n=Math.round(P.n);if(n===4||n===5)n=n===4?3:6;set("n",n);},
  tour:function(){return [{to:{n:1},ms:500},{to:{n:6},ms:3000},{to:{n:3},ms:1200}];},
  draw:function(F,P){var M=AF[P.f],f=M.f,n=P.n,h=6/n,s=sumsAt(f,0,h,n),A=M.A(0,6),i;
   for(i=0;i<n;i++){box4(F,i*h,(i+1)*h,f(i*h),"g-shadeA");box4(F,i*h,(i+1)*h,f((i+1)*h),"g-dash");}
   F.path(f,"g-curve",0,6.5);
   var html="<b>"+I("h")+" = "+num(h,0)+"</b>, "+n+" strip"+(n>1?"s":"")+" ("+I("n")+" × "+I("h")+" = 6). Left sum (filled) "+I("L")+" "+eqs(s.L,2)+"; right sum (dashed) "+I("R")+" "+eqs(s.R,2)+"."+
    "<br>The area is "+num(A,2)+". "+(M.inc?I("f")+" is increasing: "+I("L")+" too small, "+I("R")+" too big.":I("f")+" is decreasing: "+I("L")+" too big, "+I("R")+" too small.")+" The gap between "+I("L")+" and "+I("R")+" is "+num(Math.abs(s.R-s.L),2)+": it shrinks as "+I("h")+" gets smaller.";
   return {box:"h = "+num(h,0)+": L = "+num(s.L,2)+", R = "+num(s.R,2)+", area "+num(A,2),html:html};}},

 /* Key idea 4: other shapes under y = x^2/2 from 0 to 6 */
 shapes:{aria:"interactive graph comparing left, right and centred rectangles and trapezia under y = x squared over 2 from 0 to 6",
  frame:{xmin:0,xmax:6.5,ymin:0,ymax:19,xstep:1,xlab:1,ystep:1,ylab:2},
  choice:{id:"s",label:"shape",options:["left","right","centred","trapezia"],value:"centred"},
  sliders:[{id:"n",label:"strips <i>n</i>",min:1,max:6,step:1,value:3,dec:0}],
  fix:function(P,set){var n=Math.round(P.n);if(n===4||n===5)n=n===4?3:6;set("n",n);},
  tour:function(){return [{to:{n:1},ms:500},{to:{n:6},ms:3000},{to:{n:3},ms:1200}];},
  draw:function(F,P){var f=AF["x²/2"].f,n=P.n,h=6/n,s=sumsAt(f,0,h,n),i,v,name={left:"L",right:"R",centred:"M",trapezia:"T"}[P.s];
   for(i=0;i<n;i++){var x0=i*h,x1=x0+h;
    if(P.s==="trapezia")poly(F,[[x0,0],[x0,f(x0)],[x1,f(x1)],[x1,0]],"g-shadeA");
    else{var xh=P.s==="left"?x0:P.s==="right"?x1:x0+h/2;box4(F,x0,x1,f(xh),"g-shadeA");F.dot(xh,f(xh),"g-dot",3);}}
   F.path(f,"g-curve",0,6.5);v=s[name];
   var html="<b>"+P.s+"</b> with "+I("h")+" = "+num(h,0)+": "+I(name)+" "+eqs(v,2)+"; the exact area is 36 (GDC), so the error is "+num(Math.abs(v-36),2)+"."+
    "<br>All four: "+I("L")+" "+eqs(s.L,2)+", "+I("R")+" "+eqs(s.R,2)+", "+I("M")+" "+eqs(s.M,2)+", "+I("T")+" = ("+I("L")+" + "+I("R")+")/2 "+eqs(s.T,2)+".";
   return {box:name+" = "+num(v,2)+" (area 36)",html:html};}},

 /* Key idea 5: more and more strips: the sums close in on the integral */
 limit:{aria:"interactive graph of left rectangles under y = x squared plus 1 from 0 to 3 as the number of strips grows",
  frame:{xmin:0,xmax:3.3,ymin:0,ymax:11,xstep:.5,xlab:1,ystep:1,ylab:2},
  sliders:[{id:"n",label:"strips <i>n</i>",min:1,max:60,step:1,value:3,dec:0}],
  fix:function(P,set){set("n",Math.round(P.n));},
  tour:function(){return [{to:{n:1},ms:500},{to:{n:60},ms:5200},{to:{n:3},ms:1200}];},
  draw:function(F,P){var f=function(x){return x*x+1;},n=P.n,h=3/n,s=sumsAt(f,0,h,n),i;
   for(i=0;i<n;i++)box4(F,i*h,(i+1)*h,f(i*h),"g-shadeA");F.path(f,"g-curve",0,3.3);
   var html="<b>"+n+" strip"+(n>1?"s":"")+"</b> of width "+I("h")+" "+eqs(h,3)+": "+I("L")+" "+eqs(s.L,3)+", "+I("R")+" "+eqs(s.R,3)+"."+
    "<br>As "+I("h")+" gets smaller, both close in on 12 = ∫<sub>0</sub><sup>3</sup> ("+I("x")+"² + 1) "+I("dx")+", the exact area.";
   return {box:"n = "+n+": L "+eqs(s.L,3)+", R "+eqs(s.R,3)+" → 12",html:html};}}
};
var FIGS={};

function init(){
  var mark='[data-s67="3p_area_approximation"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
