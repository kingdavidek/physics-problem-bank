/* s6_m5_c3: the graphs of S6_M5_C3, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- combinatorics helpers (C3) ---------- */
function Cnk(n,k){if(k<0||k>n)return 0;k=Math.min(k,n-k);var r=1;for(var i=1;i<=k;i++)r=r*(n-k+i)/i;return Math.round(r);}
var TH="\u202F"; /* narrow no-break space: a thin space that does not break the number */
function big(v){var s=String(Math.abs(v));if(s.length>4)s=s.replace(/\B(?=(\d{3})+(?!\d))/g,TH);return (v<0?MINUS:"")+s;}
var SUPD={"0":"⁰","1":"¹","2":"²","3":"³","4":"⁴","5":"⁵","6":"⁶","7":"⁷","8":"⁸","9":"⁹","-":"⁻","−":"⁻","k":"ᵏ","n":"ⁿ"," ":""};
function sup(s){return String(s).split("").map(function(c){return SUPD[c]!=null?SUPD[c]:c;}).join("");}
function C(n,k){return "C("+n+", "+k+")";}
function par(v){return v<0?"("+MINUS+Math.abs(v)+")":String(v);}
/* one term c·x^e as text: no 1x, no x¹, no x⁰ */
function xterm(c,e,abs){var m=abs?Math.abs(c):c,s;
  if(e===0)return big(m);
  var cs=(m===1)?"":(m===-1)?MINUS:big(m);
  return cs+"x"+(e===1?"":sup(e));}
function poly(terms){/* terms: [[coef,exp],...] in order, coef != 0 */
  var out="";terms.forEach(function(t,i){var c=t[0];if(i===0)out+=xterm(c,t[1]);else out+=(c<0?" "+MINUS+" ":" + ")+xterm(c,t[1],true);});return out||"0";}
function ital(s){return s.replace(/(^|[^A-Za-z])([kxn])(?![A-Za-z])/g,"$1<i>$2</i>");}

