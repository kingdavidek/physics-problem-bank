/* s6_m3_f2: the graphs of S6_M3_F2, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
    (def.sliders||[]).forEach(function(s){outs[s.id].textContent=num(P[s.id],s.dec==null?2:s.dec);});
    if(def.fix)def.fix(P,setP);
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
/* a root to 3 significant figures, with "=" when that is exact and "≈" when it is not */
function rt(x){var s=Math.abs(x)<1e-12?"0":String(Number(x.toPrecision(3)));return (Math.abs(Number(s)-x)<1e-9?" = ":" ≈ ")+s.replace("-",MINUS);}
var EXPLORERS={
 general:{aria:"interactive graph of y = a x squared + b x + c",frame:{xmin:-5,xmax:5,ymin:-6,ymax:6,xlab:1,ylab:2},
  sliders:[{id:"a",min:-3,max:3,step:.1,value:1,dec:1},{id:"b",min:-6,max:6,step:.5,value:-2,dec:1},{id:"c",min:-5,max:5,step:.5,value:-3,dec:1}],
  fix:function(P,set){if(Math.abs(P.a)<1e-9)set("a",.1);},
  tour:function(){return [{to:{a:1,b:-2,c:-3}},{to:{a:2.5}},{to:{a:.4}},{to:{a:-1}},{to:{c:3},ms:1600},{to:{b:2},ms:1600},{to:{a:1,b:-2,c:-3},ms:1600}];},
  draw:function(F,P){var a=P.a,b=P.b,c=P.c,f=function(x){return a*x*x+b*x+c;},xv=-b/(2*a),yv=f(xv);
   F.path(f,"g-curve");F.dot(0,c,"g-dot2",4);F.label(0,c,"(0, "+num(c,1)+")","g-readB",6,c>yv?-6:14);
   F.dot(xv,yv,"g-dot",4);F.label(xv,yv,(a>0?"min":"max"),"g-readA",0,a>0?15:-8,"middle");
   return {box:"y = "+quad(a,b,c).replace(/<\/?i>/g,"")+"    a = "+num(a,1)+", b = "+num(b,1)+", c = "+num(c,1),
    html:"<b>"+I("y")+" = "+quad(a,b,c)+"</b><br>"+I("a")+" = "+num(a,1)+(a>0?": opens <b>up</b>, the vertex is a <b>minimum</b>.":": opens <b>down</b>, the vertex is a <b>maximum</b>.")+"<br>"+I("c")+" = "+num(c,1)+": crosses the "+I("y")+"-axis at <b>(0, "+num(c,1)+")</b>."};}},

 ax2:{aria:"interactive graph of y = a x squared",frame:{xmin:-4,xmax:4,ymin:-6,ymax:6,xlab:1,ylab:2},
  sliders:[{id:"a",min:-3,max:3,step:.1,value:1.5,dec:1}],
  tour:function(){return [{to:{a:1}},{to:{a:2.5}},{to:{a:.3}},{to:{a:-.5}},{to:{a:-2}},{to:{a:1.5}}];},
  draw:function(F,P){var a=P.a;F.path(function(x){return x*x;},"g-curve2");
   if(Math.abs(a)<1e-9){F.line(-4,0,4,0,"g-down");return {box:"a = 0: y = 0 is a straight line, not a parabola",html:"<b>"+I("a")+" = 0</b>: there is no "+I("x")+"² term, so the graph is a line. A quadratic needs "+I("a")+" ≠ 0."};}
   F.path(function(x){return a*x*x;},"g-curve");F.dot(0,0,"g-dot");F.dot(1,a,"g-dot2");F.label(1,a,"(1, "+num(a,1)+")","g-readB",7,a>0?10:-4);
   F.label(-3.9,4.6,"y = x²","g-lbl",0,0);
   var w=Math.abs(a)>1?"narrower than":Math.abs(a)<1?"wider than":"the same shape as";
   return {box:"y = "+num(a,1)+"x²",html:"<b>"+I("y")+" = "+quad(a,0,0)+"</b>: opens "+(a>0?"up ∪":"down ∩")+", "+w+" "+I("y")+" = "+I("x")+"².<br>Vertex (0, 0) is a <b>"+(a>0?"minimum":"maximum")+"</b>. Range "+(a>0?"[0, +∞[":"]"+MINUS+"∞, 0]")+"."};}},

 vertex:{aria:"interactive graph of the vertex form y = a(x - h) squared + k",frame:{xmin:-5,xmax:5,ymin:-5,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"a",min:-2,max:2,step:.1,value:.5,dec:1},{id:"h",min:-4,max:4,step:.5,value:2,dec:1},{id:"k",min:-4,max:4,step:.5,value:-2,dec:1}],
  fix:function(P,set){if(Math.abs(P.a)<1e-9)set("a",.1);},
  tour:function(){return [{to:{a:.5,h:0,k:0}},{to:{h:2}},{to:{k:-2}},{to:{k:3}},{to:{a:-1,h:-1.5}},{to:{a:.5,h:2,k:-2}}];},
  draw:function(F,P){var a=P.a,hh=P.h,k=P.k;
   F.path(function(x){return a*x*x;},"g-curve2");
   F.line(hh,-5,hh,5,"g-dash");
   if(hh!==0||k!==0){F.line(0,0,hh,k,"g-run");}
   F.path(function(x){return a*(x-hh)*(x-hh)+k;},"g-curve");
   F.dot(hh,k,"g-dot",4);F.label(hh,k,"V("+num(hh,1)+", "+num(k,1)+")","g-readA",6,a>0?14:-6);
   var eq=I("y")+" = "+(a===1?"":a===-1?MINUS:num(a,1))+xm(hh)+"²"+(k?signed(k):"");
   var up=a>0;
   return {box:"y = "+(a===1?"":a===-1?"−":num(a,1))+(hh===0?"x":"(x "+(hh>0?"− ":"+ ")+num(Math.abs(hh),1)+")")+"²"+(k?(k>0?" + ":" − ")+num(Math.abs(k),1):"")+"   vertex ("+num(hh,1)+", "+num(k,1)+")",
    html:"<b>"+eq+"</b><br>Vertex ("+num(hh,1)+", "+num(k,1)+"), axis "+I("x")+" = "+num(hh,1)+". "+(up?"Minimum":"Maximum")+" value <b>"+num(k,1)+"</b>.<br>Range "+(up?interval(k,Infinity,true):interval(-Infinity,k,false,true))+". "+(up?"Decreasing on "+interval(-Infinity,hh,false,true)+", increasing on "+interval(hh,Infinity,true):"Increasing on "+interval(-Infinity,hh,false,true)+", decreasing on "+interval(hh,Infinity,true))+"."};}},

 standard:{aria:"interactive graph of the standard form y = a x squared + b x + c",frame:{xmin:-5,xmax:5,ymin:-5,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"a",min:-2,max:2,step:.1,value:1,dec:1},{id:"b",min:-6,max:6,step:.5,value:-4,dec:1},{id:"c",min:-4,max:4,step:.5,value:1,dec:1},{id:"t",label:"line <i>y</i> = <i>t</i>",min:-5,max:5,step:.25,value:1,dec:2}],
  fix:function(P,set){if(Math.abs(P.a)<1e-9)set("a",.1);},
  tour:function(){return [{to:{t:1}},{to:{t:4},ms:1600},{to:{t:-2.5},ms:2200},{to:{t:1},ms:1400}];},
  draw:function(F,P){var a=P.a,b=P.b,c=P.c,t=P.t,f=function(x){return a*x*x+b*x+c;};
   var xv=-b/(2*a),yv=f(xv);
   F.line(xv,-5,xv,5,"g-dash");F.line(-5,t,5,t,"g-sec");
   F.path(f,"g-curve");
   F.dot(0,c,"g-dot");F.label(0,c,"c = "+num(c,1),"g-readA",6,c>yv?-6:14);
   F.dot(xv,yv,"g-dot",4);F.label(xv,yv,"V("+num(xv)+", "+num(yv)+")","g-read",6,a>0?14:-7);
   var S=solveQ(a,b,c-t),extra;
   if(S.r.length===2){S.r.forEach(function(x){F.dot(x,t,"g-dot2");});F.dot((S.r[0]+S.r[1])/2,t,"g-open",3.4);
     extra="The line "+I("y")+" = "+num(t)+" meets the parabola at "+I("x")+rt(S.r[0])+" and "+I("x")+rt(S.r[1])+": midpoint <b>"+num((S.r[0]+S.r[1])/2)+"</b>, on the axis.";}
   else if(S.r.length===1){F.dot(S.r[0],t,"g-dot2");extra="The line "+I("y")+" = "+num(t)+" touches the parabola at the vertex.";}
   else extra="The line "+I("y")+" = "+num(t)+" misses the parabola: move it "+(a>0?"up":"down")+".";
   return {box:"y = "+quad(a,b,c).replace(/<\/?i>/g,"")+"   axis x = −b/(2a) = "+num(xv),
    html:"<b>"+I("y")+" = "+quad(a,b,c)+"</b><br>"+I("y")+"-intercept (0, "+num(c,1)+"). Axis "+I("x")+" = "+MINUS+"("+num(b,1)+") / (2·"+num(a,1)+") = <b>"+num(xv)+"</b>. Vertex ("+num(xv)+", "+num(yv)+"), a "+(a>0?"minimum":"maximum")+".<br>"+extra};}},

 zeros:{aria:"interactive graph showing the zeros and the discriminant",frame:{xmin:-5,xmax:5,ymin:-5,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"a",min:-2,max:2,step:.1,value:1,dec:1},{id:"b",min:-6,max:6,step:.5,value:-2,dec:1},{id:"c",min:-5,max:5,step:.5,value:-3,dec:1}],
  fix:function(P,set){if(Math.abs(P.a)<1e-9)set("a",.1);},
  tour:function(){return [{to:{a:1,b:-2,c:-3}},{to:{c:1},ms:2000},{to:{c:1},ms:900},{to:{c:2.5},ms:1200},{to:{c:-3},ms:1800}];},
  draw:function(F,P){var a=P.a,b=P.b,c=P.c,f=function(x){return a*x*x+b*x+c;},S=solveQ(a,b,c);
   F.path(f,"g-curve");
   S.r.forEach(function(x,i){F.dot(x,0,"g-dot2",4);F.label(x,0,num(x),"g-readB",0,-8,"middle");});
   var D=S.D,st,cls;
   if(D>0){st="<b class='okc'>Δ &gt; 0: two x-intercepts</b>, "+I("x")+"₁"+rt(S.r[0])+" and "+I("x")+"₂"+rt(S.r[1])+". The parabola cuts the "+I("x")+"-axis.";}
   else if(D===0){st="<b class='okc'>Δ = 0: one x-intercept</b>, "+I("x")+" = "+MINUS+I("b")+"/(2"+I("a")+") = "+num(S.r[0])+". The vertex touches the "+I("x")+"-axis.";}
   else st="<b class='noc'>Δ &lt; 0: no x-intercept</b>. The parabola does not meet the "+I("x")+"-axis.";
   return {box:"Δ = b² − 4ac = "+num(D)+(D>0?" > 0: two x-intercepts":D===0?": one x-intercept":" < 0: no x-intercept"),
    html:"<b>"+I("y")+" = "+quad(a,b,c)+"</b><br>Δ = ("+num(b,1)+")² "+MINUS+" 4·("+num(a,1)+")·("+num(c,1)+") = <b>"+num(D)+"</b><br>"+st};}},

 sign:{aria:"interactive graph showing the sign of a quadratic and the solution of an inequality",frame:{xmin:-5,xmax:5,ymin:-6,ymax:6,xlab:1,ylab:2},
  sliders:[{id:"a",min:-2,max:2,step:.1,value:1,dec:1},{id:"p",label:"<i>x</i>₁",min:-4,max:4,step:.5,value:-1,dec:1},{id:"q",label:"<i>x</i>₂",min:-4,max:4,step:.5,value:3,dec:1}],
  choice:{id:"rel",label:"inequality",options:["> 0","≥ 0","< 0","≤ 0"],value:"< 0"},
  fix:function(P,set){if(Math.abs(P.a)<1e-9)set("a",.1);},
  tour:function(){return [{to:{a:1,p:-1,q:3}},{to:{a:-1},ms:2200},{to:{a:-1},ms:800},{to:{a:1},ms:2200}];},
  draw:function(F,P){var a=P.a,r1=Math.min(P.p,P.q),r2=Math.max(P.p,P.q),f=function(x){return a*(x-P.p)*(x-P.q);};
   sgnCurve(F,f);
   var rel=P.rel,wantPos=rel.charAt(0)===">"||rel.charAt(0)==="≥",strict=rel.indexOf("=")<0&&rel.indexOf("≥")<0&&rel.indexOf("≤")<0;
   var insideSign=a>0?"neg":"pos",inside=(wantPos?insideSign==="pos":insideSign==="neg");
   var ints=[];/* [lo,hi,loIn,hiIn] */
   if(r1===r2){ if(inside){ if(!strict)ints.push([r1,r1,true,true]); } else { if(strict){ints.push([-Infinity,r1,false,false]);ints.push([r1,Infinity,false,false]);} else ints.push([-Infinity,Infinity,false,false]); } }
   else if(inside)ints.push([r1,r2,!strict,!strict]);
   else {ints.push([-Infinity,r1,false,!strict]);ints.push([r2,Infinity,!strict,false]);}
   var o=F.o;
   ints.forEach(function(iv){var lo=Math.max(iv[0],o.xmin),hi=Math.min(iv[1],o.xmax);if(hi>lo)F.line(lo,0,hi,0,"g-okbar");});
   [r1,r2].forEach(function(r,i){if(i&&r1===r2)return;var isSol=ints.some(function(iv){return (r>iv[0]||(r===iv[0]&&iv[2]))&&(r<iv[1]||(r===iv[1]&&iv[3]));});F.dot(r,0,isSol?"g-dot":"g-open",4);F.label(r,0,num(r,1),"g-read",0,-9,"middle");});
   var sol;
   if(!ints.length)sol="no solution";
   else if(ints.length===1&&ints[0][0]===-Infinity&&ints[0][1]===Infinity)sol="every "+I("x");
   else if(ints.length===1&&ints[0][0]===ints[0][1])sol=I("x")+" = "+num(ints[0][0],1)+" only";
   else if(r1===r2&&ints.length===2)sol="every "+I("x")+" except "+num(r1,1);
   else sol=I("x")+" ∈ "+ints.map(function(iv){return interval(iv[0],iv[1],iv[2],iv[3]);}).join(" ∪ ");
   var fac=P.p===P.q?(P.p===0?I("x")+"²":xm(P.p)+"²"):(P.q===0?xm(P.q)+xm(P.p):xm(P.p)+xm(P.q));var expr=(a===1?"":a===-1?MINUS:num(a,1))+fac;
   var sA=a>0?"+":MINUS,sB=a>0?MINUS:"+";
   var tbl=r1===r2?"<table class='data mini'><tr><th>"+I("x")+"</th><td></td><td>"+num(r1,1)+"</td><td></td></tr><tr><th>sign</th><td>"+sA+"</td><td>0</td><td>"+sA+"</td></tr></table>"
     :"<table class='data mini'><tr><th>"+I("x")+"</th><td></td><td>"+num(r1,1)+"</td><td></td><td>"+num(r2,1)+"</td><td></td></tr><tr><th>sign</th><td>"+sA+"</td><td>0</td><td>"+sB+"</td><td>0</td><td>"+sA+"</td></tr></table>";
   return {box:"Solve "+expr.replace(/<\/?i>/g,"")+" "+rel+":  "+sol.replace(/<\/?i>/g,""),
     html:"<b>"+expr+" "+rel.replace("<","&lt;").replace(">","&gt;")+"</b>"+tbl+"Solution: <b>"+sol+"</b>"};}},

 ball:{aria:"interactive graph of the height of a thrown ball against time",frame:{xmin:0,xmax:6,ymin:0,ymax:35,xstep:.5,xlab:1,ystep:5,ylab:5,xname:"t",yname:"h"},
  sliders:[{id:"v",label:"speed <i>v</i>",min:5,max:22,step:1,value:20,dec:0},{id:"h0",label:"start <i>h</i>(0)",min:0,max:10,step:.5,value:1,dec:1},{id:"t",min:0,max:6,step:.05,value:0,dec:2}],
  fix:function(P,set){var T=(P.v+Math.sqrt(P.v*P.v+20*P.h0))/10;if(P.t>T)set("t",T);},
  tour:function(P){var T=(P.v+Math.sqrt(P.v*P.v+20*P.h0))/10;return [{to:{t:0},ms:300},{to:{t:T},ms:4200}];},
  draw:function(F,P){var v=P.v,h0=P.h0,t=P.t,f=function(x){return -5*x*x+v*x+h0;};
   var T=(v+Math.sqrt(v*v+20*h0))/10,tv=v/10,hv=f(tv);
   F.path(f,"g-curve2",0,T);
   F.path(f,"g-curve",0,Math.max(t,0.001));
   F.dot(tv,hv,"g-dot",3.4);F.label(tv,hv,"max "+num(hv,1)+" m","g-readA",4,-7,"middle");
   F.dot(T,0,"g-open",3.6);F.label(T,0,"lands "+num(T)+" s","g-read",-2,-8,"end");
   F.line(t,0,t,f(t),"g-cursor");F.dot(t,f(t),"g-dot2",5);
   return {box:"h(t) = −5t² + "+v+"t"+(h0?" + "+num(h0,1):"")+"    h("+num(t)+") = "+num(f(t),1)+" m",
    html:"<b>"+I("h")+"("+I("t")+") = "+quad(-5,v,h0,"t")+"</b><br>Now: "+I("t")+" = "+num(t)+" s, height <b>"+num(f(t),1)+" m</b>.<br>Vertex: "+I("t")+" = "+MINUS+v+"/(2·("+MINUS+"5)) = "+num(tv)+" s, maximum <b>"+num(hv,2)+" m</b>. Lands at <b>"+num(T)+" s</b>."};}},

 line:{aria:"interactive graph of a line meeting the parabola y = x squared - 1",frame:{xmin:-4,xmax:4,ymin:-3,ymax:8,xlab:1,ylab:1},
  sliders:[{id:"m",label:"slope <i>m</i>",min:-4,max:4,step:.5,value:1,dec:1},{id:"p",label:"intercept <i>p</i>",min:-5,max:5,step:.25,value:1,dec:2}],
  tour:function(){return [{to:{m:1,p:1}},{to:{p:-1.25},ms:2000},{to:{p:-1.25},ms:900},{to:{p:-3},ms:1300},{to:{m:2,p:-2},ms:1600},{to:{m:1,p:1},ms:1400}];},
  draw:function(F,P){var m=P.m,p=P.p,f=function(x){return x*x-1;};
   F.path(f,"g-curve");F.path(function(x){return m*x+p;},"g-sec");
   var S=solveQ(1,-m,-1-p),st;
   S.r.forEach(function(x){F.dot(x,m*x+p,"g-dot2",4);F.label(x,m*x+p,"("+num(x)+", "+num(m*x+p)+")","g-readB",x<0?-6:6,-6,x<0?"end":"start");});
   if(S.D>0)st="<b class='okc'>Δ &gt; 0: two points</b>, the line cuts the parabola.";
   else if(S.D===0)st="<b class='okc'>Δ = 0: one point</b>, the line touches the parabola.";
   else st="<b class='noc'>Δ &lt; 0: no point</b>, the line misses the parabola.";
   var rhs=quad(0,m,p);
   return {box:"x² − 1 = "+rhs.replace(/<\/?i>/g,"")+",  so  "+quad(1,-m,-1-p).replace(/<\/?i>/g,"")+" = 0,  Δ = "+num(S.D),
    html:I("x")+"² "+MINUS+" 1 = "+rhs+", so <b>"+quad(1,-m,-1-p)+" = 0</b><br>Δ = ("+num(-m,1)+")² "+MINUS+" 4·1·("+num(-1-p)+") = <b>"+num(S.D)+"</b><br>"+st};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={
 q13:function(host){var svg=el("svg",{role:"img","aria-label":"graph of a quadratic function f on the interval from -1 to 4: it starts at (-1, 0), rises to its highest point (1, 4), passes through (0, 3), (2, 3) and (3, 0), and ends at (4, -5)"},host);
   var F=new Frame(svg,{xmin:-2,xmax:5,ymin:-6,ymax:5,xlab:1,ylab:1,box:false});var f=function(x){return -(x-1)*(x-1)+4;};
   F.path(f,"g-curve",-1,4);F.dot(-1,0,"g-dot");F.dot(4,-5,"g-dot");F.label(4,-5,"(4, −5)","g-read",-6,4,"end");F.label(1,4,"(1, 4)","g-read",6,-4);},
 q14:function(host){var defs=[["A",function(x){return x*x+2*x+3;}],["B",function(x){return x*x-2*x-3;}],["C",function(x){return -x*x-2*x+3;}],["D",function(x){return -(x-2)*(x-2);}]];
   defs.forEach(function(d){var svg=el("svg",{role:"img","aria-label":"graph "+d[0]},host);mini(svg,d[1],d[0]);});},
 s6:function(host){var svg=el("svg",{role:"img","aria-label":"sketch of y = -x^2 + 2x + 8 with zeros -2 and 4, y-intercept 8 and vertex (1, 9)"},host);
   var F=new Frame(svg,{xmin:-3,xmax:5,ymin:-2,ymax:10,xlab:1,ylab:2,box:false});F.path(function(x){return -x*x+2*x+8;},"g-curve");F.line(1,-2,1,10,"g-dash");
   [[-2,0],[4,0],[0,8],[1,9]].forEach(function(p){F.dot(p[0],p[1],"g-dot");});F.label(1,9,"V(1, 9)","g-read",6,-2);F.label(0,8,"8","g-read",-10,4,"end");},
 s16:function(host){var svg=el("svg",{role:"img","aria-label":"y = f(x) dashed and y = |f(x)|: the part of the parabola between x = 1 and x = 3 is reflected above the x-axis, so the vertex (2, -1) becomes (2, 1)"},host);
   var F=new Frame(svg,{xmin:-1,xmax:5,ymin:-2,ymax:4,xlab:1,ylab:1,box:false});var f=function(x){return x*x-4*x+3;};
   F.path(f,"g-curve2");F.path(function(x){return Math.abs(f(x));},"g-curve");F.line(-1,1,5,1,"g-sec");F.dot(2,1,"g-dot2");F.label(2,1,"(2, 1)","g-readB",6,-6);F.label(2,-1,"y = f(x)","g-lbl",8,6);F.label(4.1,3.4,"y = |f(x)|","g-readA",0,0,"end");}
};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_f2" */
  var mark='[data-s67="s6_m3_f2"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
