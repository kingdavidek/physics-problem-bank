/* s7_m5_f7: the graphs of S7_M5_F7, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- F7 helpers ---------- */
function rnd(v,d){var p=Math.pow(10,d),r=(v<0?-1:1)*Math.round(Math.abs(v)*p+1e-7)/p;return r===0?0:r;}
function nf(v,d){if(d==null)d=2;if(!isFinite(v))return "?";return String(rnd(v,d)).replace("-",MINUS);}
function isEx(v,d){return Math.abs(v-rnd(v,d))<1e-9;}
function eqs(v,d){return (isEx(v,d)?"= ":"≈ ")+nf(v,d);}
function par(v,d){return v<0?"("+nf(v,d)+")":nf(v,d);}
function snap(v,st){return Math.round(v/st)*st;}
function signWord(v){return v>0?"&gt; 0":v<0?"&lt; 0":"= 0";}
/* draw f in two classes, split where g changes sign (g>=0: clsP, g<0: clsN) */
function bySign(F,f,g,clsP,clsN,x0,x1){var n=300,cur=null,segs=[];x0=x0==null?F.o.xmin:x0;x1=x1==null?F.o.xmax:x1;
  for(var i=0;i<=n;i++){var x=x0+(x1-x0)*i/n,s=g(x)>=0?"p":"n";if(!cur||cur.s!==s){if(cur)cur.b=x;cur={s:s,a:cur?cur.b:x,b:x};segs.push(cur);}cur.b=x;}
  segs.forEach(function(sg){F.path(f,sg.s==="p"?clsP:clsN,sg.a,sg.b);});}
function vtab(xs,ss,fs){var r1="<tr><th>"+I("x")+"</th>",r2="<tr><th>"+I("f")+"′("+I("x")+")</th>",r3="<tr><th>"+I("f")+"</th>";
  for(var i=0;i<xs.length;i++){r1+="<td>"+xs[i]+"</td>";r2+="<td>"+ss[i]+"</td>";r3+="<td>"+fs[i]+"</td>";}
  return "<table class='data mini vt'>"+r1+"</tr>"+r2+"</tr>"+r3+"</tr></table>";}
function bisect(g,a,b){var fa=g(a);for(var i=0;i<100;i++){var m=(a+b)/2,fm=g(m);if((fm>0)===(fa>0)){a=m;fa=fm;}else b=m;}return (a+b)/2;}
/* a x + b as text, e.g. "0.31x − 0.5" */
function lin(m,b,dm,db,plain){var X=plain?"x":I("x"),s;
  if(m===0)s="";else if(m===1)s=X;else if(m===-1)s=MINUS+X;else s=nf(m,dm)+X;
  if(b===0)return s||"0";return s?s+(b<0?" "+MINUS+" ":" + ")+nf(Math.abs(b),db):nf(b,db);}
var E1=1/Math.E;

