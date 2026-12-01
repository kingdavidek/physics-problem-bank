/* s7_m3_f4: the graphs of S7_M3_F4, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
var EXPLORERS={
 transform:{aria:"interactive graph of y = k e^(a(x+b)) or y = k ln(a(x+b))",frame:{xmin:-6,xmax:6,ymin:-6,ymax:8,xlab:1,ylab:2},
  sliders:[{id:"k",min:-3,max:3,step:.5,value:2,dec:1},{id:"a",min:-2,max:2,step:.25,value:.5,dec:2},{id:"b",min:-4,max:4,step:.5,value:1,dec:1}],
  choice:{id:"f",label:"function",options:["eˣ","ln x"],value:"eˣ"},
  fix:function(P,set){set("k",Math.round(P.k*2)/2);set("a",Math.round(P.a*4)/4);set("b",Math.round(P.b*2)/2);},
  tour:function(){return [{to:{k:1,a:1,b:0}},{to:{a:.5}},{to:{b:1}},{to:{k:2}},{to:{a:-.5},ms:1800},{to:{k:-1},ms:1800},{to:{k:2,a:.5,b:1}}];},
  draw:function(F,P){var k=P.k,a=P.a,b=P.b,isE=P.f==="eˣ",o=F.o;
   if(isE)F.path(function(x){return Math.exp(x);},"g-curve2");else F.path(function(x){return Math.log(x);},"g-curve2",0.001,o.xmax);
   var eq=eqHTML(k,a,b,isE),segs=eqSegs(k,a,b,isE);
   if(a===0){
     if(isE){F.line(o.xmin,k,o.xmax,k,"g-curve");boxSet(F,segs.concat([{t:"\u00a0\u00a0\u00a0a = 0: y = "+num(k,1)}]));
       return {html:"<b>"+I("y")+" = "+num(k,1)+"</b><br>"+I("a")+" = 0: the exponent is always 0, so "+I("y")+" = "+I("k")+"·e⁰ = "+num(k,1)+". The graph is a horizontal line, not a growth or decay model. Choose "+I("a")+" ≠ 0."};}
     boxSet(F,[{t:"a = 0: ln 0 is not defined"}]);
     return {html:I("a")+" = 0: the bracket "+I("a")+"("+I("x")+" + "+I("b")+") is always 0, and ln 0 is not defined. There is no graph: choose "+I("a")+" ≠ 0."};}
   var lo=o.xmin,hi=o.xmax,dom;
   if(isE)dom="ℝ";else if(a>0){lo=-b+0.001;dom="]"+num(-b,1)+", +∞[";}else{hi=-b-0.001;dom="]"+MINUS+"∞, "+num(-b,1)+"[";}
   if(!isE){var xs=F.sx(Math.max(o.xmin,Math.min(o.xmax,-b))),sh=a>0?[F.L,xs]:[xs,F.R];if(sh[1]-sh[0]>0.5)el("rect",{"class":"g-planeK",x:sh[0],y:F.T,width:sh[1]-sh[0],height:F.B-F.T},F.dyn);
     F.line(-b,o.ymin,-b,o.ymax,"g-dash");}
   var f=isE?function(x){return k*Math.exp(a*(x+b));}:function(x){return k*Math.log(a*(x+b));};
   var steps=[],ia=1/Math.abs(a);
   if(Math.abs(a)!==1)steps.push(I("a")+" = "+num(a,2)+": horizontal stretch by 1/"+num(Math.abs(a),2)+" "+eqa(ia,2)+num(ia,2)+(a<0?", and a reflection in the "+I("y")+"-axis":""));
   else if(a<0)steps.push(I("a")+" = "+MINUS+"1: a reflection in the "+I("y")+"-axis");
   if(b!==0)steps.push(I("b")+" = "+num(b,1)+": shift "+num(Math.abs(b),1)+" to the "+(b>0?"left":"right"));
   if(k===0)steps.push(I("k")+" = 0: every value becomes 0");
   else if(Math.abs(k)!==1)steps.push(I("k")+" = "+num(k,1)+": vertical stretch by "+num(Math.abs(k),1)+(k<0?", and a reflection in the "+I("x")+"-axis":""));
   else if(k<0)steps.push(I("k")+" = "+MINUS+"1: a reflection in the "+I("x")+"-axis");
   var start=isE?"e<sup>"+I("x")+"</sup>":"ln "+I("x");
   var how=steps.length?"From "+start+": "+steps.join("; ")+".":"This is "+start+" itself.";
   if(k===0){F.line(lo,0,hi,0,"g-curve");boxSet(F,[{t:"k = 0: y = 0, a flat line"}]);
     return {html:"<b>"+eq+"</b><br>"+how+"<br>The graph is the flat line "+I("y")+" = 0 (domain "+dom+"): not a model."};}
   F.path(f,"g-curve",lo,hi);
   var px,py,pt;
   if(isE){px=-b;py=k;}else{px=-b+1/a;py=0;}
   var exact=Math.abs(px*100-Math.round(px*100))<1e-9,pS="("+num(px,2)+", "+num(py,1)+")";
   var vis=F.dot(px,py,"g-dot2",4.2);if(vis)F.label(px,py,pS,"g-readB",6,py>6?14:-7);
   var off=vis?"":" (off the graph)";
   var dir=k*a>0?"increasing":"decreasing";
   var html="<b>"+eq+"</b><br>"+how+"<br>";
   if(isE){html+="Domain ℝ. The graph passes through <b>"+pS+"</b>"+off+", where the exponent is 0. Horizontal asymptote "+I("y")+" = 0. The function is "+dir+".";boxSet(F,segs.concat([{t:"\u00a0\u00a0\u00a0point "+pS}]));}
   else{html+="The bracket must be positive: domain <b>"+dom+"</b>, vertical asymptote "+I("x")+" = "+num(-b,1)+". It crosses the "+I("x")+"-axis at <b>"+(exact?"":"about ")+pS+"</b>"+off+", where the bracket equals 1. The function is "+dir+".";boxSet(F,segs.concat([{t:"\u00a0\u00a0\u00a0domain "+dom}]));}
   return {html:html};}},

 growth:{aria:"interactive graph of y = K e^(a t)",frame:{xmin:0,xmax:12,ymin:0,ymax:220,xstep:1,ystep:25,xlab:2,ylab:50,xname:"t",yname:"y"},
  sliders:[{id:"K",min:10,max:200,step:10,value:80,dec:0},{id:"a",min:-.5,max:.5,step:.01,value:-.25,dec:2},{id:"t",min:0,max:12,step:.1,value:4,dec:1}],
  fix:function(P,set){set("K",Math.round(P.K/10)*10);set("a",Math.round(P.a*100)/100);set("t",Math.round(P.t*10)/10);},
  tour:function(){return [{to:{t:0},ms:900},{to:{t:12},ms:3200},{to:{a:.15},ms:1600},{to:{t:0},ms:1400},{to:{t:12},ms:3200},{to:{K:80,a:-.25,t:4},ms:1600}];},
  draw:function(F,P){var K=P.K,a=P.a,t=P.t,f=function(x){return K*Math.exp(a*x);},y=f(t);
   var aS=num(a,2),eqH=I("y")+" = "+K+"e<sup>"+aS+I("t")+"</sup>";
   if(a===0){F.line(0,K,12,K,"g-curve");F.dot(t,K,"g-dot",4);boxSet(F,[{t:"a = 0: y = "+K+", constant"}]);
     return {html:"<b>"+I("y")+" = "+K+"</b> (because e⁰ = 1)<br>"+I("a")+" = 0: the quantity stays at "+K+". There is no growth or decay, so no doubling time and no half-life."};}
   F.path(f,"g-curve");
   var T=Math.log(2)/Math.abs(a),g=a>0;
   for(var n=1;n<=4;n++){var xn=n*T,yn=K*Math.pow(2,g?n:-n);if(xn<=12&&yn<=220){F.dot(xn,yn,"g-dot2",3.4);F.label(xn,yn,n===1?"T":n+"T","g-readB",4,g?-6:-6);}}
   if(y<=220){F.line(t,0,t,y,"g-dash");F.line(0,y,t,y,"g-dash");F.dot(t,y,"g-dot",4);}
   var A=Math.exp(a),pc=(A-1)*100;
   var val=t===0?I("y")+" = "+K+"·e⁰ = <b>"+K+"</b> (the starting value)":I("y")+" = "+K+"·e<sup>"+aS+"·"+num(t,1)+"</sup> "+eqa(y,1)+"<b>"+gr(y,1)+"</b>"+(y>220?" (off the graph)":"");
   var nm=g?"Doubling time":"Half-life",Ts=(g?"ln 2 / ":"ln 2 / ")+num(Math.abs(a),2)+" ≈ "+T.toPrecision(3)+(T>12?" (off the graph)":"");
   boxSet(F,[{t:"y = "+K+"e"},{t:aS.replace("-",MINUS)+"t",sup:true},{t:"\u00a0\u00a0\u00a0"+(g?"doubling time":"half-life")+" ≈ "+T.toPrecision(3)}]);
   return {html:"<b>"+eqH+"</b>: "+(g?"growth":"decay")+" (because "+I("a")+(g?" &gt; 0":" &lt; 0")+")<br>At "+I("t")+" = "+num(t,1)+": "+val+".<br>Growth factor "+I("A")+" = e<sup>"+aS+"</sup> ≈ "+num(A,3)+": "+(pc>=0?"+":MINUS)+Math.abs(pc).toFixed(1)+" % per unit of time.<br>"+nm+" "+Ts+"."};}},

 percent:{aria:"interactive graph of y = C times A to the power t",frame:{xmin:0,xmax:15,ymin:0,ymax:6000,xstep:1,ystep:500,xlab:3,ylab:1000,xname:"t",yname:"y (€)"},
  sliders:[{id:"C",min:500,max:4000,step:100,value:2000,dec:0},{id:"r",label:"<i>r</i> (%)",min:1,max:25,step:1,value:6,dec:0},{id:"t",min:0,max:15,step:1,value:6,dec:0}],
  choice:{id:"m",label:"model",options:["growth","depreciation"],value:"growth"},
  fix:function(P,set){set("C",Math.round(P.C/100)*100);set("r",Math.round(P.r));set("t",Math.round(P.t));},
  tour:function(){return [{to:{t:0},ms:900},{to:{t:15},ms:3200},{to:{r:12},ms:1400},{to:{C:2000,r:6,t:6},ms:1600}];},
  draw:function(F,P){var C=P.C,r=P.r/100,t=P.t,g=P.m==="growth",A=g?1+r:1-r,As=num(A,2),f=function(x){return C*Math.pow(A,x);};
   F.path(f,"g-curve2");
   for(var n=0;n<=15;n++){var v=f(n);if(v<=6000)F.dot(n,v,"g-dot",2.4);}
   var y=f(t);if(y<=6000){F.line(t,0,t,y,"g-dash");F.dot(t,y,"g-dot2",4.4);}
   var a=Math.log(A);
   var val=t===0?"the starting value <b>"+gr(C,2)+" €</b>":C+"·"+As+"<sup>"+t+"</sup> "+eqa(y,2)+"<b>"+gr(y,2)+" €</b>"+(y>6000?" (off the graph)":"");
   boxSet(F,[{t:"y = "+C+"·"+As},{t:"t",sup:true},{t:"\u00a0\u00a0\u00a0t = "+t+": "+gr(y,2)+" €"}]);
   return {html:"<b>"+I("y")+" = "+C+"·"+As+"<sup>"+I("t")+"</sup></b>: "+(g?"growth":"loss")+" of "+P.r+" % a year, so "+I("A")+" = 1 "+(g?"+":MINUS)+" "+num(r,2)+" = "+As+".<br>After "+t+" year"+(t===1?"":"s")+": "+val+".<br>In the form "+I("C")+"·e<sup>"+I("at")+"</sup>: "+I("a")+" = ln "+As+" ≈ "+gr(a,4)+", so "+I("y")+" ≈ "+C+"e<sup>"+gr(a,4)+I("t")+"</sup>."};}},

 intersect:{aria:"interactive graph: where y = K e^(a x) meets the line y = c",frame:{xmin:0,xmax:20,ymin:0,ymax:1000,xstep:1,ystep:100,xlab:2,ylab:200},
  sliders:[{id:"K",min:10,max:500,step:10,value:100,dec:0},{id:"a",min:-.5,max:.5,step:.01,value:.15,dec:2},{id:"c",label:"level <i>c</i>",min:0,max:1000,step:10,value:500,dec:0}],
  fix:function(P,set){set("K",Math.round(P.K/10)*10);set("a",Math.round(P.a*100)/100);set("c",Math.round(P.c/10)*10);},
  tour:function(){return [{to:{c:200},ms:1400},{to:{c:900},ms:2200},{to:{a:-.2,K:500,c:100},ms:2000},{to:{K:100,a:.15,c:500},ms:1800}];},
  draw:function(F,P){var K=P.K,a=P.a,c=P.c,aS=num(a,2);
   F.line(0,c,20,c,"g-sec");
   var eqH=I("y")+" = "+K+(a===0?"":"e<sup>"+aS+I("x")+"</sup>");
   F.path(function(x){return K*Math.exp(a*x);},"g-curve");
   var lead="Graphing <b>"+eqH+"</b> and <b>"+I("y")+" = "+c+"</b>";
   function bx(t){boxSet(F,[{t:"y = "+K+(a===0?"":"e")},{t:a===0?"":aS.replace("-",MINUS)+"x",sup:true},{t:" and y = "+c+": "+t}]);}
   if(c===0){bx("never meet");return {html:lead+": the model is always positive, so it never reaches 0. No intersection."};}
   if(a===0){if(c===K){bx("equal everywhere");return {html:lead+": "+I("a")+" = 0, so "+I("y")+" = "+K+" is constant and equal to "+I("c")+" for every "+I("x")+"."};}
     bx("never meet");return {html:lead+": "+I("a")+" = 0, so "+I("y")+" = "+K+" is constant. It never reaches "+c+": no intersection."};}
   var x=Math.log(c/K)/a;
   if(c===K){F.dot(0,c,"g-dot2",4.4);bx("x = 0");return {html:lead+": they meet at "+I("x")+" = 0. The starting value is already "+c+"."};}
   if(x<0){bx("only for x < 0");return {html:lead+": at "+I("x")+" = 0 the model is already "+(K>c?"above":"below")+" "+c+" and moves away from it, so they never meet after the start (the solution "+I("x")+" ≈ "+num(x,2)+" is negative)."};}
   var vis=F.dot(x,c,"g-dot2",4.4);if(vis){F.line(x,0,x,c,"g-dash");F.label(x,c,"x ≈ "+num(x,2),"g-readB",6,c>850?16:-7);}
   var up=Math.ceil(x-1e-9);
   bx("x ≈ "+num(x,2));
   return {html:lead+", intersect gives <b>"+I("x")+" ≈ "+num(x,2)+"</b>"+(vis?"":" (off the graph)")+".<br>The model "+(a>0?"rises above":"falls below")+" "+c+" after "+I("x")+" ≈ "+num(x,2)+": rounded up to a whole number, after <b>"+up+"</b>.<br>Check: e<sup>"+aS+I("x")+"</sup> = "+c+"/"+K+", so "+I("x")+" = ln("+c+"/"+K+") / "+(a<0?"("+aS+")":aS)+" ≈ "+num(x,2)+"."};}}
};
/* helpers for this lesson's explorers */
function gr(v,d){if(!isFinite(v))return "?";var s=Math.abs(v).toFixed(d),p=s.split(".");if(p[0].length>4)p[0]=p[0].replace(/\B(?=(\d{3})+(?!\d))/g," ");var r=p.join(".");if(v<0&&+s!==0)r=MINUS+r;return r;}
function eqa(v,d){var m=Math.pow(10,d);return Math.abs(v*m-Math.round(v*m))<1e-9?"= ":"≈ ";}
function kS(k){return k===1?"":k===-1?MINUS:num(k,1);}
function innerS(a,b,ital){var X=ital?I("x"):"x",br=b===0?X:"("+X+(b>0?" + ":" "+MINUS+" ")+num(Math.abs(b),1)+")";
  if(a===1)return b===0?X:br.slice(1,-1);if(a===-1)return MINUS+br;return num(a,2)+br;}
