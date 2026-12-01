/* 5p_bivariate_statistics: the graphs of a lesson written without a sheet (Phase 5, plan section 20). The engine (frame,
   controls, helpers) is the sheets' own, as in s7_m5_i4.js; the explorers below are this lesson's. */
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

/* ---------- helpers ---------- */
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
/* ---------- 5p_bivariate_statistics ---------- */
/* the cars of the lesson: age in years, price in thousands of euros; G(4.5, 13), s_xy = -8, s_x^2 = 5.25 */
var CX=[1,2,3,4,5,6,7,8],CY=[18.6,16.4,15.8,13.2,12.0,11.4,8.8,7.8];
function mean(a){var s=0;a.forEach(function(v){s+=v;});return s/a.length;}
function stats(X,Y){var mx=mean(X),my=mean(Y),sxy=0,sxx=0,syy=0;for(var i=0;i<X.length;i++){sxy+=(X[i]-mx)*(Y[i]-my);sxx+=(X[i]-mx)*(X[i]-mx);syy+=(Y[i]-my)*(Y[i]-my);}
  var n=X.length;sxy/=n;sxx/=n;syy/=n;var m=sxy/sxx;return {mx:mx,my:my,sxy:sxy,sxx:sxx,syy:syy,m:m,p:my-m*mx,r:sxy/Math.sqrt(sxx*syy)};}