var EXPLORERS={
 pascal:{aria:"interactive Pascal's triangle",frame:{canvas:true,height:300},
  sliders:[{id:"N",label:"rows shown",min:1,max:10,step:1,value:6,dec:0},{id:"r",label:"row <i>n</i>",min:0,max:10,step:1,value:6,dec:0},{id:"k",label:"position <i>k</i>",min:0,max:10,step:1,value:2,dec:0}],
  choice:{id:"mode",label:"what to show",options:["sum rule","row sum","symmetry"],value:"sum rule"},
  fix:function(P,set){var N=Math.max(1,Math.min(10,Math.round(P.N)));set("N",N);var r=Math.max(0,Math.min(N,Math.round(P.r)));set("r",r);set("k",Math.max(0,Math.min(r,Math.round(P.k))));},
  tour:function(){return [{to:{N:6,r:6,k:2},ms:600},{to:{k:5},ms:1800},{to:{N:10,r:10},ms:2200},{to:{k:0},ms:1800},{to:{N:6,r:6,k:2},ms:1800}];},
  draw:function(F,P){var N=P.N,r=P.r,k=P.k,mode=P.mode;
   var dx=Math.min(40,280/N),dy=Math.min(34,252/(N+1)),cx=192,y0=20;
   function X(i,j){return cx+(j-i/2)*dx;}function Y(i){return y0+i*dy;}
   var hi={},parents={};
   if(mode==="sum rule"){hi[r+","+k]=1;if(r>0){if(k>0)parents[(r-1)+","+(k-1)]=1;if(k<r)parents[(r-1)+","+k]=1;}}
   else if(mode==="row sum"){for(var j=0;j<=r;j++)hi[r+","+j]=1;}
   else {hi[r+","+k]=1;hi[r+","+(r-k)]=1;}
   var rw=Math.max(14,Math.min(dx-3,24)),rh=Math.min(dy-2,18);
   if(mode==="sum rule"&&r>0){if(k>0)F.seg(X(r-1,k-1),Y(r-1)+rh/2,X(r,k),Y(r)-rh/2,"g-brB");if(k<r)F.seg(X(r-1,k),Y(r-1)+rh/2,X(r,k),Y(r)-rh/2,"g-brB");}
   if(mode==="row sum")F.rect(X(r,0)-rw/2-3,Y(r)-rh/2,r*dx+rw+6,rh,"g-shadeA",4);
   for(var i=0;i<=N;i++){
     F.text(6,Y(i)+4,"row "+i,i===r?"g-readA":"g-lbl","start");
     for(var j2=0;j2<=i;j2++){var key=i+","+j2;
       if(hi[key]&&mode!=="row sum")F.rect(X(i,j2)-rw/2,Y(i)-rh/2,rw,rh,"g-fillA",4);
       if(parents[key])F.rect(X(i,j2)-rw/2,Y(i)-rh/2,rw,rh,"g-fillB",4);
       F.text(X(i,j2),Y(i)+4,String(Cnk(i,j2)),"g-txt");}
   }
   var v=Cnk(r,k),box,html,name=C(r,k);
   if(mode==="sum rule"){
     if(r===0){box="C(0, 0) = 1: the top of the triangle";html="Row 0, position 0: <b>C(0, 0) = 1</b>. This is the top of the triangle: there is no row above it.";}
     else if(k===0||k===r){var pk=k===0?0:r-1;box=name+" = 1: only one number above it";html="Row "+r+", position "+k+": <b>"+name+" = 1</b>. It is at the end of the row, so there is only one number above it, "+C(r-1,pk)+" = 1: each row starts and ends with 1.";}
     else{var a=Cnk(r-1,k-1),b=Cnk(r-1,k);box=name+" = "+C(r-1,k-1)+" + "+C(r-1,k)+" = "+a+" + "+b+" = "+v;
       html="Row "+r+", position "+k+": <b>"+name+" = "+v+" = "+C(r-1,k-1)+" + "+C(r-1,k)+" = "+a+" + "+b+"</b>. Add the two neighbours in row "+(r-1)+" to get the number below them.";}
   }else if(mode==="row sum"){var terms=[],s=0;for(var q=0;q<=r;q++){terms.push(String(Cnk(r,q)));s+=Cnk(r,q);}
     box="Row "+r+": the numbers add up to "+big(s)+" = 2"+sup(r);
     html="Row "+r+": <b>"+(r===0?"":terms.join(" + ")+" = ")+big(s)+" = 2"+sup(r)+"</b>. "+(r===0?"Row 0 has one number, and 2⁰ = 1.":"Each row adds up to twice the row above.");}
   else{var m=r-k;box=name+" = "+C(r,m)+" = "+v;
     html="Row "+r+": <b>"+name+" = "+C(r,m)+" = "+v+"</b>. "+(m===k?"This is the middle number of the row: it is its own mirror image.":"Position "+k+" from the left and position "+k+" from the right are equal: choosing "+k+" to take is the same as choosing "+m+" to leave.");}
   return {box:box,html:html};}},

 subsets:{aria:"interactive list of all the groups that can be chosen from n letters, by size",frame:{canvas:true,height:300},
  sliders:[{id:"n",label:"<i>n</i>",min:1,max:5,step:1,value:4,dec:0},{id:"k",label:"size <i>k</i>",min:0,max:5,step:1,value:2,dec:0}],
  fix:function(P,set){var n=Math.max(1,Math.min(5,Math.round(P.n)));set("n",n);set("k",Math.max(0,Math.min(n,Math.round(P.k))));},
  tour:function(){return [{to:{n:4,k:0},ms:900},{to:{k:4},ms:2400},{to:{n:5,k:2},ms:1600},{to:{n:4,k:2},ms:1200}];},
  draw:function(F,P){var n=P.n,k=P.k,L="ABCDE".slice(0,n).split("");
   var cols=[];for(var s=0;s<=n;s++)cols.push([]);
   for(var mask=0;mask<(1<<n);mask++){var sub=L.filter(function(_,i){return mask&(1<<i);});cols[sub.length].push(sub.join(""));}
   cols.forEach(function(c){c.sort();});
   var w=Math.min(56,324/(n+1)),x0=170-w*(n+1)/2,dy=20.5;
   F.rect(x0+k*w+2,26,w-4,236,"g-shadeA",5);
   for(var c=0;c<=n;c++){var xc=x0+c*w+w/2;
     F.text(xc,20,"size "+c,c===k?"g-readA":"g-lbl");
     cols[c].forEach(function(t,i){F.text(xc,44+i*dy,t===""?"none":t,"g-txt");});
     F.text(xc,256,String(cols[c].length),c===k?"g-readA":"g-read");}
   var tot=1<<n,row=cols.map(function(c){return c.length;}),set=L.join(", "),two=[];for(var i=0;i<n;i++)two.push("2");
   var first;
   if(k===0)first="Groups of 0 letters: only one, choosing none, so <b>C("+n+", 0) = 1</b>.";
   else if(k===n)first="Groups of "+n+(n===1?" letter":" letters")+": only one, all of "+set+", so <b>C("+n+", "+n+") = 1</b>.";
   else first="Groups of "+k+(k===1?" letter":" letters")+": <b>C("+n+", "+k+") = "+Cnk(n,k)+"</b>."+(k>=2?" (AB means the group of A and B.)":"");
   var lt=function(m){return m+(m===1?" letter":" letters");};
   var sym=(n-k!==k)?" Choosing the "+lt(k)+" that "+(k===1?"is":"are")+" in is the same as choosing the "+lt(n-k)+" that "+(n-k===1?"is":"are")+" out, so C("+n+", "+k+") = C("+n+", "+(n-k)+") = "+Cnk(n,k)+".":" Choosing the "+lt(k)+" that "+(k===1?"is":"are")+" in leaves "+k+" out: this is the middle column.";
   return {box:"size "+k+": C("+n+", "+k+") = "+Cnk(n,k)+";  all groups: 2"+sup(n)+" = "+tot,
     html:first+"<br>All groups from "+set+" (any size): <b>"+row.join(" + ")+" = "+tot+" = 2"+sup(n)+"</b>. "+(n===1?"The one letter is either in or out: 2 groups.":"Each of the "+n+" letters is in or out: "+two.join(" × ")+" = "+tot+".")+sym};}},

 expand:{aria:"interactive expansion of (p x + q) to the power n",frame:{canvas:true,height:300},
  sliders:[{id:"n",label:"<i>n</i>",min:1,max:6,step:1,value:4,dec:0},{id:"p",label:"<i>p</i>",min:-3,max:3,step:1,value:2,dec:0},{id:"q",label:"<i>q</i>",min:-3,max:3,step:1,value:-1,dec:0}],
  fix:(function(){var last={p:2,q:-1};return function(P,set){set("n",Math.max(1,Math.min(6,Math.round(P.n))));
    ["p","q"].forEach(function(id){var v=Math.max(-3,Math.min(3,Math.round(P[id])));if(v===0)v=last[id]>0?-1:1;last[id]=v;set(id,v);});};})(),
  tour:function(){return [{to:{n:4,p:2,q:-1},ms:600},{to:{n:6},ms:1800},{to:{n:3,q:3},ms:2000},{to:{p:1,q:1},ms:1800},{to:{n:4,p:2,q:-1},ms:1800}];},
  draw:function(F,P){var n=P.n,p=P.p,q=P.q;
   var br="("+xterm(p,1)+(q<0?" "+MINUS+" ":" + ")+Math.abs(q)+")";
   var terms=[],k;for(k=0;k<=n;k++)terms.push([Cnk(n,k)*Math.pow(p,n-k)*Math.pow(q,k),n-k]);
   var res=poly(terms);
   F.text(170,18,br+sup(n)+" = (a + b)"+sup(n)+" with a = "+xterm(p,1)+", b = "+(q<0?MINUS:"")+Math.abs(q),"g-readA");
   var w=Math.min(56,324/(n+1)),x0=170-w*(n+1)/2;
   for(k=0;k<=n;k++){var xc=x0+k*w+w/2;F.rect(x0+k*w+2,30,w-4,50,"g-rule",4);
     F.text(xc,46,String(Cnk(n,k)),"g-readB");
     var t=(k===0?"":(terms[k][0]<0?MINUS:"+"))+xterm(k===0?terms[k][0]:Math.abs(terms[k][0]),terms[k][1]);
     var tx=F.text(xc,70,t,"g-txt"),est=t.length*6.2;if(est>w-6)tx.setAttribute("style","font-size:"+(11*(w-6)/est).toFixed(1)+"px");}
   var dy=Math.min(22,150/(n+1));
   for(k=0;k<=n;k++){var c=terms[k][0];
     F.text(14,104+k*dy,C(n,k)+"·"+par(p)+sup(n-k)+"·"+par(q)+sup(k)+" = "+Cnk(n,k)+"·"+par(Math.pow(p,n-k)).replace(/\d+/,function(d){return big(+d);})+"·"+par(Math.pow(q,k)).replace(/\d+/,function(d){return big(+d);})+" = "+big(c)+"  →  "+xterm(c,n-k),"g-small","start");}
   var signs=terms.map(function(t){return t[0]<0;}),same=signs.every(function(s){return s===signs[0];});
   var sgn=same?(signs[0]?"Every term is negative.":"Every term is positive."):"The signs alternate "+(signs[0]?MINUS+", +, "+MINUS+", …":"+, "+MINUS+", +, …")+" because exactly one of "+I("p")+" and "+I("q")+" is negative.";
   var row=[];for(k=0;k<=n;k++)row.push(Cnk(n,k));
   var bx=br+sup(n)+" = "+res;
   if(bx.length>55){var lc=terms[n][0];bx=br+sup(n)+" = "+poly(terms.slice(0,2))+" + … "+(lc<0?MINUS+" ":"+ ")+xterm(Math.abs(lc),0);}
   return {box:bx,
     html:"<b>"+ital(br+sup(n)+" = "+res)+"</b><br>Row "+n+" of Pascal’s triangle (blue): "+row.join(", ")+". Here "+I("a")+" = "+ital(xterm(p,1))+" and "+I("b")+" = "+(q<0?MINUS:"")+Math.abs(q)+". Each term is C("+n+", "+I("k")+") · "+par(p)+"<sup>"+n+MINUS+I("k")+"</sup> · "+par(q)+"<sup>"+I("k")+"</sup>, times "+I("x")+"<sup>"+n+MINUS+I("k")+"</sup>. "+sgn};}},

 general_term:{aria:"interactive search for one term of (x^p + c / x^q)^n",frame:{canvas:true,height:300},
  sliders:[{id:"n",label:"<i>n</i>",min:1,max:10,step:1,value:9,dec:0},{id:"p",label:"power <i>p</i>",min:1,max:3,step:1,value:1,dec:0},{id:"q",label:"power <i>q</i>",min:0,max:3,step:1,value:1,dec:0},{id:"c",label:"number <i>c</i>",min:1,max:3,step:1,value:2,dec:0},{id:"t",label:"want <i>x</i><sup><i>t</i></sup>",min:-10,max:30,step:1,value:5,dec:0}],
  fix:function(P,set){[["n",1,10],["p",1,3],["q",0,3],["c",1,3],["t",-10,30]].forEach(function(a){set(a[0],Math.max(a[1],Math.min(a[2],Math.round(P[a[0]]))));});},
  tour:function(){return [{to:{n:9,p:1,q:1,c:2,t:5},ms:600},{to:{t:0},ms:1800},{to:{t:3},ms:1200},{to:{n:6,p:2,q:1,c:1,t:0},ms:2000},{to:{n:9,p:1,q:1,c:2,t:5},ms:1800}];},
  draw:function(F,P){var n=P.n,p=P.p,q=P.q,c=P.c,t=P.t,s=p+q,A=p*n;
   var first=p===1?"x":"x"+sup(p),second=q===0?String(c):c+"/x"+(q===1?"":sup(q));
   var br="("+first+" + "+second+")"+sup(n);
   var pw=function(k){return A-s*k;};
   var ex=String(A)+" "+MINUS+" "+(s===1?"":s)+"k";
   var cpart=c===1?"":" · "+c+"ᵏ";
   F.text(170,20,br,"g-readA");
   F.text(170,42,"general term: C("+n+", k)"+cpart+" · x"+sup(A+"−"+(s===1?"":s)+"k"),"g-read");
   var w=Math.min(28,286/(n+1)),x0=46;
   F.text(40,72,"k","g-lbl","end");F.text(40,96,"power","g-lbl","end");
   var kk=(A-t)/s,ok=Math.abs(kk-Math.round(kk))<1e-9&&kk>=0&&kk<=n;
   for(var k=0;k<=n;k++){var xc=x0+k*w+w/2,hit=ok&&k===Math.round(kk);
     if(hit)F.rect(x0+k*w+1,58,w-2,46,"g-fillA",4);
     F.text(xc,72,String(k),hit?"g-readA":"g-txt");F.text(xc,96,num(pw(k),0),hit?"g-readA":"g-txt");}
   /* number line of the powers */
   var lo=Math.min(pw(n),t,0),hi=Math.max(A,t,0),L=24,R=316,sx=function(v){return L+(v-lo)/(hi-lo)*(R-L);};
   F.seg(L,160,R,160,"g-line");
   for(k=0;k<=n;k++)F.circ(sx(pw(k)),160,3.4,ok&&k===Math.round(kk)?"g-dot":"g-dot2");
   F.seg(sx(t),146,sx(t),174,"g-brA");F.text(sx(t),142,"t = "+num(t,0),"g-readA");
   F.text(L,188,num(lo,0),"g-lbl","middle");F.text(R,188,num(hi,0),"g-lbl","middle");if(lo<0&&sx(0)-L>18&&R-sx(0)>18)F.text(sx(0),188,"0","g-lbl","middle");
   F.text(170,206,"powers of x in the terms (dots)","g-lbl");
   var eq=ex+" = "+num(t,0),kstr,res,box;
   var g=function(a,b){return b?g(b,a%b):a;},nu=A-t,dd=g(Math.abs(nu),s)||1;
   if(Math.abs(kk-Math.round(kk))<1e-9)kstr=num(Math.round(kk),0);else if(s/dd===2)kstr=num(kk,1);else kstr=(nu<0?MINUS:"")+Math.abs(nu)/dd+"/"+s/dd;
   if(ok){var K=Math.round(kk),coef=Cnk(n,K)*Math.pow(c,K),term=xterm(coef,t);
     var calc=c===1?"C("+n+", "+K+") = "+big(coef):"C("+n+", "+K+") · "+c+sup(K)+" = "+Cnk(n,K)+" · "+big(Math.pow(c,K))+" = "+big(coef);
     res="power "+eq+" → k = "+K+" → "+calc+": the "+(t===0?"constant term is "+big(coef):"term is "+term);
     box=eq+" → k = "+K+": "+(t===0?"constant term "+big(coef):term);}
   else{var why=Math.abs(kk-Math.round(kk))>1e-9?"k = "+kstr+" is not a whole number":"k = "+kstr+" is not a whole number from 0 to "+n;
     res="power "+eq+" → "+why+": there is no "+(t===0?"constant term":"such term");
     box=eq+" → k = "+kstr+": no "+(t===0?"constant term":"such term");}
   F.text(170,232,(s===1?"k = "+A+" "+MINUS+" "+par(t):"k = ("+A+" "+MINUS+" "+par(t)+") / "+s)+" = "+kstr,"g-read");
   return {box:box,html:"<b>"+ital(br)+"</b>: general term C("+n+", "+I("k")+")"+(c===1?"":" · "+c+"<sup>"+I("k")+"</sup>")+" · "+I("x")+"<sup>"+A+" "+MINUS+" "+(s===1?"":s)+I("k")+"</sup>.<br>"+ital(res)};}},

 special_x:{aria:"interactive table of the terms C(n, k) times x to the k and their running total",frame:{canvas:true,height:300},
  sliders:[{id:"n",label:"<i>n</i>",min:0,max:8,step:1,value:4,dec:0},{id:"x",label:"<i>x</i>",min:-1,max:3,step:1,value:2,dec:0}],
  fix:function(P,set){set("n",Math.max(0,Math.min(8,Math.round(P.n))));set("x",Math.max(-1,Math.min(3,Math.round(P.x))));},
  tour:function(){return [{to:{n:4,x:2},ms:600},{to:{x:1},ms:1200},{to:{x:-1},ms:1600},{to:{x:0},ms:1200},{to:{n:0},ms:1600},{to:{n:4,x:2},ms:1600}];},
  draw:function(F,P){var n=P.n,x=P.x;
   var dy=Math.min(24,208/(n+1)),y0=44;
   F.text(16,22,"k","g-lbl");F.text(92,22,"C("+n+", k) · "+par(x)+"ᵏ","g-lbl");F.text(212,22,"term","g-lbl","end");F.text(300,22,"running total","g-lbl","end");
   F.seg(8,28,332,28,"g-line");
   var tot=0,parts=[];
   for(var k=0;k<=n;k++){var t=Cnk(n,k)*Math.pow(x,k);tot+=t;parts.push(t);var y=y0+k*dy;
     F.text(16,y,String(k),"g-txt");
     F.text(92,y,C(n,k)+" · "+par(x)+sup(k)+" = "+Cnk(n,k)+" · "+par(Math.pow(x,k)).replace(/\d+/,function(d){return big(+d);}),"g-small");
     F.text(212,y,big(t),"g-txt","end");F.text(300,y,big(tot),k===n?"g-readA":"g-read","end");}
   var yb=y0+n*dy+8;F.seg(150,yb,316,yb,"g-line");
   F.text(300,yb+18,"total "+big(tot)+" = (1 + "+par(x)+")"+sup(n),"g-readA","end");
   var sum=parts.map(function(v,i){return i===0?big(v):(v<0?" "+MINUS+" "+big(-v):" + "+big(v));}).join("");
   var base=1+x,rhs="(1 + "+par(x)+")"+sup(n)+" = "+base+sup(n);
   var note;
   if(n===0)note="There is only one term, "+I("k")+" = 0, and "+(x===-1||x===0?"0⁰ = 1, so the total is 1.":"any number to the power 0 is 1.");
   else if(x===0)note="Only the first term counts: 0⁰ = 1, and every other power of 0 is 0.";
   else if(x===-1)note="The signs alternate, and the total is 0 for every "+I("n")+" ≥ 1.";
   else if(x===1)note="With "+I("x")+" = 1 this is the number of ways to choose some of "+n+" objects (any number, including none), 2"+sup(n)+" (Key idea 3).";
   else note="This is (1 + "+I("x")+")"+sup(n)+" from the box with "+I("x")+" = "+x+".";
   return {box:"Σ C("+n+", k)·"+par(x)+"ᵏ = "+big(tot)+" = (1 + "+par(x)+")"+sup(n),
     html:"<b>Σ C("+n+", "+I("k")+")·"+par(x)+"<sup>"+I("k")+"</sup> = "+(n===0?"":sum+" = ")+big(tot)+" = "+rhs+"</b>. "+note};}}
};
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_c3" */
  var mark='[data-s67="s6_m5_c3"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
