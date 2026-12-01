/* s7_m5_i3: the graphs of S7_M5_I3, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- I3 helpers ---------- */
function grp(s){return s.replace(/^(−?)(\d+)/,function(m,sg,d){return d.length>4?sg+d.replace(/\B(?=(\d{3})+(?!\d))/g," "):m;});}
function nm(v,d){return grp(num(v,d));}
function isEx(v,d){var p=Math.pow(10,d);return Math.abs(v*p-Math.round(v*p))<1e-7;}
function fx(v,d){var t=v.toFixed(d);if(/^-0\.?0*$/.test(t))t=t.slice(1);return grp(t.replace("-",MINUS));}
function eqs(v,d){return isEx(v,d)?"=\u00A0"+nm(v,d):"≈\u00A0"+fx(v,d);}
function eqv(v){return (v!==0&&Math.abs(v)<.0005)?"≈\u00A0"+fx(v,5):eqs(v,3);}
function snap(v,st){return Math.round(v/st)*st;}
function intg(lo,hi){return "∫<sub>"+lo+"</sub><sup>"+hi+"</sup>";}
function brk(lo,hi){return "<sub>"+lo+"</sub><sup>"+hi+"</sup>";}
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a;}
function fracs(n,d){var g=gcd(n,d)||1;n/=g;d/=g;return d===1?num(n,0):(n<0?MINUS:"")+Math.abs(n)+"/"+d;}
/* shade the region between the graph of f and the x-axis from x0 to x1 */
function area(F,f,x0,x1,cls){if(!(x1>x0))return;var o=F.o,n=160,sp=o.ymax-o.ymin,d="M"+F.sx(x0).toFixed(1)+","+F.sy(0).toFixed(1);
  for(var i=0;i<=n;i++){var x=x0+(x1-x0)*i/n,y=Math.max(o.ymin-sp,Math.min(o.ymax+sp,f(x)));d+=" L"+F.sx(x).toFixed(1)+","+F.sy(y).toFixed(1);}
  d+=" L"+F.sx(x1).toFixed(1)+","+F.sy(0).toFixed(1)+" Z";el("path",{"class":cls,d:d},F.dyn);}
/* above the axis in the accent colour, below the axis in the warning colour */
function sarea(F,f,x0,x1){area(F,function(x){return Math.max(f(x),0);},x0,x1,"g-shadeA");area(F,function(x){return Math.min(f(x),0);},x0,x1,"g-shadeW");}
/* "2x + 3" from p, q (whole numbers) */
function linpq(p,q){var t="";if(p!==0)t=(p===1?"":p===-1?MINUS:num(p,0))+I("x");
  if(q!==0)t+=(t?(q<0?" "+MINUS+" ":" + "):(q<0?MINUS:""))+num(Math.abs(q),0);return t||"0";}
/* " + 3 ln 1.5", " − ln 1.5", "ln 1.5" */
function lnterm(k,r,first){var m=Math.abs(k),c=(m===1?"":num(m,0)+" ")+"ln "+r;if(first)return (k<0?MINUS:"")+c;return (k<0?" "+MINUS+" ":" + ")+c;}

