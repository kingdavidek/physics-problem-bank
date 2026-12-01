/* s7_m5_i2: the graphs of S7_M5_I2, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- I2 helpers ---------- */
function rnd(v,d){var p=Math.pow(10,d),r=Math.round(Math.abs(v)*p+1e-7);return (v<0&&r?-r:r)/p;}
function fx(v,d){if(!isFinite(v))return "?";return rnd(v,d).toFixed(d).replace("-",MINUS);}
function eqv(v,d){if(d==null)d=2;var p=Math.pow(10,d);return (Math.abs(v*p-Math.round(v*p))<1e-7?"= ":"≈ ")+fx(v,d);}
function shade(F,f,x0,x1,cls){var d="M"+F.sx(x0).toFixed(1)+","+F.sy(0).toFixed(1);for(var i=0;i<=80;i++){var x=x0+(x1-x0)*i/80;d+=" L"+F.sx(x).toFixed(1)+","+F.sy(f(x)).toFixed(1);}d+=" L"+F.sx(x1).toFixed(1)+","+F.sy(0).toFixed(1)+" Z";return el("path",{"class":cls,d:d},F.dyn);}
function shadeBetween(F,top,bot,x0,x1,cls){var d="",i,x;for(i=0;i<=80;i++){x=x0+(x1-x0)*i/80;d+=(i?" L":"M")+F.sx(x).toFixed(1)+","+F.sy(top(x)).toFixed(1);}for(i=80;i>=0;i--){x=x0+(x1-x0)*i/80;d+=" L"+F.sx(x).toFixed(1)+","+F.sy(bot(x)).toFixed(1);}return el("path",{"class":cls,d:d+" Z"},F.dyn);}
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a||1;}
/* exact decimal with up to 4 places, trailing zeros removed */
function dz(v){var s=rnd(v,4).toFixed(4).replace(/0+$/,"").replace(/\.$/,"");if(s==="-0")s="0";return s.replace("-",MINUS);}
/* fraction with denominator dividing den, or null if v is not such a fraction */
function fr(v,den){var n=Math.round(v*den);if(Math.abs(v*den-n)>1e-6)return null;var g=gcd(n,den),p=n/g,q=den/g;return (p<0?MINUS:"")+Math.abs(p)+(q===1?"":"/"+q);}
function isDec(v,d){var p=Math.pow(10,d);return Math.abs(v*p-Math.round(v*p))<1e-6;}
/* a value: the exact fraction (or exact decimal) when there is one, else null */
function exact(v,den){if(isDec(v,4))return dz(v);return den?fr(v,den):null;}
/* "= 20/3 ≈ 6.67", "= 4.5", "≈ 2.80" */
function val(v,den){var e=exact(v,den);if(e==null)return "≈ "+fx(v,2);if(e.indexOf("/")<0)return "= "+e;return "= "+e+" ≈ "+fx(v,2);}
function valFr(v,den){var e=den?fr(v,den):null;if(e==null)return "≈ "+fx(v,2);if(e.indexOf("/")<0)return "= "+e;return "= "+e+(isDec(v,2)?" = "+dz(v):" ≈ "+fx(v,2));}
function par(s){return s.charAt(0)===MINUS?"("+s+")":s;}
function IN(a,b){return "∫<sub>"+a+"</sub><sup>"+b+"</sup>";}
var FX=I("f")+"("+I("x")+") "+I("dx");

