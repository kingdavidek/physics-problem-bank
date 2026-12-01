/* s7_m5_i1: the graphs of S7_M5_I1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- I1 helpers ---------- */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=b;b=a%b;a=t;}return a||1;}
/* a number that is a fraction with a small denominator -> [p,q] reduced, q > 0 */
function rat(v){for(var q=1;q<=72;q++){var p=Math.round(v*q);if(Math.abs(p-v*q)<1e-9){var g=gcd(p,q);return [p/g,q/g];}}return null;}
/* fraction as HTML (sup/sub) or plain text; integers stay integers */
function frH(v){var r=rat(v);if(!r)return fx(v,3);var s=r[0]<0?MINUS:"",p=Math.abs(r[0]);if(r[1]===1)return s+p;return s+"<sup>"+p+"</sup>&frasl;<sub>"+r[1]+"</sub>";}
function frT(v){var r=rat(v);if(!r)return fx(v,3);var s=r[0]<0?MINUS:"",p=Math.abs(r[0]);if(r[1]===1)return s+p;return s+p+"/"+r[1];}
/* coefficient in front of an expression: 1 -> "", -1 -> "−", else the fraction and a thin space */
function cfH(v){if(Math.abs(v-1)<1e-12)return "";if(Math.abs(v+1)<1e-12)return MINUS;return frH(v)+"&#8239;";}
function cfT(v){if(Math.abs(v-1)<1e-12)return "";if(Math.abs(v+1)<1e-12)return MINUS;var t=frT(v);return (t.indexOf("/")>=0?"("+t+")":t);}
/* "+ 3" / "− 3" for a term after the first */
function tail(v,txt){if(Math.abs(v)<1e-12)return "";return (v<0?" "+MINUS+" ":" + ")+txt(Math.abs(v));}
function pr(v){return v<0?"("+num(v,2)+")":num(v,2);}    /* a negative value in a product gets brackets */
/* short tangent segment of fixed screen length through (x0, y0) with slope m */
function tick(F,x0,y0,m,len,cls){var px=F.sx(1)-F.sx(0),py=F.sy(0)-F.sy(1),dx=px,dy=m*py,L=Math.sqrt(dx*dx+dy*dy),ux=dx/L*len,uy=dy/L*len,X=F.sx(x0),Y=F.sy(y0);
  return el("line",{"class":cls||"g-tan",x1:X-ux,y1:Y+uy,x2:X+ux,y2:Y-uy},F.dyn);}
function inWin(F,x,y){var o=F.o;return x>=o.xmin-1e-9&&x<=o.xmax+1e-9&&y>=o.ymin-1e-9&&y<=o.ymax+1e-9;}
/* "ax" as text: x, −x, 1.5x */
/* F'(x) written out: coefficient · derivative of the inside · g, which simplifies to g */
function ck(co,mu,g){if(Math.abs(co-1)<1e-12&&Math.abs(mu-1)<1e-12)return g;return frH(co)+" · "+pr(mu)+" · "+g+" = "+g;}
/* a sum of terms [coefficient, variable HTML] with the signs written out; 1 in front of a variable is left out */
function polyH(ts){var out="";ts.forEach(function(t){var c=t[0],v=t[1];if(Math.abs(c)<1e-12)return;var m=Math.abs(c),body=(v&&Math.abs(m-1)<1e-12)?v:num(m,2)+v;
  out+=out?(c<0?" "+MINUS+" ":" + ")+body:(c<0?MINUS:"")+body;});return out||"0";}
function axT(a){return a===1?"x":a===-1?MINUS+"x":num(a,1)+"x";}
function axH(a){return a===1?I("x"):a===-1?MINUS+I("x"):num(a,1)+I("x");}

