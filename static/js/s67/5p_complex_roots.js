/* 5p_complex_roots: the graphs of a lesson written without a sheet (Phase 5, plan section 20). The engine (frame,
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
/* ---------- 5p_complex_roots ---------- */
function arrow(F,x1,y1,x2,y2,cls,acls,parent){
  var X1=F.sx(x1),Y1=F.sy(y1),X2=F.sx(x2),Y2=F.sy(y2),dx=X2-X1,dy=Y2-Y1,L=Math.sqrt(dx*dx+dy*dy);
  if(L<1)return null;
  var ux=dx/L,uy=dy/L,hl=Math.min(9,L*.6),hw=hl*.45,bx=X2-ux*hl,by=Y2-uy*hl,g=parent||F.dyn;
  el("line",{"class":cls,x1:X1,y1:Y1,x2:X2-ux*hl*.6,y2:Y2-uy*hl*.6},g);
  el("path",{"class":acls,d:"M"+X2.toFixed(1)+","+Y2.toFixed(1)+" L"+(bx-uy*hw).toFixed(1)+","+(by+ux*hw).toFixed(1)+" L"+(bx+uy*hw).toFixed(1)+","+(by-ux*hw).toFixed(1)+" Z"},g);
  return true;}
function arc(F,r,t0,t1,cls){var n=64,d="";for(var i=0;i<=n;i++){var t=t0+(t1-t0)*i/n;d+=(i?" L":"M")+F.sx(r*Math.cos(t)).toFixed(1)+","+F.sy(r*Math.sin(t)).toFixed(1);}return el("path",{"class":cls,d:d,fill:"none"},F.dyn);}
function circle(F,r,cls){return arc(F,r,0,2*Math.PI,cls);}
function cx(a,b,d){d=d==null?3:d;var A=Math.abs(a)<5e-4?0:a,B=Math.abs(b)<5e-4?0:b;
  if(B===0)return num(A,d);var bs=Math.abs(Math.abs(B)-1)<5e-4?"":num(Math.abs(B),d);var im=bs+I("i");
  if(A===0)return (B<0?MINUS:"")+im;return num(A,d)+(B<0?" "+MINUS+" ":" + ")+im;}
function wrap(t){var w=Math.atan2(Math.sin(t),Math.cos(t));return w<=-Math.PI+1e-9?Math.PI:w;}
function ang(t){var w=wrap(t),q=[1,2,3,4,5,6,8,10,12,24],i;
  if(Math.abs(w)<1e-9)return "0";
  for(i=0;i<q.length;i++){var p=w*q[i]/Math.PI,k=Math.round(p);if(Math.abs(p-k)<1e-7){var s=(k<0?MINUS:"")+(Math.abs(k)===1?"":Math.abs(k))+"π"+(q[i]===1?"":"/"+q[i]);return s;}}
  return fx(w,3);}
