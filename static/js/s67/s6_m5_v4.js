/* s6_m5_v4: the graphs of S6_M5_V4, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- helpers for lines ---------- */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a||1;}
function fr(n,d){if(d<0){n=-n;d=-d;}var g=gcd(n,d);n=n/g;d=d/g;var s=(n<0?MINUS:"")+Math.abs(n);return d===1?s:s+"/"+d;}
function pn(v){return v<0?"("+num(v,0)+")":num(v,0);}           /* integer in a product, negative in brackets */
function pf(s){return s.charAt(0)===MINUS||s.indexOf("/")>=0?"("+s+")":s;} /* fraction string in a product */
function term(k,v,first){if(k===0)return "";var sg=k<0?(first?MINUS:" "+MINUS+" "):(first?"":" + ");var a=Math.abs(k);return sg+(a===1?"":num(a,1))+I(v);}
function eqn(a,b,c){var t=term(a,"x",true);t+=term(b,"y",t==="");if(t==="")t="0";return t+" = "+num(c,0);}
function slopeForm(m,p){var t=term(m,"x",true);if(p!==0||t===""){t+=t===""?num(p,1):(p<0?" "+MINUS+" ":" + ")+num(Math.abs(p),1);}return I("y")+" = "+t;}
function plain(s){return s.replace(/<\/?[a-z]+>/g,"");}
function drawL(F,a,b,c,cls){var o=F.o;if(b!==0)return F.line(o.xmin,(c-a*o.xmin)/b,o.xmax,(c-a*o.xmax)/b,cls);if(a!==0)return F.line(c/a,o.ymin,c/a,o.ymax,cls);return null;}
function lblL(F,a,b,c,txt,cls,side){var o=F.o,i,x,y;
  for(i=0;i<=40;i++){x=side==="left"?o.xmin+.4+i*.25:o.xmax-.4-i*.25;if(b!==0)y=(c-a*x)/b;else{x=c/a;y=side==="left"?o.ymin+.8+i*.2:o.ymax-.6-i*.2;}
    if(y>o.ymin+.5&&y<o.ymax-(side==="left"?.5:1.2)&&x>o.xmin+.2&&x<o.xmax-.2){var X=F.sx(x),st=side==="left"||X<200;return F.label(x,y,txt,cls,st?6:-6,st?-6:-7,st?"start":"end");}}
  return null;}
function bestLbl(F,x,y,txt,cls,lines){var o=F.o,k=(o.xmax-o.xmin)/(F.R-F.L),w=6.2*txt.length,best=null,bd=-1e9;
  if(!F._bx)F._bx=[];
  [[8,-7,"start"],[8,15,"start"],[-8,-7,"end"],[-8,15,"end"]].forEach(function(c){var X=F.sx(x)+c[0]+(c[2]==="start"?w/2:-w/2),Y=F.sy(y)+c[1]-4;
    if(X-w/2<F.L||X+w/2>F.R+6||Y<F.T||Y>F.B)return;var px=o.xmin+(X-F.L)*k,py=o.ymin+(F.B-Y)*k,dm=1e9;
    lines.forEach(function(l){var dd=Math.abs(l[0]*px+l[1]*py-l[2])/Math.sqrt(l[0]*l[0]+l[1]*l[1]);if(dd<dm)dm=dd;});
    F._bx.forEach(function(q){if(Math.abs(q[0]-X)<(q[2]+w)/2+2&&Math.abs(q[1]-Y)<16)dm-=100;});
    if(dm>bd){bd=dm;best=[c,X,Y];}});
  if(!best)best=[[8,-7,"start"],F.sx(x)+8+w/2,F.sy(y)-11];F._bx.push([best[1],best[2],w]);
  return F.label(x,y,txt,cls,best[0][0],best[0][1],best[0][2]);}
function inside(F,x,y){var o=F.o;return x>=o.xmin&&x<=o.xmax&&y>=o.ymin&&y<=o.ymax;}
function meet(a1,b1,c1,a2,b2,c2){var D=a1*b2-a2*b1;if(D===0)return null;return {xn:c1*b2-c2*b1,yn:a1*c2-a2*c1,d:D,x:(c1*b2-c2*b1)/D,y:(a1*c2-a2*c1)/D};}
function same(a1,b1,c1,a2,b2,c2){return a1*b2===a2*b1&&a1*c2===a2*c1&&b1*c2===b2*c1;}
function pt(P){return "("+fr(P.xn,P.d)+", "+fr(P.yn,P.d)+")";}

