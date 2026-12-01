/* s6_m5_f11: the graphs of S6_M5_F11, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- F11 helpers ---------- */
function rnd(v,d){var p=Math.pow(10,d),r=(v<0?-1:1)*Math.round(Math.abs(v)*p+1e-7)/p;return r===0?0:r;}
function nf(v,d){if(d==null)d=2;if(!isFinite(v))return "?";return String(rnd(v,d)).replace("-",MINUS);}
function isEx(v,d){return Math.abs(v-rnd(v,d))<1e-9;}
function eqs(v,d){return (isEx(v,d)?"= ":"≈ ")+nf(v,d);}
function par(v,d){return v<0?"("+nf(v,d)+")":nf(v,d);}
function snap(v,st){return Math.round(v/st)*st;}
function signWord(v){return v>0?"&gt; 0":v<0?"&lt; 0":"= 0";}
/* draw f in two classes, split where g changes sign (g>0: clsP, g<0: clsN) */
function bySign(F,f,g,clsP,clsN,x0,x1){var n=300,cur=null,segs=[];x0=x0==null?F.o.xmin:x0;x1=x1==null?F.o.xmax:x1;
  for(var i=0;i<=n;i++){var x=x0+(x1-x0)*i/n,s=g(x)>=0?"p":"n";if(!cur||cur.s!==s){if(cur)cur.b=x;cur={s:s,a:cur?cur.b:x,b:x};segs.push(cur);}cur.b=x;}
  segs.forEach(function(sg){F.path(f,sg.s==="p"?clsP:clsN,sg.a,sg.b);});}
/* table of variations, filled up to x0. cols: list of {x:label, pos:number|null, s:'+'|'−'|'0'|'‖', f:'value'} */
function varTable(cells,x0){
  var r1="<tr><th>"+I("x")+"</th>",r2="<tr><th>"+I("f")+"′("+I("x")+")</th>",r3="<tr><th>"+I("f")+"</th>";
  cells.forEach(function(c){var show=(c.from==null||x0>=c.from-1e-9);
    r1+="<td>"+(c.x!=null&&show?c.x:"")+"</td>";r2+="<td>"+(show?c.s:"")+"</td>";r3+="<td>"+(show?c.f:"")+"</td>";});
  return "<table class='data mini vt'>"+r1+"</tr>"+r2+"</tr>"+r3+"</tr></table>";}
function bisect(g,a,b){var fa=g(a);for(var i=0;i<80;i++){var m=(a+b)/2,fm=g(m);if((fm>0)===(fa>0)){a=m;fa=fm;}else b=m;}return (a+b)/2;}

