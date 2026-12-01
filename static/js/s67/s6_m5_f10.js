/* s6_m5_f10: the graphs of S6_M5_F10, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
    (def.sliders||[]).forEach(function(s){outs[s.id].textContent=s.fmt?s.fmt(P[s.id]):num(P[s.id],s.dec==null?2:s.dec);});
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
/* ---------- F10 helpers ---------- */
function isEx(v,d){var p=Math.pow(10,d),w=v*p;return Math.abs(w-Math.round(w))<1e-6+1e-9*Math.abs(w);}
/* exact decimal (up to 6 places) when it is exact, else "≈" rounded to d places */
function eqs(v,d){return isEx(v,6)?"= "+num(v,6):"≈ "+num(v,d);}
function ex6(v){return num(v,6);}
function pr(v){var s=ex6(v);return v<0?"("+s+")":s;} /* a factor in a product: brackets round negatives */
function snap(v,st){return Math.round(v/st)*st;}
function x1(v){return num(v,1);}
function tanLine(F,x0,y0,m,cls,half){var o=F.o,a=half?x0-half:o.xmin,b=half?x0+half:o.xmax;F.line(a,y0+m*(a-x0),b,y0+m*(b-x0),cls||"g-tan");}
function piStr(k){ /* k twelfths of pi */
 if(k===0)return "0";var g=function(a,b){return b?g(b,a%b):a;},d=g(k,12),p=k/d,q=12/d;
 return (p===1?"":String(p))+"π"+(q===1?"":"/"+q);}
function trigVal(v){ /* exact for 0, ±0.5, ±1, otherwise 2 decimals */
 var r=Math.round(v*2)/2;if(Math.abs(v-r)<1e-9)return {t:"= "+num(r,1),v:r,ex:true};return {t:"≈ "+num(v,2),v:v,ex:false};}
function sgnWord(v){return v>0?"positive":v<0?"negative":"0";}

