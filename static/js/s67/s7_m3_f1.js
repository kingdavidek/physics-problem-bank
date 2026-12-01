/* s7_m3_f1: the graphs of S7_M3_F1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* helpers for this lesson */
function r6(v){return Math.round(v*1e6)/1e6;}
function near(a,b){return Math.abs(a-b)<1e-9;}
function isEx(v,d){return near(v,Math.round(v*Math.pow(10,d))/Math.pow(10,d));}
function eqs(v,d){return (isEx(v,d)?" = ":" ≈ ")+num(v,d);}
function plain(s){return s.replace(/<[^>]+>/g,"");}
function par(v,d){return v<0?"("+num(v,d)+")":num(v,d);}
function pt(x,y,d1,d2){return "("+num(x,d1)+", "+num(y,d2==null?d1:d2)+")";}
function Ix(){return I("x");}
function lin(m,p,d){var s,mr=+num(m,d).replace(MINUS,"-"),pr=+num(p,d).replace(MINUS,"-");
  if(mr===0)s=num(pr,d);else{s=(mr===1?"":mr===-1?MINUS:num(mr,d))+Ix();if(pr!==0)s+=(pr<0?" "+MINUS+" ":" + ")+num(Math.abs(pr),d);}
  return I("y")+" = "+s;}
function roots(f,k,lo,hi){var n=6000,out=[],i,x0,x1,y0,y1;
  for(i=0;i<=n;i++){x0=lo+(hi-lo)*i/n;y0=f(x0)-k;if(Math.abs(y0)<1e-12)out.push(x0);
    if(i<n){x1=lo+(hi-lo)*(i+1)/n;y1=f(x1)-k;if(y0*y1<0&&Math.abs(y1)>=1e-12){var a=x0,b=x1;for(var j=0;j<60;j++){var m=(a+b)/2,ym=f(m)-k;if((f(a)-k)*ym<=0)b=m;else a=m;}out.push((a+b)/2);}}}
  var res=[];out.forEach(function(x){if(!res.some(function(y){return Math.abs(x-y)<1e-6;}))res.push(x);});return res.sort(function(a,b){return a-b;});}
function xval(x,f,k){var r=Math.round(x*100)/100;return (Math.abs(f(r)-k)<1e-9?Ix()+" = ":Ix()+" ≈ ")+num(r,2);}
function list(a){return a.length<2?a.join(""):a.slice(0,-1).join(", ")+" and "+a[a.length-1];}
var KI1=function(x){return .25*(x+1)*(x-2)*(x-4);},KI1MIN=KI1((5+Math.sqrt(19))/3);
var HALF=function(x){return x*x/2;};
var CUB3=function(x){return x*x*x/3-x;},CUB3P=function(x){return x*x-1;};
var VARF=function(x){return x*x*x-6*x*x+9*x+1;},VARFP=function(x){return 3*(x-1)*(x-3);};
var BOXV=function(x){return x*(12-2*x)*(12-2*x);},BOXVP=function(x){return 12*(x-2)*(x-6);};