/* ---------- the explorers ---------- */
var EXPLORERS={
 incdec:{aria:"interactive graph: where f increases and decreases, from the sign of f′",frame:{xmin:-3,xmax:3,ymin:-5,ymax:7,xlab:1,ylab:2},
  sliders:[{id:"x",min:-3,max:3,step:.1,value:-1.8,dec:1}],
  choice:{id:"fn",label:"function",options:["−x³ + 3x + 2","x + 1/x"],value:"−x³ + 3x + 2"},
  fix:function(P,set){var x=rnd(P.x,1);if(P.fn==="−x³ + 3x + 2"){x=Math.max(-2.2,Math.min(2.2,x));}else{if(Math.abs(x)>1e-9&&Math.abs(x)<0.15)x=x<0?-0.2:0.2;}set("x",rnd(x,1));},
  tour:function(P){return P.fn==="−x³ + 3x + 2"?[{to:{x:-2.2},ms:400},{to:{x:-1},ms:2000},{to:{x:-1},ms:700},{to:{x:1},ms:2200},{to:{x:1},ms:700},{to:{x:2.2},ms:1600}]
     :[{to:{x:-3},ms:400},{to:{x:-1},ms:1600},{to:{x:-1},ms:700},{to:{x:-0.2},ms:1300},{to:{x:0.2},ms:300},{to:{x:1},ms:1300},{to:{x:1},ms:700},{to:{x:3},ms:1600}];},
  draw:function(F,P){var x=P.x,cub=P.fn==="−x³ + 3x + 2",f,d,fs,ds,html,box,tbl;
   if(cub){f=function(t){return -t*t*t+3*t+2;};d=function(t){return -3*t*t+3;};
     bySign(F,f,d,"g-up","g-down",-2.4,2.4);
     tbl=varTable([{x:MINUS+"∞",s:"",f:"+∞"},{s:MINUS,f:"↘"},{x:MINUS+"1",from:-1,s:"0",f:"0"},{from:-1+1e-6,s:"+",f:"↗"},{x:"1",from:1,s:"0",f:"4"},{from:1+1e-6,s:MINUS,f:"↘"},{x:"+∞",from:1+1e-6,s:"",f:MINUS+"∞"}],x);
     ds=I("f")+"′("+nf(x,1)+") = "+MINUS+"3·"+par(x,1)+"² + 3 "+eqs(d(x),2);
   }else{f=function(t){return t+1/t;};d=function(t){return 1-1/(t*t);};
     F.line(0,-5,0,7,"g-dash");
     bySign(F,f,d,"g-up","g-down",-3,-0.12);bySign(F,f,d,"g-up","g-down",0.12,3);
     tbl=varTable([{x:MINUS+"∞",s:"",f:MINUS+"∞"},{s:"+",f:"↗"},{x:MINUS+"1",from:-1,s:"0",f:MINUS+"2"},{from:-1+1e-6,s:MINUS,f:"↘ "+MINUS+"∞"},{x:"0",from:0,s:"‖",f:"‖"},{from:1e-6,s:MINUS,f:"+∞ ↘"},{x:"1",from:1,s:"0",f:"2"},{from:1+1e-6,s:"+",f:"↗"},{x:"+∞",from:1+1e-6,s:"",f:"+∞"}],x);
     if(Math.abs(x)>1e-9)ds=I("f")+"′("+nf(x,1)+") = 1 "+MINUS+" 1/"+par(x,1)+"² "+eqs(d(x),2);
   }
   var st=cub?[[-1,0,"min 0"],[1,4,"max 4"]]:[[-1,-2,"max −2"],[1,2,"min 2"]];
   st.forEach(function(p){F.dot(p[0],p[1],"g-dot",3.2);});
   if(!cub&&Math.abs(x)<1e-9){
     html="<b>"+I("x")+" = 0 is not in the domain</b>: 1/"+I("x")+" is not defined there. The graph has a vertical asymptote, shown in the table by a double bar ‖.";
     box="x = 0: not in the domain (vertical asymptote)";
   }else{
     var y=f(x),dv=d(x);dv=Math.abs(dv)<1e-9?0:dv;
     F.line(x-3,y-3*dv,x+3,y+3*dv,"g-tan");F.dot(x,y,"g-dot2",4.2);
     if(dv===0){var mx=(cub?x>0:x<0);
       html=ds+": <b>stationary point</b>, the tangent is horizontal.<br>The signs of "+I("f")+"′ are "+(mx?"+ 0 "+MINUS:MINUS+" 0 +")+", so <b>"+(mx?"local maximum":"local minimum")+" "+I("f")+"("+nf(x,1)+") = "+nf(y,1)+"</b>.";
       box="f′("+nf(x,1)+") = 0: "+(mx?"local maximum":"local minimum")+" f("+nf(x,1)+") = "+nf(y,1);
     }else{
       html=ds+" "+signWord(dv)+", so <b>"+I("f")+(dv>0?" increases":" decreases")+"</b> here.<br>"+I("f")+"("+nf(x,1)+") "+eqs(y,2)+".";
       box="f′("+nf(x,1)+") "+(dv>0?"> 0: f increases (green)":"< 0: f decreases (orange)");
     }
   }
   return {box:box,html:html+"<br>Table of variations so far:"+tbl};}},

 stat:{aria:"interactive graph: classifying stationary points",frame:{xmin:-2,xmax:3.5,ymin:-3,ymax:4,xlab:1,ylab:1},
  sliders:[{id:"x",min:-2,max:3.5,step:.1,value:-1,dec:1}],
  choice:{id:"fn",label:"function",options:["x⁴/4 − 2x³/3","x³ − 3x","x³"],value:"x⁴/4 − 2x³/3"},
  fix:function(P,set){var x=rnd(P.x,1),lim=P.fn==="x³"?[-1.4,1.4]:P.fn==="x³ − 3x"?[-2,2]:[-1.4,3.1];set("x",rnd(Math.max(lim[0],Math.min(lim[1],x)),1));},
  tour:function(P){var L=P.fn==="x³"?[-1.4,0,1.4]:P.fn==="x³ − 3x"?[-2,-1,1,2]:[-1.4,0,2,3.1],k=[{to:{x:L[0]},ms:400}];
    for(var i=1;i<L.length;i++){k.push({to:{x:L[i]},ms:1700});if(i<L.length-1)k.push({to:{x:L[i]},ms:800});}return k;},
  draw:function(F,P){var x=P.x,fn=P.fn,f,d,d2,ds,stp,fx,fexact;
   if(fn==="x³"){f=function(t){return t*t*t;};d=function(t){return 3*t*t;};d2=function(t){return 6*t;};ds=function(t){return "3·"+par(t,1)+"²";};stp=[[0,"neither","+ 0 +","0"]];}
   else if(fn==="x³ − 3x"){f=function(t){return t*t*t-3*t;};d=function(t){return 3*t*t-3;};d2=function(t){return 6*t;};ds=function(t){return "3·"+par(t,1)+"² "+MINUS+" 3";};stp=[[-1,"local maximum","+ 0 "+MINUS,"2"],[1,"local minimum",MINUS+" 0 +",MINUS+"2"]];}
   else{f=function(t){return t*t*t*t/4-2*t*t*t/3;};d=function(t){return t*t*(t-2);};d2=function(t){return 3*t*t-4*t;};ds=function(t){return par(t,1)+"²·("+nf(t,1)+" "+MINUS+" 2)";};stp=[[0,"neither",MINUS+" 0 "+MINUS,"0"],[2,"local minimum",MINUS+" 0 +",MINUS+"4/3 ≈ "+MINUS+"1.33"]];}
   var lim=fn==="x³"?[-1.45,1.45]:fn==="x³ − 3x"?[-2.05,2.05]:[-1.45,3.15];
   bySign(F,f,d,"g-up","g-down",lim[0],lim[1]);
   stp.forEach(function(p){F.dot(p[0],f(p[0]),"g-dot",3.2);});
   var y=f(x),dv=d(x);if(Math.abs(dv)<1e-9)dv=0;
   F.line(x-4,y-4*dv,x+4,y+4*dv,"g-tan");F.dot(x,y,"g-dot2",4.2);
   var head=I("f")+"′("+I("x")+") = "+(fn==="x³"?"3"+I("x")+"²":fn==="x³ − 3x"?"3"+I("x")+"² "+MINUS+" 3":I("x")+"²("+I("x")+" "+MINUS+" 2)")+"<br>";
   if(dv===0){var s=null;stp.forEach(function(p){if(Math.abs(p[0]-x)<1e-9)s=p;});
     var dd=d2(x);if(Math.abs(dd)<1e-9)dd=0;
     var ft=(dd===0)?"Here "+I("f")+"″("+nf(x,1)+") = 0, so the "+I("f")+"″ test gives no conclusion: use the signs.":
        I("f")+"″("+nf(x,1)+") = "+nf(dd,1)+(dd>0?" &gt; 0":" &lt; 0")+" agrees.";
     var sg=fn==="x³"?"+ 0 +":s[2];
     var res=s[1]==="neither"?"<b>neither</b> a maximum nor a minimum":"a <b>"+s[1]+"</b>, "+I("f")+"("+nf(x,1)+") = "+s[3];
     return {box:"f′("+nf(x,1)+") = 0, signs "+sg+": "+(s[1]==="neither"?"neither max nor min":s[1]),
      html:head+I("f")+"′("+nf(x,1)+") = 0: <b>stationary point</b>, the tangent is horizontal.<br>The signs of "+I("f")+"′ on each side are "+sg+", so it is "+res+".<br>"+ft};}
   return {box:"f′("+nf(x,1)+") "+eqs(dv,3)+(dv>0?" > 0: f increases":" < 0: f decreases"),
     html:head+I("f")+"′("+nf(x,1)+") = "+ds(x)+" "+eqs(dv,3)+" "+signWord(dv)+": "+I("f")+(dv>0?" increases (green)":" decreases (orange)")+" here. Move "+I("x")+" to a dot, where "+I("f")+"′ = 0."};}},

 bend:{aria:"interactive graph: convex, concave and points of inflexion",frame:{xmin:-1,xmax:3,ymin:-4,ymax:3,xlab:1,ylab:1},
  sliders:[{id:"x",min:-1,max:3,step:.1,value:0,dec:1}],
  choice:{id:"fn",label:"function",options:["x³ − 3x² + 1","x⁴"],value:"x³ − 3x² + 1"},
  fix:function(P,set){var x=rnd(P.x,1);if(P.fn==="x⁴")x=Math.max(-1,Math.min(1.3,x));set("x",rnd(x,1));},
  tour:function(P){return P.fn==="x⁴"?[{to:{x:-1},ms:400},{to:{x:0},ms:1500},{to:{x:0},ms:900},{to:{x:1.3},ms:1500}]:[{to:{x:-1},ms:400},{to:{x:1},ms:2200},{to:{x:1},ms:900},{to:{x:3},ms:2200}];},
  draw:function(F,P){var x=P.x,q=P.fn==="x⁴",f,d,d2,d2s;
   if(q){f=function(t){return t*t*t*t;};d=function(t){return 4*t*t*t;};d2=function(t){return 12*t*t;};d2s=function(t){return "12·"+par(t,1)+"²";};}
   else{f=function(t){return t*t*t-3*t*t+1;};d=function(t){return 3*t*t-6*t;};d2=function(t){return 6*t-6;};d2s=function(t){return "6·"+par(t,1)+" "+MINUS+" 6";};}
   var lo=-1,hi=q?1.35:3;
   bySign(F,f,function(t){return q?1:d2(t);},"g-cvx","g-ccv",lo,hi);
   if(!q)F.dot(1,-1,"g-dot",3.2);
   var y=f(x),s=d(x);F.line(x-5,y-5*s,x+5,y+5*s,"g-tan");F.dot(x,y,"g-dot2",4.2);
   var v=d2(x);if(Math.abs(v)<1e-9)v=0;
   var head=I("f")+"″("+I("x")+") = "+(q?"12"+I("x")+"²":"6"+I("x")+" "+MINUS+" 6")+"<br>",lead=I("f")+"″("+nf(x,1)+") = "+d2s(x)+" "+eqs(v,2);
   if(v===0&&!q)return {box:"f″(1) = 0 and f″ changes sign: point of inflexion",
     html:head+lead+", and "+I("f")+"″ changes sign here ("+MINUS+" before, + after).<br><b>Point of inflexion (1, "+MINUS+"1)</b>: the graph changes from concave to convex, and the tangent crosses the graph."};
   if(v===0&&q)return {box:"f″(0) = 0, but no sign change: not an inflexion",
     html:head+lead+", but 12"+I("x")+"² is positive on both sides: the graph is convex on both sides.<br><b>Not a point of inflexion.</b> "+I("f")+"″ = 0 is not enough."};
   return {box:"f″("+nf(x,1)+") "+(v>0?"> 0: convex, tangent below the graph":"< 0: concave, tangent above the graph"),
     html:head+lead+" "+signWord(v)+": <b>"+(v>0?"convex":"concave")+"</b> here (bends "+(v>0?"upwards ∪":"downwards ∩")+").<br>The tangent lies "+(v>0?"below":"above")+" the graph."};}},

 boxopt:{aria:"interactive graph: the volume of an open box made from a 12 cm square sheet",frame:{xmin:0,xmax:6,ymin:0,ymax:140,xstep:.5,xlab:1,ystep:20,ylab:20,xname:"x",yname:"V"},
  sliders:[{id:"x",label:"cut <i>x</i>",min:0,max:6,step:.1,value:1,dec:1}],
  fix:function(P,set){set("x",rnd(P.x,1));},
  tour:function(){return [{to:{x:0.3},ms:500},{to:{x:2},ms:2200},{to:{x:2},ms:1000},{to:{x:5.7},ms:2600},{to:{x:1},ms:1400}];},
  draw:function(F,P){var x=P.x,b=12-2*x,V=x*b*b,dV=(12-2*x)*(12-6*x);if(Math.abs(dV)<1e-9)dV=0;if(Math.abs(b)<1e-9)b=0;
   F.path(function(t){return t*(12-2*t)*(12-2*t);},"g-curve");
   /* picture: the sheet with its corner squares, and the box */
   var g=F.top,s=3,X0=214,Y0=38,S=12*s,c=x*s;
   el("rect",{"class":"g-rule",x:X0,y:Y0,width:S,height:S,rx:0},g);
   if(c>0){[[0,0],[S-c,0],[0,S-c],[S-c,S-c]].forEach(function(p){el("rect",{"class":"g-cut",x:X0+p[0],y:Y0+p[1],width:c,height:c},g);});
     if(b>0)el("rect",{"class":"g-fold",x:X0+c,y:Y0+c,width:S-2*c,height:S-2*c},g);}
   el("text",{"class":"g-lbl",x:X0+S/2,y:Y0+S+10,"text-anchor":"middle"},g,"sheet 12 cm");
   var bx=262,by=Y0+S,w=b*s,dp=w*0.45,hh=x*s;
   if(b>0&&x>0){el("path",{"class":"g-boxf",d:"M"+bx+","+by+" h"+w+" v"+(-hh)+" h"+(-w)+" Z"},g);
     el("path",{"class":"g-boxs",d:"M"+(bx+w)+","+by+" l"+dp*0.8+","+(-dp*0.5)+" v"+(-hh)+" l"+(-dp*0.8)+","+(dp*0.5)+" Z"},g);
     el("path",{"class":"g-boxs",d:"M"+bx+","+(by-hh)+" l"+dp*0.8+","+(-dp*0.5)+" h"+w+" l"+(-dp*0.8)+","+(dp*0.5)+" Z"},g);
     el("text",{"class":"g-lbl",x:bx+w/2,y:Y0+S+10,"text-anchor":"middle"},g,"box");}
   F.line(x,0,x,V,"g-cursor");F.dot(x,V,"g-dot2",4.2);
   if(Math.abs(x-2)<1e-9){F.label(2,128,"largest 128","g-readA",6,-6);}
   var base="base 12 "+MINUS+" 2·"+nf(x,1)+" = "+nf(b,1)+" cm";
   if(x<1e-9)return {box:"x = 0: no cut, the sheet stays flat, V = 0",html:"<b>"+I("x")+" = 0</b>: nothing is cut out, so there is no box: "+I("V")+" = 0. The cut must be more than 0."};
   if(b===0)return {box:"x = 6: the squares meet, no base, V = 0",html:"<b>"+I("x")+" = 6</b>: the four squares meet in the middle and the base is 12 "+MINUS+" 2·6 = 0 cm: "+I("V")+" = 0. The cut must be less than 6, so the domain is 0 &lt; "+I("x")+" &lt; 6."};
   var vl="<b>"+I("V")+" = "+nf(x,1)+" × "+nf(b,1)+" × "+nf(b,1)+" "+eqs(V,2)+" cm³</b>.";
   var dl=I("V")+"′("+nf(x,1)+") = (12 "+MINUS+" 2·"+nf(x,1)+")(12 "+MINUS+" 6·"+nf(x,1)+") = "+nf(b,1)+" × "+par(12-6*x,1)+" "+eqs(dV,2);
   var head=I("V")+"("+I("x")+") = "+I("x")+"(12 "+MINUS+" 2"+I("x")+")², "+I("V")+"′("+I("x")+") = (12 "+MINUS+" 2"+I("x")+")(12 "+MINUS+" 6"+I("x")+")<br>";
   if(dV===0)return {box:"x = 2: V′(2) = 0, largest volume 128 cm³",html:head+"Cut "+I("x")+" = 2 cm: "+base+", "+vl+"<br>"+dl+": V′ changes from + to "+MINUS+", so this is the <b>largest volume, 128 cm³</b>."};
   return {box:"x = "+nf(x,1)+": V "+eqs(V,1)+" cm³, "+(dV>0?"V′ > 0, still increasing":"V′ < 0, decreasing"),
     html:head+"Cut "+I("x")+" = "+nf(x,1)+" cm: "+base+", "+vl+"<br>"+dl+(dV>0?" &gt; 0: the volume is still increasing.":" &lt; 0: the volume is decreasing.")};}},

 motion:{aria:"interactive graph: position and velocity of an object moving on a line",frame:{xmin:0,xmax:4,ymin:-4,ymax:10,xstep:.5,xlab:1,ystep:2,ylab:2,xname:"t",yname:" "},
  sliders:[{id:"t",min:0,max:4,step:.1,value:0,dec:1}],
  fix:function(P,set){set("t",rnd(Math.max(0,Math.min(4,P.t)),1));},
  tour:function(){return [{to:{t:0},ms:300},{to:{t:1},ms:1600},{to:{t:1},ms:900},{to:{t:3},ms:2400},{to:{t:3},ms:900},{to:{t:4},ms:1400}];},
  draw:function(F,P){var t=P.t,s=function(u){return u*u*u-6*u*u+9*u;},v=function(u){return 3*u*u-12*u+9;};
   var S=s(t),V=v(t),A=6*t-12;if(Math.abs(V)<1e-9)V=0;if(Math.abs(A)<1e-9)A=0;
   F.path(v,"g-run",0,4);F.path(s,"g-curve",0,4);
   F.label(3.55,v(3.55),"v(t)","g-readB",-4,-6,"end");F.label(1.6,s(1.6),"s(t)","g-readA",0,-8,"middle");
   F.line(t,-4,t,10,"g-cursor");F.dot(t,S,"g-dot",4);F.dot(t,V,"g-dot2",4);
   /* the track: the object at position s */
   var g=F.top,tx=function(p){return 150+p*40;};
   el("line",{"class":"g-axis",x1:tx(-0.4),y1:14,x2:tx(4.3),y2:14},g);
   for(var p=0;p<=4;p++){el("line",{"class":"g-tick",x1:tx(p),y1:11,x2:tx(p),y2:17},g);el("text",{"class":"g-lbl",x:tx(p),y:27,"text-anchor":"middle"},g,String(p));}
   el("text",{"class":"g-lbl",x:tx(-0.6),y:17,"text-anchor":"end"},g,"track, s in m");
   el("circle",{"class":"g-dot2",cx:tx(S),cy:14,r:5},g);
   if(V!==0)el("path",{"class":"g-arrow",d:V>0?"M"+(tx(S)+8)+",10 l7,4 l-7,4 Z":"M"+(tx(S)-8)+",10 l-7,4 l7,4 Z"},g);
   /* distance so far, stage by stage */
   var pts=[0];[1,3].forEach(function(u){if(t>u+1e-9)pts.push(u);});pts.push(t);
   var parts=[],tot=0;for(var i=1;i<pts.length;i++){var dd=Math.abs(s(pts[i])-s(pts[i-1]));if(dd>1e-9||pts.length===2){parts.push(nf(dd,3));tot+=dd;}}
   var dist="Distance so far"+(parts.length>1?": "+parts.join(" + ")+" ":" ")+eqs(tot,3)+" m.";
   if(t===0)dist="Distance so far: 0 m.";
   var sl=I("s")+"("+nf(t,1)+") "+eqs(S,3)+" m",vl=I("v")+"("+nf(t,1)+") = 3·"+nf(t,1)+"² "+MINUS+" 12·"+nf(t,1)+" + 9 "+eqs(V,2)+" m/s",al=I("a")+"("+nf(t,1)+") = 6·"+nf(t,1)+" "+MINUS+" 12 = "+nf(A,1)+" m/s²";
   var head=I("s")+"("+I("t")+") = "+I("t")+"³ "+MINUS+" 6"+I("t")+"² + 9"+I("t")+", "+I("v")+"("+I("t")+") = 3"+I("t")+"² "+MINUS+" 12"+I("t")+" + 9<br>";
   var state;
   if(V===0)state="<b>at rest for an instant, the object turns round</b> ("+I("v")+" changes from "+(t<2?"+ to "+MINUS:MINUS+" to +")+").";
   else state=V>0?"<b>moving forward</b> ("+I("v")+" &gt; 0).":"<b>moving back</b> ("+I("v")+" &lt; 0).";
   var box=V===0?"t = "+nf(t,0)+": v = 0, at rest, turns round":"t = "+nf(t,1)+": s "+eqs(S,2)+" m, v "+eqs(V,2)+" m/s, "+(V>0?"forward":"back");
   if(t===4)dist="Total distance from "+I("t")+" = 0 to 4: 4 + 4 + 4 = <b>12 m</b> (not "+I("s")+"(4) "+MINUS+" "+I("s")+"(0) = 4 m).";
   return {box:box,html:head+sl+", "+vl+": "+state+"<br>"+al+".<br>"+dist};}},

 count:{aria:"interactive graph: the number of solutions of x cubed - 3x = k",frame:{xmin:-3,xmax:3,ymin:-5,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"k",min:-4,max:4,step:.5,value:1,dec:1}],
  fix:function(P,set){set("k",snap(P.k,.5));},
  tour:function(){return [{to:{k:4},ms:500},{to:{k:2},ms:1400},{to:{k:2},ms:900},{to:{k:-2},ms:2400},{to:{k:-2},ms:900},{to:{k:-4},ms:1200},{to:{k:1},ms:1600}];},
  draw:function(F,P){var k=P.k,f=function(t){return t*t*t-3*t;},g=function(t){return f(t)-k;};
   bySign(F,f,function(t){return 3*t*t-3;},"g-up","g-down");
   F.line(-3,k,3,k,"g-sec");
   F.dot(-1,2,"g-dot",3.2);F.dot(1,-2,"g-dot",3.2);
   F.label(-1,2,"local max 2","g-read",0,-8,"middle");F.label(1,-2,"local min −2","g-read",0,15,"middle");
   var sols=[],parts=[[-4,-1],[-1,1],[1,4]];
   parts.forEach(function(iv){var a=g(iv[0]),b=g(iv[1]);if(Math.abs(b)<1e-12){return;}if(Math.abs(a)<1e-12){return;}if((a<0)!==(b<0))sols.push(bisect(g,iv[0],iv[1]));});
   if(k===2)sols=[-1,2];if(k===-2)sols=[-2,1];
   sols.sort(function(p,q){return p-q;});
   sols.forEach(function(r){F.dot(r,k,"g-dot2",4);});
   var n=sols.length,list=sols.map(function(r){return I("x")+" "+eqs(r,2);}).join(", ");
   var why;
   if(k>2)why=nf(k,1)+" is above the local maximum 2: only the last increasing part (from "+MINUS+"2 to +∞) reaches it.";
   else if(k<-2)why=nf(k,1)+" is below the local minimum "+MINUS+"2: only the first increasing part (from "+MINUS+"∞ to 2) reaches it.";
   else if(k===2)why=I("k")+" = 2 is the local maximum: the line touches the graph at "+I("x")+" = "+MINUS+"1, and crosses it once more.";
   else if(k===-2)why=I("k")+" = "+MINUS+"2 is the local minimum: the line touches the graph at "+I("x")+" = 1, and crosses it once more.";
   else why=MINUS+"2 &lt; "+nf(k,1)+" &lt; 2: "+I("k")+" is between the end values of each of the three parts, so each part gives one solution.";
   var word=n===1?"one solution":n===2?"two solutions":"three solutions";
   return {box:"k = "+nf(k,1)+": "+word+(n===3?" (−2 < k < 2)":""),
     html:I("f")+"("+I("x")+") = "+I("x")+"³ "+MINUS+" 3"+I("x")+": "+I("f")+" increases to "+I("f")+"("+MINUS+"1) = 2, decreases to "+I("f")+"(1) = "+MINUS+"2, then increases.<br>"+why+"<br>So "+I("f")+"("+I("x")+") = "+nf(k,1)+" has <b>"+word+"</b>: "+list+"."};}}
};

/* ---------- static figure: the graph of f′ for Quick check 3 ---------- */
var FIGS={
 fprime:function(host){var svg=el("svg",{role:"img","aria-label":"graph of y = f′(x): a parabola opening upwards, crossing the x-axis at x = -1 and x = 3, with its lowest point at (1, -4)"},host);
   var F=new Frame(svg,{xmin:-3,xmax:5,ymin:-5,ymax:6,xlab:1,ylab:1,box:false});F.path(function(x){return x*x-2*x-3;},"g-curve");
   F.dot(-1,0,"g-dot");F.dot(3,0,"g-dot");F.dot(1,-4,"g-dot");F.label(0.2,5.2,"y = f′(x)","g-readA",0,0,"start");}
};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_f11" */
  var mark='[data-s67="s6_m5_f11"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