var CS=stats(CX,CY);
function lin(m,p,d){var c=Math.abs(m-1)<1e-9?"":Math.abs(m+1)<1e-9?MINUS:num(m,d);return Math.abs(m)<1e-9?I("y")+" = "+num(p,d):I("y")+" = "+c+I("x")+(p<0?" − "+num(-p,d):" + "+num(p,d));}
function band(r){var a=Math.abs(r),dir=r>0?"positive":"negative";if(a>0.8)return "strong "+dir;if(a>=0.5)return "moderate "+dir;if(a>=0.1)return "weak "+dir;return "almost no";}
function sqsum(X,Y,m,p){var S=0;for(var i=0;i<X.length;i++){var e=Y[i]-(m*X[i]+p);S+=e*e;}return S;}
var CARS={xmin:0,xmax:10,ymin:0,ymax:22,xlab:2,ylab:4,ystep:2,xname:"age",yname:"price"};
var EXPLORERS={
 /* Key idea 1: the scatter diagram and the mean point, with a ninth car */
 scatter:{aria:"interactive scatter diagram of the ages and prices of eight cars, a ninth car you place, and the mean point G",
  frame:CARS,
  sliders:[{id:"a",label:"age of the new car",min:0,max:10,step:.5,value:9,dec:1},{id:"v",label:"its price",min:2,max:22,step:.2,value:6.2,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);set("v",Math.round(P.v*5)/5);},
  tour:function(){return [{to:{a:9,v:6.2}},{to:{a:2,v:6},ms:1800},{to:{a:9,v:20},ms:1800},{to:{a:9,v:6.2},ms:1400}];},
  draw:function(F,P){var a=P.a,v=P.v,X=CX.concat([a]),Y=CY.concat([v]),gx=mean(X),gy=mean(Y),out=Math.abs(v-(CS.m*a+CS.p))>2.5;
   CX.forEach(function(x,i){F.dot(x,CY[i],"g-dot",3.6);});F.dot(a,v,"g-dot2",4.6);F.label(a,v,"new","g-readB",7,-5);
   F.dot(4.5,13,"g-dotF",2.6);F.dot(gx,gy,"g-open",6);F.label(gx,gy,"G","g-readA",-15,-7);
   var html="Ninth car: <b>"+num(a,1)+" years, "+num(v,1)+" thousand €</b>.<br>"+I("x̄")+" = (36 + "+num(a,1)+") ÷ 9 "+eqs(gx,2)+", "+I("ȳ")+" = (104 + "+num(v,1)+") ÷ 9 "+eqs(gy,2)+
    ": <b>G("+num(gx,2)+", "+num(gy,2)+")</b>. With eight cars it was (4.5, 13) (grey dot).<br>"+
    (out?"The new car is far from the trend of the others: it is an <b>outlier</b>.":"The new car follows the trend: older cars are cheaper.");
   return {box:"G("+num(gx,2)+", "+num(gy,2)+")"+(out?"   outlier":""),html:html};}},

 /* Key idea 2: a line by eye through G */
 eyeline:{aria:"interactive scatter diagram of the cars with a line through the mean point G whose slope you choose, and the vertical distances from the points to the line",
  frame:CARS,
  sliders:[{id:"m",label:"slope of your line",min:-3,max:0,step:.05,value:-1,dec:2}],
  fix:function(P,set){set("m",Math.round(P.m*20)/20);},
  tour:function(){return [{to:{m:0},ms:1200},{to:{m:-3},ms:2600},{to:{m:-1.5},ms:1600}];},
  draw:function(F,P){var m=P.m,p=13-4.5*m,S=sqsum(CX,CY,m,p),Smin=sqsum(CX,CY,CS.m,CS.p);
   F.path(function(x){return CS.m*x+CS.p;},"g-curve2");F.path(function(x){return m*x+p;},"g-curve");
   CX.forEach(function(x,i){F.line(x,CY[i],x,m*x+p,"g-run");F.dot(x,CY[i],"g-dot",3.6);});F.dot(4.5,13,"g-open",6);F.label(4.5,13,"G","g-readA",8,-8);
   var html="<b>Your line through G: "+lin(m,p,2)+"</b>. Sum of the squared vertical distances: <b>"+num(S,2)+"</b>."+
    "<br>The least squares line (dashed) gives "+num(Smin,2)+", the smallest sum for any line"+(Math.abs(m-CS.m)<.03?": your line is very close to it.":".");
   return {box:"sum of squares = "+num(S,2),html:html};}},

 /* Key idea 3: the covariance as signed rectangles, and the least squares line; the 8-year-old car can move */
 lsq:{aria:"interactive scatter diagram of the cars with the rectangles from G to each point, positive or negative, and the least squares line",
  frame:CARS,
  sliders:[{id:"v",label:"price of the 8-year-old car",min:4,max:20,step:.2,value:7.8,dec:1}],
  fix:function(P,set){set("v",Math.round(P.v*5)/5);},
  tour:function(){return [{to:{v:20},ms:2600},{to:{v:4},ms:2400},{to:{v:7.8},ms:1200}];},
  draw:function(F,P){var Y=CY.slice(0,7).concat([P.v]),s=stats(CX,Y);
   CX.forEach(function(x,i){var x0=F.sx(s.mx),y0=F.sy(s.my),x1=F.sx(x),y1=F.sy(Y[i]),pos=(x-s.mx)*(Y[i]-s.my)>0;
    el("rect",{"class":pos?"g-fillB":"g-fillA",x:Math.min(x0,x1),y:Math.min(y0,y1),width:Math.abs(x1-x0),height:Math.abs(y1-y0)},F.dyn);});
   F.line(s.mx,0,s.mx,22,"g-dash");F.line(0,s.my,10,s.my,"g-dash");F.path(function(x){return s.m*x+s.p;},"g-curve");
   CX.forEach(function(x,i){F.dot(x,Y[i],i===7?"g-dot2":"g-dot",i===7?4.4:3.6);});F.label(s.mx,s.my,"G","g-readA",6,-6);
   var html=I("s")+"<sub>"+I("xy")+"</sub> "+eqs(s.sxy,3)+": the blue rectangles (product negative) "+(s.sxy<0?"outweigh":"no longer outweigh")+" the teal ones. "+I("s")+"<sub>"+I("x")+"</sub>² = 5.25."+
    "<br><b>"+I("m")+" = "+I("s")+"<sub>"+I("xy")+"</sub> ÷ "+I("s")+"<sub>"+I("x")+"</sub>² "+eqs(s.m,3)+"</b>, "+I("p")+" = "+I("ȳ")+" − "+I("m")+I("x̄")+" "+eqs(s.p,3)+": "+lin(s.m,s.p,3)+". "+I("r")+" "+eqs(s.r,3)+"."+
    (P.v>12?" The moved car is an outlier: it pulls the line and weakens "+I("r")+".":"");
   return {box:lin(s.m,s.p,3).replace(/<\/?i>/g,"")+"   r "+eqs(s.r,3),html:html};}},

 /* Key idea 4: r and the coefficient of determination r^2 */
 rdet:{aria:"interactive scatter diagram of twenty points around a line, with a spread you choose, and the values of r and r squared",
  frame:{xmin:0,xmax:10,ymin:0,ymax:12,xlab:2,ylab:2,ystep:2},
  sliders:[{id:"s",label:"spread of the points",min:0,max:3,step:.1,value:1,dec:1}],
  fix:function(P,set){set("s",Math.round(P.s*10)/10);},
  tour:function(){return [{to:{s:0},ms:1200},{to:{s:3},ms:3000},{to:{s:1},ms:1400}];},
  draw:function(F,P){var X=[],Z=[.42,-1.1,.83,-.31,1.52,-.72,.05,-1.64,.97,.21,-.48,1.21,-.9,.36,-.12,1.68,-1.31,.6,-.25,-.75],i;
   for(i=0;i<20;i++)X.push(.5+i*.47);var Y=X.map(function(x,j){return 2+.8*x+P.s*Z[j];}),s=stats(X,Y),r2=s.r*s.r;
   F.path(function(x){return s.m*x+s.p;},"g-curve");X.forEach(function(x,j){F.dot(x,Y[j],"g-dot2",3.2);});
   var html="<b>"+I("r")+" "+eqs(s.r,3)+"</b>: "+band(s.r)+" linear correlation. <b>"+I("r")+"² "+eqs(r2,3)+"</b>: "+(r2>1-1e-9?"all the variation of "+I("y")+" is explained by the line: every point is on it.":"about "+Math.round(r2*100)+" % of the variation of "+I("y")+" is explained by the line; the rest is the spread of the points around it.");
   return {box:"r "+eqs(s.r,3)+",  r² "+eqs(r2,3),html:html};}},

 /* Key idea 5: a linear or an exponential model */
 models:{aria:"interactive scatter diagram of a growing population with a linear or an exponential model and a forecast",
  frame:{xmin:0,xmax:8,ymin:0,ymax:60,xlab:1,ylab:10,ystep:10,xname:"t",yname:"N"},
  sliders:[{id:"t",label:"forecast for t",min:0,max:8,step:.5,value:7,dec:1}],
  choice:{id:"mode",label:"model",options:["linear","exponential"],value:"linear"},
  fix:function(P,set){set("t",Math.round(P.t*2)/2);},
  tour:function(){return [{to:{t:8},ms:1200},{to:{t:3},ms:1800},{to:{t:7},ms:1400}];},
  draw:function(F,P){var T=[0,1,2,3,4,5,6],N=[3.0,4.4,6.9,10.1,15.6,23.0,35.2],lnN=N.map(Math.log),L=stats(T,N),E=stats(T,lnN),a=Math.exp(E.p),b=E.m,ex=P.mode==="exponential";
   var f=ex?function(x){return a*Math.exp(b*x);}:function(x){return L.m*x+L.p;},y=f(P.t);
   F.path(f,"g-curve");T.forEach(function(x,j){F.dot(x,N[j],"g-dot2",3.6);});F.line(P.t,0,P.t,Math.min(y,60),"g-cursor");F.dot(P.t,y,"g-dot",4.4);
   var html=(ex?"<b>Exponential model: "+I("N")+" = "+num(a,2)+" e<sup>"+num(b,3)+I("t")+"</sup></b>, from the line of ln "+I("N")+" against "+I("t")+": "+I("r")+"² "+eqs(E.r*E.r,4)+".":
     "<b>Linear model: "+lin(L.m,L.p,2).replace(I("y"),I("N")).replace(I("x"),I("t"))+"</b>: "+I("r")+"² "+eqs(L.r*L.r,3)+". The points curve away from the line.")+
    "<br>Forecast for "+I("t")+" = "+num(P.t,1)+": <b>"+I("N")+" "+eqs(y,3)+"</b>"+(P.t>6?" (outside the data: an extrapolation).":".");
   return {box:(ex?"exponential":"linear")+": N("+num(P.t,1)+") "+eqs(y,3),html:html};}},

 /* Key idea 6: predictions inside and outside the data */
 predict:{aria:"interactive graph of the least squares line of the cars, with a prediction for an age you choose, inside or outside the data",
  frame:{xmin:0,xmax:16,ymin:-6,ymax:22,xlab:2,ylab:4,ystep:2,xname:"age",yname:"price"},
  sliders:[{id:"x",label:"age",min:0,max:16,step:.5,value:5.5,dec:1}],
  fix:function(P,set){set("x",Math.round(P.x*2)/2);},
  tour:function(){return [{to:{x:1},ms:1200},{to:{x:8},ms:1600},{to:{x:16},ms:2200},{to:{x:5.5},ms:1600}];},
  draw:function(F,P){var x=P.x,y=CS.m*x+CS.p,inside=x>=1&&x<=8;
   el("rect",{"class":"g-fillA",x:F.sx(1),y:F.T,width:F.sx(8)-F.sx(1),height:F.B-F.T,opacity:.35},F.dyn);
   F.path(function(t){return CS.m*t+CS.p;},"g-curve");CX.forEach(function(t,i){F.dot(t,CY[i],"g-dot2",3.2);});
   F.line(x,0,x,y,"g-cursor");F.dot(x,y,"g-dot",4.6);
   var html=lin(CS.m,CS.p,3)+": at "+I("x")+" = "+num(x,1)+", <b>"+I("y")+" "+eqs(y,2)+" thousand €</b>."+
    "<br>"+(inside?"Inside the data (ages 1 to 8, shaded): an <b>interpolation</b>, which you can trust when |"+I("r")+"| is close to 1.":
      (y<0?"<b class='noc'>A negative price is nonsense</b>: the line cannot be used this far outside the data.":"Outside the data: an <b>extrapolation</b>, less reliable the further you go."));
   return {box:"predicted price "+eqs(y,2)+(inside?"   interpolation":"   extrapolation"),html:html};}}
};
var FIGS={};

function init(){
  var mark='[data-s67="5p_bivariate_statistics"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
