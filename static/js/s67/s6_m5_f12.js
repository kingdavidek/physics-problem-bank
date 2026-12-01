/* s6_m5_f12: the graphs of S6_M5_F12, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- F12 helpers ---------- */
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
var EXPLORERS={
 /* Key idea 1: y = a^x and the base e */
 expbase:{aria:"interactive graph of y = a to the power x with its tangent at (0, 1)",frame:{xmin:-3,xmax:3,ymin:-1,ymax:7,xlab:1,ylab:1},
  sliders:[{id:"a",label:"base <i>a</i>",min:.2,max:4,step:.1,value:2,dec:2}],
  fix:function(P,set){var a=Math.round(P.a*10)/10;if(a<.2)a=.2;if(a>4)a=4;if(Math.abs(a-2.7)<1e-9)a=EE;set("a",a);},
  tour:function(){return [{to:{a:2},ms:400},{to:{a:.5}},{to:{a:1}},{to:{a:2.6},ms:1600},{to:{a:2.7},ms:600},{to:{a:2.7},ms:1400},{to:{a:3.5}},{to:{a:2}}];},
  draw:function(F,P){var a=P.a,isE=a===EE,one=Math.abs(a-1)<1e-9,s=Math.log(a);
   F.path(function(x){return x+1;},"g-dash");
   F.path(function(x){return Math.pow(a,x);},"g-curve");
   if(!one)F.path(function(x){return 1+s*x;},"g-tan");
   F.dot(0,1,"g-dot",4);F.label(0,1,"(0, 1)","g-read",6,14);
   F.label(-2.9,6.3,"dashed: y = x + 1","g-lbl",0,0);
   var as=isE?"e":num(a,1),eq=I("y")+" = "+pw(as,I("x"));
   var asy=" The graph passes through (0, 1) and stays above the "+I("x")+"-axis; the "+I("x")+"-axis is a horizontal asymptote.";
   if(one)return {box:"a = 1: y = 1ˣ = 1, a horizontal line",
     html:"<b>"+I("a")+" = 1:</b> "+eq+" = 1 for every "+I("x")+": a horizontal line, neither increasing nor decreasing. That is why the base is never 1."};
   if(isE)return {box:"a = e ≈ 2.718: slope at (0, 1) is exactly 1",
     html:"<b>"+eq+"</b> with "+I("a")+" = e ≈ 2.718: always increasing.<br><b class='okc'>The tangent at (0, 1) is the dashed line "+I("y")+" = "+I("x")+" + 1: its slope is exactly 1.</b> Only the base e does this."+asy};
   var dir=a>1?"always increasing (<i>a</i> is more than 1)":"always decreasing (<i>a</i> is between 0 and 1)";
   var cmp=s<0?"negative, because the graph goes down":Math.abs(s-1)<.06?"close to 1, but not 1: only "+I("a")+" = e gives exactly 1":(s<1?"less than 1":"more than 1");
   return {box:"y = "+as+"ˣ: slope of the tangent at (0, 1) ≈ "+fx(s,3),
    html:"<b>"+eq+"</b>: "+dir+".<br>Slope of the tangent at (0, 1) ≈ <b>"+fx(s,3)+"</b>, "+cmp+". (This slope is ln "+I("a")+", Key idea 4.)"+asy};}},

 /* Key idea 2: e^x and ln x (or 2^x and log2 x) are mirror images in y = x */
 mirror:{aria:"interactive graph: a point on y = e to the x and its mirror point on y = ln x",frame:{xmin:-3,xmax:6,ymin:-2.5,ymax:4.5,xlab:1,ylab:1},
  choice:{id:"b",label:"base",options:["base e","base 2"],value:"base e"},
  sliders:[{id:"p",label:"<i>x</i> of P",min:-2,max:1.4,step:.1,value:.5,dec:1}],
  fix:function(P,set){set("p",r1(P.p));},
  tour:function(){return [{to:{p:.5},ms:400},{to:{p:0}},{to:{p:0},ms:1200},{to:{p:1}},{to:{p:1},ms:1200},{to:{p:-1.5},ms:2000},{to:{p:.5}}];},
  draw:function(F,P){var two=P.b==="base 2",a=two?2:EE,p=P.p,y=Math.pow(a,p),B=two?"2":"e",L=two?"log₂":"ln";
   F.path(function(x){return x;},"g-dash");
   F.path(function(x){return Math.pow(a,x);},"g-curve");
   F.path(function(x){return Math.log(x)/Math.log(a);},"g-sec",.005,6);
   F.label(1.2,two?2.9:4.1,"y = "+B+"ˣ","g-readA",0,0,"end");F.label(5.9,Math.log(5.9)/Math.log(a),"y = "+L+" x","g-readB",0,-8,"end");F.label(4.3,4.3,"y = x","g-lbl",4,4);
   F.line(p,y,y,p,"g-cursor");F.dot(p,y,"g-dot",4);F.dot(y,p,"g-dot2",4);
   var ps=num(p,1),ys=isEx(y,2)?nm(y,2):fx(y,2),yeq=eqs(y,2);
   F.label(p,y,"P","g-readA",-6,-6,"end");F.label(y,p,"P′","g-readB",6,12);
   var key="",box;
   if(p===0){key="<br><b class='okc'>Key pair: (0, 1) on "+I("y")+" = "+pw(B,I("x"))+" and (1, 0) on "+I("y")+" = "+L+" "+I("x")+".</b> So "+L+" 1 = 0, because "+pw(B,"0")+" = 1.";box="(0, 1) ↔ (1, 0):  "+L+" 1 = 0";}
   else if(p===1){key="<br><b class='okc'>Key pair: (1, "+B+") on "+I("y")+" = "+pw(B,I("x"))+" and ("+B+", 1) on "+I("y")+" = "+L+" "+I("x")+".</b> So "+L+" "+B+" = 1"+(two?"":" (e ≈ 2.72)")+".";box="(1, "+B+") ↔ ("+B+", 1):  "+L+" "+B+" = 1";}
   else box="P("+ps+", "+ys+") ↔ P′("+ys+", "+ps+")";
   var pt="P("+ps+", "+ys+") is on "+I("y")+" = "+pw(B,I("x"))+", because "+pw(B,ps)+" "+yeq+".";
   var mir="Swap the coordinates: P′("+ys+", "+ps+") is on "+I("y")+" = "+L+" "+I("x")+", because "+L+"("+pw(B,ps)+") = "+ps+".";
   var sg=p<0?"<br>P′ has "+I("x")+" between 0 and 1, so its "+I("y")+" is negative: "+L+" "+I("x")+" &lt; 0 for 0 &lt; "+I("x")+" &lt; 1.":p>0?"<br>P′ has "+I("x")+" more than 1, so "+L+" "+I("x")+" &gt; 0 there.":"";
   var off=(y>4.5)?" (P is above the graph window.)":"";
   return {box:box,html:pt+off+"<br>"+mir+key+sg+"<br>"+L+" "+I("x")+" exists only for "+I("x")+" &gt; 0: the "+I("y")+"-axis is a vertical asymptote."};}},

 /* Key idea 3: solving a^x = b */
 solveab:{aria:"interactive graph: the curve y = a to the x meets the line y = b at x = ln b / ln a",frame:{xmin:-5,xmax:5,ymin:-2,ymax:10,xlab:1,ylab:2},
  sliders:[{id:"a",label:"base <i>a</i>",min:.5,max:3,step:.5,value:2,dec:1},{id:"b",label:"<i>b</i>",min:-2,max:10,step:.5,value:6,dec:1}],
  fix:function(P,set){set("a",Math.min(3,Math.max(.5,snap(P.a,.5))));set("b",Math.min(10,Math.max(-2,snap(P.b,.5))));},
  tour:function(){return [{to:{a:2,b:6},ms:400},{to:{b:8}},{to:{b:1}},{to:{b:1},ms:900},{to:{b:-1}},{to:{b:4}},{to:{a:.5},ms:1600},{to:{a:2,b:6}}];},
  draw:function(F,P){var a=P.a,b=P.b,as=num(a,1),bs=num(b,1);
   F.path(function(x){return Math.pow(a,x);},"g-curve");F.line(-5,b,5,b,"g-sec");
   F.label(-4.9,b,"y = "+bs,"g-readB",0,b>8?14:-5);
   var eq=pw(as,I("x"))+" = "+bs;
   if(a===1)return {box:"a = 1: 1ˣ = 1 for every x",
     html:"<b>"+I("a")+" = 1:</b> "+pw("1",I("x"))+" = 1 for every "+I("x")+", so "+eq+" "+(b===1?"is true for every "+I("x"):"has no solution")+". That is why the base is never 1."};
   if(b<=0)return {box:as+"ˣ = "+bs+": no solution",
     html:"<b>"+eq+"</b><br><b class='noc'>No solution:</b> "+pw(as,I("x"))+" is always positive, so it is never equal to "+bs+". (ln "+bs+" does not exist.)"};
   if(b===1){F.dot(0,1,"g-dot",4);F.label(0,1,"x = 0","g-readA",6,14);
     return {box:as+"ˣ = 1:  x = 0",html:"<b>"+eq+"</b><br>"+pw(as,"0")+" = 1, so <b>"+I("x")+" = 0</b>. (ln 1 = 0, so ln 1 / ln "+as+" = 0.)"};}
   var x=Math.log(b)/Math.log(a),xs=eqs(x,3);
   F.line(x,0,x,b,"g-cursor");F.dot(x,b,"g-dot",4);F.dot(x,0,"g-dot2",3.4);F.label(x,0,"x ≈ "+fx(x,2),"g-readA",4,-6,"start");
   var neg=a<1?"<br>Here ln "+as+" is negative, so "+I("x")+" has the opposite sign to ln "+bs+".":"";
   var chk=isEx(x,3)?" Check: "+pw(as,num(x,3))+" = "+bs+".":"";
   var off=(x<-5||x>5)?" (The meeting point is outside the graph window.)":"";
   return {box:as+"ˣ = "+bs+":  x = ln "+bs+" / ln "+as+" "+xs,
    html:"<b>"+eq+"</b><br>Take ln of both sides: "+I("x")+" ln "+as+" = ln "+bs+", so <b>"+I("x")+" = ln "+bs+" / ln "+as+" "+xs+"</b> (this is log<sub>"+as+"</sub> "+bs+")."+chk+neg+off};}},

 /* Key idea 4: slope of e^x and of ln x */
 tangent:{aria:"interactive graph: the tangent to y = e to the x, or to y = ln x, at a point",frame:{xmin:-3,xmax:4,ymin:-3,ymax:8,xlab:1,ylab:1},
  choice:{id:"f",label:"function",options:["y = eˣ","y = ln x"],value:"y = eˣ"},
  sliders:[{id:"x",label:"<i>x</i>",min:-1.5,max:2,step:.1,value:1,dec:1}],
  fix:function(P,set){set("x",r1(P.x));},
  tour:function(){return [{to:{x:1},ms:400},{to:{x:0}},{to:{x:0},ms:1000},{to:{x:2},ms:2000},{to:{x:-1.5},ms:2400},{to:{x:1}}];},
  draw:function(F,P){var x0=P.x,xs=num(x0,1);
   if(P.f==="y = eˣ"){var y0=Math.exp(x0),ys=eqs(y0,2);
    F.path(Math.exp,"g-curve");
    F.path(function(x){return y0*(x-x0+1);},"g-tan");
    F.line(x0,0,x0,y0,"g-cursor");F.line(x0-1,0,x0,0,"g-run");
    F.dot(x0,y0,"g-dot",4);F.dot(x0-1,0,"g-dot2",3.6);
    F.label(x0-.5,0,"1 unit","g-readB",0,14,"middle");F.label(x0,y0/2,"height","g-read",5,4);
    F.label(-2.9,7.2,"y = eˣ","g-readA",0,0);
    var hv=x0===0?"1":"≈ "+fx(y0,2),pe=pw("e",xs);
    return {box:"x = "+xs+":  height "+hv+",  slope "+hv,
     html:"At "+I("x")+" = "+xs+": height "+pe+" "+ys+", and slope (e<sup>"+I("x")+"</sup>)′ = "+pe+" "+ys+": <b>the same</b>.<br>The tangent meets the "+I("x")+"-axis at "+I("x")+" = "+num(x0-1,1)+", <b>one unit to the left</b> of "+I("x")+" = "+xs+"."+(y0>8?" (The point is above the graph window.)":"")};}
   F.path(function(x){return Math.log(x);},"g-curve",.005,4);F.label(3.9,Math.log(3.9),"y = ln x","g-readA",0,-8,"end");
   if(x0<=0)return {box:"x = "+xs+": not in the domain of ln x",
     html:"<b class='noc'>"+I("x")+" = "+xs+" is not in the domain:</b> ln "+I("x")+" exists only for "+I("x")+" &gt; 0, so there is no point and no tangent here."};
   var m=1/x0,l0=Math.log(x0);
   F.path(function(x){return l0+m*(x-x0);},"g-tan");F.dot(x0,l0,"g-dot",4);
   var ls=x0===1?"= 0":"≈ "+fx(l0,3),ms=eqs(m,3);
   var t1=x0===1?"<br>At (1, 0) the slope is 1, so the tangent is "+I("y")+" = "+I("x")+" − 1.":"";
   return {box:"x = "+xs+":  slope 1/"+xs+" "+ms,
    html:"At "+I("x")+" = "+xs+": ln "+xs+" "+ls+", and slope (ln "+I("x")+")′ = 1/"+I("x")+" = 1/"+xs+" <b>"+ms+"</b>."+t1+"<br>The slope is always positive (ln "+I("x")+" always increases), and it gets smaller as "+I("x")+" grows."};}},

 /* Key idea 5: growth and decay with half-life or doubling time T */
 decay:{aria:"interactive graph of exponential decay or growth with half-life or doubling time T",frame:{xmin:0,xmax:20,ymin:0,ymax:220,xstep:1,xlab:2,ystep:25,ylab:50,xname:"t",yname:"N"},
  choice:{id:"m",label:"model",options:["decay","growth"],value:"decay"},
  sliders:[{id:"N",label:"<i>N</i>₀",min:20,max:200,step:10,value:100,dec:0},{id:"T",label:"<i>T</i>",min:2,max:10,step:.5,value:4,dec:1},{id:"t",label:"<i>t</i>",min:0,max:20,step:.1,value:0,dec:1}],
  fix:function(P,set){set("N",Math.min(200,Math.max(20,snap(P.N,10))));set("T",Math.min(10,Math.max(2,snap(P.T,.5))));set("t",Math.min(20,Math.max(0,r1(P.t))));},
  tour:function(P){return [{to:{t:0},ms:400},{to:{t:P.T},ms:1400},{to:{t:P.T},ms:900},{to:{t:2*P.T},ms:1400},{to:{t:2*P.T},ms:900},{to:{t:3*P.T},ms:1400},{to:{t:3*P.T},ms:900},{to:{t:20},ms:1600}];},
  draw:function(F,P){var g=P.m==="growth",N0=P.N,T=P.T,t=P.t,k=Math.log(2)/T,sg=g?1:-1;
   var f=function(x){return N0*Math.pow(2,sg*x/T);};
   for(var n=1;n*T<=20+1e-9;n++){var v=f(n*T);if(v>220)break;F.line(n*T,0,n*T,v,"g-dash");F.line(0,v,n*T,v,"g-dash");
     if(n<=3)F.label(n*T,v,nm(v,2),"g-read",4,g?12:-5);}
   F.path(f,"g-curve");
   var N=f(t);F.line(t,0,t,Math.min(N,220),"g-cursor");F.dot(t,N,"g-dot2",4.4);
   var Ts=num(T,1),ts=num(t,1),Ns=nm(N0,0),word=g?"doubling time":"half-life";
   var model=g?I("N")+"("+I("t")+") = "+Ns+pw("e",I("kt")):I("N")+"("+I("t")+") = "+Ns+pw("e","−"+I("kt"));
   var head="<b>"+(g?"Growth":"Decay")+":</b> "+model+", "+word+" "+I("T")+" = "+Ts+", so "+I("k")+" = ln 2 / "+Ts+" "+eqs(k,3)+".";
   var q=t/T,nn=Math.round(q),line,box;
   if(t===0){line=I("t")+" = 0: "+I("N")+" = "+I("N")+"₀ = "+Ns+".";box="t = 0:  N = N₀ = "+Ns;}
   else if(Math.abs(q-nn)<1e-9){var nw=nn===1?"one "+word:nn+" "+(g?"doubling times":"half-lives");
     line="<b class='okc'>"+I("t")+" = "+ts+" is "+nw+":</b> "+I("N")+" = "+Ns+(g?" × ":" ÷ ")+(nn===1?"2":"2"+sup(nn))+" "+eqs(N,3)+"."+(g?" The amount has doubled":" The amount has halved")+(nn===1?".":" "+nn+" times.");
     box="t = "+ts+" ("+(nn===1?"one ":nn+" ")+(g?(nn===1?"doubling":"doublings"):(nn===1?"half-life":"half-lives"))+"):  N "+eqs(N,3);}
   else{var ex=g?pw("e",ts+I("k")):pw("e","−"+ts+I("k"));
     line=I("t")+" = "+ts+": "+I("N")+" = "+Ns+ex+" "+eqs(N,2)+".";box="t = "+ts+":  N "+eqs(N,2);}
   var off=N>220?" (The point is above the graph window.)":"";
   return {box:box,html:head+"<br>"+line+off+"<br>The dashed lines mark each "+word+": the amount "+(g?"doubles":"halves")+" in each time "+I("T")+"."};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_f12" */
  var mark='[data-s67="s6_m5_f12"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
