/* s6_m5_v1: the graphs of S6_M5_V1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- V1 helpers ---------- */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a||1;}
/* exact fraction n/d as text: "1/3", "−5/6", "2" */
function fr(n,d){if(d<0){n=-n;d=-d;}var g=gcd(n,d);n/=g;d/=g;if(n===0)return "0";var s=(n<0?MINUS:"")+Math.abs(n);return d===1?s:s+"/"+d;}
function nn(v){return num(v,1);}                 /* one decimal at most */
function par(v){return v<0?"("+nn(v)+")":nn(v);} /* bracket a negative factor */
function vec(a,b){return "("+nn(a)+", "+nn(b)+")";}
function sub(b,a){return nn(b)+" "+MINUS+" "+par(a);}
function add(a,b){return nn(a)+" + "+par(b);}
function arrow(F,x1,y1,x2,y2,cls,acls,parent){
  var X1=F.sx(x1),Y1=F.sy(y1),X2=F.sx(x2),Y2=F.sy(y2),dx=X2-X1,dy=Y2-Y1,L=Math.sqrt(dx*dx+dy*dy);
  if(L<1)return null;                            /* zero vector: no arrow, no arrowhead */
  var ux=dx/L,uy=dy/L,hl=Math.min(9,L*.6),hw=hl*.45,bx=X2-ux*hl,by=Y2-uy*hl,g=parent||F.dyn;
  el("line",{"class":cls,x1:X1,y1:Y1,x2:X2-ux*hl*.6,y2:Y2-uy*hl*.6},g);
  el("path",{"class":acls,d:"M"+X2.toFixed(1)+","+Y2.toFixed(1)+" L"+(bx-uy*hw).toFixed(1)+","+(by+ux*hw).toFixed(1)+" L"+(bx+uy*hw).toFixed(1)+","+(by-ux*hw).toFixed(1)+" Z"},g);
  return true;}
function inside(F,x,y){var o=F.o;return x>=o.xmin&&x<=o.xmax&&y>=o.ymin&&y<=o.ymax;}
function stepWords(dx,dy){
  var a=dx>0?nn(dx)+" right":dx<0?nn(-dx)+" left":"0 across",b=dy>0?nn(dy)+" up":dy<0?nn(-dy)+" down":"0 up";return a+", "+b;}
function sqrtText(s){var r=Math.round(Math.sqrt(s));return r*r===s?"√"+s+" = "+r:"√"+s+" ≈ "+num(Math.sqrt(s),2);}
function sq(v){return (v<0?"("+nn(v)+")":nn(v))+"²";}
var TW={1:"one twelfth",2:"one sixth",3:"one quarter",4:"one third",6:"half",8:"two thirds",9:"three quarters"};

