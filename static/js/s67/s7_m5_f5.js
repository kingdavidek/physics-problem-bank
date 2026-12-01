/* s7_m5_f5: the graphs of S7_M5_F5, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- F5 helpers ---------- */
var NB=" ";
function grp(s){return s.replace(/^(−?)(\d+)/,function(m,sg,d){return d.length>4?sg+d.replace(/\B(?=(\d{3})+(?!\d))/g,NB):m;});}
function nm(v,d){return grp(num(v,d));}
function isEx(v,d){var p=Math.pow(10,d);return Math.abs(v-Math.round(v*p)/p)<1e-9;}
function eqs(v,d){return (isEx(v,d)?"= ":"≈ ")+nm(v,d);}
function snap(v,st){return Math.round(v/st)*st;}
function clamp(v,a,b){return Math.max(a,Math.min(b,v));}
var SUP={1:"",2:"²",3:"³",4:"⁴"};
function xn(n,ital){return (ital?I("x"):"x")+SUP[n];}
/* a simple axis frame whose scale changes with the window (canvas mode) */
function nice(r){var e=Math.pow(10,Math.floor(Math.log10(r))),f=r/e;return (f<1.5?1:f<3?2:f<7?5:10)*e;}
function dynAxes(F,x0,x1,y0,y1){
 var L=48,R=326,T=16,B=222,el2=F.el,g=F.dyn;
 var sx=function(x){return L+(x-x0)/(x1-x0)*(R-L);},sy=function(y){return B-(y-y0)/(y1-y0)*(B-T);};
 var xs=nice((x1-x0)/6),ys=nice((y1-y0)/5),eps=1e-9,dx=xs<1?1:0,dy=ys<1?(ys<0.1?2:1):0;
 for(var x=Math.ceil(x0/xs)*xs;x<=x1+eps;x+=xs){el2("line",{"class":"g-grid",x1:sx(x),y1:B,x2:sx(x),y2:T},g);el2("text",{"class":"g-lbl",x:sx(x),y:B+12,"text-anchor":"middle"},g,nm(x,dx));}
 for(var y=Math.ceil(y0/ys)*ys;y<=y1+eps;y+=ys){el2("line",{"class":"g-grid",x1:L,y1:sy(y),x2:R,y2:sy(y)},g);if(Math.abs(y)>eps)el2("text",{"class":"g-lbl",x:L-4,y:sy(y)+3.3,"text-anchor":"end"},g,nm(y,dy));}
 var ay=sy(Math.max(0,y0));el2("line",{"class":"g-axis",x1:L,y1:ay,x2:R+6,y2:ay},g);el2("line",{"class":"g-axis",x1:L,y1:B,x2:L,y2:T-6},g);
 el2("text",{"class":"g-name",x:R+8,y:ay-5,"text-anchor":"end"},g,"x");el2("text",{"class":"g-name",x:L+6,y:T-4},g,"y");
 function path(f,cls){var d="",pen=false;for(var i=0;i<=240;i++){var xx=x0+(x1-x0)*i/240,yy=f(xx);if(!isFinite(yy)||yy>y1||yy<y0){pen=false;continue;}d+=(pen?" L":" M")+sx(xx).toFixed(1)+","+sy(yy).toFixed(1);pen=true;}return el2("path",{"class":cls,d:d},g);}
 return {sx:sx,sy:sy,path:path,L:L,R:R,T:T,B:B};
}

