/* 5p_complex_numbers: the graphs of a lesson written without a sheet (Phase 5, plan section 20). The engine (frame,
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
/* ---------- 5p_complex_numbers ---------- */
function arrow(F,x1,y1,x2,y2,cls,acls,parent){
  var X1=F.sx(x1),Y1=F.sy(y1),X2=F.sx(x2),Y2=F.sy(y2),dx=X2-X1,dy=Y2-Y1,L=Math.sqrt(dx*dx+dy*dy);
  if(L<1)return null;
  var ux=dx/L,uy=dy/L,hl=Math.min(9,L*.6),hw=hl*.45,bx=X2-ux*hl,by=Y2-uy*hl,g=parent||F.dyn;
  el("line",{"class":cls,x1:X1,y1:Y1,x2:X2-ux*hl*.6,y2:Y2-uy*hl*.6},g);
  el("path",{"class":acls,d:"M"+X2.toFixed(1)+","+Y2.toFixed(1)+" L"+(bx-uy*hw).toFixed(1)+","+(by+ux*hw).toFixed(1)+" L"+(bx+uy*hw).toFixed(1)+","+(by-ux*hw).toFixed(1)+" Z"},g);
  return true;}
function arc(F,r,t0,t1,cls){var n=48,d="";for(var i=0;i<=n;i++){var t=t0+(t1-t0)*i/n;d+=(i?" L":"M")+F.sx(r*Math.cos(t)).toFixed(1)+","+F.sy(r*Math.sin(t)).toFixed(1);}return el("path",{"class":cls,d:d,fill:"none"},F.dyn);}
function circle(F,r,cls){return arc(F,r,0,2*Math.PI,cls);}
/* a + bi as text */
function cx(a,b,d){d=d==null?2:d;var A=Math.abs(a)<1e-9?0:a,B=Math.abs(b)<1e-9?0:b;
  if(B===0)return num(A,d);var bs=Math.abs(B)===1?"":num(Math.abs(B),d);var im=bs+I("i");
  if(A===0)return (B<0?MINUS:"")+im;return num(A,d)+(B<0?" "+MINUS+" ":" + ")+im;}
/* an angle in ]-pi, pi] as a multiple of pi when it is one of k pi/12 */
function ang(t){var w=Math.atan2(Math.sin(t),Math.cos(t));if(w<=-Math.PI+1e-9)w=Math.PI;var k=Math.round(w/(Math.PI/12));
  if(Math.abs(w-k*Math.PI/12)>1e-6)return fx(w,3);if(k===0)return "0";
  var g=function(p,q){return q?g(q,p%q):p;},n=Math.abs(k),dd=g(n,12),p=n/dd,q=12/dd;
  return (k<0?MINUS:"")+(p===1?"":p)+"π"+(q===1?"":"/"+q);}
function wrap(t){var w=Math.atan2(Math.sin(t),Math.cos(t));return w<=-Math.PI+1e-9?Math.PI:w;}
/* a negative part in brackets before it is squared */
function par(v){return v<0?"("+num(v,1)+")":num(v,1);}
/* k pi/12 as a multiple of pi, not reduced to ]-pi, pi] */
function angk(k){if(k===0)return "0";var g=function(p,q){return q?g(q,p%q):p;},n=Math.abs(k),dd=g(n,12),p=n/dd,q=12/dd;
  return (k<0?MINUS:"")+(p===1?"":p)+"π"+(q===1?"":"/"+q);}