/* ---------- the explorers ---------- */
var EXPLORERS={
 /* Key idea 1: L1 y = 0.5x + 1 fixed, L2 y = mx + p */
 slopes:{aria:"interactive graph of two lines y = 0.5x + 1 and y = mx + p",frame:{xmin:-5,xmax:7.38,ymin:-3,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"m",label:"slope <i>m</i>",min:-3,max:3,step:.5,value:-1,dec:1},{id:"p",label:"intercept <i>p</i>",min:-4,max:4,step:.5,value:4,dec:1}],
  fix:function(P,set){set("m",Math.round(P.m*2)/2);set("p",Math.round(P.p*2)/2);},
  tour:function(){return [{to:{m:-1,p:4},ms:600},{to:{m:.5,p:4},ms:1800},{to:{m:.5,p:-1},ms:1600},{to:{m:.5,p:-1},ms:1200},{to:{p:1},ms:1400},{to:{p:1},ms:1400},{to:{m:-1,p:4},ms:1600}];},
  draw:function(F,P){F._bx=[];var m=P.m,p=P.p,e2=slopeForm(m,p),html,box;
   F.line(-5,-1.5,7.38,4.69,"g-curve");
   F.line(-5,-5*m+p,7.38,7.38*m+p,m===.5&&p===1?"g-run":"g-sec");
   F.label(-4.6,-1.3,"L₁","g-readA",0,-8);
   if(!(m===.5&&p===1)){var xl=m>.5?-3.2:5.6,yl=m*xl+p;if(m!==0&&(yl>4.3||yl<-2.6)){yl=Math.max(-2.4,Math.min(4.3,yl));xl=(yl-p)/m;}F.label(xl,yl,"L₂","g-readB",6,4);}
   html="<b>L₁: "+I("y")+" = 0.5"+I("x")+" + 1</b> (this is "+I("x")+" "+MINUS+" 2"+I("y")+" = "+MINUS+"2)<br><b>L₂: "+e2+"</b><br>";
   if(m!==.5){var n=Math.round(2*p-2),d=Math.round(1-2*m),X={xn:n,yn:n+2*d,d:2*d},xs=fr(n,d);X.x=n/d;X.y=(n+2*d)/(2*d);
     F.dot(X.x,X.y,"g-dot",4);bestLbl(F,X.x,X.y,"("+xs+", "+fr(n+2*d,2*d)+")","g-read",[[-.5,1,1],[-m,1,p]]);
     html+="Different slopes (0.5 and "+num(m,1)+"): the lines meet at one point.<br>Set the right-hand sides equal: 0.5"+I("x")+" + 1 = "+e2.replace(I("y")+" = ","")+", so "+term(.5-m,"x",true)+" = "+num(p-1,1)+" and "+I("x")+"&nbsp;= "+xs+".<br>Then "+I("y")+" = 0.5·"+pf(xs)+" + 1 = "+fr(n+2*d,2*d)+". <b class='okc'>They meet at ("+xs+", "+fr(n+2*d,2*d)+")</b>"+(inside(F,X.x,X.y)?".":", outside the picture.");
     box="L₂: "+plain(e2)+": one point ("+xs+", "+fr(n+2*d,2*d)+")";}
   else if(p!==1){html+="The same slope 0.5, but different intercepts (1 and "+num(p,1)+").<br>Setting the right-hand sides equal gives 1 = "+num(p,1)+", which is false. <b class='noc'>The lines are parallel: no common point.</b>";
     box="L₂: "+plain(e2)+": parallel to L₁, no common point";}
   else{html+="The same slope 0.5 and the same intercept 1.<br>Setting the right-hand sides equal gives 1 = 1, always true. <b class='okc'>The lines are coincident (the same line)</b>: every point is common.";
     box="L₂: "+plain(e2)+": coincident with L₁ (the same line)";}
   return {box:box,html:html};}},

 /* Key idea 2: L1 2x + 3y = 6 fixed, L2 a2 x + b2 y = c2 */
 system:{aria:"interactive graph of the lines 2x + 3y = 6 and a2 x + b2 y = c2",frame:{xmin:-6,xmax:7.92,ymin:-4,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"a",label:"<i>a</i>₂",min:-4,max:4,step:1,value:1,dec:0},{id:"b",label:"<i>b</i>₂",min:-4,max:4,step:1,value:-1,dec:0},{id:"c",label:"<i>c</i>₂",min:-6,max:6,step:1,value:-2,dec:0}],
  fix:function(P,set){set("a",Math.round(P.a));set("b",Math.round(P.b));set("c",Math.round(P.c));},
  tour:function(){return [{to:{a:1,b:-1,c:-2},ms:600},{to:{a:2,b:1,c:-2},ms:1600},{to:{b:3},ms:1600},{to:{b:3},ms:1200},{to:{c:6},ms:1800},{to:{c:6},ms:1400},{to:{a:1,b:-1,c:-2},ms:1600}];},
  draw:function(F,P){F._bx=[];var a=P.a,b=P.b,c=P.c,e2=eqn(a,b,c),html,box;
   drawL(F,2,3,6,"g-curve");lblL(F,2,3,6,"2x + 3y = 6","g-readA","left");
   html="<b>L₁: "+eqn(2,3,6)+"</b><br><b>L₂: "+e2+"</b><br>";
   if(a===0&&b===0){return {box:"0 = "+num(c,0)+" is not a line: change a₂ or b₂",html:html+"<b class='noc'>This is not a line</b>: there is no "+I("x")+" or "+I("y")+". Make "+I("a")+"₂ or "+I("b")+"₂ different from 0."};}
   var D=2*b-a*3;
   drawL(F,a,b,c,D===0&&same(2,3,6,a,b,c)?"g-run":"g-sec");if(!(D===0&&same(2,3,6,a,b,c)))lblL(F,a,b,c,plain(e2),"g-readB","right");
   html+=I("D")+" = "+I("a")+"₁"+I("b")+"₂ "+MINUS+" "+I("a")+"₂"+I("b")+"₁ = 2·"+pn(b)+" "+MINUS+" "+pn(a)+"·3 = <b>"+num(D,0)+"</b><br>";
   if(D!==0){var X=meet(2,3,6,a,b,c),ps=pt(X),xs=fr(X.xn,X.d),ys=fr(X.yn,X.d);F.dot(X.x,X.y,"g-dot",4);bestLbl(F,X.x,X.y,ps,"g-read",[[2,3,6],[a,b,c]]);
     html+="<b class='okc'>"+I("D")+" ≠ 0: one meeting point "+ps+"</b>"+(inside(F,X.x,X.y)?"":", outside the picture")+".<br>Check: 2·"+pf(xs)+" + 3·"+pf(ys)+" = 6 ✓ and "+num(a,0)+"·"+pf(xs)+" + "+pn(b)+"·"+pf(ys)+" = "+num(c,0)+" ✓";
     box="D = "+num(D,0)+" ≠ 0: they meet at "+ps;}
   else if(same(2,3,6,a,b,c)){var lam=fr(a,2);html+="<b class='okc'>"+I("D")+" = 0</b>, and "+(lam==="1"?"L₂ is the same equation as L₁":"L₂ is "+lam+" × L₁ (every number, including the right-hand side)")+": <b class='okc'>coincident</b>, every point is common.";
     box="D = 0: "+(lam==="1"?"L₂ is L₁":"L₂ = "+lam+" × L₁")+", coincident (the same line)";}
   else{html+="<b class='noc'>"+I("D")+" = 0</b>: the numbers in front of "+I("x")+" and "+I("y")+" are in the same ratio, but the right-hand side is not. <b class='noc'>Parallel: no common point.</b>";
     box="D = 0: parallel, no common point";}
   return {box:box,html:html};}},

 /* Key idea 3: one point on each line (two parametric lines), or a parametric line and a Cartesian line */
 param:{aria:"interactive graph of two parametric lines with a moving point on each",frame:{xmin:-1.5,xmax:7.78,ymin:-1,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"s",min:-1,max:4,step:.25,value:0,dec:2},{id:"t",min:-1,max:4,step:.25,value:0,dec:2}],
  choice:{id:"mode",label:"which lines",options:["two parametric lines","parametric and Cartesian"],value:"two parametric lines"},
  fix:function(P,set){set("s",Math.round(P.s*4)/4);set("t",Math.round(P.t*4)/4);},
  tour:function(P){return P.mode==="two parametric lines"?[{to:{s:0,t:0},ms:500},{to:{s:3,t:2},ms:3200}]:[{to:{t:0},ms:500},{to:{t:2},ms:2600}];},
  draw:function(F,P){F._bx=[];var s=P.s,t=P.t,html,box;
   if(P.mode==="two parametric lines"){
    F.line(-1.5,-.5,7.78,8.78,"g-curve");F.line(6.25,-2.5,1.5,7,"g-sec");
    F.line(0,1,1,2,"g-vecA");F.line(5,0,4,2,"g-vecB");
    F.dot(0,1,"g-open",3);F.dot(5,0,"g-open",3);F.label(0,1,"(0, 1)","g-lbl",7,12);F.label(5,0,"(5, 0)","g-lbl",7,-4);
    F.label(1.6,2.6,"L₁","g-readA",-8,-2,"end");F.label(4.2,1.6,"L₂","g-readB",8,4);
    var P1=[s,1+s],P2=[5-t,2*t],hit=s===3&&t===2;
    F.dot(P1[0],P1[1],"g-dot",4.4);F.dot(P2[0],P2[1],"g-dot2",4);
    html="<b>L₁</b> at "+I("s")+" = "+num(s)+": ("+I("s")+", 1 + "+I("s")+") = <b>("+num(P1[0])+", "+num(P1[1])+")</b><br><b>L₂</b> at "+I("t")+" = "+num(t)+": (5 "+MINUS+" "+I("t")+", 2"+I("t")+") = <b>("+num(P2[0])+", "+num(P2[1])+")</b><br>";
    if(hit){bestLbl(F,3,4,"(3, 4)","g-read",[[1,-1,-1],[2,1,10]]);html+="<b class='okc'>Both points are (3, 4): the lines meet here, at "+I("s")+" = 3 on L₁ and "+I("t")+" = 2 on L₂.</b>";box="s = 3, t = 2: both points are (3, 4), the lines meet";}
    else{html+=(P1[0]===P2[0]?"The "+I("x")+"-coordinates are equal, but the "+I("y")+"-coordinates are not: d":"D")+"ifferent points. To find the meeting point, solve "+I("s")+" = 5 "+MINUS+" "+I("t")+" and 1 + "+I("s")+" = 2"+I("t")+".";
      box="L₁: ("+num(P1[0])+", "+num(P1[1])+")   L₂: ("+num(P2[0])+", "+num(P2[1])+")   different points";}
    if(!inside(F,P1[0],P1[1])||!inside(F,P2[0],P2[1]))html+="<br>(A point is outside the picture.)";
   } else {
    F.line(-1.5,-3.5,7.78,5.78,"g-curve");F.line(-1.5,4.75,7.78,.11,"g-sec");
    F.label(6.2,4.2,"x − y = 2","g-readA",-4,0,"end");F.label(0.7,4.45,"L: x = 2t, y = 4 − t","g-readB",0,0,"start");
    var X=2*t,Y=4-t,v=3*t-4,ok=v===2;F.dot(X,Y,ok?"g-dot":"g-dot2",4.4);
    html="<b>L: "+I("x")+" = 2"+I("t")+", "+I("y")+" = 4 "+MINUS+" "+I("t")+"</b> and the line <b>"+I("x")+" "+MINUS+" "+I("y")+" = 2</b> (only "+I("t")+" is used here)<br>At "+I("t")+" = "+num(t)+": (2"+I("t")+", 4 "+MINUS+" "+I("t")+") = <b>("+num(X)+", "+num(Y)+")</b><br>Put it into "+I("x")+" "+MINUS+" "+I("y")+": 2"+I("t")+" "+MINUS+" (4 "+MINUS+" "+I("t")+") = 3"+I("t")+" "+MINUS+" 4 = "+num(v)+" ";
    if(ok){bestLbl(F,4,2,"(4, 2)","g-read",[[1,-1,2],[1,2,8]]);html+="✓ <b class='okc'>so "+I("t")+" = 2 and the lines meet at (4, 2).</b>";box="t = 2: 3t − 4 = 2 ✓, the lines meet at (4, 2)";}
    else{html+="≠ 2: this point is not on "+I("x")+" "+MINUS+" "+I("y")+" = 2. Solve 3"+I("t")+" "+MINUS+" 4 = 2.";box="t = "+num(t)+": point ("+num(X)+", "+num(Y)+"), 3t − 4 = "+num(v)+" ≠ 2";}
    if(!inside(F,X,Y))html+="<br>(The point is outside the picture.)";
   }
   return {box:box,html:html};}},

 /* Key idea 4: L1 x − y = 1 and L2 x + 2y = 7 fixed (meet at (3, 2)), L3 ax + by = c */
 three:{aria:"interactive graph of three lines: concurrent or forming a triangle",frame:{xmin:-3,xmax:9.38,ymin:-2,ymax:6,xlab:1,ylab:1},
  sliders:[{id:"a",min:-3,max:3,step:1,value:3,dec:0},{id:"b",min:-3,max:3,step:1,value:-1,dec:0},{id:"c",min:-8,max:8,step:1,value:7,dec:0}],
  fix:function(P,set){set("a",Math.round(P.a));set("b",Math.round(P.b));set("c",Math.round(P.c));},
  tour:function(){return [{to:{a:3,b:-1,c:7},ms:600},{to:{c:3},ms:1800},{to:{c:3},ms:1200},{to:{a:1,b:1},ms:1600},{to:{c:5},ms:1400},{to:{c:5},ms:1200},{to:{a:1,b:-1,c:-2},ms:1600},{to:{a:3,b:-1,c:7},ms:1600}];},
  draw:function(F,P){F._bx=[];var a=P.a,b=P.b,c=P.c,e3=eqn(a,b,c),html,box;
   drawL(F,1,-1,1,"g-curve");drawL(F,1,2,7,"g-curve");lblL(F,1,-1,1,"L₁","g-readA","right");lblL(F,1,2,7,"L₂","g-readA","left");
   F.dot(3,2,"g-dot",4);
   html="<b>L₁: "+eqn(1,-1,1)+"</b>, <b>L₂: "+eqn(1,2,7)+"</b>, <b>L₃: "+e3+"</b><br>L₁ and L₂ meet at <b>(3, 2)</b> (subtract: 3"+I("y")+" = 6).<br>";
   if(a===0&&b===0){bestLbl(F,3,2,"(3, 2)","g-read",[[1,-1,1],[1,2,7]].concat(a||b?[[a,b,c]]:[]));return {box:"L₃: 0 = "+num(c,0)+" is not a line: change a or b",html:html+"<b class='noc'>L₃ is not a line</b>: make "+I("a")+" or "+I("b")+" different from 0."};}
   drawL(F,a,b,c,"g-sec");lblL(F,a,b,c,"L₃","g-readB","right");
   var v=3*a+2*b;html+="Put (3, 2) into L₃: "+pn(a)+"·3 + "+pn(b)+"·2 = "+num(v,0)+" ";
   if(same(1,-1,1,a,b,c)||same(1,2,7,a,b,c)){bestLbl(F,3,2,"(3, 2)","g-read",[[1,-1,1],[1,2,7]].concat(a||b?[[a,b,c]]:[]));var w=same(1,-1,1,a,b,c)?"L₁":"L₂";html+="= "+num(c,0)+" ✓, but <b class='noc'>L₃ is the same line as "+w+"</b> (coincident). Choose a different third line.";box="L₃ is the same line as "+w+": choose another line";}
   else if(v===c){bestLbl(F,3,2,"(3, 2)","g-read",[[1,-1,1],[1,2,7]].concat(a||b?[[a,b,c]]:[]));html+="= "+num(c,0)+" ✓. <b class='okc'>L₃ passes through (3, 2): the three lines are concurrent.</b>";box="L₃ passes through (3, 2): the lines are concurrent";}
   else{var A=meet(1,-1,1,a,b,c),B=meet(1,2,7,a,b,c);html+="≠ "+num(c,0)+": <b class='noc'>not concurrent</b>.<br>";
     if(!A||!B){bestLbl(F,3,2,"(3, 2)","g-read",[[1,-1,1],[1,2,7]].concat(a||b?[[a,b,c]]:[]));var q=!A?"L₁":"L₂";html+="L₃ is parallel to "+q+", so there is no triangle.";box="Not concurrent: L₃ is parallel to "+q+", no triangle";}
     else{el("polygon",{"class":"g-shadeA",points:[[3,2],[A.x,A.y],[B.x,B.y]].map(function(q){return F.sx(q[0]).toFixed(1)+","+F.sy(q[1]).toFixed(1);}).join(" ")},F.dyn);
       F.dot(A.x,A.y,"g-dot2",4);F.dot(B.x,B.y,"g-dot2",4);
       var out=!inside(F,A.x,A.y)||!inside(F,B.x,B.y);
       html+="They form a triangle with vertices <b>(3, 2)</b>, <b>"+pt(A)+"</b> (L₁ and L₃) and <b>"+pt(B)+"</b> (L₂ and L₃)"+(out?"; a vertex is outside the picture.":".");
       box="Triangle: (3, 2), "+pt(A)+", "+pt(B);
       bestLbl(F,3,2,"(3, 2)","g-read",[[1,-1,1],[1,2,7]].concat(a||b?[[a,b,c]]:[]));bestLbl(F,A.x,A.y,pt(A),"g-readB",[[1,-1,1],[a,b,c]]);bestLbl(F,B.x,B.y,pt(B),"g-readB",[[1,2,7],[a,b,c]]);}
   }
   return {box:box,html:html};}}
};
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_v4" */
  var mark='[data-s67="s6_m5_v4"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