function eqHTML(k,a,b,isE){var y=I("y")+" = ";if(k===0)return y+"0";if(isE)return y+kS(k)+"e<sup>"+innerS(a,b,true)+"</sup>";
  if(a===1&&b===0)return y+kS(k)+(k===1||k===-1?"":" ")+"ln "+I("x");return y+kS(k)+(k===1||k===-1?"":" ")+"ln("+innerS(a,b,true)+")";}
function eqSegs(k,a,b,isE){if(k===0)return [{t:"y = 0"}];if(isE)return [{t:"y = "+kS(k)+"e"},{t:innerS(a,b,false),sup:true}];
  var sp=(k===1||k===-1)?"":" ";return [{t:"y = "+kS(k)+sp+(a===1&&b===0?"ln x":"ln("+innerS(a,b,false)+")")}];}
function boxSet(F,segs){var B=F.boxText;if(!B)return;B.textContent="";var up=false;
  segs.forEach(function(s){if(!s.t)return;var at={};if(s.sup&&!up){at.dy="-4";at["font-size"]="8.5px";up=true;}else if(!s.sup&&up){at.dy="4";up=false;}else if(s.sup){at["font-size"]="8.5px";}el("tspan",at,B,s.t);});}

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m3_f4" */
  var mark='[data-s67="s7_m3_f4"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