/* ---------- the explorers ---------- */
var FTC={
 "x² − 2x + 3":{name:I("f")+"("+I("x")+") = "+I("x")+"² − 2"+I("x")+" + 3",Fn:I("F")+"("+I("x")+") = "+I("x")+"³/3 − "+I("x")+"² + 3"+I("x"),f:function(x){return x*x-2*x+3;},F:function(x){return x*x*x/3-x*x+3*x;},den:24,pos:function(){return true;}},
 "√x":{name:I("f")+"("+I("x")+") = √"+I("x"),Fn:I("F")+"("+I("x")+") = (2/3)"+I("x")+"√"+I("x"),f:function(x){return Math.sqrt(Math.max(0,x));},F:function(x){return 2/3*Math.pow(x,1.5);},den:3,pos:function(){return true;}},
 "cos x":{name:I("f")+"("+I("x")+") = cos "+I("x"),Fn:I("F")+"("+I("x")+") = sin "+I("x"),f:Math.cos,F:Math.sin,den:0,sym:function(x){return x===0?"0":"sin "+dz(x);},pos:function(a,b){return Math.max(a,b)<=Math.PI/2;}}
};
var EXPLORERS={
 /* Key idea 1: F(b) - F(a) */
 ftc:{aria:"interactive graph of a function f with the region between the graph and the x-axis from x = a to x = b shaded, and the integral F(b) minus F(a)",
  frame:{xmin:-.5,xmax:4,ymin:-1.5,ymax:7,xstep:.5,xlab:1,ystep:1,ylab:2},
  choice:{id:"f",label:"function",options:["x² − 2x + 3","√x","cos x"],value:"x² − 2x + 3"},
  sliders:[{id:"a",label:"<i>a</i>",min:0,max:3.5,step:.5,value:1,dec:1},{id:"b",label:"<i>b</i>",min:0,max:3.5,step:.5,value:3,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);set("b",Math.round(P.b*2)/2);},
  tour:function(){return [{to:{a:1,b:1},ms:600},{to:{b:3},ms:1800},{to:{a:0},ms:1200},{to:{b:.5,a:3},ms:2000},{to:{a:1,b:3},ms:1400}];},
  draw:function(F,P){var M=FTC[P.f],a=P.a,b=P.b,f=M.f,lo=Math.min(a,b),hi=Math.max(a,b);
   if(hi>lo){if(P.f==="cos x"&&hi>Math.PI/2&&lo<Math.PI/2){shade(F,f,lo,Math.PI/2,"g-shadeA");shade(F,f,Math.PI/2,hi,"g-shadeAlt");}
     else shade(F,f,lo,hi,f((lo+hi)/2)>=0?"g-shadeA":"g-shadeAlt");}
   F.path(f,"g-curve",P.f==="√x"?0:-.5,4);
   F.dot(a,0,"g-dot2",3.4);F.dot(b,0,"g-dot",3.4);
   F.label(a,0,"a","g-readB",0,a===b?-8:(a<b?-7:-7),a===b?"end":"middle");F.label(b,0,"b","g-readA",a===b?4:0,-7,a===b?"start":"middle");
   var as=dz(a),bs=dz(b),v=M.F(b)-M.F(a),Fb=M.F(b),Fa=M.F(a);
   var Fbs=M.sym?M.sym(b):(M.den?fr(Fb,M.den):null),Fas=M.sym?M.sym(a):(M.den?fr(Fa,M.den):null);
   var line=IN(as,bs)+" "+FX+" = "+I("F")+"("+bs+") "+MINUS+" "+I("F")+"("+as+")";
   if(Fbs!=null&&Fas!=null)line+=" = "+Fbs+" "+MINUS+" "+par(Fas);
   line+=" "+valFr(v,M.den);
   var note;
   if(a===b)note="<b>"+I("a")+" = "+I("b")+"</b>: there is no width, so the integral from "+as+" to "+as+" is 0. Move "+I("b")+".";
   else if(a>b)note="<b>"+I("a")+" &gt; "+I("b")+"</b>: the ends are swapped, so the integral changes sign (Key idea 2).";
   else if(M.pos(a,b))note=I("f")+"("+I("x")+") ≥ 0 from "+I("x")+" = "+as+" to "+I("x")+" = "+bs+", so the integral is the <b>shaded area</b>.";
   else if(a>=Math.PI/2)note="The graph is below the "+I("x")+"-axis from "+as+" to "+bs+": the integral is negative, so it is not the area (Key idea 4).";
   else note="The graph goes below the "+I("x")+"-axis after "+I("x")+" = π/2 ≈ 1.57: that part counts as negative, so the integral is not the area (Key idea 4).";
   return {box:"integral from "+as+" to "+bs+" "+valFr(v,M.den),html:"<b>"+M.name+"</b>; a primitive is "+M.Fn+"<br>"+line+"<br>"+note};}},

 /* Key idea 2: joining integrals */
 join:{aria:"interactive graph of f(x) = x + 1 with the pieces from a to b and from b to c shaded, showing that the two integrals add up to the integral from a to c",
  frame:{xmin:-.5,xmax:4.5,ymin:-.9,ymax:6,xstep:.5,xlab:1,ystep:1,ylab:1},
  sliders:[{id:"a",label:"<i>a</i>",min:0,max:4,step:.5,value:0,dec:1},{id:"b",label:"<i>b</i>",min:0,max:4,step:.5,value:2,dec:1},{id:"c",label:"<i>c</i>",min:0,max:4,step:.5,value:4,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);set("b",Math.round(P.b*2)/2);set("c",Math.round(P.c*2)/2);},
  tour:function(){return [{to:{a:0,b:2,c:4},ms:600},{to:{b:3},ms:1400},{to:{b:1},ms:1600},{to:{c:.5},ms:1600},{to:{b:4},ms:1600},{to:{a:0,b:2,c:4},ms:1400}];},
  draw:function(F,P){var a=P.a,b=P.b,c=P.c,f=function(x){return x+1;},G=function(x){return x*x/2+x;};
   if(a!==b)shade(F,f,Math.min(a,b),Math.max(a,b),"g-shadeA");
   if(b!==c)shade(F,f,Math.min(b,c),Math.max(b,c),"g-shadeAlt");
   F.path(f,"g-curve");
   F.dot(a,0,"g-dot",3.2);F.dot(b,0,"g-dot2",3.2);F.dot(c,0,"g-dot",3.2);
   var lab=[["a",a,"g-readA"],["b",b,"g-readB"],["c",c,"g-readA"]],seen={};
   lab.forEach(function(L){var k=String(L[1]),n=seen[k]||0;seen[k]=n+1;F.label(L[1],0,L[0],L[2],(n-0)*9-(n?0:0),24,"middle");});
   var v1=G(b)-G(a),v2=G(c)-G(b),v3=G(c)-G(a),as=dz(a),bs=dz(b),cs=dz(c);
   var html="<b>"+I("f")+"("+I("x")+") = "+I("x")+" + 1</b>; a primitive is "+I("F")+"("+I("x")+") = "+I("x")+"²/2 + "+I("x")+"<br>"+
    IN(as,bs)+" "+FX+" = "+dz(v1)+" (orange)&emsp;"+IN(bs,cs)+" "+FX+" = "+dz(v2)+" (teal)<br>"+
    "Join: "+dz(v1)+" + "+par(dz(v2))+" = "+dz(v3)+" = "+IN(as,cs)+" "+FX;
   var notes=[];
   if(a===b)notes.push("From "+I("a")+" to "+I("b")+": the ends are equal, so that piece is 0.");
   else if(b<a)notes.push("From "+I("a")+" to "+I("b")+" the ends are swapped ("+I("b")+" &lt; "+I("a")+"), so that piece counts as negative.");
   if(b===c)notes.push("From "+I("b")+" to "+I("c")+": the ends are equal, so that piece is 0.");
   else if(c<b)notes.push("From "+I("b")+" to "+I("c")+" the ends are swapped ("+I("c")+" &lt; "+I("b")+"), so that piece counts as negative.");
   if(notes.length)html+="<br>"+notes.join(" ");
   return {box:"a to b: "+dz(v1)+"  +  b to c: "+par(dz(v2))+"  =  a to c: "+dz(v3),html:html};}},

 /* Key idea 3: integral and area when f changes sign */
 signed:{aria:"interactive graph of f(x) = x squared minus k from x = a to x = b, with the parts above and below the x-axis shaded in two colours, comparing the integral with the area",
  frame:{xmin:-3.3,xmax:3.3,ymin:-4.5,ymax:9,xstep:.5,xlab:1,ystep:1,ylab:2},
  sliders:[{id:"k",label:"<i>k</i>",min:0,max:4,step:.25,value:1,dec:2},{id:"a",label:"<i>a</i>",min:-3,max:3,step:.5,value:0,dec:1},{id:"b",label:"<i>b</i>",min:-3,max:3,step:.5,value:2,dec:1}],
  fix:function(P,set){set("k",Math.round(P.k*4)/4);var a=Math.round(P.a*2)/2,b=Math.round(P.b*2)/2;if(a>2.5)a=2.5;if(b<=a)b=a+.5;set("a",a);set("b",b);},
  tour:function(){return [{to:{k:1,a:0,b:2},ms:600},{to:{k:4,b:3},ms:2200},{to:{k:3},ms:1400},{to:{a:-2},ms:1400},{to:{k:0},ms:1600},{to:{k:1,a:0,b:2},ms:1400}];},
  draw:function(F,P){var k=P.k,a=P.a,b=P.b,f=function(x){return x*x-k;},G=function(x){return x*x*x/3-k*x;};
   var r=Math.sqrt(k),rex=isDec(r,4),roots=k>0?[-r,r]:[],inside=roots.filter(function(x){return x>a+1e-9&&x<b-1e-9;}),atEnd=roots.filter(function(x){return Math.abs(x-a)<1e-9||Math.abs(x-b)<1e-9;});
   var cuts=[a].concat(inside,[b]),pieces=[],total=0,area=0,den=24;
   for(var i=0;i+1<cuts.length;i++){var p=cuts[i],q=cuts[i+1],d=G(q)-G(p);pieces.push({p:p,q:q,v:d});total+=d;area+=Math.abs(d);shade(F,f,p,q,f((p+q)/2)>=0?"g-shadeA":"g-shadeAlt");}
   F.path(f,"g-curve");
   roots.forEach(function(x){if(x>=a-1e-9&&x<=b+1e-9)F.dot(x,0,"g-dot2",3.4);});
   if(k===0&&a<=0&&b>=0)F.dot(0,0,"g-dot2",3.4);
   F.line(a,-4.5,a,9,"g-cursor");F.line(b,-4.5,b,9,"g-cursor");
   var ks=dz(k),as=dz(a),bs=dz(b);
   function rs(x){if(rex)return dz(x);return (x<0?MINUS:"")+"√"+ks+" ≈ "+fx(x,2);}
   function ends(x){return rex?dz(x):(Math.abs(x-a)<1e-9?as:Math.abs(x-b)<1e-9?bs:(x<0?MINUS:"")+"√"+ks);}
   var allEx=pieces.every(function(pc){return exact(pc.v,den)!=null;});
   var html="<b>"+I("f")+"("+I("x")+") = "+I("x")+"² "+(k===0?"":MINUS+" "+ks)+"</b> from "+I("x")+" = "+as+" to "+I("x")+" = "+bs+"; a primitive is "+I("x")+"³/3"+(k===0?"":" "+MINUS+" "+(k===1?"":ks)+I("x"))+"<br>";
   if(k===0)html+="Step 1: "+I("x")+"² = 0 only at "+I("x")+" = 0"+(a<=0&&b>=0?", where the graph touches the "+I("x")+"-axis without crossing it: "+I("f")+" is never negative, so no split is needed.":", which is not between "+as+" and "+bs+": no split is needed.")+"<br>";
   else html+="Step 1: "+(inside.length?I("x")+"-intercepts between "+as+" and "+bs+": "+inside.map(function(x){return I("x")+" = "+rs(x);}).join(" and "):"no "+I("x")+"-intercept between "+as+" and "+bs+", so no split is needed")+
     (atEnd.length?". "+atEnd.map(function(x){return I("x")+" = "+dz(x);}).join(" and ")+(atEnd.length>1?" are ends":" is an end")+", so no split is needed there":"")+".<br>";
   var sz;
   if(pieces.length>1){
     html+="Steps 2–3: "+pieces.map(function(pc){var e=allEx?"= "+exact(pc.v,den):"≈ "+fx(pc.v,2);return IN(ends(pc.p),ends(pc.q))+" "+e;}).join(", ")+"<br>";
     if(allEx){html+="Integral: "+IN(as,bs)+" "+FX+" = "+pieces.map(function(pc,j){var e=exact(pc.v,den);return j?par(e):e;}).join(" + ")+" "+val(total,den)+"<br>";
       html+="Area = "+pieces.map(function(pc){return exact(Math.abs(pc.v),den);}).join(" + ")+" "+val(area,den);}
     else html+="Integral: "+IN(as,bs)+" "+FX+" "+val(total,den)+"<br>Area (the pieces without their minus signs, added) ≈ "+fx(area,2);
   } else {
     html+="Integral: "+IN(as,bs)+" "+FX+" "+val(total,den)+"<br>";
     html+=(total<-1e-9?"The graph is below the "+I("x")+"-axis here, so the area is minus the integral: area "+val(area,den)+".":"The graph is not below the "+I("x")+"-axis here, so the area is the integral: area "+val(area,den)+".");
   }
   if(Math.abs(total)<1e-9&&area>1e-9)html+="<br><b>The integral is 0, but the area is not 0.</b>";
   sz=(exact(total,den)!=null?"= "+exact(total,den):"≈ "+fx(total,2))+"   area "+(exact(area,den)!=null&&allEx?"= "+exact(area,den):"≈ "+fx(area,2));
   return {box:"integral "+sz,html:html};}},

 /* Key idea 4: area between a parabola and a line */
 between:{aria:"interactive graph of the parabola y = 4 minus x squared and the line y = x + c, with the region between them shaded and a strip at x",
  frame:{xmin:-3.5,xmax:3.5,ymin:-6,ymax:7,xstep:.5,xlab:1,ystep:1,ylab:2},
  sliders:[{id:"c",label:"<i>c</i>",min:-2,max:5,step:.25,value:2,dec:2},{id:"x",label:"<i>x</i>",min:-3,max:3,step:.1,value:.5,dec:1}],
  fix:function(P,set){set("c",Math.round(P.c*4)/4);set("x",Math.round(P.x*10)/10);},
  tour:function(){return [{to:{c:2,x:-2},ms:700},{to:{x:1},ms:2400},{to:{c:4.25,x:-.5},ms:1800},{to:{c:5},ms:900},{to:{c:-1,x:0},ms:2200},{to:{c:2,x:.5},ms:1400}];},
  draw:function(F,P){var c=P.c,x=P.x,top=function(t){return 4-t*t;},bot=function(t){return t+c;};
   var D=17-4*c,sq=D>0?Math.sqrt(D):0,sqx=D>=0&&isDec(sq,4),x1=(-1-sq)/2,x2=(-1+sq)/2;
   if(D>0)shadeBetween(F,top,bot,x1,x2,"g-shadeA");
   F.path(top,"g-curve");F.path(bot,"g-sec");
   var cs=dz(c),xs=dz(x),lin=I("x")+(c===0?"":c<0?" "+MINUS+" "+dz(-c):" + "+cs);
   var k=4-c,eq=I("x")+"² + "+I("x")+(k===0?"":k>0?" "+MINUS+" "+dz(k):" + "+dz(-k))+" = 0";
   var html="<b>Top: "+I("y")+" = 4 − "+I("x")+"²</b>, bottom: "+I("y")+" = "+lin+"<br>Step 1: 4 − "+I("x")+"² = "+lin+" gives "+eq;
   var box;
   if(D<0){html+=": no solution. The graphs do not meet, so there is no region between them.";box="the graphs do not meet: no region";F.line(x,-6,x,7,"g-cursor");return {box:box,html:html};}
   if(D===0){F.dot(-.5,3.75,"g-dot",3.6);html+=": one solution, "+I("x")+" = "+MINUS+"0.5. The line touches the parabola, so there is no region (area 0).";box="the line touches the parabola: no region";F.line(x,-6,x,7,"g-cursor");return {box:box,html:html};}
   F.dot(x1,top(x1),"g-dot",3.6);F.dot(x2,top(x2),"g-dot",3.6);
   var xs1=sqx?dz(x1):"(−1 − √"+D+")/2 ≈ "+fx(x1,2),xs2=sqx?dz(x2):"(−1 + √"+D+")/2 ≈ "+fx(x2,2),e1=sqx?dz(x1):fx(x1,2),e2=sqx?dz(x2):fx(x2,2);
   var A=Math.pow(D,1.5)/6;
   html+=", so "+I("x")+" = "+xs1+" and "+I("x")+" = "+xs2+".<br>Step 2: test "+I("x")+" = "+MINUS+"0.5, between them: 4 − 0.25 = 3.75 and "+MINUS+"0.5 + "+par(cs)+" = "+dz(c-.5)+", so the parabola is on top.<br>";
   html+="Step 3: area = "+IN(e1,e2)+" ((4 − "+I("x")+"²) − ("+lin+")) "+I("dx")+" "+(sqx?val(A,6):"≈ "+fx(A,2))+(sqx?"":" (with the exact ends)")+"<br>";
   var inR=x>x1-1e-9&&x<x2+1e-9,ht=rnd(4-x*x,4)-rnd(x+c,4);
   var t1=dz(4-x*x),t2=dz(x+c),xx=dz(x*x);
   if(sqx&&(Math.abs(x-x1)<1e-9||Math.abs(x-x2)<1e-9)){F.dot(x,top(x),"g-dot2",4.4);html+="At "+I("x")+" = "+xs+" the graphs meet: the strip height is 0.";box="area "+(sqx?val(A,6):"≈ "+fx(A,2))+"   strip at x = "+xs+": 0";}
   else if(inR){F.line(x,bot(x),x,top(x),"g-tan");F.dot(x,top(x),"g-dot2",3.4);F.dot(x,bot(x),"g-dot2",3.4);
     html+="At "+I("x")+" = "+xs+": strip height = (4 − "+par(xx)+") − ("+xs+(c===0?"":c<0?" − "+dz(-c):" + "+cs)+") = "+t1+" − "+par(t2)+" = "+dz(ht)+".";
     box="area "+(sqx?val(A,6):"≈ "+fx(A,2))+"   strip at x = "+xs+": "+dz(ht);}
   else{F.line(x,-6,x,7,"g-cursor");html+="At "+I("x")+" = "+xs+" the line is above the parabola: this is outside the region, so there is no strip.";box="area "+(sqx?val(A,6):"≈ "+fx(A,2))+"   x = "+xs+" is outside the region";}
   if(x1+c<-1e-9)html+="<br>Part of the region is below the "+I("x")+"-axis: top minus bottom still gives the area.";
   return {box:box,html:html};}}
};

/* ---------- static figures for problems and solutions ---------- */
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_i2" */
  var mark='[data-s67="s7_m5_i2"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