/* ---------- the explorers ---------- */
var EXPLORERS={
 /* Key idea 1: the product rule */
 prod:{aria:"interactive graph: a product f = u times v and its tangent, with the product rule",frame:{xmin:-1.5,xmax:2.5,ymin:-3,ymax:5,xlab:1,ylab:1},
  choice:{id:"f",label:"product",options:["x²(x − 1)","(x + 1)√x"],value:"x²(x − 1)"},
  sliders:[{id:"x",label:"<i>x</i>",min:-1.5,max:2.5,step:.1,value:1.5,dec:1}],
  fix:function(P,set){var x=Math.round(P.x*10)/10;if(P.f.charAt(0)==="("&&x<0)x=0;set("x",x);},
  tour:function(){return [{to:{x:1.5},ms:400},{to:{x:0},ms:1600},{to:{x:-1},ms:1400},{to:{x:2},ms:2200},{to:{x:1.5},ms:900}];},
  draw:function(F,P){var x=P.x,xs=x1(x),sq=P.f.charAt(0)==="(";
   var U=sq?function(t){return t+1;}:function(t){return t*t;},V=sq?function(t){return Math.sqrt(t);}:function(t){return t-1;},f=function(t){return U(t)*V(t);};
   var a=sq?0:F.o.xmin;
   F.path(U,"g-curve2",a);F.path(V,"g-ghost",a);F.path(f,"g-curve",a);
   var lx=sq?2.3:-1.25;F.label(lx,U(lx),"u","g-txt",sq?-4:6,-6,sq?"end":"start");F.label(lx,V(lx),"v","g-readB",sq?-4:8,sq?14:4,sq?"end":"start");
   var u=U(x),v=V(x),up=sq?1:2*x,y=f(x),head="<b>"+I("f")+"("+I("x")+") = "+(sq?"("+I("x")+" + 1)√"+I("x"):I("x")+"²("+I("x")+" − 1)")+"</b>: "+I("u")+" = "+(sq?I("x")+" + 1":I("x")+"²")+", "+I("v")+" = "+(sq?"√"+I("x"):I("x")+" − 1")+".";
   F.dot(x,y,"g-dot",4);
   if(sq&&x===0){F.line(0,F.o.ymin,0,F.o.ymax,"g-tan");
    return {box:"x = 0: v′ = 1/(2√x) is not defined, no f′(0)",
     html:head+"<br>At "+I("x")+" = 0: "+I("u")+" = 1, "+I("u")+"′ = 1; "+I("v")+" = √0 = 0, but "+I("v")+"′ = 1/(2√"+I("x")+") is <b>not defined</b> at 0 (it would be 1/0).<br>So the product rule cannot be used here: "+I("f")+"′(0) is not defined and the tangent is vertical."};}
   var fp,line,wrong,vp;
   if(!sq){vp=1;fp=up*v+u*vp;
    line=I("u")+" = "+ex6(u)+", "+I("u")+"′ = 2"+I("x")+" = "+ex6(up)+"; "+I("v")+" = "+ex6(v)+", "+I("v")+"′ = 1.<br>"+I("f")+"′("+xs+") = "+I("u")+"′"+I("v")+" + "+I("u")+I("v")+"′ = "+pr(up)+"·"+pr(v)+" + "+pr(u)+"·1 = <b>"+ex6(fp)+"</b>";
    wrong=up*vp;wrong=Math.abs(wrong-fp)<1e-9?"":"<br>Not "+I("u")+"′·"+I("v")+"′ = "+pr(up)+"·1 = "+ex6(wrong)+": that is a different number.";
   }else{vp=1/(2*Math.sqrt(x));fp=v+u*vp;
    line=I("u")+" = "+ex6(u)+", "+I("u")+"′ = 1; "+I("v")+" = √"+xs+" "+eqs(v,2)+", "+I("v")+"′ = 1/(2√"+xs+") "+eqs(vp,2)+".<br>"+I("f")+"′("+xs+") = "+I("u")+"′"+I("v")+" + "+I("u")+I("v")+"′ = 1·√"+xs+" + "+ex6(u)+"/(2√"+xs+") <b>"+eqs(fp,2)+"</b>";
    wrong="<br>Not "+I("u")+"′·"+I("v")+"′ = 1/(2√"+xs+") "+eqs(vp,2)+": that is a different number.";}
   tanLine(F,x,y,fp);
   var flat=Math.abs(fp)<1e-9;
   return {box:"x = "+xs+": f′ = u′v + uv′ "+(sq?eqs(fp,2):"= "+ex6(fp))+(flat?", horizontal tangent":""),
    html:head+"<br>At "+I("x")+" = "+xs+": "+line+(flat?": the tangent is <b>horizontal</b>.":", the slope of the tangent.")+wrong};}},

 /* Key idea 2: the quotient rule */
 quot:{aria:"interactive graph: a quotient f = u / v and its tangent, with the quotient rule",frame:{xmin:-3,xmax:5,ymin:-4,ymax:5,xlab:1,ylab:1},
  choice:{id:"f",label:"quotient",options:["(x + 2)/(x − 1)","8x/(x² + 4)"],value:"(x + 2)/(x − 1)"},
  sliders:[{id:"x",label:"<i>x</i>",min:-3,max:5,step:.1,value:2,dec:1}],
  fix:function(P,set){set("x",Math.round(P.x*10)/10);},
  tour:function(){return [{to:{x:2},ms:400},{to:{x:1.4},ms:1400},{to:{x:1},ms:900},{to:{x:-2},ms:1800},{to:{x:4},ms:2600},{to:{x:2},ms:1200}];},
  draw:function(F,P){var x=P.x,xs=x1(x),A=P.f.charAt(0)==="(";
   var f,u,up,v,vp,head;
   if(A){f=function(t){return (t+2)/(t-1);};F.line(1,F.o.ymin,1,F.o.ymax,"g-dash");F.path(f,"g-curve",F.o.xmin,0.995);F.path(f,"g-curve",1.005,F.o.xmax);
    u=x+2;up=1;v=x-1;vp=1;head="<b>"+I("f")+"("+I("x")+") = ("+I("x")+" + 2)/("+I("x")+" − 1)</b>: top "+I("u")+" = "+I("x")+" + 2, "+I("u")+"′ = 1; bottom "+I("v")+" = "+I("x")+" − 1, "+I("v")+"′ = 1.";}
   else{f=function(t){return 8*t/(t*t+4);};F.path(f,"g-curve");
    u=8*x;up=8;v=x*x+4;vp=2*x;head="<b>"+I("f")+"("+I("x")+") = 8"+I("x")+"/("+I("x")+"² + 4)</b>: top "+I("u")+" = 8"+I("x")+", "+I("u")+"′ = 8; bottom "+I("v")+" = "+I("x")+"² + 4, "+I("v")+"′ = 2"+I("x")+".";}
   if(A&&x===1){return {box:"x = 1: the bottom is 0, f(1) is not defined",
     html:head+"<br>At "+I("x")+" = 1 the bottom "+I("v")+" = 0, so "+I("f")+"(1) is <b>not defined</b>: "+I("x")+" = 1 is a vertical asymptote and there is no tangent."};}
   var top=up*v-u*vp,v2=v*v,fp=top/v2,y=f(x);
   F.dot(x,y,"g-dot",4);tanLine(F,x,y,fp);
   var subst="("+pr(up)+"·"+pr(v)+" − "+pr(u)+"·"+pr(vp)+")/"+(v<0?"("+ex6(v)+")":ex6(v))+"²";
   var res=Math.abs(top)<1e-9?"0":(ex6(top)+"/"+ex6(v2)+" "+eqs(fp,2));
   var sign=Math.abs(top)<1e-9?"The top is 0, so "+I("f")+"′("+xs+") = 0: the tangent is <b>horizontal</b>."
     :I("v")+"² &gt; 0, so the sign of "+I("f")+"′ is the sign of the top: "+sgnWord(top)+". Here "+I("f")+" is <b>"+(top>0?"increasing":"decreasing")+"</b>.";
   return {box:"x = "+xs+": f′ = (u′v − uv′)/v² "+(Math.abs(top)<1e-9?"= 0, horizontal tangent":eqs(fp,2)),
    html:head+"<br>At "+I("x")+" = "+xs+": "+I("f")+"′ = ("+I("u")+"′"+I("v")+" − "+I("u")+I("v")+"′)/"+I("v")+"² = "+subst+" = <b>"+res+"</b>.<br>"+sign};}},

 /* Key idea 3: the chain rule */
 chain:{aria:"interactive graph: a function of a function and its tangent, with the chain rule",frame:{xmin:-2,xmax:2,ymin:-2,ymax:3,xlab:1,ylab:1},
  choice:{id:"f",label:"function",options:["(x² − 1)³","√(x² + 1)"],value:"(x² − 1)³"},
  sliders:[{id:"x",label:"<i>x</i>",min:-1.5,max:1.5,step:.1,value:.5,dec:1}],
  fix:function(P,set){set("x",Math.round(P.x*10)/10);},
  tour:function(){return [{to:{x:.5},ms:400},{to:{x:0},ms:1200},{to:{x:-1},ms:1400},{to:{x:1.3},ms:2600},{to:{x:.5},ms:1200}];},
  draw:function(F,P){var x=P.x,xs=x1(x),cube=P.f.charAt(0)==="(";
   var u=x*x+(cube?-1:1),up=2*x,f=cube?function(t){return Math.pow(t*t-1,3);}:function(t){return Math.sqrt(t*t+1);};
   F.path(f,"g-curve");var y=f(x),gp,fp,outs,slope,head,why="";
   head="<b>"+I("f")+"("+I("x")+") = "+(cube?"("+I("x")+"² − 1)³":"√("+I("x")+"² + 1)")+"</b>: the inside is "+I("u")+" = "+I("x")+"² "+(cube?"− 1":"+ 1")+", and "+I("u")+"′ = 2"+I("x")+".";
   var step1="At "+I("x")+" = "+xs+": inside "+I("u")+" = "+ex6(u)+", "+I("u")+"′ = "+ex6(up)+".";
   if(cube){gp=3*u*u;fp=gp*up;
    outs="Outside: ("+I("u")+"³)′ = 3"+I("u")+"² = 3·"+pr(u)+"² = "+ex6(gp)+".";
    slope="Slope = 3"+I("u")+"²·"+I("u")+"′ = "+ex6(gp)+"·"+pr(up)+" <b>"+(Math.abs(fp)<1e-9?"= 0":eqs(fp,2))+"</b>";
    if(Math.abs(up)<1e-9)why=": the tangent is <b>horizontal</b>, because the inside has slope "+I("u")+"′ = 0 here.";
    else if(Math.abs(u)<1e-9)why=": the tangent is <b>horizontal</b>, because the outside has slope 0 at "+I("u")+" = 0.";
    else why=".";
   }else{fp=up/(2*Math.sqrt(u));
    outs="Outside: (√"+I("u")+")′ = 1/(2√"+I("u")+").";
    slope="Slope = "+I("u")+"′/(2√"+I("u")+") = "+ex6(up)+"/(2√"+ex6(u)+") <b>"+(Math.abs(fp)<1e-9?"= 0":eqs(fp,2))+"</b>";
    why=Math.abs(up)<1e-9?": the tangent is <b>horizontal</b>, because the inside has slope "+I("u")+"′ = 0 here.":".";}
   F.dot(x,y,"g-dot",4);tanLine(F,x,y,fp);
   return {box:"x = "+xs+": u = "+ex6(u)+", u′ = "+ex6(up)+", slope "+(Math.abs(fp)<1e-9?"= 0":eqs(fp,2)),
    html:head+"<br>"+step1+"<br>"+outs+"<br>"+slope+why};}},

 /* Key idea 4: sine and cosine */
 trig:{aria:"interactive graph: the tangent to y = sin x or y = cos x, and its slope plotted as a second curve",frame:{xmin:0,xmax:6.6,ymin:-1.6,ymax:1.6,xstep:Math.PI/2,xlab:100,ystep:.5,ylab:1},
  choice:{id:"f",label:"function",options:["sin x","cos x"],value:"sin x"},
  sliders:[{id:"x",label:"<i>x</i>",min:0,max:2*Math.PI,step:Math.PI/12,value:Math.PI/3,fmt:function(v){return piStr(Math.round(v/(Math.PI/12)));}}],
  fix:function(P,set){var k=Math.max(0,Math.min(24,Math.round(P.x/(Math.PI/12))));set("x",k*Math.PI/12);},
  tour:function(){return [{to:{x:0},ms:500},{to:{x:2*Math.PI},ms:6000},{to:{x:Math.PI/3},ms:1500}];},
  draw:function(F,P){var k=Math.max(0,Math.min(24,Math.round(P.x/(Math.PI/12)))),x=k*Math.PI/12,xs=piStr(k),isS=P.f.charAt(0)==="s";
   var f=isS?Math.sin:Math.cos,d=isS?Math.cos:function(t){return -Math.sin(t);};
   for(var j=1;j<=4;j++)F.label(j*Math.PI/2,F.o.ymin,["π/2","π","3π/2","2π"][j-1],"g-lbl",0,-3,"middle");
   F.path(f,"g-curve",0,2*Math.PI);
   if(x>0)F.path(d,"g-run",0,x);
   var y=trigVal(f(x)),m=trigVal(d(x));
   F.line(x,f(x),x,d(x),"g-cursor");tanLine(F,x,f(x),d(x),"g-tan",.9);
   F.dot(x,f(x),"g-dot",4);F.dot(x,d(x),"g-dot2",4);
   var nm=isS?"sin":"cos",dn=isS?"cos("+xs+")":"−sin("+xs+")";
   var note=m.ex&&m.v===0?": the tangent is <b>horizontal</b>.":m.ex&&Math.abs(m.v)===1?": the steepest "+(m.v>0?"uphill":"downhill")+" slope.":".";
   return {box:"x = "+xs+": slope = "+dn+" "+m.t,
    html:"<b>"+I("y")+" = "+nm+" "+I("x")+"</b>, "+I("x")+" = "+xs+(k%24===0?"":" (≈ "+num(x,2)+")")+": the point is at "+I("y")+" = "+nm+"("+xs+") "+y.t+".<br>Slope of the tangent: ("+nm+" "+I("x")+")′ = "+(isS?"cos "+I("x"):"−sin "+I("x"))+", so the slope is "+dn+" <b>"+m.t+"</b>"+note+"<br>Thick curve: "+I("y")+" = "+nm+" "+I("x")+". Dashed curve: the slopes so far; it follows "+I("y")+" = "+(isS?"cos "+I("x"):"−sin "+I("x"))+"."};}},

 /* Key idea 6: the second derivative */
 second:{aria:"interactive graph of f, its derivative f prime and its second derivative f double prime",frame:{xmin:-2.5,xmax:2.5,ymin:-5,ymax:5,xlab:1,ylab:1},
  choice:{id:"f",label:"function",options:["x³ − 3x","sin x"],value:"x³ − 3x"},
  sliders:[{id:"x",label:"<i>x</i>",min:-2.5,max:2.5,step:.1,value:1.5,dec:1}],
  fix:function(P,set){set("x",Math.round(P.x*10)/10);},
  tour:function(){return [{to:{x:-2},ms:600},{to:{x:-1},ms:1400},{to:{x:0},ms:1400},{to:{x:1},ms:1400},{to:{x:2},ms:1400},{to:{x:1.5},ms:800}];},
  draw:function(F,P){var x=P.x,xs=x1(x),cub=P.f.charAt(0)==="x";
   var f=cub?function(t){return t*t*t-3*t;}:Math.sin,d1=cub?function(t){return 3*t*t-3;}:Math.cos,d2=cub?function(t){return 6*t;}:function(t){return -Math.sin(t);};
   F.path(d2,"g-dotted");F.path(d1,"g-run");F.path(f,"g-curve");
   var y=f(x),a=d1(x),b=d2(x);
   F.line(x,F.o.ymin,x,F.o.ymax,"g-cursor");tanLine(F,x,y,a,"g-tan",.8);
   F.dot(x,b,"g-dot3",3.4);F.dot(x,a,"g-dot2",3.6);F.dot(x,y,"g-dot",4);
   var L1,L2,L3;
   if(cub){L1=I("f")+"("+xs+") = "+pr(x)+"³ − 3·"+pr(x)+" = "+ex6(y)+".";
    L2=I("f")+"′("+I("x")+") = 3"+I("x")+"² − 3, so "+I("f")+"′("+xs+") = "+ex6(a);
    L3=I("f")+"″("+I("x")+") = 6"+I("x")+", so "+I("f")+"″("+xs+") = "+ex6(b);}
   else{L1=I("f")+"("+xs+") = sin("+xs+") "+eqs(y,2)+".";
    L2=I("f")+"′("+I("x")+") = cos "+I("x")+", so "+I("f")+"′("+xs+") "+eqs(a,2);
    L3=I("f")+"″("+I("x")+") = −sin "+I("x")+", so "+I("f")+"″("+xs+") "+eqs(b,2);}
   var z=Math.abs(b)<1e-9,za=Math.abs(a)<1e-9;
   L2+=za?": the tangent is <b>horizontal</b>.":": the slope of the tangent.";
   L3+=z?".":(b>0?" &gt; 0: the slope "+I("f")+"′ is <b>increasing</b> here.":" &lt; 0: the slope "+I("f")+"′ is <b>decreasing</b> here.");
   return {box:"x = "+xs+": f′ "+(cub?"= "+ex6(a):eqs(a,2))+", f″ "+(cub?"= "+ex6(b):eqs(b,2)),
    html:"<b>"+I("f")+"("+I("x")+") = "+(cub?I("x")+"³ − 3"+I("x"):"sin "+I("x"))+"</b>, "+I("x")+" = "+xs+"<br>"+L1+"<br>"+L2+"<br>"+L3+"<br>Thick: "+I("f")+". Dashed: "+I("f")+"′. Dotted: "+I("f")+"″."};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_f10" */
  var mark='[data-s67="s6_m5_f10"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