/* ---------- the explorers ---------- */
var EXPLORERS={
 subst:{aria:"interactive graph: the area under a function of x from a to b and the equal area under the new function of u between the new bounds",
  frame:{xmin:0,xmax:5.4,ymin:0,ymax:1.4,xstep:.5,xlab:1,ystep:.2,ylab:.2,xname:"x, u"},
  sliders:[{id:"a",min:0,max:2,step:.1,value:0,dec:1},{id:"b",min:0,max:2,step:.1,value:1,dec:1}],
  choice:{id:"f",label:"function",options:["2x/(x² + 1)","x e⁻ˣ²","sin²x cos x"],value:"2x/(x² + 1)"},
  fix:function(P,set){var a=snap(P.a,.1),b=snap(P.b,.1);if(P.f==="sin²x cos x"){if(b>1.5)b=1.5;if(a>1.5)a=1.5;}if(a>b)a=b;set("a",Math.round(a*10)/10);set("b",Math.round(b*10)/10);},
  tour:function(){return [{to:{a:0,b:1},ms:600},{to:{b:2},ms:1800},{to:{a:1},ms:1600},{to:{a:0,b:1},ms:1600}];},
  draw:function(F,P){var a=P.a,b=P.b,opt=P.f,f,g,hu,u0,u1,xe,lines,val,V,box;
   var A=num(a,1),B=num(b,1);
   if(opt==="2x/(x² + 1)"){f=function(x){return 2*x/(x*x+1);};g=function(x){return x*x+1;};hu=function(u){return 1/u;};u0=1;u1=5.4;xe=2.2;}
   else if(opt==="x e⁻ˣ²"){f=function(x){return x*Math.exp(-x*x);};g=function(x){return x*x;};hu=function(u){return .5*Math.exp(-u);};u0=0;u1=5.4;xe=2.2;}
   else {f=function(x){var s=Math.sin(x);return s*s*Math.cos(x);};g=Math.sin;hu=function(u){return u*u;};u0=0;u1=1;xe=1.6;}
   var ga=g(a),gb=g(b);
   area(F,hu,ga,gb,"g-shadeAlt");area(F,f,a,b,"g-shadeA");
   F.path(hu,"g-sec",Math.max(u0,.001),u1);F.path(f,"g-curve",0,xe);
   F.dot(a,0,"g-dot",3.4);F.dot(b,0,"g-dot",3.4);F.dot(ga,0,"g-dot2",3.4);F.dot(gb,0,"g-dot2",3.4);
   F.label(.08,1.31,"orange: in x, from a to b","g-readA",0,0);
   F.label(.08,1.19,"blue: in u, between the new bounds","g-readB",0,0);
   var head,ub,cal;
   if(opt==="2x/(x² + 1)"){
     var GA=num(ga,2),GB=num(gb,2);V=Math.log(gb)-Math.log(ga);
     head="<b>"+I("u")+" = "+I("x")+"² + 1</b>, so "+I("du")+" = 2"+I("x")+" "+I("dx")+".";
     ub=I("x")+" = "+A+" gives "+I("u")+" = "+GA+"; "+I("x")+" = "+B+" gives "+I("u")+" = "+GB+".";
     cal=intg(A,B)+" 2"+I("x")+"/("+I("x")+"² + 1) "+I("dx")+" = "+intg(GA,GB)+" 1/"+I("u")+" "+I("du")+" = [ln "+I("u")+"]"+brk(GA,GB)+" = ln "+GB+" "+MINUS+" ln "+GA+(ga===1?" = ln "+GB:"")+" "+eqv(V)+".";}
   else if(opt==="x e⁻ˣ²"){
     var GA2=num(ga,2),GB2=num(gb,2);V=.5*(Math.exp(-ga)-Math.exp(-gb));
     head="<b>"+I("u")+" = "+I("x")+"²</b>, so "+I("du")+" = 2"+I("x")+" "+I("dx")+" and "+I("x")+" "+I("dx")+" = ½ "+I("du")+".";
     ub=I("x")+" = "+A+" gives "+I("u")+" = "+GA2+"; "+I("x")+" = "+B+" gives "+I("u")+" = "+GB2+".";
     var ea=ga===0?"1":"e<sup>"+MINUS+GA2+"</sup>";
     cal=intg(A,B)+" "+I("x")+" e<sup>"+MINUS+I("x")+"²</sup> "+I("dx")+" = ½"+intg(GA2,GB2)+" e<sup>"+MINUS+I("u")+"</sup> "+I("du")+" = ½("+ea+" "+MINUS+" e<sup>"+MINUS+GB2+"</sup>) "+(a===b?"= 0":eqv(V))+".";}
   else {
     V=(gb*gb*gb-ga*ga*ga)/3;
     var SA=a===0?"0":"sin "+A+" ≈ "+fx(ga,3),SB=b===0?"0":"sin "+B+" ≈ "+fx(gb,3);
     head="<b>"+I("u")+" = sin "+I("x")+"</b>, so "+I("du")+" = cos "+I("x")+" "+I("dx")+".";
     ub=I("x")+" = "+A+" gives "+I("u")+" = "+SA+"; "+I("x")+" = "+B+" gives "+I("u")+" = "+SB+".";
     cal=intg(A,B)+" sin²"+I("x")+" cos "+I("x")+" "+I("dx")+" = "+intg("sin "+A,"sin "+B)+" "+I("u")+"² "+I("du")+" = (sin³ "+B+" "+MINUS+" sin³ "+A+")/3 "+(a===b?"= 0":eqv(V))+".";}
   if(a===b){return {box:"a = b: both areas are 0",html:head+"<br>"+ub+"<br>The bounds are equal, so the integral is <b>0</b>."};}
   box="orange area = blue area "+eqv(V).replace("=\u00A0","");
   return {box:box,html:head+"<br>"+ub+"<br>"+cal+"<br>Both shaded areas are <b>"+eqv(V).replace("=\u00A0","")+"</b>."};}},

 rootsub:{aria:"interactive graph of y = x times the square root of (a x + 1), with the area from 0 to b shaded",
  frame:{xmin:0,xmax:4.2,ymin:0,ymax:15,xstep:.5,xlab:1,ystep:2.5,ylab:5},
  sliders:[{id:"b",min:0,max:4,step:.5,value:3,dec:1}],
  choice:{id:"a",label:"a",options:["a = 1","a = 2","a = 3"],value:"a = 1"},
  fix:function(P,set){set("b",snap(P.b,.5));},
  tour:function(){return [{to:{b:0},ms:1200},{to:{b:4},ms:2600},{to:{b:3},ms:1000}];},
  draw:function(F,P){var a=+P.a.slice(-1),b=P.b,f=function(x){return x*Math.sqrt(a*x+1);};
   area(F,f,0,b,"g-shadeA");F.path(f,"g-curve",0,4.2);F.dot(b,f(b),"g-dot",3.6);
   var U=a*b+1,UU=num(U,1),s=Math.round(Math.sqrt(U)),sq=Math.abs(s*s-U)<1e-9;
   var fn=I("x")+"√("+(a===1?"":a)+I("x")+" + 1)";
   var l1="<b>"+I("u")+" = "+(a===1?"":a)+I("x")+" + 1</b>, so "+I("x")+" = "+(a===1?I("u")+" "+MINUS+" 1":"("+I("u")+" "+MINUS+" 1)/"+a)+" and "+I("dx")+" = "+(a===1?I("du"):I("du")+"/"+a)+".";
   var l2=I("x")+" = 0 gives "+I("u")+" = 1; "+I("x")+" = "+num(b,1)+" gives "+I("u")+" = "+UU+".";
   if(b===0)return {box:"b = 0: the integral is 0",html:l1+"<br>"+l2+"<br>The bounds are equal, so the integral is <b>0</b>."};
   var fac=a===1?"":a===2?"¼":"(1/9)";
   var l3=intg("0",num(b,1))+" "+fn+" "+I("dx")+" = "+fac+intg("1",UU)+" ("+I("u")+"<sup>3/2</sup> "+MINUS+" "+I("u")+"<sup>1/2</sup>) "+I("du")+" = "+fac+"[⅖"+I("u")+"<sup>5/2</sup> "+MINUS+" ⅔"+I("u")+"<sup>3/2</sup>]"+brk("1",UU);
   var V=(1/(a*a))*((.4*Math.pow(U,2.5)-2/3*Math.pow(U,1.5))-(.4-2/3)),vs;
   if(sq){vs="=\u00A0"+fracs(6*Math.pow(s,5)-10*Math.pow(s,3)+4,15*a*a)+" ≈\u00A0"+fx(V,3);}else vs="≈\u00A0"+fx(V,3);
   return {box:"shaded area "+vs.replace(/<\/?[a-z]+>/g,""),html:l1+"<br>"+l2+"<br>"+l3+"<br>Shaded area <b>"+vs+"</b>"+(sq?"":" ("+I("u")+" = "+UU+" is not a perfect square, so the value is rounded)")+"."};}},

 parts:{aria:"interactive graph of a product, with the area from 0 to b shaded, split by integration by parts",
  frame:{xmin:0,xmax:4.2,ymin:-3.5,ymax:1.5,xstep:.5,xlab:1,ystep:.5,ylab:1},
  sliders:[{id:"b",min:0,max:4,step:.1,value:2,dec:1}],
  choice:{id:"f",label:"product",options:["x cos x","x e⁻ˣ"],value:"x cos x"},
  fix:function(P,set){set("b",Math.round(snap(P.b,.1)*10)/10);},
  tour:function(){return [{to:{b:0},ms:1000},{to:{b:4},ms:3200},{to:{b:2},ms:1200}];},
  draw:function(F,P){var b=P.b,B=num(b,1),cosx=P.f==="x cos x",f=cosx?function(x){return x*Math.cos(x);}:function(x){return x*Math.exp(-x);};
   sarea(F,f,0,b);F.path(f,"g-curve",0,4.2);F.dot(b,f(b),"g-dot",3.6);
   var l1,l2,l3,V,below=false;
   if(cosx){l1="<b>"+I("u")+" = "+I("x")+"</b>, "+I("v")+"′ = cos "+I("x")+"; "+I("u")+"′ = 1, "+I("v")+" = sin "+I("x")+".";
     l2=intg("0",B)+" "+I("x")+" cos "+I("x")+" "+I("dx")+" = ["+I("x")+" sin "+I("x")+"]"+brk("0",B)+" "+MINUS+" "+intg("0",B)+" sin "+I("x")+" "+I("dx");
     var T1=b*Math.sin(b),T2=1-Math.cos(b);V=T1-T2;below=b>Math.PI/2;
     var CB=(b===1?"":B+" ");l3="[uv] part: "+CB+"sin "+B+" "+eqs(T1,3)+"; new integral: 1 "+MINUS+" cos "+B+" "+eqs(T2,3)+".<br>Value: "+CB+"sin "+B+" "+MINUS+" (1 "+MINUS+" cos "+B+") <b>"+eqv(V)+"</b>.";}
   else {l1="<b>"+I("u")+" = "+I("x")+"</b>, "+I("v")+"′ = e<sup>"+MINUS+I("x")+"</sup>; "+I("u")+"′ = 1, "+I("v")+" = "+MINUS+"e<sup>"+MINUS+I("x")+"</sup>.";
     l2=intg("0",B)+" "+I("x")+" e<sup>"+MINUS+I("x")+"</sup> "+I("dx")+" = ["+MINUS+I("x")+" e<sup>"+MINUS+I("x")+"</sup>]"+brk("0",B)+" + "+intg("0",B)+" e<sup>"+MINUS+I("x")+"</sup> "+I("dx");
     var S1=-b*Math.exp(-b),S2=1-Math.exp(-b);V=S1+S2;
     l3="[uv] part: "+MINUS+(b===1?"":B+" ")+"e<sup>"+MINUS+B+"</sup> "+eqs(S1,3)+"; new integral: 1 "+MINUS+" e<sup>"+MINUS+B+"</sup> "+eqs(S2,3)+".<br>Value: 1 "+MINUS+" "+num(b+1,1)+" e<sup>"+MINUS+B+"</sup> <b>"+eqv(V)+"</b>.";}
   if(b===0)return {box:"b = 0: the integral is 0",html:l1+"<br>The bounds are equal, so the integral is <b>0</b>."};
   return {box:"integral from 0 to "+B+" "+eqv(V),html:l1+"<br>"+l2+"<br>"+l3+(below?"<br>Part of the shaded area is below the "+I("x")+"-axis: it counts as negative.":"")};}},

 lnparts:{aria:"interactive graph of ln x or x ln x, with the area from 1 to b shaded",
  frame:{xmin:0,xmax:4.2,ymin:-1,ymax:6,xstep:.5,xlab:1,ystep:1,ylab:1},
  sliders:[{id:"b",min:1,max:4,step:.5,value:2,dec:1}],
  choice:{id:"f",label:"function",options:["ln x","x ln x"],value:"x ln x"},
  fix:function(P,set){set("b",snap(P.b,.5));},
  tour:function(){return [{to:{b:1},ms:1000},{to:{b:4},ms:2600},{to:{b:2},ms:1000}];},
  draw:function(F,P){var b=P.b,B=num(b,1),lnx=P.f==="ln x",f=lnx?Math.log:function(x){return x*Math.log(x);};
   area(F,f,1,b,"g-shadeA");F.path(f,"g-curve",.02,4.2);F.dot(b,f(b),"g-dot",3.6);F.dot(1,0,"g-dot2",3.4);
   var l1,l2,l3,V;
   if(lnx){l1="<b>"+I("u")+" = ln "+I("x")+"</b>, "+I("v")+"′ = 1; "+I("u")+"′ = 1/"+I("x")+", "+I("v")+" = "+I("x")+".";
     l2=intg("1",B)+" ln "+I("x")+" "+I("dx")+" = ["+I("x")+" ln "+I("x")+"]"+brk("1",B)+" "+MINUS+" "+intg("1",B)+" 1 "+I("dx");
     V=b*Math.log(b)-(b-1);l3="= "+(b===1?"":B+" ")+"ln "+B+" "+MINUS+" "+num(b-1,1)+" <b>"+eqs(V,3)+"</b>.";}
   else {l1="<b>"+I("u")+" = ln "+I("x")+"</b>, "+I("v")+"′ = "+I("x")+"; "+I("u")+"′ = 1/"+I("x")+", "+I("v")+" = "+I("x")+"²/2.";
     l2=intg("1",B)+" "+I("x")+" ln "+I("x")+" "+I("dx")+" = ["+I("x")+"²/2 · ln "+I("x")+"]"+brk("1",B)+" "+MINUS+" "+intg("1",B)+" "+I("x")+"/2 "+I("dx");
     var c1=b*b/2,c2=(b*b-1)/4;V=c1*Math.log(b)-c2;l3="= "+(c1===1?"":nm(c1,4)+" ")+"ln "+B+" "+MINUS+" "+nm(c2,4)+" <b>"+eqs(V,3)+"</b>.";}
   if(b===1)return {box:"b = 1: the integral is 0",html:l1+"<br>The bounds are equal (and ln 1 = 0), so the integral is <b>0</b>."};
   return {box:"shaded area from 1 to "+B+" "+eqs(V,3),html:l1+"<br>"+l2+"<br>"+l3+"<br>The lower bound gives 0, because ln 1 = 0."};}},

 linlin:{aria:"interactive graph of y = (p x + q)/(x + 2), with its asymptotes and the area from 0 to b shaded",
  frame:{xmin:-4,xmax:3.5,ymin:-6,ymax:6,xstep:.5,xlab:1,ystep:1,ylab:2},
  sliders:[{id:"p",min:-2,max:3,step:1,value:2,dec:0},{id:"q",min:-3,max:4,step:1,value:3,dec:0},{id:"b",min:0,max:3,step:.5,value:1,dec:1}],
  fix:function(P,set){set("p",Math.round(P.p));set("q",Math.round(P.q));set("b",snap(P.b,.5));},
  tour:function(){return [{to:{p:2,q:3,b:1},ms:600},{to:{b:3},ms:1600},{to:{q:-1},ms:1800},{to:{p:1,q:2},ms:1600},{to:{p:2,q:3,b:1},ms:1400}];},
  draw:function(F,P){var p=P.p,q=P.q,b=P.b,B=num(b,1),k=q-2*p,f=function(x){return (p*x+q)/(x+2);};
   if(k!==0){F.line(-2,-6,-2,6,"g-dash");F.line(-4,p,3.5,p,"g-dash");}
   sarea(F,f,0,b);
   if(k!==0){F.path(f,"g-curve",-4,-2.0005);F.path(f,"g-curve",-1.9995,3.5);}else F.path(function(){return p;},"g-curve",-4,3.5);
   if(b>0)F.dot(b,f(b),"g-dot",3.6);
   var top=linpq(p,q),l1,fxs,prim;
   var kk=(k<0?" "+MINUS+" ":" + ")+Math.abs(k);
   if(p===0&&q===0){l1="The top is 0, so "+I("f")+"("+I("x")+") = 0 and every integral of it is 0.";return {box:"f(x) = 0: the integral is 0",html:l1};}
   if(p===0){l1="The top is just a number: "+I("f")+"("+I("x")+") = "+(q<0?MINUS:"")+Math.abs(q)+"/("+I("x")+" + 2). There is nothing to rewrite.";}
   else if(k===0){l1=top+" = "+(p===1?"":p===-1?MINUS:num(p,0))+"("+I("x")+" + 2), so "+I("f")+"("+I("x")+") = "+num(p,0)+": a constant, with no ln term.";}
   else {fxs=num(p,0)+kk+"/("+I("x")+" + 2)";l1=top+" = "+(p===1?"":p===-1?MINUS:num(p,0))+"("+I("x")+" + 2)"+kk+", so "+I("f")+"("+I("x")+") = "+fxs+".";}
   if(b===0)return {box:"b = 0: the integral is 0",html:l1+"<br>The bounds are equal, so the integral is <b>0</b>."};
   var r=(b+2)/2,R=num(r,2),V=p*b+k*Math.log(r);
   var px=p===0?"":(p===1?"":p===-1?MINUS:num(p,0))+I("x"),lnp=k===0?"":(px?(k<0?" "+MINUS+" ":" + "):(k<0?MINUS:""))+(Math.abs(k)===1?"":Math.abs(k)+" ")+"ln("+I("x")+" + 2)";
   prim="["+px+lnp+"]"+brk("0",B);
   var pb=p*b,val=(pb!==0?nm(pb,1):"")+(k!==0?lnterm(k,R,pb===0):"");
   var l2=intg("0",B)+" "+I("f")+"("+I("x")+") "+I("dx")+" = "+prim+" = "+(k!==0?val+" <b>"+eqv(V)+"</b>":"<b>"+val+"</b>")+".";
   if(k!==0)l2+="<br>(ln("+B+" + 2) "+MINUS+" ln 2 = ln "+R+".)";
   var z=p!==0?-q/p:null,note="";
   if(z!==null&&z>0&&z<b)note="<br>Part of the shaded area is below the "+I("x")+"-axis: it counts as negative.";
   else if(f(b/2)<0)note="<br>The shaded area is below the "+I("x")+"-axis, so the integral is negative.";
   return {box:"integral from 0 to "+B+" "+eqv(V),html:l1+"<br>"+l2+note};}}
};
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_i3" */
  var mark='[data-s67="s7_m5_i3"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