/* ---------- the explorers ---------- */
var EXPLORERS={
 vec_ab:{aria:"interactive graph of the vector from A to B",frame:{xmin:-3,xmax:7.8,ymin:-2.5,ymax:4.5,xlab:1,ylab:1},
  sliders:[{id:"xA",label:"<i>x</i><sub>A</sub>",min:-2,max:3,step:1,value:1,dec:0},{id:"yA",label:"<i>y</i><sub>A</sub>",min:-2,max:3,step:1,value:1,dec:0},
           {id:"xB",label:"<i>x</i><sub>B</sub>",min:-3,max:7,step:.5,value:3,dec:1},{id:"yB",label:"<i>y</i><sub>B</sub>",min:-2,max:4,step:.5,value:4,dec:1}],
  fix:function(P,set){set("xA",Math.round(P.xA));set("yA",Math.round(P.yA));set("xB",Math.round(P.xB*2)/2);set("yB",Math.round(P.yB*2)/2);},
  tour:function(){return [{to:{xB:-1,yB:3}},{to:{xB:5,yB:-1},ms:1800},{to:{xB:1,yB:1}},{to:{xB:3,yB:4}}];},
  draw:function(F,P){var xA=P.xA,yA=P.yA,xB=P.xB,yB=P.yB,dx=xB-xA,dy=yB-yA;
   F.dot(xA,yA,"g-dot",4);
   if(dx===0&&dy===0){F.label(xA,yA,"A = B","g-readA",7,-7);
     return {box:"B is A: vector AB = (0, 0)",html:"<b>B is the same point as A</b>, so vector AB = (0, 0), the <b>zero vector</b>. Move B."};}
   arrow(F,0,0,dx,dy,"g-ghost","g-arrM");
   if(dx!==0)F.line(xA,yA,xB,yA,"g-dash");
   if(dy!==0)F.line(xB,yA,xB,yB,"g-dash");
   arrow(F,xA,yA,xB,yB,"g-vecA","g-arrA");
   F.dot(xB,yB,"g-dot2",4);
   if(dx!==0)F.label((xA+xB)/2,yA,(dx>0?"+":MINUS)+nn(Math.abs(dx)),"g-readB",0,dy>0?13:-6,"middle");
   if(dy!==0)F.label(xB,(yA+yB)/2,(dy>0?"+":MINUS)+nn(Math.abs(dy)),"g-readB",dx>=0?5:-5,4,dx>=0?"start":"end");
   F.label(xA,yA,"A("+nn(xA)+", "+nn(yA)+")","g-readA",dx>=0?-6:6,dy>=0?13:-6,dx>=0?"end":"start");
   F.label(xB,yB,"B("+nn(xB)+", "+nn(yB)+")","g-readB",dx>=0?6:-6,dy>=0?-6:13,dx>=0?"start":"end");
   return {box:"vector AB = "+vec(dx,dy)+": "+stepWords(dx,dy),
    html:"<b>vector AB = (end "+MINUS+" start) = ("+sub(xB,xA)+", "+sub(yB,yA)+") = "+vec(dx,dy)+"</b>: "+stepWords(dx,dy)+".<br>vector BA = "+vec(-dx,-dy)+": the same steps with the opposite signs.<br>The faint arrow from O has the same components, so it is the same vector."};}},

 vec_ops:{aria:"interactive graph of adding and subtracting vectors and multiplying a vector by a number",frame:{xmin:-7,xmax:7,ymin:-4.5,ymax:4.5,xlab:1,ylab:1},
  sliders:[{id:"u1",label:"<i>u</i><sub>1</sub>",min:-3,max:3,step:1,value:3,dec:0},{id:"u2",label:"<i>u</i><sub>2</sub>",min:-3,max:3,step:1,value:1,dec:0},
           {id:"v1",label:"<i>v</i><sub>1</sub>",min:-3,max:3,step:1,value:1,dec:0},{id:"v2",label:"<i>v</i><sub>2</sub>",min:-3,max:3,step:1,value:2,dec:0},
           {id:"k",min:-2,max:2,step:.5,value:1.5,dec:1}],
  choice:{id:"op",label:"operation",options:["u + v","u − v","k·u"],value:"u + v"},
  fix:function(P,set){["u1","u2","v1","v2"].forEach(function(s){set(s,Math.round(P[s]));});set("k",Math.round(P.k*2)/2);},
  tour:function(){return [{to:{v1:-2,v2:3}},{to:{v1:1,v2:2}},{to:{k:-1.5},ms:2000},{to:{k:1.5}}];},
  draw:function(F,P){var u1=P.u1,u2=P.u2,v1=P.v1,v2=P.v2,k=P.k,op=P.op,uz=(u1===0&&u2===0),vz=(v1===0&&v2===0),note="",off=false;
   function lab(x,y,t,cls){var L=Math.sqrt(x*x+y*y)||1;F.label(x/2,y/2,t,cls,-y/L*11,x/L*11+4,"middle");}
   F.dot(0,0,"g-dot",3);
   if(op==="k·u"){
     var w1=k*u1,w2=k*u2;
     if(!uz){var m=20;F.line(-m*u1,-m*u2,m*u1,m*u2,"g-ghost");}
     arrow(F,0,0,w1,w2,"g-vecG","g-arrG");arrow(F,0,0,u1,u2,"g-vecB","g-arrB");
     if(!uz){lab(u1,u2,"u","g-readB");if(k!==0&&k!==1)F.label(w1,w2,"k·u","g-readG",6,-6);}
     off=!inside(F,w1,w2);
     var d;
     if(uz)d="u is the zero vector, so k·u = (0, 0) for every k.";
     else if(k===0)d="0·u = (0, 0), the <b>zero vector</b>.";
     else if(k===1)d="1·u is the same vector as u.";
     else if(k===-1)d="the <b>opposite direction</b>, the same length.";
     else if(k<0)d="parallel to u, the <b>opposite direction</b>, "+nn(-k)+" times as long.";
     else d="parallel to u, the same direction, "+nn(k)+" times as long"+(k<1?" (shorter)":"")+".";
     return {box:"k·u = "+nn(k)+"·"+vec(u1,u2)+" = "+vec(w1,w2),
      html:"<b>k·u = "+nn(k)+"·"+vec(u1,u2)+" = ("+nn(k)+"·"+par(u1)+", "+nn(k)+"·"+par(u2)+") = "+vec(w1,w2)+"</b>: "+d+(off?"<br>The arrow k·u runs off the graph.":"")};}
   var s1,s2,name,how;
   if(op==="u + v"){s1=u1+v1;s2=u2+v2;
     F.line(0,0,v1,v2,"g-dash");F.line(v1,v2,s1,s2,"g-dash");
     arrow(F,0,0,u1,u2,"g-vecA","g-arrA");arrow(F,u1,u2,s1,s2,"g-vecB","g-arrB");arrow(F,0,0,s1,s2,"g-vecG","g-arrG");
     if(!uz)lab(u1,u2,"u","g-readA");if(!vz){var L=Math.sqrt(v1*v1+v2*v2);F.label(u1+v1/2,u2+v2/2,"v","g-readB",-v2/L*11,v1/L*11+4,"middle");}
     if(!(s1===0&&s2===0))F.label(s1,s2,"u + v","g-readG",6,-6);
     how="("+add(u1,v1)+", "+add(u2,v2)+")";
     if(uz||vz)note=(uz?"u":"v")+" is the zero vector, so u + v = "+(uz?"v":"u")+".";
     else if(u1*v2-u2*v1===0)note="u and v are parallel: the parallelogram is flat.";
     else note="Draw v from the end of u (tip to tail): u + v is a diagonal of the parallelogram on u and v.";
     name="u + v";}
   else{s1=u1-v1;s2=u2-v2;
     arrow(F,0,0,u1,u2,"g-vecA","g-arrA");arrow(F,0,0,v1,v2,"g-vecB","g-arrB");arrow(F,v1,v2,u1,u2,"g-vecG","g-arrG");
     if(!uz)lab(u1,u2,"u","g-readA");if(!vz)lab(v1,v2,"v","g-readB");
     if(!(s1===0&&s2===0))F.label((u1+v1)/2,(u2+v2)/2,"u − v","g-readG",6,-6);
     how="("+sub(u1,v1)+", "+sub(u2,v2)+")";
     if(s1===0&&s2===0)note="u and v are equal, so u − v = (0, 0), the zero vector.";
     else note="u − v goes from the end of v to the end of u.";
     name="u − v";}
   off=!inside(F,s1,s2);
   return {box:name+" = "+vec(s1,s2),html:"u = "+vec(u1,u2)+", v = "+vec(v1,v2)+"<br><b>"+name+" = "+how+" = "+vec(s1,s2)+"</b><br>"+note+(off?" The arrow runs off the graph.":"")};}},

 vec_length:{aria:"interactive graph of the distance AB as the long side of a right triangle",frame:{xmin:-3,xmax:8,ymin:-2,ymax:5.1,xlab:1,ylab:1},
  sliders:[{id:"xB",label:"<i>x</i><sub>B</sub>",min:-2,max:7,step:1,value:5,dec:0},{id:"yB",label:"<i>y</i><sub>B</sub>",min:-1,max:5,step:1,value:4,dec:0}],
  fix:function(P,set){set("xB",Math.round(P.xB));set("yB",Math.round(P.yB));},
  tour:function(){return [{to:{xB:-1,yB:5}},{to:{xB:6,yB:-1},ms:1800},{to:{xB:1,yB:4}},{to:{xB:5,yB:4}}];},
  draw:function(F,P){var xA=1,yA=1,xB=P.xB,yB=P.yB,dx=xB-xA,dy=yB-yA,s=dx*dx+dy*dy;
   F.dot(xA,yA,"g-dot",4);
   if(s===0){F.label(xA,yA,"A = B","g-readA",7,-7);return {box:"B is A: AB = 0",html:"<b>B is the same point as A</b>, so vector AB = (0, 0) and <b>AB = 0</b>. Move B."};}
   if(dx!==0&&dy!==0)el("path",{"class":"g-shadeA",d:"M"+F.sx(xA)+","+F.sy(yA)+" L"+F.sx(xB)+","+F.sy(yA)+" L"+F.sx(xB)+","+F.sy(yB)+" Z"},F.dyn);
   if(dx!==0)F.line(xA,yA,xB,yA,"g-dash");if(dy!==0)F.line(xB,yA,xB,yB,"g-dash");
   F.line(xA,yA,xB,yB,"g-vecA");F.dot(xB,yB,"g-dot2",4);
   if(dx!==0)F.label((xA+xB)/2,yA,nn(Math.abs(dx)),"g-readB",0,dy>0?13:-6,"middle");
   if(dy!==0)F.label(xB,(yA+yB)/2,nn(Math.abs(dy)),"g-readB",dx>=0?5:-5,4,dx>=0?"start":"end");
   F.label(xA,yA,"A(1, 1)","g-readA",dx>=0?-6:6,dy>=0?13:-6,dx>=0?"end":"start");
   F.label(xB,yB,"B("+nn(xB)+", "+nn(yB)+")","g-readB",dx>=0?6:-6,dy>=0?-6:13,dx>=0?"start":"end");
   var root=sqrtText(s),line="AB = √("+sq(dx)+" + "+sq(dy)+") = √("+(dx*dx)+" + "+(dy*dy)+") = "+root;
   var extra=(dx===0||dy===0)?"<br>A and B are on a "+(dx===0?"vertical":"horizontal")+" line, so AB is just the "+(dx===0?"vertical":"horizontal")+" step.":"<br>The steps across and up are the two short sides of a right triangle; AB is the long side.";
   return {box:"AB = "+root,
    html:"vector AB = "+vec(dx,dy)+"<br><b>"+line+"</b>"+extra};}},

 vec_divide:{aria:"interactive graph of the point P a fraction t of the way from A to B",frame:{xmin:-3,xmax:6,ymin:-2,ymax:3.8,xlab:1,ylab:1},
  sliders:[{id:"t",min:0,max:1,step:1/12,value:1/3,fmt:function(v){return fr(Math.round(v*12),12);}},
           {id:"xB",label:"<i>x</i><sub>B</sub>",min:-2,max:6,step:1,value:4,dec:0},{id:"yB",label:"<i>y</i><sub>B</sub>",min:-2,max:3,step:1,value:3,dec:0}],
  fix:function(P,set){set("t",Math.round(P.t*12)/12);set("xB",Math.round(P.xB));set("yB",Math.round(P.yB));},
  tour:function(){return [{to:{t:0},ms:600},{to:{t:1},ms:3600},{to:{t:.5}},{to:{t:1/3}}];},
  draw:function(F,P){var xA=-2,yA=-1,xB=P.xB,yB=P.yB,dx=xB-xA,dy=yB-yA,n=Math.round(P.t*12);
   F.dot(xA,yA,"g-dot",4);
   if(dx===0&&dy===0){F.label(xA,yA,"A = B","g-readA",7,-7);return {box:"B is A: every t gives A",html:"<b>B is the same point as A</b>, so vector AB = (0, 0) and every <i>t</i> gives the point A. Move B."};}
   F.line(xA,yA,xB,yB,"g-sec");
   [4,6,8].forEach(function(m){F.dot(xA+m/12*dx,yA+m/12*dy,"g-open",2.6);});
   var mx=(xA+xB)/2,my=(yA+yB)/2,L=Math.sqrt(dx*dx+dy*dy);
   if(n!==6)F.label(mx,my,"M","g-lbl",dy/L*12,-dx/L*12+4,"middle");
   var px=xA+n/12*dx,py=yA+n/12*dy;
   if(n>0)arrow(F,xA,yA,px,py,"g-vecA","g-arrA");
   F.dot(xB,yB,"g-dot",4);
   F.label(xA,yA,"A(−2, −1)","g-readA",dx>=0?-6:6,dy>=0?13:-6,dx>=0?"end":"start");
   F.label(xB,yB,"B("+nn(xB)+", "+nn(yB)+")","g-readB",dx>=0?6:-6,dy>=0?-6:13,dx>=0?"start":"end");
   if(n>0&&n<12){F.dot(px,py,"g-dot2",4.4);F.label(px,py,n===6?"P = M":"P","g-readG",-dy/L*12,dx/L*12+4,"middle");}
   var X=fr(12*xA+n*dx,12),Y=fr(12*yA+n*dy,12),T=fr(n,12),pt="("+X+", "+Y+")";
   var calc="P = ("+nn(xA)+" + "+T+"·"+par(dx)+", "+nn(yA)+" + "+T+"·"+par(dy)+") = <b>"+pt+"</b>";
   if(n===0)calc="P = A = <b>"+pt+"</b>";if(n===12)calc="P = A + vector AB = B = <b>"+pt+"</b>";
   var what=n===0?"<b>t = 0: P is A.</b>":n===12?"<b>t = 1: P is B.</b>":n===6?"<b>t = 1/2: P is the midpoint M of [AB].</b>":TW[n]?"P is "+TW[n]+" of the way from A to B.":"P is "+T+" of the way from A to B.";
   return {box:"t = "+T+": P = "+pt,html:"vector AB = "+vec(dx,dy)+"<br>"+(n===0||n===12?"":"<i>t</i> = "+T+": ")+calc+"<br>"+what};}},

 vec_parallel:{aria:"interactive graph of the parallel test for vectors and for three points on one line",frame:{xmin:-2,xmax:8,ymin:-1.5,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"xC",label:"<i>x</i><sub>C</sub>",min:-1,max:7,step:1,value:6,dec:0},{id:"yC",label:"<i>y</i><sub>C</sub>",min:-1,max:5,step:.5,value:2.5,dec:1},
           {id:"k",min:-2,max:6,step:.5,value:1,dec:1}],
  choice:{id:"mode",label:"what to test",options:["A, B, C collinear?","find k"],value:"A, B, C collinear?"},
  fix:function(P,set){set("xC",Math.round(P.xC));set("yC",Math.round(P.yC*2)/2);set("k",Math.round(P.k*2)/2);},
  tour:function(P){return P.mode==="find k"?[{to:{k:-2}},{to:{k:6},ms:2600},{to:{k:2}}]:[{to:{xC:6,yC:0}},{to:{yC:5},ms:2600},{to:{yC:4}}];},
  draw:function(F,P){
   if(P.mode==="find k"){var k=P.k,t=2*k-4;
     F.dot(0,0,"g-dot",3);arrow(F,0,0,1,2,"g-vecB","g-arrB");arrow(F,0,0,k,4,"g-vecA","g-arrA");
     F.label(1,2,"(1, 2)","g-readB",6,10);F.label(k,4,"("+nn(k)+", 4)","g-readA",k>=0?6:-6,-4,k>=0?"start":"end");
     var res=t===0?" = 0: <b class='okc'>parallel</b>. ("+nn(k)+", 4) = 2·(1, 2).":" = "+nn(t)+" ≠ 0: <b class='noc'>not parallel</b>.";
     return {box:"ad − bc = "+par(k)+"·2 − 4·1 = "+nn(t)+(t===0?": parallel":" ≠ 0"),
      html:"(<i>a</i>, <i>b</i>) = ("+nn(k)+", 4) and (<i>c</i>, <i>d</i>) = (1, 2)<br><b><i>ad</i> − <i>bc</i> = "+par(k)+"·2 − 4·1</b>"+res+"<br>With <i>k</i> in it, the test is 2<i>k</i> − 4 = 0, so <i>k</i> = 2."};}
   var xC=P.xC,yC=P.yC,c=xC,d=yC-1,t=2*d-1*c;
   F.line(-2,0,8,5,"g-ghost");
   F.dot(0,1,"g-dot",4);F.dot(2,2,"g-dot",4);
   if(c===0&&d===0){F.label(0,1,"A = C","g-readA",-6,-7,"end");return {box:"C is A: vector AC = (0, 0)",html:"<b>C is the same point as A</b>, so vector AC = (0, 0). Move C."};}
   arrow(F,0,1,xC,yC,"g-vecB","g-arrB");arrow(F,0,1,2,2,"g-vecA","g-arrA");F.dot(xC,yC,"g-dot2",4);
   F.label(0,1,"A","g-readA",-5,-6,"end");F.label(2,2,"B","g-readA",0,15,"middle");F.label(xC,yC,"C("+nn(xC)+", "+nn(yC)+")","g-readB",6,-6,xC>5?"end":"start");
   var res;
   if(t===0){var m=c/2,mt=m===1?"C is B.":m<0?"vector AC = "+nn(m)+"·vector AB: the opposite direction, but still parallel.":"vector AC = "+nn(m)+"·vector AB.";
     res=" = 0: <b class='okc'>parallel</b>, so A, B and C are <b class='okc'>collinear</b>. "+mt;}
   else res=" = "+nn(t)+" ≠ 0: not parallel, so A, B and C are <b class='noc'>not collinear</b>.";
   return {box:"ad − bc = 2·"+par(d)+" − 1·"+par(c)+" = "+nn(t)+(t===0?": collinear":" ≠ 0"),
    html:"vector AB = (<i>a</i>, <i>b</i>) = (2, 1), vector AC = (<i>c</i>, <i>d</i>) = "+vec(c,d)+"<br><b><i>ad</i> − <i>bc</i> = 2·"+par(d)+" − 1·"+par(c)+"</b>"+res};}}
};
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_v1" */
  var mark='[data-s67="s6_m5_v1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