var DEG=Math.PI/12;
var EXPLORERS={
 /* Key idea 1: points of the complex plane, the conjugate and a sum */
 plane:{aria:"interactive complex plane with two numbers, their sum and the conjugate of the first",
  frame:{xmin:-3.9,xmax:3.9,ymin:-2.5,ymax:2.5,xstep:.5,xlab:1,ystep:.5,ylab:1,xname:"Re",yname:"Im"},
  sliders:[{id:"a",label:"<i>z</i>₁: <i>a</i>",min:-3,max:3,step:.5,value:2,dec:1},{id:"b",label:"<i>z</i>₁: <i>b</i>",min:-2,max:2,step:.5,value:1,dec:1},
           {id:"c",label:"<i>z</i>₂: <i>a</i>",min:-3,max:3,step:.5,value:-1,dec:1},{id:"d",label:"<i>z</i>₂: <i>b</i>",min:-2,max:2,step:.5,value:1,dec:1}],
  fix:function(P,set){["a","b","c","d"].forEach(function(k){set(k,Math.round(P[k]*2)/2);});},
  tour:function(){return [{to:{a:2,b:-1},ms:1200},{to:{c:1,d:1.5},ms:1400},{to:{a:2,b:1,c:-1,d:1},ms:1400}];},
  draw:function(F,P){var a=P.a,b=P.b,c=P.c,d=P.d,s1=a+c,s2=b+d;
   F.line(a,b,s1,s2,"g-dash");F.line(c,d,s1,s2,"g-dash");F.line(a,b,a,-b,"g-dotted");
   arrow(F,0,0,a,b,"g-vecA","g-arrA");arrow(F,0,0,c,d,"g-vecB","g-arrB");
   if(Math.abs(s1)<=3.9&&Math.abs(s2)<=2.5)arrow(F,0,0,s1,s2,"g-vecG","g-arrG");
   F.dot(a,-b,"g-dot2",3.4);F.label(a,b,"z₁","g-readA",5,-5);F.label(c,d,"z₂","g-readB",5,-5);F.label(a,-b,"z̄₁","g-readB",5,12);F.label(s1,s2,"z₁ + z₂","g-readG",5,-5);
   var D=Math.sqrt((a-c)*(a-c)+(b-d)*(b-d));
   var html=I("z")+"₁ = "+cx(a,b,1)+" is the point ("+num(a,1)+", "+num(b,1)+"); "+I("z")+"₂ = "+cx(c,d,1)+" is ("+num(c,1)+", "+num(d,1)+")."+
    "<br><i>z̄</i>₁ = "+cx(a,-b,1)+": the reflection in the real axis. <b>"+I("z")+"₁ + "+I("z")+"₂ = "+cx(s1,s2,1)+"</b>: the fourth corner of the parallelogram (green). Distance "+I("z")+"₁"+I("z")+"₂ = |"+I("z")+"₁ − "+I("z")+"₂| "+eqs(D,3)+".";
   return {box:"z₁ + z₂ = "+cx(s1,s2,1).replace(/<[^>]+>/g,""),html:html};}},

 /* Key idea 2: modulus and argument of a + bi */
 modarg:{aria:"interactive complex plane showing the modulus and the argument of a + bi",
  frame:{xmin:-3.9,xmax:3.9,ymin:-2.5,ymax:2.5,xstep:.5,xlab:1,ystep:.5,ylab:1,xname:"Re",yname:"Im"},
  sliders:[{id:"a",label:"<i>a</i>",min:-3,max:3,step:.5,value:-1,dec:1},{id:"b",label:"<i>b</i>",min:-2,max:2,step:.5,value:1.5,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);set("b",Math.round(P.b*2)/2);},
  tour:function(){return [{to:{a:2,b:1},ms:1200},{to:{a:-2,b:1},ms:1400},{to:{a:-2,b:-1.5},ms:1400},{to:{a:1.5,b:-1.5},ms:1400},{to:{a:-1,b:1.5},ms:1200}];},
  draw:function(F,P){var a=P.a,b=P.b,r=Math.sqrt(a*a+b*b);
   if(r<1e-9)return {box:"z = 0: modulus 0, no argument",html:"<b>"+I("z")+" = 0</b>: its modulus is 0, and it has no argument. Move "+I("a")+" or "+I("b")+"."};
   var t=wrap(Math.atan2(b,a));F.line(a,0,a,b,"g-dotted");F.line(0,b,a,b,"g-dotted");
   arc(F,Math.min(.8,r*.6),0,t,"g-tan");arrow(F,0,0,a,b,"g-vecA","g-arrA");F.label(a,b,"z","g-readA",5,-5);
   var q=a>0&&b>0?"first":a<0&&b>0?"second":a<0&&b<0?"third":a>0&&b<0?"fourth":"an axis";
   var al=Math.atan(Math.abs(b/(a||1e-12)));
   var html="<b>"+I("z")+" = "+cx(a,b,1)+"</b>: |"+I("z")+"| = √("+par(a)+"² + "+par(b)+"²) "+eqs(r,3)+"."+
    (q==="an axis"?"<br>"+I("z")+" is on an axis, so its argument is "+ang(t)+".":
     "<br>Quadrant: "+q+". tan α = |"+num(b,1)+"/"+num(a,1)+"| gives α ≈ "+fx(al,3)+", so <b>arg "+I("z")+" = "+ang(t)+(ang(t).indexOf("π")>=0?" ≈ "+fx(t,3):"")+"</b> (in ]−π, π]).");
   return {box:"|z| ≈ "+fx(r,3)+", arg z = "+ang(t).replace(/<[^>]+>/g,""),html:html};}},

 /* Key idea 3: r(cos t + i sin t) to a + bi */
 polar:{aria:"interactive complex plane building r times (cos theta plus i sin theta) from r and theta",
  frame:{xmin:-3.9,xmax:3.9,ymin:-2.5,ymax:2.5,xstep:.5,xlab:1,ystep:.5,ylab:1,xname:"Re",yname:"Im"},
  sliders:[{id:"r",label:"<i>r</i>",min:.5,max:2.4,step:.1,value:2,dec:1},{id:"k",label:"<span class=\"nc\">θ</span> (× <span class=\"nc\">π</span>/12)",min:-11,max:12,step:1,value:4,dec:0}],
  fix:function(P,set){set("r",Math.round(P.r*10)/10);set("k",Math.round(P.k));},
  tour:function(){return [{to:{k:-11},ms:600},{to:{k:12},ms:5200},{to:{k:4},ms:1400}];},
  draw:function(F,P){var r=P.r,t=P.k*DEG,a=r*Math.cos(t),b=r*Math.sin(t);
   circle(F,r,"g-ghost");F.line(a,0,a,b,"g-dotted");F.line(0,0,a,0,"g-vecB");arc(F,Math.min(.7,r*.5),0,t,"g-tan");
   arrow(F,0,0,a,b,"g-vecA","g-arrA");F.label(a,b,"z","g-readA",5,-5);
   var html="<b>"+I("z")+" = "+num(r,1)+"(cos "+ang(t)+" + "+I("i")+" sin "+ang(t)+")</b>.<br>"+I("a")+" = "+I("r")+" cos θ "+eqs(a,3)+" and "+I("b")+" = "+I("r")+" sin θ "+eqs(b,3)+", so "+I("z")+" ≈ "+cx(+a.toFixed(3),+b.toFixed(3),3)+".";
   return {box:"r = "+num(r,1)+", θ = "+ang(t)+": z ≈ "+cx(+a.toFixed(3),+b.toFixed(3),3).replace(/<[^>]+>/g,""),html:html};}},

 /* Key idea 4: e^(i theta) on the unit circle */
 euler:{aria:"interactive unit circle with the point e to the i theta, its cosine and its sine",
  frame:{xmin:-1.95,xmax:1.95,ymin:-1.25,ymax:1.25,xstep:.25,xlab:.5,ystep:.25,ylab:.5,xname:"Re",yname:"Im"},
  sliders:[{id:"k",label:"<span class=\"nc\">θ</span> (× <span class=\"nc\">π</span>/12)",min:-11,max:12,step:1,value:2,dec:0}],
  fix:function(P,set){set("k",Math.round(P.k));},
  tour:function(){return [{to:{k:0},ms:600},{to:{k:12},ms:4000},{to:{k:-11},ms:4000},{to:{k:2},ms:1200}];},
  draw:function(F,P){var t=P.k*DEG,c=Math.cos(t),s=Math.sin(t);
   circle(F,1,"g-curve");F.line(c,0,c,s,"g-vecB");F.line(0,0,c,0,"g-vecG");arc(F,.3,0,t,"g-tan");arrow(F,0,0,c,s,"g-vecA","g-arrA");
   F.label(c,s,"e^(iθ)","g-readA",6,-6);
   var html="<b>"+I("e")+"<sup>"+I("i")+"θ</sup> = cos θ + "+I("i")+" sin θ</b> with θ = "+ang(t)+": cos θ "+eqs(c,3)+" (green), sin θ "+eqs(s,3)+" (teal), modulus 1."+
    (P.k===12?"<br><b>θ = π: "+I("e")+"<sup>"+I("i")+"π</sup> = −1</b>, so "+I("e")+"<sup>"+I("i")+"π</sup> + 1 = 0 (Euler’s identity).":P.k===6?"<br>θ = π/2: "+I("e")+"<sup>"+I("i")+"π/2</sup> = "+I("i")+".":"");
   return {box:"θ = "+ang(t)+": e^(iθ) ≈ "+cx(+c.toFixed(3),+s.toFixed(3),3).replace(/<[^>]+>/g,""),html:html};}},

 /* Key idea 5: a product turns and stretches */
 product:{aria:"interactive complex plane with two numbers in exponential form and their product",
  frame:{xmin:-7.8,xmax:7.8,ymin:-5,ymax:5,xstep:1,xlab:2,ystep:1,ylab:2,xname:"Re",yname:"Im"},
  sliders:[{id:"r1",label:"<i>r</i>₁",min:.5,max:2.5,step:.5,value:2,dec:1},{id:"k1",label:"<span class=\"nc\">θ</span>₁ (× <span class=\"nc\">π</span>/12)",min:-11,max:12,step:1,value:3,dec:0},
           {id:"r2",label:"<i>r</i>₂",min:.5,max:2,step:.5,value:1.5,dec:1},{id:"k2",label:"<span class=\"nc\">θ</span>₂ (× <span class=\"nc\">π</span>/12)",min:-11,max:12,step:1,value:2,dec:0}],
  fix:function(P,set){["r1","r2"].forEach(function(k){set(k,Math.round(P[k]*2)/2);});["k1","k2"].forEach(function(k){set(k,Math.round(P[k]));});},
  tour:function(){return [{to:{k2:0},ms:900},{to:{k2:12},ms:3600},{to:{r2:2},ms:900},{to:{k2:2,r2:1.5},ms:1200}];},
  draw:function(F,P){var t1=P.k1*DEG,t2=P.k2*DEG,R=P.r1*P.r2,T=t1+t2,K=P.k1+P.k2;
   var sumtxt=angk(P.k1)+(P.k2<0?" "+MINUS+" "+angk(-P.k2):" + "+angk(P.k2))+" = "+angk(K)+
    (K>12?"; subtract 2π: "+ang(T):K<=-12?"; add 2π: "+ang(T):"")+" in ]−π, π]";
   arrow(F,0,0,P.r1*Math.cos(t1),P.r1*Math.sin(t1),"g-vecA","g-arrA");arrow(F,0,0,P.r2*Math.cos(t2),P.r2*Math.sin(t2),"g-vecB","g-arrB");
   arrow(F,0,0,R*Math.cos(T),R*Math.sin(T),"g-vecG","g-arrG");
   F.label(P.r1*Math.cos(t1),P.r1*Math.sin(t1),"z₁","g-readA",5,-5);F.label(P.r2*Math.cos(t2),P.r2*Math.sin(t2),"z₂","g-readB",5,-5);F.label(R*Math.cos(T),R*Math.sin(T),"z₁z₂","g-readG",5,-5);
   var html=I("z")+"₁ = "+num(P.r1,1)+I("e")+"<sup>"+I("i")+"("+ang(t1)+")</sup>, "+I("z")+"₂ = "+num(P.r2,1)+I("e")+"<sup>"+I("i")+"("+ang(t2)+")</sup>."+
    "<br><b>"+I("z")+"₁"+I("z")+"₂ = "+num(R,2)+I("e")+"<sup>"+I("i")+"("+ang(T)+")</sup></b>: multiply the moduli ("+num(P.r1,1)+" × "+num(P.r2,1)+"), add the arguments; "+sumtxt+"."+
    "<br>Multiplying by "+I("z")+"₂ turns "+I("z")+"₁ by "+ang(t2)+" and stretches it by "+num(P.r2,1)+".";
   return {box:"z₁z₂ = "+num(R,2)+"·e^(i·"+ang(T)+")",html:html};}},

 /* Key idea 6: the powers z, z^2, ..., z^n */
 powers:{aria:"interactive complex plane with the powers of a complex number, which turn and grow or shrink",
  frame:{xmin:-3.9,xmax:3.9,ymin:-2.5,ymax:2.5,xstep:.5,xlab:1,ystep:.5,ylab:1,xname:"Re",yname:"Im"},
  sliders:[{id:"r",label:"<i>r</i>",min:.8,max:1.2,step:.05,value:1.1,dec:2},{id:"k",label:"<span class=\"nc\">θ</span> (× <span class=\"nc\">π</span>/12)",min:1,max:6,step:1,value:2,dec:0},{id:"n",label:"power <i>n</i>",min:1,max:12,step:1,value:6,dec:0}],
  fix:function(P,set){set("r",Math.round(P.r*20)/20);set("k",Math.round(P.k));set("n",Math.round(P.n));},
  tour:function(){return [{to:{n:1},ms:500},{to:{n:12},ms:4800},{to:{r:1},ms:1000},{to:{r:1.1,n:6},ms:1200}];},
  draw:function(F,P){var r=P.r,t=P.k*DEG,n=P.n,j,pts=[];circle(F,1,"g-ghost");
   for(j=1;j<=n;j++){var m=Math.pow(r,j),x=m*Math.cos(j*t),y=m*Math.sin(j*t);pts.push([x,y]);}
   for(j=1;j<pts.length;j++)F.line(pts[j-1][0],pts[j-1][1],pts[j][0],pts[j][1],"g-dash");
   pts.forEach(function(p,i){F.dot(p[0],p[1],i===pts.length-1?"g-dot":"g-dot2",i===pts.length-1?4:2.8);});
   var M=Math.pow(r,n),T=n*t;F.label(pts[n-1][0],pts[n-1][1],"z"+sup(n),"g-readA",5,-5);
   var html=I("z")+" = "+num(r,2)+I("e")+"<sup>"+I("i")+"("+ang(t)+")</sup>. <b>"+I("z")+sup(n)+" = "+num(r,2)+sup(n)+I("e")+"<sup>"+I("i")+"·"+n+"("+ang(t)+")</sup></b> "+eqs(M,3)+"·"+I("e")+"<sup>"+I("i")+"("+ang(T)+")</sup>."+
    "<br>Each power turns by "+ang(t)+" and multiplies the distance from O by "+num(r,2)+(r>1?": the points spiral out.":r<1?": the points spiral in.":": they stay on the unit circle.");
   return {box:"z^"+n+" ≈ "+fx(M,3)+"·e^(i·"+ang(T)+")",html:html};}}
};
var FIGS={};

function init(){
  var mark='[data-s67="5p_complex_numbers"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