var EXPLORERS={
 /* Key idea 1: the family F(x) = x^3 - 3x + C and the condition F(1) = 0 */
 family:{aria:"interactive graph of the primitives y = x cubed minus 3x plus C of f(x) = 3x squared minus 3",frame:{xmin:-2.5,xmax:2.5,ymin:-8,ymax:8,xstep:.5,xlab:1,ystep:2,ylab:2},
  sliders:[{id:"C",label:"<i>C</i>",min:-4,max:4,step:.5,value:-1,dec:1},{id:"x",label:"<i>x</i>",min:-2,max:2,step:.1,value:1.5,dec:1}],
  fix:function(P,set){set("C",Math.min(4,Math.max(-4,snap(P.C,.5))));set("x",Math.min(2,Math.max(-2,r1(P.x))));},
  tour:function(){return [{to:{C:-1,x:1.5},ms:400},{to:{C:2},ms:1600},{to:{C:2},ms:900},{to:{x:1},ms:1200},{to:{x:1},ms:900},{to:{x:-1.5},ms:1800},{to:{C:-1,x:1.5}}];},
  draw:function(F,P){var C=P.C,x0=P.x,Fn=function(c){return function(x){return x*x*x-3*x+c;};},m=3*x0*x0-3;
   [-4,-2,0,2,4].forEach(function(c){if(Math.abs(c-C)>1e-9)F.path(Fn(c),"g-ghost");});
   F.path(Fn(C),"g-curve");
   F.line(x0,-8,x0,8,"g-cursor");
   [-4,-2,0,2,4].forEach(function(c){if(Math.abs(c-C)>1e-9)tick(F,x0,Fn(c)(x0),m,13,"g-tandash");});
   var y0=Fn(C)(x0);tick(F,x0,y0,m,22,"g-tan");F.dot(x0,y0,"g-dot",3.8);
   var F1=-2+C,hit=Math.abs(F1)<1e-9;
   F.dot(1,0,hit?"g-dot2":"g-open",4.4);F.label(1,0,"(1, 0)","g-read",6,13);
   var Fs="<i>F</i>(<i>x</i>) = <i>x</i>³ "+MINUS+" 3<i>x</i>"+tail(C,function(v){return num(v,1);});
   var html="<i>f</i>(<i>x</i>) = 3<i>x</i>² "+MINUS+" 3. Its primitives are <i>F</i>(<i>x</i>) = <i>x</i>³ "+MINUS+" 3<i>x</i> + <i>C</i>. With <i>C</i> = "+num(C,1)+": <b>"+Fs+"</b>.";
   html+="<br><i>F</i>(1) = 1 "+MINUS+" 3"+tail(C,function(v){return num(v,1);})+" = "+num(F1,1)+". ";
   if(hit)html+="<b class='okc'>"+I("F")+"(1) = 0: this is the primitive with "+I("F")+"(1) = 0, the curve through (1, 0).</b>";
   else if(F1<0)html+="The curve passes below the point (1, 0): increase <i>C</i>.";
   else html+="The curve passes above the point (1, 0): decrease <i>C</i>.";
   var xs=num(x0,1),ms=num(m,2);
   if(Math.abs(m)<1e-9)html+="<br><b class='okc'>At "+I("x")+" = "+xs+", every curve has slope "+I("f")+"("+xs+") = 3 · "+pr(x0)+"² "+MINUS+" 3 = 0: a horizontal tangent on every curve.</b>";
   else html+="<br>At <i>x</i> = "+xs+", every curve has the same slope <i>f</i>("+xs+") = 3 · "+pr(x0)+"² "+MINUS+" 3 = "+ms+": the tangents are parallel.";
   var box="C = "+num(C,1)+": F(1) = "+num(F1,1)+(hit?" ✓":"")+";  slope at x = "+xs+": "+ms;
   return {box:box,html:html};}},

 /* Key idea 2: a row of the table, f and its primitive F, the tangent to F */
 table:{aria:"interactive graph of a function f from the table of primitives and its primitive F",frame:{xmin:-3,xmax:3,ymin:-4,ymax:4,xlab:1,ylab:1},
  choice:{id:"r",label:"row of the table",options:["eᵃˣ","cos(ax)","sin(ax)","1/(1 + ax)"],value:"eᵃˣ"},
  sliders:[{id:"a",label:"<i>a</i>",min:-2,max:2,step:.5,value:1.5,dec:1},{id:"x",label:"<i>x</i>",min:-2.5,max:2.5,step:.1,value:.5,dec:1}],
  fix:function(P,set){var a=Math.min(2,Math.max(-2,snap(P.a,.5)));if(Math.abs(a)<1e-9)a=.5;set("a",a);set("x",Math.min(2.5,Math.max(-2.5,r1(P.x))));},
  tour:function(){return [{to:{a:1.5,x:.5},ms:400},{to:{x:-1.5},ms:1600},{to:{x:1},ms:1600},{to:{a:-1},ms:1600},{to:{a:-1},ms:900},{to:{a:.5},ms:1600},{to:{a:1.5,x:.5}}];},
  draw:function(F,P){var a=P.a,x0=P.x,r=P.r,ia=1/a,as=num(a,1),xs=num(x0,1),u=Math.round(a*x0*100)/100,us=num(u,2);
   var f,Fp,fH,FH,chk,val,FT,und=false;
   if(r==="eᵃˣ"){f=function(x){return Math.exp(a*x);};Fp=function(x){return ia*Math.exp(a*x);};
     fH=pw("e",axH(a));FH=cfH(ia)+pw("e",axH(a));FT=cfT(ia)+"e^("+axT(a)+")";
     chk=ck(ia,a,fH);val=u===0?pw("e","0")+" = 1":pw("e",us)+" ≈ "+fx(Math.exp(u),3);}
   else if(r==="cos(ax)"){f=function(x){return Math.cos(a*x);};Fp=function(x){return ia*Math.sin(a*x);};
     var c1=a===1?"cos "+I("x"):"cos("+axH(a)+")",s1=a===1?"sin "+I("x"):"sin("+axH(a)+")";
     fH=c1;FH=cfH(ia)+s1;FT=cfT(ia)+"sin("+axT(a)+")";chk=ck(ia,a,c1);
     val=u===0?"cos 0 = 1":"cos("+us+") "+eqs(Math.cos(u),3);}
   else if(r==="sin(ax)"){f=function(x){return Math.sin(a*x);};Fp=function(x){return -ia*Math.cos(a*x);};
     var s2=a===1?"sin "+I("x"):"sin("+axH(a)+")",c2=a===1?"cos "+I("x"):"cos("+axH(a)+")";
     fH=s2;FH=cfH(-ia)+c2;FT=cfT(-ia)+"cos("+axT(a)+")";chk=ck(-ia,-a,s2);
     val=u===0?"sin 0 = 0":"sin("+us+") "+eqs(Math.sin(u),3);}
   else{var bot=function(x){return 1+a*x;},bH="1"+(a<0?" "+MINUS+" ":" + ")+(Math.abs(a)===1?"":num(Math.abs(a),1))+I("x"),bT="1"+(a<0?" − ":" + ")+(Math.abs(a)===1?"":num(Math.abs(a),1))+"x";
     f=function(x){return 1/bot(x);};Fp=function(x){return ia*Math.log(Math.abs(bot(x)));};
     fH="1/("+bH+")";FH=cfH(ia)+"ln|"+bH+"|";FT=cfT(ia)+"ln|"+bT+"|";chk=ck(ia,a,"1/("+bH+")");
     var b0=Math.round((1+u)*100)/100;und=Math.abs(b0)<1e-9;val=und?"":"1/"+(b0<0?"("+num(b0,2)+")":num(b0,2))+" "+eqs(1/b0,3);
     var xa=-1/a;F.line(xa,-4,xa,4,"g-dash");F.label(xa,3.6,"x = "+frT(xa),"g-lbl",4,0);}
   if(r==="1/(1 + ax)"){var xa2=-1/a,lo=Math.min(xa2,3),hi=Math.max(xa2,-3);
     F.path(f,"g-sec",-3,xa2-1e-3);F.path(f,"g-sec",xa2+1e-3,3);F.path(Fp,"g-curve",-3,xa2-1e-3);F.path(Fp,"g-curve",xa2+1e-3,3);}
   else{F.path(f,"g-sec");F.path(Fp,"g-curve");}
   F.label(-2.9,3.55,"f (teal)   F (orange)","g-lbl",0,0);
   var html="<b><i>f</i>(<i>x</i>) = "+fH+"</b>: a primitive is <b><i>F</i>(<i>x</i>) = "+FH+"</b>";
   html+=(Math.abs(a-1)<1e-12?" (here <i>a</i> = 1, so there is nothing to divide by).":" (divide by <i>a</i> = "+as+": 1/"+(a<0?"("+as+")":as)+" = "+frH(ia)+").");
   html+="<br>Check: <i>F</i>′(<i>x</i>) = "+chk+" = <i>f</i>(<i>x</i>).";
   if(r==="1/(1 + ax)")html+=" The absolute value lets <i>F</i> work on both sides of the asymptote <i>x</i> = "+frH(-1/a)+".";
   var box;
   if(und){html+="<br><b class='noc'>At "+I("x")+" = "+xs+", 1 + "+I("ax")+" = 0: "+I("f")+" is not defined here</b> (vertical asymptote), and neither is <i>F</i>.";
     box="x = "+xs+": f is not defined (1 + ax = 0)";}
   else{var y0=Fp(x0),m=f(x0);tick(F,x0,y0,m,24,"g-tan");F.dot(x0,y0,"g-dot",3.8);F.dot(x0,m,"g-dot2",3.6);
     var off=(!inWin(F,x0,y0)||!inWin(F,x0,m))?" (A point is outside the graph window.)":"";
     html+="<br>At <i>x</i> = "+xs+", the slope of the tangent to <i>F</i> is <i>f</i>("+xs+") = "+val+"."+off;
     box="F(x) = "+FT+";  F′("+xs+") = f("+xs+") "+(val.indexOf("≈")>=0?"≈ "+fx(m,3):"= "+num(m,3));}
   return {box:box,html:html};}},

 /* Key idea 3: reverse chain rule, f(x) = m x g(u) with a fixed inside u */
 revchain:{aria:"interactive graph of a function of the form u prime times a function of u, and its primitive",frame:{xmin:-2,xmax:2,ymin:-4,ymax:4,xstep:.5,xlab:1,ylab:1},
  choice:{id:"k",label:"form",options:["u′u²","u′/u","u′eᵘ","u′cos u"],value:"u′u²"},
  sliders:[{id:"m",label:"<i>m</i>",min:1,max:4,step:1,value:3,dec:0},{id:"x",label:"<i>x</i>",min:-2,max:2,step:.1,value:.5,dec:1}],
  fix:function(P,set){set("m",Math.min(4,Math.max(1,Math.round(P.m))));set("x",Math.min(2,Math.max(-2,r1(P.x))));},
  tour:function(){return [{to:{m:3,x:.5},ms:400},{to:{m:2},ms:1200},{to:{m:2},ms:900},{to:{x:1.4},ms:1600},{to:{m:4},ms:1200},{to:{x:-1},ms:1800},{to:{m:3,x:.5}}];},
  draw:function(F,P){var m=P.m,x0=P.x,k=P.k,c=m/2,xs=num(x0,1);
   var mx=(m===1?"":m)+I("x"),f,Fp,uH,upH,fH,rw,FH,FT,note="";
   if(k==="u′u²"){uH=I("x")+"² "+MINUS+" 1";upH="2"+I("x");f=function(x){return m*x*Math.pow(x*x-1,2);};Fp=function(x){return m/6*Math.pow(x*x-1,3);};
     fH=mx+"("+uH+")²";rw=(m===2?"":cfH(c)+"· ")+"2"+I("x")+"("+uH+")²";
     FH=(m===2?"":cfH(c)+"· ")+"("+uH+")³/3"+(m===2?"":" = "+cfH(m/6)+"("+uH+")³");FT=cfT(m/6)+"(x² − 1)³";}
   else if(k==="u′/u"){uH=I("x")+"² + 2";upH="2"+I("x");f=function(x){return m*x/(x*x+2);};Fp=function(x){return c*Math.log(x*x+2);};
     fH=mx+"/("+uH+")";rw=(m===2?"":cfH(c)+"· ")+"2"+I("x")+"/("+uH+")";FH=cfH(c)+"ln("+uH+")";FT=cfT(c)+"ln(x² + 2)";
     note=" Here <i>u</i> = <i>x</i>² + 2 is always positive, so no absolute value is needed.";}
   else if(k==="u′eᵘ"){uH=MINUS+I("x")+"²";upH=MINUS+"2"+I("x");f=function(x){return m*x*Math.exp(-x*x);};Fp=function(x){return -c*Math.exp(-x*x);};
     fH=mx+pw("e",MINUS+I("x")+"²");rw=cfH(-c)+(m===2?"":"· ")+"("+MINUS+"2"+I("x")+")"+pw("e",MINUS+I("x")+"²");FH=cfH(-c)+pw("e",MINUS+I("x")+"²");FT=cfT(-c)+"e^(−x²)";}
   else{uH=I("x")+"²";upH="2"+I("x");f=function(x){return m*x*Math.cos(x*x);};Fp=function(x){return c*Math.sin(x*x);};
     fH=mx+" cos("+uH+")";rw=(m===2?"":cfH(c)+"· ")+"2"+I("x")+" cos("+uH+")";FH=cfH(c)+"sin("+uH+")";FT=cfT(c)+"sin(x²)";}
   F.path(f,"g-sec");F.path(Fp,"g-curve");F.label(-1.95,3.55,"f (teal)   F (orange)","g-lbl",0,0);
   var html="<b><i>f</i>(<i>x</i>) = "+fH+"</b>. <i>u</i> = "+uH+" and <i>u</i>′ = "+upH+".";
   if(m===2)html+=k==="u′eᵘ"?" The factor 2<i>x</i> is <i>u</i>′ apart from the sign: <i>f</i>(<i>x</i>) = "+rw+".":" <b class='okc'>The factor 2"+I("x")+" is exactly "+I("u")+"′</b>: no number to adjust.";
   else html+=" Adjust the number: <i>f</i>(<i>x</i>) = "+rw+".";
   html+="<br>So a primitive is <b><i>F</i>(<i>x</i>) = "+FH+"</b>."+note;
   var y0=Fp(x0),sl=f(x0);tick(F,x0,y0,sl,24,"g-tan");F.dot(x0,y0,"g-dot",3.8);F.dot(x0,sl,"g-dot2",3.6);
   var off=(!inWin(F,x0,y0)||!inWin(F,x0,sl))?" (A point is outside the graph window.)":"";
   var sv=Math.abs(sl)<1e-12?"= 0":eqs(sl,3);
   html+="<br>At <i>x</i> = "+xs+", the slope of <i>F</i> is <i>f</i>("+xs+") "+sv+"."+off;
   var box="F(x) = "+FT+";  F′("+xs+") = f("+xs+") "+sv;
   return {box:box,html:html};}},

 /* Key idea 4: (ax + b)/(cx + d) = a/c + k/(cx + d) and its primitive */
 linlin:{aria:"interactive graph of f(x) = (a x + b)/(c x + d) and a primitive on one side of the asymptote",frame:{xmin:-6,xmax:6,ymin:-6,ymax:8,xstep:1,xlab:2,ystep:1,ylab:2},
  choice:{id:"side",label:"interval",options:["right of the asymptote","left of the asymptote"],value:"right of the asymptote"},
  sliders:[{id:"a",label:"<i>a</i>",min:1,max:4,step:1,value:3,dec:0},{id:"b",label:"<i>b</i>",min:-4,max:4,step:1,value:-1,dec:0},{id:"c",label:"<i>c</i>",min:1,max:3,step:1,value:1,dec:0},{id:"d",label:"<i>d</i>",min:-3,max:3,step:1,value:2,dec:0}],
  fix:function(P,set){set("a",Math.min(4,Math.max(1,Math.round(P.a))));set("b",Math.min(4,Math.max(-4,Math.round(P.b))));set("c",Math.min(3,Math.max(1,Math.round(P.c))));set("d",Math.min(3,Math.max(-3,Math.round(P.d))));},
  tour:function(){return [{to:{a:3,b:-1,c:1,d:2},ms:400},{to:{b:2},ms:1400},{to:{a:2,b:4,c:1,d:2},ms:1400},{to:{b:4},ms:900},{to:{c:2,d:1,a:3,b:1},ms:1600},{to:{a:3,b:-1,c:1,d:2},ms:1400}];},
  draw:function(F,P){var a=P.a,b=P.b,c=P.c,d=P.d,right=P.side!=="left of the asymptote";
   var x0=-d/c,q=a/c,N=b*c-a*d,k=N/c,kc=N/(c*c);
   var lin=function(p,r){var t=(p===1?"":p)+I("x");if(r!==0)t+=(r<0?" "+MINUS+" ":" + ")+Math.abs(r);return t;};
   var linT=function(p,r){var t=(p===1?"":p)+"x";if(r!==0)t+=(r<0?" − ":" + ")+Math.abs(r);return t;};
   var top=b===0?(a===1?"":a)+I("x"):lin(a,b),bot=lin(c,d),botT=linT(c,d),botP=(d===0&&c===1)?I("x"):"("+bot+")";
   var f=function(x){return (a*x+b)/(c*x+d);},Fp=function(x){return q*x+kc*Math.log(Math.abs(c*x+d));};
   F.line(x0,-6,x0,8,"g-dash");F.line(-6,q,6,q,"g-dash");F.label(x0,7.4,"x = "+frT(x0),"g-lbl",4,0);
   F.path(f,"g-sec",-6,x0-1e-3);F.path(f,"g-sec",x0+1e-3,6);
   if(right)F.path(Fp,"g-curve",x0+1e-3,6);else F.path(Fp,"g-curve",-6,x0-1e-3);
   F.label(-5.9,-5.4,"f (teal)   F (orange)","g-lbl",0,0);
   var html="<b><i>f</i>(<i>x</i>) = "+(b===0?top:"("+top+")")+"/"+botP+"</b>.";
   var qH=frH(q),qx=(Math.abs(q-1)<1e-12?"":frH(q)+(rat(q)[1]===1?"":"&#8239;"))+I("x");
   var iv=right?"]"+frH(x0)+", +∞[":"]"+MINUS+"∞, "+frH(x0)+"[";
   if(N===0){html+="<br>Step 1: "+(Math.abs(q-1)<1e-12?"the top is equal to the bottom":top+" = "+cfH(q)+botP+": the top is a number times the bottom")+", so <i>k</i> = 0.";
     html+="<br><b class='okc'>"+I("f")+"("+I("x")+") = "+qH+" for every "+I("x")+" ≠ "+frH(x0)+"</b>: a constant. A primitive on "+iv+" is <b><i>F</i>(<i>x</i>) = "+qx+"</b>.";
     return {box:"k = 0: f(x) = "+frT(q)+" (x ≠ "+frT(x0)+"), F(x) = "+(Math.abs(q-1)<1e-12?"":cfT(q))+"x",html:html};}
   var kH=frH(Math.abs(k)),sg=k<0?" "+MINUS+" ":" + ";
   var qb=(d===0&&c===1)?cfH(q).replace("&#8239;",""):cfH(q);html+="<br>Step 1: "+top+" = "+qb+botP+(d===0&&c===1&&k<0?" + ("+MINUS+kH+")":sg+kH)+", so <i>k</i> = "+frH(k)+".";
   /* k/(cx + d) written with whole numbers: N/(c(cx + d)) */
   var g=gcd(N,c),Nn=Math.abs(N)/g,cd=c/g,fracH=Nn+"/"+(cd===1?botP:"("+cd+botP+")"),fracT=Nn+"/"+(cd===1?(d===0&&c===1?"x":"("+botT+")"):"("+cd+"("+botT+"))");
   html+="<br>Step 2: <i>f</i>(<i>x</i>) = "+qH+sg+fracH+".";
   var lnH=(right&&c*1>0)?"ln"+botP:"ln|"+bot+"|",lnA="ln|"+bot+"|";
   var FH=qx+(kc<0?" "+MINUS+" ":" + ")+cfH(Math.abs(kc))+(right?(d===0&&c===1?"ln "+I("x"):"ln("+bot+")"):lnA);
   html+="<br>Step 3: the second part gives a logarithm, divided by <i>c</i> = "+c+". A primitive on "+iv+" is <b><i>F</i>(<i>x</i>) = "+FH+"</b>.";
   html+=right?" Here "+bot+" &gt; 0, so no absolute value is needed.":" <b>Here "+bot+" &lt; 0, so keep the absolute value</b>: ln|"+bot+"| is defined, ln("+bot+") is not.";
   var FT=(Math.abs(q-1)<1e-12?"":cfT(q))+"x"+(kc<0?" − ":" + ")+cfT(Math.abs(kc))+"ln"+(right?(d===0&&c===1?" x":"("+botT+")"):"|"+botT+"|");
   var box="f(x) = "+frT(q)+(k<0?" − ":" + ")+fracT+";  F(x) = "+FT;
   if(box.length>56)box="F(x) = "+FT+" on "+(right?"the right":"the left");
   return {box:box,html:html};}},

 /* Key idea 5: v(t) = v0 + a t, s(t) = v0 t + a t^2 / 2 with s(0) = 0 */
 motion:{aria:"interactive graph of the velocity v(t) = v(0) + a t, with the position s(t) as the shaded area",frame:{xmin:0,xmax:6,ymin:-8,ymax:12,xstep:1,xlab:1,ystep:2,ylab:4,xname:"t",yname:"v"},
  sliders:[{id:"a",label:"<i>a</i>",min:-2,max:2,step:.5,value:-1,dec:1},{id:"v",label:"<i>v</i>(0)",min:0,max:4,step:.5,value:3,dec:1},{id:"t",label:"<i>t</i>",min:0,max:6,step:.1,value:2,dec:1}],
  fix:function(P,set){set("a",Math.min(2,Math.max(-2,snap(P.a,.5))));set("v",Math.min(4,Math.max(0,snap(P.v,.5))));set("t",Math.min(6,Math.max(0,r1(P.t))));},
  tour:function(){return [{to:{a:-1,v:3,t:2},ms:400},{to:{t:3},ms:1200},{to:{t:3},ms:900},{to:{t:5},ms:1600},{to:{a:1},ms:1400},{to:{a:0},ms:1200},{to:{a:0},ms:900},{to:{a:-1,v:3,t:2}}];},
  draw:function(F,P){var a=P.a,v0=P.v,t=P.t,h=a/2,vt=function(x){return v0+a*x;},st=function(x){return v0*x+h*x*x;};
   var V=Math.round(vt(t)*100)/100,S=st(t),ts=num(t,1),as=num(a,1),vs=num(v0,1);
   /* shade from 0 to t: above the axis orange, below teal */
   if(t>0){var n=60,up="",dn="";
     for(var i=0;i<=n;i++){var x=t*i/n,y=vt(x);up+=(i?" L":"M")+F.sx(x).toFixed(1)+","+F.sy(Math.max(0,y)).toFixed(1);dn+=(i?" L":"M")+F.sx(x).toFixed(1)+","+F.sy(Math.min(0,y)).toFixed(1);}
     var z=" L"+F.sx(t).toFixed(1)+","+F.sy(0).toFixed(1)+" L"+F.sx(0).toFixed(1)+","+F.sy(0).toFixed(1)+" Z";
     el("path",{"class":"g-shadeA",d:up+z},F.dyn);el("path",{"class":"g-shadeAlt",d:dn+z},F.dyn);}
   F.path(vt,"g-curve");F.line(t,-8,t,12,"g-cursor");F.dot(t,V,"g-dot",3.8);
   var vH="<i>v</i>(<i>t</i>) = "+polyH([[v0,""],[a,I("t")]]),sH="<i>s</i>(<i>t</i>) = "+polyH([[v0,I("t")],[h,I("t")+"²"]]);
   var html="<b><i>a</i> = "+as+" m/s²</b>, <i>v</i>(0) = "+vs+" m/s, <i>s</i>(0) = 0.<br>"+vH+" (a primitive of <i>a</i> with <i>v</i>(0) = "+vs+"), and "+sH+" (a primitive of <i>v</i> with <i>s</i>(0) = 0).";
   var Ss=(isEx(S,2)?"= ":"≈ ")+(isEx(S,2)?num(S,2):fx(S,2));
   var sub=function(ts2){var out="";ts2.forEach(function(q){var c=q[0],body=q[1];if(Math.abs(c)<1e-12)return;var m=num(Math.abs(c),2)+body;out+=out?(c<0?" "+MINUS+" ":" + ")+m:(c<0?MINUS:"")+m;});return out||"0";};
   html+="<br>At <i>t</i> = "+ts+" s: <i>v</i>("+ts+") = "+(v0!==0&&a!==0&&t!==0?sub([[v0,""],[a," · "+ts]])+" = ":"")+num(V,2)+" m/s and <i>s</i>("+ts+") "+(t!==0&&(v0!==0||a!==0)?"= "+sub([[v0," · "+ts],[h," · "+ts+"²"]])+" ":"")+Ss+" m.";
   var box="t = "+ts+" s: v = "+num(V,2)+" m/s, s "+Ss+" m";
   if(a===0&&v0===0){html+="<br><b>"+I("v")+" = 0 all the time: the object does not move.</b>";box="v = 0: the object does not move";}
   else if(a===0)html+="<br><i>a</i> = 0: constant velocity, so the object is never at rest.";
   else{var tr=-v0/a;
     if(v0===0){html+="<br>The object starts at rest: <i>v</i>(0) = 0. After that <i>v</i> is "+(a>0?"positive, so it is not at rest again.":"negative: the object moves back.")+(t===0?" <b class='okc'>At "+I("t")+" = 0 it is at rest.</b>":"");if(t===0)box+=": at rest";}
     else if(tr>=0&&tr<=6+1e-9){var trs=isEx(tr,2)?"= "+num(tr,2):"≈ "+fx(tr,2);
       if(Math.abs(V)<1e-9){html+="<br><b class='okc'>"+I("v")+"("+ts+") = 0: the object is at rest at this moment.</b>";box+=": at rest";}
       else html+="<br>The object is at rest when <i>v</i>(<i>t</i>) = 0: <i>t</i> "+trs+" s"+(t>tr?". After that <i>v</i> is negative: the object moves back.":".");}
     else if(a>0)html+="<br><i>v</i> stays positive: the object is never at rest after <i>t</i> = 0.";
     else html+="<br><i>v</i> is not 0 in the window.";}
   if(t>0&&!(a===0&&v0===0))html+="<br><i>s</i>("+ts+") is the shaded area"+(Math.min(v0,V)<0?": the teal part, below the <i>t</i>-axis, counts as negative.":".");
   if(V>12||V<-8)html+=" (The point is outside the graph window.)";
   return {box:box,html:html};}}
};


/* ---------- static figures for problems and solutions ---------- */
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_i1" */
  var mark='[data-s67="s7_m5_i1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