/* ---------- the explorers ---------- */
var EXPLORERS={
 tangent:{aria:"interactive graph: the tangent to y = x ln x at x = a",frame:{xmin:-0.25,xmax:3,ymin:-1.5,ymax:3.5,xstep:0.25,xlab:1,ystep:0.5,ylab:1},
  sliders:[{id:"a",min:0.1,max:3,step:0.05,value:0.5,dec:2}],
  fix:function(P,set){var a=rnd(snap(P.a,0.05),2);a=Math.max(0.1,Math.min(3,a));if(Math.abs(a-E1)<0.026)a=E1;set("a",a);},
  tour:function(){return [{to:{a:0.15},ms:500},{to:{a:E1},ms:1800},{to:{a:E1},ms:1000},{to:{a:1},ms:1800},{to:{a:1},ms:900},{to:{a:3},ms:2200},{to:{a:0.5},ms:1500}];},
  draw:function(F,P){var a=P.a,isE=Math.abs(a-E1)<1e-9,f=function(t){return t*Math.log(t);};
   F.path(f,"g-curve",0.0005,3);F.dot(0,0,"g-open",3.2);
   var m=isE?0:Math.log(a)+1,fa=isE?-E1:f(a);
   F.line(-0.25,m*(-0.25-a)+fa,3,m*(3-a)+fa,"g-tan");F.dot(a,fa,"g-dot2",4.2);
   var head=I("f")+"("+I("x")+") = "+I("x")+" ln "+I("x")+", "+I("f")+"′("+I("x")+") = ln "+I("x")+" + 1<br>";
   if(isE)return {box:"a = 1/e ≈ 0.37: slope f′(a) = 0, horizontal tangent",
     html:head+I("a")+" = 1/e ≈ 0.37: "+I("f")+"′(1/e) = ln(1/e) + 1 = "+MINUS+"1 + 1 = 0.<br><b>The tangent is horizontal</b>: "+I("y")+" = "+I("f")+"(1/e) = "+MINUS+"1/e ≈ "+MINUS+"0.37. Here "+I("f")+" has its local minimum."};
   if(Math.abs(a-1)<1e-9)return {box:"a = 1: slope f′(1) = ln 1 + 1 = 1, tangent y = x − 1",
     html:head+I("f")+"(1) = 1·ln 1 = 0 and "+I("f")+"′(1) = ln 1 + 1 = 1.<br>Tangent: "+I("y")+" = 1·("+I("x")+" "+MINUS+" 1) + 0, so <b>"+I("y")+" = "+I("x")+" "+MINUS+" 1</b>. The slope is positive: "+I("f")+" increases here."};
   var ms=rnd(m,2),A=nf(a,2);
   return {box:"a = "+A+": slope f′("+A+") = ln "+A+" + 1 ≈ "+nf(m,2),
     html:head+I("f")+"("+A+") = "+A+" ln "+A+" ≈ "+nf(fa,3)+" and the slope is "+I("f")+"′("+A+") = ln "+A+" + 1 ≈ "+nf(m,2)+".<br>Tangent: "+I("y")+" = "+I("f")+"′("+I("a")+")("+I("x")+" "+MINUS+" "+I("a")+") + "+I("f")+"("+I("a")+"), so <b>"+I("y")+" ≈ "+lin(ms,-a,2,2)+"</b>.<br>The slope is "+(m>0?"positive: "+I("f")+" increases here.":"negative: "+I("f")+" decreases here.")};}},

 vary:{aria:"interactive graph: where f increases and decreases, from the sign of f′",frame:{xmin:-2.5,xmax:2.5,ymin:-3.5,ymax:3.5,xstep:0.5,xlab:1,ystep:0.5,ylab:1},
  sliders:[{id:"x",min:-2,max:2,step:0.1,value:-1.5,dec:1}],
  choice:{id:"fn",label:"function",options:["x³ − 3x","x³"],value:"x³ − 3x"},
  fix:function(P,set){var x=rnd(P.x,1),L=P.fn==="x³"?1.5:2;set("x",rnd(Math.max(-L,Math.min(L,x)),1));},
  tour:function(P){return P.fn==="x³"?[{to:{x:-1.5},ms:400},{to:{x:0},ms:1800},{to:{x:0},ms:1000},{to:{x:1.5},ms:1800}]
     :[{to:{x:-2},ms:400},{to:{x:-1},ms:1500},{to:{x:-1},ms:900},{to:{x:1},ms:2000},{to:{x:1},ms:900},{to:{x:2},ms:1500}];},
  draw:function(F,P){var x=P.x,cub=P.fn==="x³ − 3x",f,d,ds,tbl,st;
   if(cub){f=function(t){return t*t*t-3*t;};d=function(t){return 3*t*t-3;};ds="3·"+par(x,1)+"² "+MINUS+" 3";
     st=[[-1,2,"local maximum","+ 0 "+MINUS],[1,-2,"local minimum",MINUS+" 0 +"]];
     tbl=vtab([MINUS+"∞","",MINUS+"1","","1","","+∞"],["","+","0",MINUS,"0","+",""],[MINUS+"∞","↗","2","↘",MINUS+"2","↗","+∞"]);
   }else{f=function(t){return t*t*t;};d=function(t){return 3*t*t;};ds="3·"+par(x,1)+"²";
     st=[[0,0,"neither","+ 0 +"]];
     tbl=vtab([MINUS+"∞","","0","","+∞"],["","+","0","+",""],[MINUS+"∞","↗","0","↗","+∞"]);}
   F.path(d,"g-curve2");
   if(cub)F.label(0.7,-3.1,"y = f′(x)","g-lbl",0,0,"start");else F.label(1.05,3.3,"y = f′(x)","g-lbl",6,4,"start");
   bySign(F,f,d,"g-up","g-down");
   st.forEach(function(p){F.dot(p[0],p[1],"g-dot",3.2);});
   var y=f(x),dv=d(x);if(Math.abs(dv)<1e-9)dv=0;
   F.line(x-3,y-3*dv,x+3,y+3*dv,"g-tan");F.dot(x,y,"g-dot2",4.2);
   var head=I("f")+"("+I("x")+") = "+(cub?I("x")+"³ "+MINUS+" 3"+I("x"):I("x")+"³")+", "+I("f")+"′("+I("x")+") = "+(cub?"3"+I("x")+"² "+MINUS+" 3":"3"+I("x")+"²")+"<br>";
   var X=nf(x,1),html,box;
   if(dv===0){var s=null;st.forEach(function(p){if(Math.abs(p[0]-x)<1e-9)s=p;});
     if(s[2]==="neither"){box="f′(0) = 0, signs + 0 +: neither max nor min";
       html=head+I("f")+"′(0) = 0: the tangent is horizontal. But "+I("f")+"′ is positive on both sides (signs + 0 +), so there is <b>neither a maximum nor a minimum</b>: the graph only flattens out.";}
     else{box="f′("+X+") = 0, signs "+s[3]+": "+s[2]+" f("+X+") = "+nf(s[1],0);
       html=head+I("f")+"′("+X+") = 0: the tangent is horizontal. The signs of "+I("f")+"′ are "+s[3]+", so <b>"+s[2]+" "+I("f")+"("+X+") = "+nf(s[1],0)+"</b>.";}
   }else{box="f′("+X+") "+eqs(dv,2)+(dv>0?" > 0: f increases (green)":" < 0: f decreases (orange)");
     html=head+I("f")+"′("+X+") = "+ds+" "+eqs(dv,2)+" "+signWord(dv)+", so <b>"+I("f")+(dv>0?" increases":" decreases")+"</b> here. "+I("f")+"("+X+") "+eqs(y,3)+".";}
   return {box:box,html:html+"<br>Table of variations:"+tbl};}},

 bend:{aria:"interactive graph: where x e to the minus x is convex or concave, and its point of inflexion",frame:{xmin:-0.5,xmax:5,ymin:-0.3,ymax:0.45,xstep:0.5,xlab:1,ystep:0.05,ylab:0.1},
  sliders:[{id:"x",min:-0.2,max:5,step:0.1,value:1,dec:1}],
  fix:function(P,set){set("x",rnd(Math.max(-0.2,Math.min(5,rnd(P.x,1))),1));},
  tour:function(){return [{to:{x:0},ms:500},{to:{x:2},ms:2200},{to:{x:2},ms:1000},{to:{x:5},ms:2200},{to:{x:1},ms:1500}];},
  draw:function(F,P){var x=P.x,f=function(t){return t*Math.exp(-t);},d=function(t){return (1-t)*Math.exp(-t);},d2=function(t){return (t-2)*Math.exp(-t);};
   bySign(F,f,d2,"g-cvx","g-ccv");
   var yi=2*Math.exp(-2);F.dot(2,yi,"g-dot",3.2);
   var y=f(x),s=d(x);F.line(x-6,y-6*s,x+6,y+6*s,"g-tan");F.dot(x,y,"g-dot2",4.2);
   var head=I("f")+"″("+I("x")+") = ("+I("x")+" "+MINUS+" 2)e<sup>"+MINUS+I("x")+"</sup><br>",X=nf(x,1);
   if(Math.abs(x-2)<1e-9){F.label(2,yi,"point of inflexion","g-readA",8,-12,"start");
     return {box:"f″(2) = 0 and f″ changes sign: point of inflexion",
     html:head+I("f")+"″(2) = 0·e<sup>"+MINUS+"2</sup> = 0, and "+I("f")+"″ changes sign here ("+MINUS+" before, + after).<br><b>Point of inflexion (2, 2/e²) ≈ (2, 0.27)</b>: the graph changes from concave to convex, and the tangent crosses the graph."};}
   var v=d2(x);
   return {box:"f″("+X+") "+eqs(v,3)+(v>0?" > 0: convex, tangent below the graph":" < 0: concave, tangent above the graph"),
     html:head+I("f")+"″("+X+") = ("+X+" "+MINUS+" 2)e<sup>"+(x<0?nf(-x,1):x===0?"0":MINUS+X)+"</sup> "+eqs(v,3)+" "+signWord(v)+": <b>"+(v>0?"convex":"concave")+"</b> here (bends "+(v>0?"upwards ∪":"downwards ∩")+").<br>The tangent lies "+(v>0?"below":"above")+" the graph."};}},

 study:{aria:"interactive graph: the study of x squared ln x, step by step",frame:{xmin:-0.1,xmax:1.6,ymin:-0.4,ymax:1,xstep:0.1,xlab:0.5,ystep:0.1,ylab:0.2},
  sliders:[{id:"s",label:"step",min:1,max:7,step:1,value:1,dec:0}],
  fix:function(P,set){set("s",Math.max(1,Math.min(7,Math.round(P.s))));},
  tour:function(){var k=[{to:{s:1},ms:300}];for(var i=2;i<=7;i++){k.push({to:{s:i},ms:500});k.push({to:{s:i},ms:1300});}return k;},
  draw:function(F,P){var s=P.s,f=function(t){return t*t*Math.log(t);},xm=Math.exp(-0.5),ym=-0.5/Math.E,xi=Math.exp(-1.5),yi=f(xi);
   var e=function(p){return "e<sup>"+p+"</sup>";};
   if(s<3)F.line(0,0,1.6,0,"g-okbar");
   else{F.line(0,0,xm,0,"g-nobar");F.line(xm,0,1.6,0,"g-okbar");F.line(xm,-0.4,xm,1,"g-dash");
     F.label(xm/2,0,"f ↘","g-readW",0,-8,"middle");F.label(1.38,0,"f ↗","g-readG",0,-8,"middle");}
   F.dot(0,0,"g-open",4);
   if(s>=2){F.label(0,0,"limit 0","g-lbl",6,-8,"start");F.label(1.52,0.88,"↑ +∞","g-readA",0,0,"end");}
   if(s>=4){F.dot(xm,ym,"g-dot",3.6);F.label(xm,ym,"local min","g-read",0,15,"middle");}
   if(s>=5){F.dot(1,0,"g-dot2",3.6);F.label(1,0,"(1, 0)","g-readB",6,14,"start");}
   if(s>=6){F.dot(xi,yi,"g-dot",3.6);F.label(xi,yi,"inflexion","g-read",-5,16,"end");}
   if(s>=7)F.path(f,"g-curve",0.0005,1.6);
   var tb=vtab(["0","",e(MINUS+"1/2"),"","+∞"],["‖",MINUS,"0","+",""],["0","↘",MINUS+"1/(2e)","↗","+∞"]);
   var R=[null,
    ["Step 1: domain ]0, +∞[ because ln x needs x > 0","<b>Step 1: the domain.</b> ln "+I("x")+" is only defined for "+I("x")+" &gt; 0, so the domain is ]0, +∞[. The open dot at 0 shows that 0 is not in the domain."],
    ["Step 2: limit 0 at 0⁺, +∞ at +∞: no asymptote","<b>Step 2: the limits.</b> "+I("x")+"² ln "+I("x")+" → 0 as "+I("x")+" → 0⁺ (compared growth), and → +∞ as "+I("x")+" → +∞. Neither limit gives an asymptote."],
    ["Step 3: f′(x) = x(2 ln x + 1): − then +","<b>Step 3: the sign of "+I("f")+"′.</b> "+I("f")+"′("+I("x")+") = 2"+I("x")+" ln "+I("x")+" + "+I("x")+" = "+I("x")+"(2 ln "+I("x")+" + 1). Since "+I("x")+" &gt; 0, it has the sign of 2 ln "+I("x")+" + 1, which is 0 at "+I("x")+" = "+e(MINUS+"1/2")+" ≈ 0.61: negative before ("+I("f")+" decreases), positive after ("+I("f")+" increases)."],
    ["Step 4: local minimum −1/(2e) ≈ −0.18 at x ≈ 0.61","<b>Step 4: the local minimum.</b> "+I("f")+"("+e(MINUS+"1/2")+") = "+e(MINUS+"1")+"·("+MINUS+"1/2) = "+MINUS+"1/(2e) ≈ "+MINUS+"0.18. It is also the smallest value of "+I("f")+"."],
    ["Step 5: x-intercept x = 1; f < 0 on ]0, 1[, f > 0 after","<b>Step 5: the "+I("x")+"-intercepts.</b> "+I("x")+"² ln "+I("x")+" = 0 gives ln "+I("x")+" = 0 (as "+I("x")+" ≠ 0), so "+I("x")+" = 1. "+I("f")+" is negative on ]0, 1[ and positive on ]1, +∞[."],
    ["Step 6: f″(x) = 2 ln x + 3 = 0 at x ≈ 0.22: inflexion","<b>Step 6: the point of inflexion.</b> "+I("f")+"″("+I("x")+") = 2 ln "+I("x")+" + 3 changes sign at "+I("x")+" = "+e(MINUS+"3/2")+" ≈ 0.22: concave before, convex after. The point of inflexion is about (0.22, "+MINUS+"0.07)."],
    ["Step 7: sketch the graph through the features","<b>Step 7: the graph.</b> It starts near the open dot (0, 0), goes down to the local minimum, crosses the "+I("x")+"-axis at 1 and rises to +∞."]];
   var r=R[s];return {box:r[0],html:r[1]+(s>=3?"<br>Table of variations:"+tb:"")};}},

 count:{aria:"interactive graph: the number of solutions of x ln x = k",frame:{xmin:-0.2,xmax:3.5,ymin:-0.6,ymax:2.2,xstep:0.25,xlab:1,ystep:0.2,ylab:0.5},
  sliders:[{id:"k",min:-0.6,max:2,step:0.05,value:-0.2,dec:2}],
  fix:function(P,set){var k=rnd(snap(P.k,0.05),2);k=Math.max(-0.6,Math.min(2,k));if(Math.abs(k+E1)<0.026)k=-E1;set("k",k);},
  tour:function(){return [{to:{k:-0.6},ms:500},{to:{k:-E1},ms:1500},{to:{k:-E1},ms:1000},{to:{k:-0.2},ms:1200},{to:{k:-0.2},ms:800},{to:{k:0},ms:1200},{to:{k:0},ms:1000},{to:{k:1.5},ms:1600},{to:{k:-0.2},ms:1600}];},
  draw:function(F,P){var k=P.k,isE=Math.abs(k+E1)<1e-9,f=function(t){return t*Math.log(t);},g=function(t){return f(t)-k;};
   F.path(f,"g-curve",0.0005,3.5);F.dot(0,0,"g-open",3.6);
   F.line(-0.2,k,3.5,k,"g-sec");
   F.dot(E1,-E1,"g-dot",3.2);F.label(E1,-E1,"local min −1/e","g-read",4,15,"start");
   var sols=[];
   if(isE)sols=[E1];
   else{if(k>-E1&&k<0)sols.push(bisect(g,1e-12,E1));if(k>-E1)sols.push(bisect(g,E1,60));}
   sols.forEach(function(r){F.dot(r,k,"g-dot2",4);});
   var n=sols.length,K=isE?MINUS+"1/e":nf(k,2),word=n===0?"no solution":n===1?"one solution":"two solutions";
   var list=sols.map(function(r){return I("x")+(isE?" = 1/e ≈ 0.37":k===0?" = 1":" ≈ "+nf(r,r<0.1?3:2));}).join(" and ");
   var why,row;
   if(isE){why=I("k")+" = "+MINUS+"1/e is the local minimum: the line touches the graph at "+I("x")+" = 1/e.";row=1;}
   else if(k<-E1){why=nf(k,2)+" is below the local minimum "+MINUS+"1/e ≈ "+MINUS+"0.37: the line misses the graph.";row=0;}
   else if(k<0){why=MINUS+"1/e &lt; "+nf(k,2)+" &lt; 0: "+I("k")+" is between the end values of both parts, so each part gives one solution.";row=2;}
   else if(k===0){why=I("k")+" = 0: the left part tends to 0 at 0⁺ but never reaches it (open dot), so only the right part gives a solution.";row=3;}
   else{why=nf(k,2)+" &gt; 0: the left part only takes values below 0, so only the right part gives a solution.";row=3;}
   var hd=["<i>k</i> &lt; "+MINUS+"1/e","<i>k</i> = "+MINUS+"1/e",MINUS+"1/e &lt; <i>k</i> &lt; 0","<i>k</i> ≥ 0"],cnt=["0","1","2","1"],r1="<tr><th>"+I("k")+"</th>",r2="<tr><th>solutions</th>";
   for(var i=0;i<4;i++){r1+="<td>"+(i===row?"<b>"+hd[i]+"</b>":hd[i])+"</td>";r2+="<td>"+(i===row?"<b>"+cnt[i]+"</b>":cnt[i])+"</td>";}
   return {box:"k = "+(isE?"−1/e ≈ −0.37":nf(k,2))+": "+word,
     html:I("x")+" ln "+I("x")+" decreases from 0 (not reached) to "+MINUS+"1/e on ]0, 1/e], then increases to +∞.<br>"+why+"<br>So "+I("x")+" ln "+I("x")+" = "+K+" has <b>"+word+"</b>"+(n?": "+list:"")+".<table class='data mini'>"+r1+"</tr>"+r2+"</tr></table>"};}}
};

var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_f7" */
  var mark='[data-s67="s7_m5_f7"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