/* ---------- the explorers ---------- */
var EXPLORERS={
 /* Key idea 1: the same form, different answers */
 forms:{aria:"interactive graph: two pieces that both tend to plus infinity, and their difference or sum",frame:{xmin:0,xmax:10,ymin:-20,ymax:20,xlab:1,ystep:5,ylab:5},
  choice:{id:"f",label:"expression",options:["(x + 3) − x","x² − x","x − x²","x² + x"],value:"(x + 3) − x"},
  sliders:[{id:"x",label:"<i>x</i>",min:0,max:10,step:.5,value:2,dec:1}],
  fix:function(P,set){set("x",clamp(snap(P.x,.5),0,10));},
  tour:function(){return [{to:{x:0},ms:500},{to:{x:5},ms:1800},{to:{x:10},ms:1800}];},
  draw:function(F,P){var x=P.x,c=P.f,xi=I("x"),u,v,un,vn,r,name,plus=false,lim,rew;
   if(c==="(x + 3) − x"){u=function(t){return t+3;};v=function(t){return t;};un=xi+" + 3";vn=xi;name="("+xi+" + 3) − "+xi;lim="3";
    rew="Rewrite: ("+xi+" + 3) − "+xi+" = 3 for every "+xi+", so the limit is <b>3</b>.";}
   else if(c==="x² − x"){u=function(t){return t*t;};v=function(t){return t;};un=xi+"²";vn=xi;name=xi+"² − "+xi;lim="+∞";
    rew="Rewrite: "+xi+"² − "+xi+" = "+xi+"("+xi+" − 1). Both factors tend to +∞, so the limit is <b>+∞</b>.";}
   else if(c==="x − x²"){u=function(t){return t;};v=function(t){return t*t;};un=xi;vn=xi+"²";name=xi+" − "+xi+"²";lim="−∞";
    rew="Rewrite: "+xi+" − "+xi+"² = "+xi+"(1 − "+xi+"). The first factor tends to +∞ and the second to −∞, so the limit is <b>−∞</b>.";}
   else{u=function(t){return t*t;};v=function(t){return t;};un=xi+"²";vn=xi;name=xi+"² + "+xi;lim="+∞";plus=true;
    rew="No rewriting is needed: the limit is <b>+∞</b>.";}
   var res=plus?function(t){return u(t)+v(t);}:function(t){return u(t)-v(t);};
   F.path(u,"g-curve2");F.path(v,"g-curve2");F.path(res,"g-curve");
   var U=u(x),V=v(x),D=res(x),xs=num(x,1);
   F.dot(x,D,"g-dot",4);
   var off=D>20?" (above the window)":D<-20?" (below the window)":"";
   var head="<b>"+xi+" = "+xs+":</b> the first piece "+un+" is "+nm(U,2)+" and the second piece "+vn+" is "+nm(V,2)+", so "+name+" = "+nm(U,2)+(plus?" + ":" − ")+nm(V,2)+" = <b>"+nm(D,2)+"</b>"+off+".";
   var form=plus?"As "+xi+" → +∞ both pieces tend to +∞, and (+∞) + (+∞) = +∞ is a known result: this is <b>not</b> an indeterminate form.":
    "As "+xi+" → +∞ both pieces tend to +∞, so the form is <b>∞ − ∞</b>: the rules alone cannot decide.";
   var bn=name.replace(/<\/?i>/g,"");
   return {box:"x = "+xs+": "+bn+" = "+nm(D,2)+"   "+(plus?"∞ + ∞":"form ∞ − ∞")+", limit "+lim,html:head+"<br>"+form+"<br>"+rew};}},

 /* Key idea 2: limits at +infinity of a fraction of polynomials */
 leading:{aria:"interactive graph: the limit as x tends to plus infinity of a fraction of two polynomials",frame:{xmin:0,xmax:40,ymin:-1,ymax:4,xstep:5,xlab:5,ystep:1,ylab:1},
  choice:{id:"d",label:"degrees",options:["equal degrees","top degree smaller","top degree larger"],value:"equal degrees"},
  sliders:[{id:"x",label:"<i>x</i>",min:0,max:40,step:.5,value:1,dec:1}],
  fix:function(P,set){set("x",clamp(snap(P.x,.5),0,40));},
  tour:function(){return [{to:{x:0},ms:500},{to:{x:2},ms:1400},{to:{x:5},ms:1400},{to:{x:20},ms:2000},{to:{x:40},ms:2000}];},
  draw:function(F,P){var x=P.x,d=P.d,xi=I("x"),xs=num(x,1),tp,bt,f,fs,L,rule,box;
   if(d==="equal degrees"){tp=function(t){return 2*t*t+t;};bt=function(t){return t*t+1;};fs="(2"+xi+"² + "+xi+")/("+xi+"² + 1)";L=2;
    rule="Equal degrees (2 and 2): the limit is the ratio of the leading coefficients, 2/1 = <b>2</b>. The line "+I("y")+" = 2 is a horizontal asymptote.";}
   else if(d==="top degree smaller"){tp=function(t){return 3*t+2;};bt=function(t){return t*t+1;};fs="(3"+xi+" + 2)/("+xi+"² + 1)";L=0;
    rule="Top degree 1, bottom degree 2: the top degree is smaller, so the limit is <b>0</b>. The line "+I("y")+" = 0 (the "+xi+"-axis) is a horizontal asymptote.";}
   else{tp=function(t){return t*t-4;};bt=function(t){return t+1;};fs="("+xi+"² − 4)/("+xi+" + 1)";L=null;
    rule="Top degree 2, bottom degree 1: the top degree is larger, so "+I("f")+"("+xi+") → <b>+∞</b> (it behaves like "+xi+"²/"+xi+" = "+xi+"). There is no horizontal asymptote.";}
   f=function(t){return tp(t)/bt(t);};
   F.path(f,"g-curve");
   if(L!==null&&L!==0){F.line(0,L,40,L,"g-dash");F.label(40,L,"y = "+L,"g-readB",-2,13,"end");}
   var T=tp(x),Bv=bt(x),y=T/Bv;
   if(L!==null&&Math.abs(y-L)>1e-12)F.line(x,L,x,clamp(y,-1,4),"g-sec");
   if(y<=4&&y>=-1)F.dot(x,y,"g-dot",4);
   var off=y>4?" (above the window)":y<-1?" (below the window)":"";
   var head="<b>"+xi+" = "+xs+":</b> "+I("f")+"("+xs+") = "+nm(T,2)+"/"+nm(Bv,2)+" "+eqs(y,4)+off+".";
   var gapS="";
   if(L===2){var g=y-2;
    if(Math.abs(g)<1e-12)gapS=" So "+I("f")+"("+xi+") − 2 = 0: <b>the curve crosses "+I("y")+" = 2 here</b>.";
    else gapS=" So "+I("f")+"("+xi+") − 2 "+eqs(g,4)+": the curve is "+(g>0?"above":"below")+" "+I("y")+" = 2.";
    gapS+="<br>The curve crosses "+I("y")+" = 2 at "+xi+" = 2, then stays above it, and "+I("f")+"("+xi+") − 2 tends to 0.";
    box="x = "+xs+": f(x) "+eqs(y,4)+", f(x) − 2 "+eqs(g,4)+", limit 2";}
   else if(L===0){gapS=" The curve is above "+I("y")+" = 0, and "+I("f")+"("+xi+") tends to 0.";box="x = "+xs+": f(x) "+eqs(y,4)+", limit 0";}
   else{if(Math.abs(y)<1e-12)gapS=" This is the "+xi+"-intercept.";box="x = "+xs+": f(x) "+eqs(y,4)+", limit +∞";}
   return {box:box,html:I("f")+"("+xi+") = "+fs+"<br>"+head+gapS+"<br>"+rule};}},

 /* Key idea 3: 0/0 at x = 2 (a hole), compared with a number divided by 0 */
 hole:{aria:"interactive graph: values of a fraction on each side of x = 2",frame:{xmin:-1,xmax:5,ymin:-6,ymax:8,xlab:1,ystep:1,ylab:2},
  choice:{id:"f",label:"function",options:["(x² − 4)/(x − 2)","(x + 1)/(x − 2)"],value:"(x² − 4)/(x − 2)"},
  sliders:[{id:"h",label:"<i>h</i>",min:.01,max:1,step:.01,value:.5,dec:2}],
  fix:function(P,set){set("h",clamp(Math.round(P.h*100)/100,.01,1));},
  tour:function(){return [{to:{h:1},ms:500},{to:{h:.2},ms:1800},{to:{h:.01},ms:1600}];},
  draw:function(F,P){var h=P.h,xi=I("x"),xl=Math.round((2-h)*100)/100,xr=Math.round((2+h)*100)/100,hole=P.f.indexOf("²")>=0;
   var ls=num(xl,2),rs=num(xr,2);
   if(hole){var f=function(t){return t+2;};F.path(f,"g-curve");
    var yl=xl+2,yr=xr+2;F.dot(xl,yl,"g-dot2",3);F.dot(xr,yr,"g-dot2",3);F.dot(2,4,"g-open",4.4);
    return {box:"x = "+ls+": "+nm(yl,2)+",  x = "+rs+": "+nm(yr,2)+"   hole at (2, 4), limit 4",
     html:"<b>From the left:</b> "+I("f")+"("+ls+") = "+nm(yl,2)+". <b>From the right:</b> "+I("f")+"("+rs+") = "+nm(yr,2)+".<br>Putting "+xi+" = 2 in gives 0/0, so "+I("f")+"(2) is <b>not defined</b>. For "+xi+" ≠ 2, ("+xi+"² − 4)/("+xi+" − 2) = ("+xi+" − 2)("+xi+" + 2)/("+xi+" − 2) = "+xi+" + 2.<br>So <b>the limit as "+xi+" → 2 is 4</b>. The graph is the line "+I("y")+" = "+xi+" + 2 with a hole at (2, 4)."};}
   var g=function(t){return (t+1)/(t-2);};
   F.path(g,"g-curve",-1,1.998);F.path(g,"g-curve",2.002,5);F.line(2,-6,2,8,"g-dash");F.label(2,7.2,"x = 2","g-readB",4,0);
   var vl=(xl+1)/(xl-2),vr=(xr+1)/(xr-2);
   function say(v,x){if(v<-6){F.label(x,-5.6,"↓","g-readB",0,0,"middle");return eqs(v,2)+" (below the window)";}if(v>8){F.label(x,7.6,"↑","g-readB",0,0,"middle");return eqs(v,2)+" (above the window)";}F.dot(x,v,"g-dot2",3);return eqs(v,2);}
   var sl=say(vl,xl),sr=say(vr,xr);
   return {box:"x = "+ls+": "+nm(vl,2)+",  x = "+rs+": "+nm(vr,2)+"   asymptote x = 2",
    html:"<b>From the left:</b> "+I("f")+"("+ls+") "+sl+". <b>From the right:</b> "+I("f")+"("+rs+") "+sr+".<br>Putting "+xi+" = 2 in gives 3/0, not 0/0: a number divided by 0. From the left the bottom is a small negative number, so "+I("f")+"("+xi+") → <b>−∞</b>; from the right it is a small positive number, so "+I("f")+"("+xi+") → <b>+∞</b>.<br>The line "+xi+" = 2 is a vertical asymptote (see the lesson on asymptotes), not a hole."};}},

 /* Key idea 4: which grows faster */
 growth:{aria:"interactive graph: x to the power n against e to the x, or ln x against x to the power n, on a window from 0 to x",frame:{canvas:true,height:268},
  choice:{id:"c",label:"compare",options:["xⁿ and eˣ","ln x and xⁿ"],value:"xⁿ and eˣ"},
  sliders:[{id:"n",label:"<i>n</i>",min:1,max:4,step:1,value:3,dec:0},{id:"x",label:"<i>x</i>",min:1,max:12,step:.5,value:3,dec:1}],
  fix:function(P,set){set("n",clamp(Math.round(P.n),1,4));set("x",clamp(snap(P.x,.5),1,12));},
  tour:function(){return [{to:{x:1},ms:500},{to:{x:3},ms:1600},{to:{x:5},ms:1600},{to:{x:9},ms:2200},{to:{x:12},ms:1600}];},
  draw:function(F,P){var n=P.n,X=P.x,xs=num(X,1),xi=I("x"),pw=function(t){return Math.pow(t,n);};
   var pn=xn(n,true),pb=xn(n,false),PX=pw(X),ps=nm(PX,4);
   if(P.c==="xⁿ and eˣ"){var EX=Math.exp(X),top=1.1*Math.max(EX,PX);
    var A=dynAxes(F,0,X,0,top);A.path(Math.exp,"g-curve");A.path(pw,"g-sec");
    F.text(A.R-4,Math.max(A.sy(EX)+(EX>=PX?-6:14),A.T+10),"eˣ","g-readA g-halo","end");F.text(A.R-4,Math.max(A.sy(PX)+(PX>EX?-6:14),A.T+10),pb,"g-readB g-halo","end");
    var cr=n===3?[1.857,4.536]:n===4?[1.430,8.613]:[];
    cr.forEach(function(c){if(c<=X){var cx=A.sx(c),cy=A.sy(Math.exp(c));F.circ(cx,cy,3.4,"g-dot");}});
    var es=EX<100?num(EX,2):nm(EX,0),r=PX/EX,rs=Number(r.toPrecision(2)).toString();
    if(rs.indexOf("e")>=0)rs=r.toFixed(7).replace(/0+$/,"");
    var where;
    if(!cr.length)where=I("e")+"<sup>"+xi+"</sup> is bigger than "+pn+" for every "+xi+" &gt; 0.";
    else{var c1=num(cr[0],2),c2=num(cr[1],2);
     if(X<cr[0])where="Here "+I("e")+"<sup>"+xi+"</sup> is bigger. "+pn+" overtakes it at "+xi+" ≈ "+c1+", and "+I("e")+"<sup>"+xi+"</sup> overtakes "+pn+" again at "+xi+" ≈ "+c2+".";
     else if(X<cr[1])where="Here "+pn+" is still bigger: "+pn+" is ahead for "+c1+" &lt; "+xi+" &lt; "+c2+". "+I("e")+"<sup>"+xi+"</sup> overtakes it at "+xi+" ≈ "+c2+".";
     else where=I("e")+"<sup>"+xi+"</sup> overtook "+pn+" at "+xi+" ≈ "+c2+" and keeps moving further ahead.";}
    return {box:"x = "+xs+": eˣ ≈ "+es+", "+pb+" = "+ps+", "+pb+"/eˣ ≈ "+rs,
     html:"<b>At "+xi+" = "+xs+":</b> "+I("e")+"<sup>"+xi+"</sup> ≈ "+es+" and "+pn+" = "+ps+", so "+pn+"/"+I("e")+"<sup>"+xi+"</sup> ≈ "+rs+".<br>"+where+"<br>As "+xi+" → +∞, "+pn+"/"+I("e")+"<sup>"+xi+"</sup> → 0: "+I("e")+"<sup>"+xi+"</sup> grows faster than any power of "+xi+"."};}
   var LX=Math.log(X),top2=1.1*Math.max(PX,1),bot=-0.25*top2;
   var A2=dynAxes(F,0,X,bot,top2);A2.path(Math.log,"g-curve");A2.path(pw,"g-sec");
   F.text(A2.R-4,A2.sy(LX)+14,"ln x","g-readA g-halo","end");F.text(A2.R-4,Math.max(A2.sy(PX)-6,A2.T+10),pb,"g-readB g-halo","end");
   var lq=X===1?"= 0":"≈ "+num(LX,2),r2=LX/PX,r2s=X===1?"0":Number(r2.toPrecision(2)).toString();
   return {box:"x = "+xs+": ln x "+lq+", "+pb+" = "+ps+", ln x/"+pb+" "+(X===1?"= 0":"≈ "+r2s),
    html:"<b>At "+xi+" = "+xs+":</b> ln "+xi+" "+lq+" and "+pn+" = "+ps+", so ln "+xi+"/"+pn+" "+(X===1?"= 0":"≈ "+r2s)+".<br>ln "+xi+" is below "+pn+" for every "+xi+" &gt; 0.<br>As "+xi+" → +∞, ln "+xi+"/"+pn+" → 0: any power of "+xi+" grows faster than ln "+xi+"."};}}
};

var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_f5" */
  var mark='[data-s67="s7_m5_f5"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