/* ---------- the explorers ---------- */
var EXPLORERS={
 readGraph:{aria:"interactive graph: reading the domain, range, x-intercepts, sign and the solutions of f(x) = k from a graph",
  frame:{xmin:-1.5,xmax:5.5,ymin:-2.5,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"x",label:"point <i>x</i>",min:-1,max:5,step:.1,value:3,dec:1},{id:"k",label:"line <i>y</i> = <i>k</i>",min:-2,max:5,step:.25,value:1,dec:2}],
  fix:function(P,set){set("x",r6(Math.round(P.x*10)/10));set("k",r6(Math.round(P.k*4)/4));},
  tour:function(){return [{to:{x:-1,k:1},ms:700},{to:{x:5},ms:5000},{to:{x:3},ms:1200},{to:{k:-2},ms:1500},{to:{k:5},ms:4200},{to:{k:1},ms:1500}];},
  draw:function(F,P){var x=P.x,k=P.k,f=KI1,y=f(x),X=num(x,1),K=num(k,2);
   F.line(-1,0,5,0,"g-barA");F.line(0,KI1MIN,0,4.5,"g-barA");
   F.line(0,KI1MIN,3.12,KI1MIN,"g-dash");F.line(0,4.5,5,4.5,"g-dash");
   F.path(f,"g-up",-1,2);F.path(f,"g-down",2,4);F.path(f,"g-up",4,5);
   F.dot(-1,0,"g-dot",3.6);F.dot(5,4.5,"g-dot",3.6);
   F.line(-1.5,k,5.5,k,"g-sec");
   var xs=roots(f,k,-1,5);xs.forEach(function(t){F.dot(t,k,"g-dot2",4);});
   F.line(x,0,x,y,"g-cursor");F.dot(x,y,"g-dot",4.4);
   /* line 1: the sign at x */
   var l1,b1,zero=near(y,0);
   if(zero){l1="<b>"+Ix()+" = "+X+"</b>: "+I("f")+"("+X+") = 0, so "+X+" is an <b>x-intercept</b>"+(near(x,-1)?" (and the left end of the domain).":".");b1="f("+X+") = 0: x-intercept";}
   else{var pos=y>0;l1="<b>"+Ix()+" = "+X+"</b>: "+I("f")+"("+X+")"+eqs(y,2)+(pos?" &gt; 0":" &lt; 0")+". The graph is "+(pos?"above":"below")+" the "+Ix()+"-axis, so "+I("f")+"("+Ix()+") is <b>"+(pos?"positive":"negative")+"</b>"+(near(x,5)?". This is the right end of the domain.":".");
    b1="f("+X+")"+eqs(y,2)+(pos?" > 0":" < 0");}
   /* line 2: solving f(x) = k */
   var n=xs.length,l2,b2,vals=xs.map(function(t){return xval(t,f,k);});
   if(!n){l2=I("f")+"("+Ix()+") = "+K+": <b>no solution</b>. The line "+I("y")+" = "+K+" does not meet the graph ("+(k>4.5?"the highest point is (5, 4.5)":"the lowest point is about (3.12, "+MINUS+"1.02)")+").";b2="f(x) = "+K+": no solution";}
   else{l2=I("f")+"("+Ix()+") = "+K+": <b>"+n+" solution"+(n>1?"s":"")+"</b>, "+list(vals)+(near(k,4.5)?", the right end of the domain":near(k,0)?", the x-intercepts":"")+".";b2="f(x) = "+K+": "+n+" solution"+(n>1?"s":"");}
   var l3="Domain <b>["+MINUS+"1, 5]</b> (blue bar on the "+Ix()+"-axis). Range <b>about ["+MINUS+"1.02, 4.5]</b> (blue bar on the "+I("y")+"-axis): from the lowest point, about (3.12, "+MINUS+"1.02), to the highest point (5, 4.5), at the right end.";
   return {box:b1+";   "+b2,html:l1+"<br>"+l2+"<br>"+l3};}},

 twoPoints:{aria:"interactive graph of y = x squared over 2 with the line through two points P and Q and the tangent at P",
  frame:{xmin:-2,xmax:4,ymin:-1,ymax:6.5,xlab:1,ylab:1},
  sliders:[{id:"a",label:"point P: <i>a</i>",min:-1,max:3,step:.5,value:1,dec:1},{id:"b",label:"point Q: <i>b</i>",min:-1.5,max:3.5,step:.1,value:3,dec:1}],
  fix:function(P,set){set("a",r6(Math.round(P.a*2)/2));set("b",r6(Math.round(P.b*10)/10));},
  tour:function(){return [{to:{a:1,b:3},ms:600},{to:{b:1.1},ms:4200},{to:{b:1.1},ms:900},{to:{b:-1},ms:3000},{to:{b:3},ms:2200}];},
  draw:function(F,P){var a=P.a,b=P.b,f=HALF,fa=f(a),fb=f(b),A=num(a,1),B=num(b,1),FA=num(fa,3),FB=num(fb,3);
   F.path(f,"g-curve");F.label(-1.95,6.05,"f(x) = x²/2","g-lbl",0,0);
   F.path(function(x){return a*(x-a)+fa;},"g-tandash");
   F.dot(a,fa,"g-dot",4.4);F.label(a,fa,"P","g-readA",-7,-6,"end");
   var head="<b>P"+pt(a,fa,1,3)+"</b>";
   var tan="Rate of change at "+I("a")+" = "+A+": "+I("f")+"′("+Ix()+") = "+Ix()+", so "+I("f")+"′("+A+") = <b>"+A+"</b>, the slope of the dashed tangent at P.";
   if(near(a,b)){
    return {box:"Q = P: no line through two points;  f′("+A+") = "+A,
     html:head+": Q is the same point as P, so there is <b>no line through two points</b>. Move Q away from P.<br>"+tan};}
   var s=(a+b)/2,S=num(s,2);
   F.line(a,fa,b,fa,"g-dash");F.line(b,fa,b,fb,"g-dash");
   F.path(function(x){return s*(x-a)+fa;},"g-sec");
   F.dot(b,fb,"g-dot2",4.4);F.label(b,fb,"Q","g-readB",7,-6,"start");
   var df=fb-fa,dx=b-a;
   var calc="("+I("f")+"("+B+") "+MINUS+" "+I("f")+"("+A+"))/("+B+" "+MINUS+" "+par(a,1)+") = ("+FB+" "+MINUS+" "+FA+")/"+(dx<0?"("+num(dx,1)+")":num(dx,1))+" = <b>"+S+"</b>";
   return {box:"average rate from "+A+" to "+B+" = "+S+";  f′("+A+") = "+A,
    html:head+" and <b>Q"+pt(b,fb,1,3)+"</b>.<br>Average rate of change from "+I("a")+" = "+A+" to "+I("b")+" = "+B+": "+calc+", the slope of the line PQ.<br>"+tan};}},

 tangentTrace:{aria:"interactive graph: the tangent to f(x) = x cubed over 3 minus x, and its slope drawing the graph of f prime",
  frame:{xmin:-2.5,xmax:2.5,ymin:-3,ymax:4.5,xlab:1,ylab:1},
  sliders:[{id:"a",label:"point <i>x</i> = <i>a</i>",min:-2.3,max:2.3,step:.1,value:-2,dec:1}],
  fix:function(P,set){set("a",r6(Math.round(P.a*10)/10));},
  tour:function(){return [{to:{a:-2.3},ms:700},{to:{a:2.3},ms:8000},{to:{a:-2},ms:1600}];},
  draw:function(F,P){var a=P.a,fa=CUB3(a),m=CUB3P(a),p=-2*a*a*a/3,A=num(a,1);
   F.path(CUB3P,"g-curve2");F.path(CUB3P,"g-sec",-2.5,Math.max(a,-2.499));
   F.path(CUB3,"g-curve");
   F.label(0.1,-2.2,"blue: f(x) = x³/3 − x","g-readA",0,0);F.label(0.1,-2.75,"orange: f′(x) = x² − 1","g-readB",0,0);
   F.line(a-.7,fa-.7*m,a+.7,fa+.7*m,"g-tan");
   F.line(a,fa,a,m,"g-cursor");F.dot(a,fa,"g-dot",4.4);F.dot(a,m,"g-dot2",4.4);
   var l1="<b>"+I("a")+" = "+A+"</b>: the point of the graph is ("+A+", "+I("f")+"("+A+")) "+(isEx(fa,3)?"= ":"≈ ")+pt(a,fa,1,3)+".";
   var l2="Slope of the tangent: "+I("f")+"′("+A+") = "+par(a,1)+"² "+MINUS+" 1 = <b>"+num(m,2)+"</b>",b;
   if(near(m,0)){var mx=a<0;l2+=": a <b>horizontal tangent</b>. This is a stationary point, a <b>local "+(mx?"maximum":"minimum")+"</b>, "+I("f")+"("+A+") = "+(mx?"":MINUS)+"2/3 ≈ "+num(fa,3)+".";b="f′("+A+") = 0: horizontal tangent, local "+(mx?"maximum":"minimum");}
   else{var pos=m>0;l2+=(pos?" &gt; 0":" &lt; 0")+", so "+I("f")+" is <b>"+(pos?"increasing":"decreasing")+"</b> here.";b="f′("+A+") = "+num(m,2)+(pos?" > 0: f increasing":" < 0: f decreasing");}
   var sgn=function(v){return (v<0?" "+MINUS+" ":" + ")+num(Math.abs(v),3);};
   var xa=near(a,0)?Ix():"("+Ix()+(a<0?" + ":" "+MINUS+" ")+num(Math.abs(a),1)+")";
   var ex=isEx(p,3)&&isEx(fa,3),eq=lin(m,p,3).replace(I("y")+" = 1"+Ix(),I("y")+" = "+Ix());
   var l3=ex?"Tangent: "+I("y")+" = "+num(m,2).replace(/^1$/,"").replace(/^−1$/,MINUS)+xa+(near(fa,0)?"":sgn(fa))+", so <b>"+eq+"</b>."
     :"Tangent: "+I("y")+" = "+I("f")+"′("+I("a")+")("+Ix()+" "+MINUS+" "+I("a")+") + "+I("f")+"("+I("a")+") gives <b>"+eq.replace(" = "," ≈ ")+"</b>.";
   if(near(a,0))l3="Tangent through (0, 0) with slope "+MINUS+"1: <b>"+eq+"</b>.";
   if(near(m,0))l3="Tangent: <b>"+I("y")+(isEx(fa,3)?" = ":" ≈ ")+num(fa,3)+"</b>, a horizontal line.";
   return {box:b,html:l1+"<br>"+l2+"<br>"+l3+"<br>The orange dot ("+A+", "+num(m,2)+") is on the graph of "+I("f")+"′."};}},

 tableVar:{aria:"interactive graph of f(x) = x cubed - 6x squared + 9x + 1 coloured by the sign of f prime, with its table of variations and the greatest and least values on an interval",
  frame:{xmin:-.5,xmax:4.5,ymin:-2,ymax:10,xlab:1,ylab:2},
  sliders:[{id:"x",label:"point <i>x</i>",min:0,max:4.4,step:.1,value:0,dec:1},{id:"b",label:"right end <i>b</i>",min:.5,max:4.4,step:.1,value:4.4,dec:1}],
  fix:function(P,set){set("x",r6(Math.round(P.x*10)/10));set("b",r6(Math.round(P.b*10)/10));},
  tour:function(){return [{to:{x:0},ms:600},{to:{x:4.4},ms:7000},{to:{b:4},ms:1500},{to:{b:4},ms:900},{to:{b:2},ms:1800},{to:{b:4.4,x:0},ms:1600}];},
  draw:function(F,P){var x=P.x,b=P.b,f=VARF,fp=VARFP,X=num(x,1),Bt=num(b,1);
   F.path(f,"g-up",-.5,1);F.path(f,"g-down",1,3);F.path(f,"g-up",3,4.5);
   F.line(0,0,b,0,"g-barA");F.line(b,-2,b,10,"g-dash");
   F.dot(1,5,"g-dot",3.6);F.label(1,5,"local max 5","g-readG",0,-9,"middle");
   F.dot(3,1,"g-dot",3.6);F.label(3,1,"local min 1","g-readW",0,-11,"middle");
   /* candidates on [0, b] */
   var cand=[{x:0,t:"end point"}];[1,3].forEach(function(s){if(s<b-1e-9)cand.push({x:s,t:s===1?"local maximum":"local minimum"});});
   cand.push({x:b,t:near(b,1)?"end point, local maximum":near(b,3)?"end point, local minimum":"end point"});
   cand.forEach(function(c){c.y=r6(f(c.x));});
   var hi=Math.max.apply(null,cand.map(function(c){return c.y;})),lo=Math.min.apply(null,cand.map(function(c){return c.y;}));
   var H=cand.filter(function(c){return near(c.y,hi);}),L=cand.filter(function(c){return near(c.y,lo);});
   H.forEach(function(c){F.dot(c.x,c.y,"g-posring",8);});L.forEach(function(c){F.dot(c.x,c.y,"g-posring",8);});
   var y=r6(f(x)),m=r6(fp(x));
   F.line(x-.4,y-.4*m,x+.4,y+.4*m,"g-tan");F.line(x,-2,x,10,"g-cursor");F.dot(x,y,"g-dot2",4.4);
   var l1,b1,calc=I("f")+"′("+X+") = 3("+num(x-1,1)+")("+num(x-3,1)+") = "+num(m,2);
   if(near(x,1)){l1="<b>"+Ix()+" = 1</b>: "+I("f")+"′(1) = 0 and "+I("f")+"′ changes from + to "+MINUS+": a <b>local maximum</b>, "+I("f")+"(1) = 5.";b1="f′(1) = 0: local maximum f(1) = 5";}
   else if(near(x,3)){l1="<b>"+Ix()+" = 3</b>: "+I("f")+"′(3) = 0 and "+I("f")+"′ changes from "+MINUS+" to +: a <b>local minimum</b>, "+I("f")+"(3) = 1.";b1="f′(3) = 0: local minimum f(3) = 1";}
   else{var pos=m>0;l1="<b>"+Ix()+" = "+X+"</b>: "+calc+(pos?" &gt; 0":" &lt; 0")+", so "+I("f")+" is <b>"+(pos?"increasing":"decreasing")+"</b> here. "+I("f")+"("+X+") = "+num(y,3)+".";b1="f′("+X+") = "+num(m,2)+(pos?" > 0: f increasing":" < 0: f decreasing");}
   /* table of variations, filled up to the point x */
   var cols=[{iv:true,lo:-Infinity,hi:1},{s:1},{iv:true,lo:1,hi:3},{s:3},{iv:true,lo:3,hi:Infinity}];
   var r1="<tr><th>"+Ix()+"</th>",r2="<tr><th>"+I("f")+"′("+Ix()+")</th>",r3="<tr><th>"+I("f")+"("+Ix()+")</th>";
   cols.forEach(function(c){if(c.iv){var on=c.lo===-Infinity||x>c.lo+1e-9,up=c.lo!==1;r1+="<td></td>";r2+="<td>"+(on?(up?"+":MINUS):"")+"</td>";r3+="<td>"+(on?(up?"↗":"↘"):"")+"</td>";}
     else{var on2=x>=c.s-1e-9;r1+="<td>"+c.s+"</td>";r2+="<td>"+(on2?"0":"")+"</td>";r3+="<td>"+(on2?num(f(c.s),0):"")+"</td>";}});
   var tbl="<table class='data mini'>"+r1+"</tr>"+r2+"</tr>"+r3+"</tr></table>";
   var where=function(G){return list(G.map(function(c){return Ix()+" = "+num(c.x,1)+(c.t.indexOf("end point")===0?" (end point)":"");}));};
   var l2="On <b>[0, "+Bt+"]</b>, compare "+list(cand.map(function(c){return I("f")+"("+num(c.x,1)+") = "+num(c.y,3);}))+". Greatest value <b>"+num(hi,3)+"</b>, at "+where(H)+"; least value <b>"+num(lo,3)+"</b>, at "+where(L)+".";
   if(b<1-1e-9)l2+=" There is no stationary point inside: "+I("f")+" is increasing on [0, "+Bt+"].";
   return {box:b1,html:l1+tbl+l2};}},

 openBox:{aria:"interactive graph of the volume of an open box made from a 12 cm square card, against the side x of the cut squares",
  frame:{xmin:0,xmax:6.5,ymin:0,ymax:150,xstep:1,xlab:1,ystep:25,ylab:25,xname:"x (cm)",yname:"V (cm³)"},
  sliders:[{id:"x",label:"side <i>x</i> (cm)",min:.1,max:5.9,step:.1,value:1,dec:1}],
  fix:function(P,set){set("x",r6(Math.round(P.x*10)/10));},
  tour:function(){return [{to:{x:.5},ms:700},{to:{x:2},ms:2600},{to:{x:2},ms:1000},{to:{x:5.5},ms:3400},{to:{x:1},ms:2000}];},
  draw:function(F,P){var x=P.x,V=r6(BOXV(x)),Vp=r6(BOXVP(x)),base=r6(12-2*x),X=num(x,1);
   F.path(BOXV,"g-curve",0,6);
   F.dot(2,128,"g-dot",3);F.label(2,128,"max 128","g-readA",0,-8,"middle");
   var dx=.35;F.line(x-dx,V-dx*Vp,x+dx,V+dx*Vp,"g-tan");F.line(x,0,x,V,"g-cursor");F.dot(x,V,"g-dot2",4.6);
   /* the card, 12 cm by 12 cm, with the four corner squares of side x */
   var cx0=246,cy0=44,S=66,u=S/12,s=x*u;
   el("rect",{"class":"g-machine",x:cx0,y:cy0,width:S,height:S},F.dyn);
   [[cx0,cy0],[cx0+S-s,cy0],[cx0,cy0+S-s],[cx0+S-s,cy0+S-s]].forEach(function(q){el("rect",{"class":"g-fillB",x:q[0],y:q[1],width:s,height:s},F.dyn);});
   el("rect",{"class":"g-dash",x:cx0+s,y:cy0+s,width:Math.max(S-2*s,0),height:Math.max(S-2*s,0)},F.dyn);
   el("text",{"class":"g-lbl","text-anchor":"middle",x:cx0+S/2,y:cy0-4},F.dyn,"card 12 cm by 12 cm");
   el("text",{"class":"g-readB","text-anchor":"end",x:cx0-3,y:cy0+Math.max(s,8)/2+4},F.dyn,"x");
   el("text",{"class":"g-lbl","text-anchor":"middle",x:cx0+S/2,y:cy0+S+11},F.dyn,"base 12 − 2x");
   var l1="<b>"+Ix()+" = "+X+" cm</b>: the base is 12 "+MINUS+" 2·"+X+" = "+num(base,1)+" cm by "+num(base,1)+" cm, and the height is "+X+" cm.";
   var l2=I("V")+" = "+X+" × "+num(base,1)+"² = <b>"+num(V,3)+" cm³</b>.";
   var l3,b;
   if(near(x,2)){l3=I("V")+"′(2) = 12(2 "+MINUS+" 2)(2 "+MINUS+" 6) = 0, and "+I("V")+"′ changes from + to "+MINUS+": this is the <b>maximum</b>. The largest volume is 2 × 8² = <b>128 cm³</b>.";b="x = 2 cm:  V′ = 0, largest volume 128 cm³";}
   else{var pos=Vp>0;l3=I("V")+"′("+X+") = 12("+num(x-2,1)+")("+num(x-6,1)+") = "+num(Vp,2)+(pos?" &gt; 0: the volume is still <b>increasing</b>.":" &lt; 0: the volume is <b>decreasing</b>.");
    b="x = "+X+" cm:  V = "+num(V,3)+" cm³,  "+(pos?"increasing":"decreasing");}
   if(x>=5.5-1e-9)l3+=" The base is only "+num(base,1)+" cm wide: almost no box.";
   if(x<=.3+1e-9)l3+=" The box is very flat.";
   return {box:b,html:l1+"<br>"+l2+"<br>"+l3};}}
};

/* ---------- static figures for problems and solutions ---------- */
var FIGS={
 q1:function(host){var svg=el("svg",{role:"img","aria-label":"graph of a function f on [0, 4]: it rises from (0, 0) to (1, 2), falls to (3, 0), then rises to (4, 2)"},host);
   var F=new Frame(svg,{xmin:-.5,xmax:4.5,ymin:-.5,ymax:2.5,xstep:.5,ystep:.5,xlab:1,ylab:1,box:false});var f=function(x){return .5*x*(x-3)*(x-3);};
   F.path(f,"g-curve",0,4);F.dot(0,0,"g-dot");F.dot(4,2,"g-dot");}
};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m3_f1" */
  var mark='[data-s67="s7_m3_f1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
