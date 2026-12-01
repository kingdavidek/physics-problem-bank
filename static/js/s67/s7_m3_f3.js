/* s7_m3_f3: the graphs of S7_M3_F3, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* 3 significant figures, with a true minus sign */
function sig3(v){if(!isFinite(v))return "?";if(Math.abs(v)<1e-12)return "0";var s=Number(v).toPrecision(3);if(s.indexOf("e")>=0)s=String(Math.round(v));return s.replace("-",MINUS);}
var EXPLORERS={
 mirror:{aria:"interactive graph of y = e to the x and its reflection y = ln x in the line y = x",frame:{xmin:-2.5,xmax:6.1,ymin:-2.2,ymax:3.36,xlab:1,ylab:1},
  sliders:[{id:"a",min:-2,max:1.2,step:.1,value:.5,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*10)/10);},
  tour:function(){return [{to:{a:.5},ms:400},{to:{a:0},ms:1400},{to:{a:0},ms:900},{to:{a:1},ms:1600},{to:{a:1},ms:900},{to:{a:-1.5},ms:2600},{to:{a:.5},ms:1600}];},
  draw:function(F,P){var a=P.a,o=F.o;
   F.line(o.ymin,o.ymin,o.ymax,o.ymax,"g-dash");
   F.path(Math.exp,"g-curve2",o.xmin,Math.log(o.ymax+2));
   F.path(Math.log,"g-curve",0.005,o.xmax);
   F.label(1.3,Math.exp(1.3),"y = eˣ","g-lbl",-6,0,"end");F.label(5.1,Math.log(5.1),"y = ln x","g-readA",0,-8,"middle");F.label(2.6,2.6,"y = x","g-lbl",4,12);
   var b=Math.exp(a),bd=Math.round(b*100)/100;
   F.line(a,b,b,a,"g-run");
   F.dot(a,b,"g-dot2",4.2);F.dot(b,a,"g-dot",4.2);
   var A=num(a,1),B,html,box,ea="e<sup>"+A+"</sup>";
   if(a===0){F.label(0,1,"(0, 1)","g-readB",-6,-6,"end");F.label(1,0,"(1, 0)","g-readA",6,14);
     html="<b>e<sup>0</sup> = 1, so ln 1 = 0.</b><br>The point (0, 1) on <i>y</i> = e<sup><i>x</i></sup> reflects to (1, 0) on <i>y</i> = ln <i>x</i>.";
     box="e^0 = 1, so ln 1 = 0";}
   else if(a===1){F.label(1,b,"(1, e)","g-readB",-6,-6,"end");F.label(b,1,"(e, 1)","g-readA",6,14);
     html="<b>e<sup>1</sup> = e ≈ 2.72, so ln e = 1.</b><br>The point (1, e) on <i>y</i> = e<sup><i>x</i></sup> reflects to (e, 1) on <i>y</i> = ln <i>x</i>. ln e is positive because e is more than 1.";
     box="e^1 = e ≈ 2.72, so ln e = 1";}
   else {B=num(bd,2);
     F.label(a,b,"("+A+", "+B+")","g-readB",-6,-6,"end");F.label(b,a,"("+B+", "+A+")","g-readA",6,a<0?-6:14);
     html="<b>"+ea+" ≈ "+B+", so ln "+B+" ≈ "+A+".</b><br>The point ("+A+", "+B+") on <i>y</i> = e<sup><i>x</i></sup> reflects in the line <i>y</i> = <i>x</i> to ("+B+", "+A+") on <i>y</i> = ln <i>x</i>.<br>"+
       (a<0?"ln "+B+" is negative, because "+B+" is between 0 and 1.":"ln "+B+" is positive, because "+B+" is more than 1.");
     box="e^"+(a<0?"("+A+")":A)+" ≈ "+B+", so ln "+B+" ≈ "+A;}
   return {box:box,html:html};}},

 exact:{aria:"interactive graph of y = K e to the a x and the line y = c",frame:{xmin:-4,xmax:6,ymin:-2,ymax:12,xlab:1,ylab:2},
  sliders:[{id:"K",label:"<i>K</i>",min:1,max:5,step:1,value:2,dec:0},{id:"a",min:.1,max:2,step:.1,value:.4,dec:1},{id:"c",min:-2,max:12,step:.5,value:10,dec:1}],
  fix:function(P,set){set("K",Math.round(P.K));set("a",Math.round(P.a*10)/10);if(P.a<.1)set("a",.1);set("c",Math.round(P.c*2)/2);},
  tour:function(){return [{to:{K:2,a:.4,c:10},ms:400},{to:{c:4},ms:1600},{to:{c:2},ms:1400},{to:{c:2},ms:900},{to:{c:1},ms:1300},{to:{c:-1},ms:1600},{to:{c:-1},ms:900},{to:{c:10},ms:1800}];},
  draw:function(F,P){var K=P.K,a=P.a,c=P.c,o=F.o;
   var ks=K===1?"":String(K),as=a===1?"":num(a,1),pw="e<sup>"+as+"<i>x</i></sup>",pwT="e^("+as+"x)";
   F.path(function(x){return K*Math.exp(a*x);},"g-curve");F.line(o.xmin,c,o.xmax,c,"g-sec");
   F.label(o.xmax,c,"y = "+num(c,1),"g-readB",-4,-5,"end");
   var lhs=ks+pw,lhsT=ks+pwT;
   if(c<=0){return {box:lhsT+" = "+num(c,1)+": no solution",
     html:"<b>"+lhs+" = "+num(c,1)+"</b><br><b class='noc'>No solution</b>: "+(K===1?"":K+"·")+"e<sup>"+as+"<i>x</i></sup> is always positive, so the line <i>y</i> = "+num(c,1)+" never meets the curve."};}
   var x=Math.log(c/K)/a;
   F.line(x,0,x,c,"g-dash");F.dot(x,c,"g-dot2",4.2);F.dot(x,0,"g-dot",3.4);
   /* c/K as an exact decimal or a fraction */
   var nn=Math.round(2*c),dd=2*K,g=function(p,q){return q?g(q,p%q):p;},gg=g(nn,dd);nn/=gg;dd/=gg;
   var q=c/K,qs,qT;
   if(dd===1){qs=String(nn);}else if(Math.abs(Math.round(q*1000)-q*1000)<1e-9){qs=num(q,3);}else{qs=nn+"/"+dd;}
   var lnq=(dd===1||qs.indexOf("/")<0)?"ln "+qs:"ln("+qs+")";
   var st1=K===1?"":"Step 1: divide by "+K+": "+pw+" = "+qs+".<br>";
   var off=(x<o.xmin||x>o.xmax)?" (the meeting point is off the visible graph)":"";
   if(Math.abs(q-1)<1e-12){
     return {box:lhsT+" = "+num(c,1)+(K===1?"":"  →  e^("+as+"x) = 1")+"  →  x = 0",
      html:"<b>"+lhs+" = "+num(c,1)+"</b><br>"+st1+"Step "+(K===1?"1":"2")+": "+as+"<i>x</i> = ln 1 = 0.<br>Step "+(K===1?"2":"3")+": <b><i>x</i> = 0</b> exactly. The line meets the curve on the <i>y</i>-axis."};}
   var xs=sig3(x);
   var st3=a===1?"<i>x</i> = "+lnq+" ≈ <b>"+xs+"</b>":"<i>x</i> = "+lnq+" / "+num(a,1)+" ≈ <b>"+xs+"</b>";
   return {box:lhsT+" = "+num(c,1)+"  →  x = "+lnq+(a===1?"":" / "+num(a,1))+" ≈ "+xs,
    html:"<b>"+lhs+" = "+num(c,1)+"</b><br>"+st1+"Step "+(K===1?"1":"2")+": take ln: "+(a===1?"":num(a,1))+"<i>x</i> = "+lnq+".<br>Step "+(K===1?"2":"3")+": "+st3+off+"."+(x<0?"<br>The answer is negative because <i>c</i> is less than <i>K</i>.":"")};}},

 gdc:{aria:"interactive graph of Y1 = A to the x and Y2 = c with their intersection",frame:{xmin:-5,xmax:8,ymin:-1,ymax:10,xlab:1,ylab:1},
  sliders:[{id:"A",label:"<i>A</i>",min:.5,max:3,step:.1,value:1.5,dec:1},{id:"c",min:-1,max:10,step:.5,value:6,dec:1}],
  fix:function(P,set){set("A",Math.round(P.A*10)/10);set("c",Math.round(P.c*2)/2);},
  tour:function(){return [{to:{A:1.5,c:6},ms:400},{to:{c:9},ms:1400},{to:{A:2.5},ms:1600},{to:{A:1.1},ms:2000},{to:{A:1.1},ms:900},{to:{A:.7,c:4},ms:1800},{to:{c:-.5},ms:1500},{to:{c:-.5},ms:900},{to:{A:1.5,c:6},ms:1600}];},
  draw:function(F,P){var A=P.A,c=P.c,o=F.o,As=num(A,1),cs=num(c,1);
   F.path(function(x){return Math.pow(A,x);},"g-curve");F.line(o.xmin,c,o.xmax,c,"g-sec");
   F.label(o.xmin,Math.min(c,o.ymax),"Y2 = "+cs,"g-readB",4,-5);
   var y1="Y1 = "+As+"^X, Y2 = "+cs,h0="<b>Y1 = "+As+"^X, Y2 = "+cs+"</b><br>";
   if(Math.abs(A-1)<1e-9){
     if(Math.abs(c-1)<1e-9)return {box:y1+": the same line",html:h0+"Y1 = 1 for every <i>x</i>, and Y2 = 1: the two graphs are the same line, so <b>every <i>x</i></b> is a solution."};
     return {box:y1+": no intersection",html:h0+"Y1 = 1<sup><i>x</i></sup> = 1 for every <i>x</i>: a horizontal line that never meets Y2 = "+cs+". <b class='noc'>No solution.</b>"};}
   if(c<=0)return {box:y1+": no intersection",html:h0+"<b class='noc'>No intersection</b>: "+As+"<sup><i>x</i></sup> is always positive, so it never equals "+cs+". There is no solution."};
   var x=Math.log(c)/Math.log(A);
   if(Math.abs(c-1)<1e-9){F.dot(0,1,"g-dot2",4.4);return {box:y1+": intersect at x = 0",html:h0+"Intersect at <b><i>x</i> = 0</b> exactly: "+As+"<sup>0</sup> = 1."};}
   var xs=sig3(x),inside=x>=o.xmin&&x<=o.xmax,xr=Math.round(x);
    if(inside&&Math.abs(x-xr)<1e-9){F.dot(x,c,"g-dot2",4.4);
     return {box:y1+": intersect at x = "+num(xr,0),html:h0+"Intersect at <b><i>x</i> = "+num(xr,0)+"</b> exactly: "+As+"<sup>"+num(xr,0)+"</sup> = "+cs+"."};}
   if(inside){F.dot(x,c,"g-dot2",4.4);F.label(x,c,"("+xs+", "+cs+")","g-readA",x>4?-6:6,c>8?14:-7,x>4?"end":"start");
     return {box:y1+": intersect at x ≈ "+xs,html:h0+"Intersect at <i>x</i> = "+num(x,4)+"…, so <b><i>x</i> ≈ "+xs+"</b> (to 3 significant figures)."+(x<0?"<br>The answer is negative: "+(A<1?"for <i>A</i> between 0 and 1 the graph decreases.":"<i>c</i> is less than 1."):"")};}
   return {box:y1+": change the window",html:h0+"The intersection is outside this window (<i>x</i> from "+MINUS+"5 to 8): <b>change the window</b> to see it. The GDC then gives <b><i>x</i> ≈ "+xs+"</b>."};}},

 slope:{aria:"interactive graph of y = k ln(a x + b), its tangent and the graph of its slope",frame:{xmin:-1,xmax:6.5,ymin:-3,ymax:3.2,xlab:1,ylab:1},
  sliders:[{id:"k",min:-3,max:3,step:.5,value:1,dec:1},{id:"a",min:.5,max:3,step:.5,value:1,dec:1},{id:"b",min:-2,max:3,step:.5,value:0,dec:1},{id:"x0",label:"<i>x</i>₀",min:.1,max:6,step:.1,value:2,dec:1}],
  fix:function(P,set){set("k",Math.round(P.k*2)/2);if(P.k===0)set("k",.5);set("a",Math.round(P.a*2)/2);if(P.a<.5)set("a",.5);set("b",Math.round(P.b*2)/2);set("x0",Math.round(P.x0*10)/10);},
  tour:function(){return [{to:{k:1,a:1,b:0,x0:.3},ms:900},{to:{x0:6},ms:3600},{to:{x0:2},ms:1400},{to:{k:2,a:2,b:3},ms:1600},{to:{x0:-1},ms:1600},{to:{x0:1},ms:1200},{to:{k:-1},ms:1200},{to:{k:1,a:1,b:0,x0:2},ms:1400}];},
  draw:function(F,P){var k=P.k,a=P.a,b=P.b,x0=P.x0,o=F.o;
   var as=a===1?"":num(a,1),inner=(b===0?as+"x":"("+as+"x"+(b>0?" + ":" − ")+num(Math.abs(b),1)+")"),innerH=(b===0?as+"<i>x</i>":"("+as+"<i>x</i>"+(b>0?" + ":" "+MINUS+" ")+num(Math.abs(b),1)+")");
   var plain=(a===1&&b===0),ks=k===1?"":k===-1?MINUS:num(k,1)+" ";
   var fT="y = "+(k===1?"":k===-1?"−":num(k,1)+" ")+"ln"+(b===0&&a===1?" x":(b===0?"("+inner+")":inner));
   var fH="<i>y</i> = "+ks+"ln"+(plain?" <i>x</i>":(b===0?"("+innerH+")":innerH));
   var xa=-b/a,f=function(x){return k*Math.log(a*x+b);},s=function(x){return k*a/(a*x+b);};
   var x1=Math.max(o.xmin,xa+1e-4);
   if(xa>o.xmin&&Math.abs(xa)>1e-9)F.line(xa,o.ymin,xa,o.ymax,"g-dash");
   F.path(s,"g-ghost",x1,o.xmax);
   F.path(f,"g-curve",x1,o.xmax);
   var u=a*x0+b;
   if(u<=1e-12){var xas=Math.abs(Math.round(xa*100)-xa*100)<1e-9?num(xa,2):"≈ "+num(xa,2);
     return {box:fT+":  x = "+num(x0,1)+" is outside the domain",
      html:"<b>"+fH+"</b><br><b class='noc'><i>x</i> = "+num(x0,1)+" is outside the domain</b>: "+as+"<i>x</i>"+(b?(b>0?" + ":" "+MINUS+" ")+num(Math.abs(b),1):"")+" must be more than 0, so <i>x</i> must be more than "+xas.replace("-",MINUS)+"."};}
   var m=s(x0),y0=f(x0),ka=k*a;
   F.path(s,"g-sec",x1,x0);
   F.path(function(x){return y0+m*(x-x0);},"g-tan",Math.max(x1,x0-2.2),Math.min(o.xmax,x0+2.2));
   F.dot(x0,y0,"g-dot",4.2);F.dot(x0,m,"g-dot2",4);
   var exact=Math.abs(Math.round(m*1000)-m*1000)<1e-9,ms=exact?num(m,3):sig3(m),eqs=exact?" = ":" ≈ ";
   var line;
   if(plain&&k===1)line="slope = 1/<i>x</i> = 1/"+num(x0,1)+eqs+"<b>"+ms+"</b>";
   else line="slope = <i>ka</i>/(<i>ax</i> + <i>b</i>) = "+num(ka,2)+"/"+num(u,2)+eqs+"<b>"+ms+"</b>";
   var boxl=plain&&k===1?"slope = 1/"+num(x0,1)+eqs+ms:"slope = "+num(ka,2)+"/"+num(u,2)+eqs+ms;
   var note=k>0?"The slope is positive, so the function increases; it gets smaller as <i>x</i> grows, so the curve rises more and more slowly.":"<i>k</i> is negative, so the slope is negative and the function decreases.";
   var offg=(m>o.ymax||m<o.ymin)?" (the slope point is off the graph)":"";
   return {box:fT+", x = "+num(x0,1)+": slope "+(exact?"= ":"≈ ")+ms,
    html:"<b>"+fH+"</b><br>At <i>x</i> = "+num(x0,1)+": "+line+"."+offg+"<br>"+note};}},

 doubling:{aria:"interactive graph of N = C times A to the t with its doubling or halving times",frame:{xmin:0,xmax:80,ymin:0,ymax:1000,xstep:10,xlab:20,ystep:100,ylab:200,xname:"t",yname:"N"},
  sliders:[{id:"C",label:"<i>C</i>",min:50,max:250,step:50,value:100,dec:0},{id:"A",label:"<i>A</i>",min:.8,max:1.2,step:.01,value:1.04,dec:2}],
  fix:function(P,set){set("C",Math.round(P.C/50)*50);set("A",Math.round(P.A*100)/100);},
  tour:function(){return [{to:{C:100,A:1.04},ms:400},{to:{C:200},ms:1400},{to:{C:100},ms:1200},{to:{A:1.08},ms:1500},{to:{A:1},ms:1800},{to:{A:1},ms:900},{to:{A:.8},ms:2000},{to:{C:250},ms:1200},{to:{C:100,A:1.04},ms:1800}];},
  draw:function(F,P){var C=P.C,A=P.A,o=F.o,As=num(A,2);
   F.path(function(t){return C*Math.pow(A,t);},"g-curve");
   F.dot(0,C,"g-dot",3.6);
   var hN="<b><i>N</i> = "+C+" × "+As+"<sup><i>t</i></sup>",bN="N = "+C+" × "+As+"^t";
   if(Math.abs(A-1)<1e-9)return {box:bN+" = "+C+": no doubling time",html:hN+" = "+C+"</b><br><i>A</i> = 1, so <i>a</i> = ln 1 = 0: <i>N</i> stays at "+C+". There is no doubling time and no half-life."};
   var a=Math.log(A),T=Math.log(2)/Math.abs(a),grow=a>0,as=sig3(a);
   var pts=[],vals=[],drawn=0;
   for(var j=1;j<=3;j++){var t=j*T,v=grow?C*Math.pow(2,j):C/Math.pow(2,j);pts.push(sig3(t));vals.push(num(v,2));
     if(t<=o.xmax&&v<=o.ymax){drawn++;F.line(0,v,t,v,"g-dash");F.line(t,0,t,v,"g-dash");F.dot(t,v,"g-dot2",3.8);F.label(t,0,sig3(t),"g-readA",0,-5,"middle");}}
   var more=drawn<3?"<br>(Marks after t = 80 or above N = 1000 are not drawn.)":"";
   var hE=hN+" ≈ "+C+"e<sup>"+(grow?"":MINUS)+sig3(Math.abs(a))+"<i>t</i></sup></b>",bE=bN+" ≈ "+C+"e^("+(grow?"":"−")+sig3(Math.abs(a))+"t)";
   if(grow)return {box:bE+"   T ≈ "+pts[0],
     html:hE+"<br><i>a</i> = ln "+As+" ≈ "+as+", positive: growth.<br>Doubling time <i>T</i> = ln 2 / ln "+As+" ≈ <b>"+pts[0]+"</b>: <i>N</i> doubles to "+vals.join(", ")+" at <i>t</i> ≈ "+pts.join(", ")+"."+more};
   return {box:bE+"   T ≈ "+pts[0],
     html:hE+"<br><i>a</i> = ln "+As+" ≈ "+as+", negative: decay.<br>Half-life <i>T</i> = ln 2 / |ln "+As+"| ≈ <b>"+pts[0]+"</b>: <i>N</i> halves to "+vals.join(", ")+" at <i>t</i> ≈ "+pts.join(", ")+"."+more};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m3_f3" */
  var mark='[data-s67="s7_m3_f3"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