function poly(F,pts,cls){return el("path",{"class":cls,d:"M"+pts.map(function(p){return F.sx(p[0]).toFixed(1)+","+F.sy(p[1]).toFixed(1);}).join(" L")+" Z"},F.dyn);}
var DEG=Math.PI/12;
var EQS={
 "z³ = 8i":{n:3,R:8,al:Math.PI/2},"z⁴ = −16":{n:4,R:16,al:Math.PI},"z⁵ = 32":{n:5,R:32,al:0},"z⁶ = 64":{n:6,R:64,al:0}
};
var EXPLORERS={
 /* Key idea 1: the two square roots of a */
 sqroot:{aria:"interactive complex plane with a number a and its two square roots",
  frame:{xmin:-6.2,xmax:6.2,ymin:-4,ymax:4,xstep:1,xlab:2,ystep:1,ylab:2,xname:"Re",yname:"Im"},
  sliders:[{id:"R",label:"|<i>a</i>|",min:.5,max:4,step:.5,value:4,dec:1},{id:"k",label:"arg <i>a</i> (× <span class=\"nc\">π</span>/12)",min:-11,max:12,step:1,value:6,dec:0}],
  fix:function(P,set){set("R",Math.round(P.R*2)/2);set("k",Math.round(P.k));},
  tour:function(){return [{to:{k:-11},ms:700},{to:{k:12},ms:5600},{to:{k:6},ms:1400}];},
  draw:function(F,P){var R=P.R,al=P.k*DEG,r=Math.sqrt(R),t=al/2;
   circle(F,r,"g-ghost");arrow(F,0,0,R*Math.cos(al),R*Math.sin(al),"g-vecA","g-arrA");F.label(R*Math.cos(al),R*Math.sin(al),"a","g-readA",5,-5);
   arrow(F,0,0,r*Math.cos(t),r*Math.sin(t),"g-vecB","g-arrB");arrow(F,0,0,-r*Math.cos(t),-r*Math.sin(t),"g-vecB","g-arrB");
   F.dot(r*Math.cos(t),r*Math.sin(t),"g-dot",4);F.dot(-r*Math.cos(t),-r*Math.sin(t),"g-dot",4);
   var html=I("a")+" = "+(R===1?"":num(R,1))+I("e")+"<sup>"+I("i")+"("+ang(al)+")</sup>. <b>"+I("z")+"² = "+I("a")+": "+I("z")+" = ±"+(R===4?"2":R===1?"":"√"+num(R,1))+I("e")+"<sup>"+I("i")+"("+ang(t)+")</sup></b>: the square root of the modulus, half the argument."+
    "<br>The roots are "+cx(r*Math.cos(t),r*Math.sin(t))+" and "+cx(-r*Math.cos(t),-r*Math.sin(t))+": opposite points of the circle of radius √"+num(R,1)+(Math.abs(r-Math.round(r))<1e-9?" = "+Math.round(r):"")+".";
   var zs=cx(r*Math.cos(t),r*Math.sin(t)).replace(/<[^>]+>/g,"");
   return {box:"z = ±"+(/ [+−] /.test(zs)?"("+zs+")":zs),html:html};}},

 /* Key idea 2: the nth roots of unity */
 unity:{aria:"interactive complex plane with the n-th roots of unity, the vertices of a regular polygon on the unit circle",
  frame:{xmin:-1.95,xmax:1.95,ymin:-1.25,ymax:1.25,xstep:.25,xlab:.5,ystep:.25,ylab:.5,xname:"Re",yname:"Im"},
  sliders:[{id:"n",label:"<i>n</i>",min:2,max:12,step:1,value:3,dec:0}],
  fix:function(P,set){set("n",Math.round(P.n));},
  tour:function(){return [{to:{n:2},ms:500},{to:{n:12},ms:5000},{to:{n:3},ms:1200}];},
  draw:function(F,P){var n=P.n,pts=[],k;circle(F,1,"g-ghost");
   for(k=0;k<n;k++)pts.push([Math.cos(2*k*Math.PI/n),Math.sin(2*k*Math.PI/n)]);
   if(n>2)poly(F,pts,"g-shadeA");else F.line(-1,0,1,0,"g-vecA");
   pts.forEach(function(p,i){F.dot(p[0],p[1],i===0?"g-dot2":"g-dot",3.6);if(n<=6)F.label(p[0],p[1],"z"+["₀","₁","₂","₃","₄","₅"][i],"g-readA",p[0]>=0?5:-16,p[1]>=0?-5:12);});
   var list=n<=6?pts.map(function(p){return cx(p[0],p[1]);}).join(", "):"";
   var html="<b>"+I("z")+sup(n)+" = 1</b>: "+n+" roots "+I("z")+"<sub>"+I("k")+"</sub> = "+I("e")+"<sup>2"+I("k")+"π"+I("i")+"/"+n+"</sup>, "+I("k")+" = 0, …, "+(n-1)+(list?": "+list:"")+"."+
    "<br>They are the vertices of a regular "+n+"-gon on the unit circle, one at 1 (teal); each is the previous one turned by 2π/"+n+". Their sum is 0.";
   return {box:n+" roots, turns of 2π/"+n,html:html};}},

 /* Key idea 3: the n roots of z^n = R e^(i alpha) */
 nroots:{aria:"interactive complex plane with the n roots of z to the n equals a, on a circle",
  frame:{xmin:-3.1,xmax:3.1,ymin:-2,ymax:2,xstep:.5,xlab:1,ystep:.5,ylab:1,xname:"Re",yname:"Im"},
  sliders:[{id:"n",label:"<i>n</i>",min:2,max:8,step:1,value:3,dec:0},{id:"R",label:"|<i>a</i>|",min:1,max:8,step:1,value:8,dec:0},{id:"k",label:"arg <i>a</i> (× <span class=\"nc\">π</span>/12)",min:-11,max:12,step:1,value:6,dec:0}],
  fix:function(P,set){set("n",Math.round(P.n));set("R",Math.round(P.R));set("k",Math.round(P.k));},
  tour:function(){return [{to:{k:-11},ms:700},{to:{k:12},ms:4800},{to:{k:6},ms:1000},{to:{n:6},ms:1400},{to:{n:3},ms:1000}];},
  draw:function(F,P){var n=P.n,R=P.R,al=P.k*DEG,r=Math.pow(R,1/n),pts=[],j;circle(F,r,"g-ghost");
   for(j=0;j<n;j++){var t=al/n+2*j*Math.PI/n;pts.push([r*Math.cos(t),r*Math.sin(t),t]);}
   if(n>2)poly(F,pts,"g-shadeA");else F.line(pts[0][0],pts[0][1],pts[1][0],pts[1][1],"g-vecA");
   pts.forEach(function(p,i){F.dot(p[0],p[1],i===0?"g-dot2":"g-dot",3.6);});
   var html=I("a")+" = "+(R===1?"":R)+I("e")+"<sup>"+I("i")+"("+ang(al)+")</sup>. <b>"+I("z")+sup(n)+" = "+I("a")+"</b>: "+I("r")+" = "+(n===2?"√":sup(n)+"√")+R+" "+eqs(r,3)+", θ = ("+ang(al)+" + 2"+I("k")+"π)/"+n+"."+
    "<br>Arguments: "+pts.map(function(p){return ang(p[2]);}).join(", ")+". The first root (teal) is at "+ang(al/n)+"; the others follow by turns of 2π/"+n+".";
   return {box:"z^"+n+" = a: r ≈ "+fx(r,3)+", first at "+ang(al/n).replace(/<[^>]+>/g,""),html:html};}},

 /* Key idea 4: building the polygon one turn at a time */
 build:{aria:"interactive complex plane drawing the solutions of an equation z to the n equals a one at a time, by turns of 2 pi over n",
  frame:{xmin:-3.1,xmax:3.1,ymin:-2,ymax:2,xstep:.5,xlab:1,ystep:.5,ylab:1,xname:"Re",yname:"Im"},
  choice:{id:"e",label:"equation",options:["z³ = 8i","z⁴ = −16","z⁵ = 32","z⁶ = 64"],value:"z³ = 8i"},
  sliders:[{id:"m",label:"roots drawn",min:1,max:6,step:1,value:1,dec:0}],
  fix:function(P,set){set("m",Math.min(EQS[P.e].n,Math.max(1,Math.round(P.m))));},
  tour:function(P){return [{to:{m:1},ms:500},{to:{m:EQS[P.e].n},ms:3000}];},
  draw:function(F,P){var Q=EQS[P.e],n=Q.n,r=Math.pow(Q.R,1/n),m=P.m,pts=[],j;circle(F,r,"g-ghost");
   for(j=0;j<n;j++){var t=Q.al/n+2*j*Math.PI/n;pts.push([r*Math.cos(t),r*Math.sin(t),t]);}
   if(m===n&&n>2)poly(F,pts,"g-shadeA");
   for(j=0;j<m;j++){if(j>0)arc(F,r*.35,pts[j-1][2],pts[j][2],"g-tan");arrow(F,0,0,pts[j][0],pts[j][1],j===0?"g-vecB":"g-vecA",j===0?"g-arrB":"g-arrA");}
   var html="<b>"+P.e+"</b>: radius "+(n===2?"√":sup(n)+"√")+Q.R+" = "+num(r,3)+"; the first root at ("+ang(Q.al)+")/"+n+" = "+ang(Q.al/n)+" (teal), then turns of 2π/"+n+"."+
    "<br>Drawn: "+pts.slice(0,m).map(function(p){return cx(p[0],p[1]);}).join(", ")+(m===n?". <b>All "+n+" roots: a regular "+n+"-gon.</b>":". Move the slider to add the next one.");
   return {box:m+" of "+n+" roots drawn",html:html};}}
};
var FIGS={};

function init(){
  var mark='[data-s67="5p_complex_roots"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
