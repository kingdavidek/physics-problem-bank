/* s7_m3_s1: the graphs of S7_M3_S1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
var EXPLORERS=(function(){
 var HX=[1,2,3,4,5,6,7,8],HY=[52,55,61,64,70,71,78,81];
 var RM=59/14,RP=66.5-RM*4.5; /* least squares line of the revision data: m = 4.2143, p = 47.536 */
 function fx(v,d){var s=(Math.round(v*Math.pow(10,d))/Math.pow(10,d)).toFixed(d);if(+s===0)s=(0).toFixed(d);return s.replace("-",MINUS);}
 function ex2(v){return Math.abs(v*100-Math.round(v*100))<1e-9;}
 function mean(a){var s=0;a.forEach(function(v){s+=v;});return s/a.length;}
 function pear(X,Y){var mx=mean(X),my=mean(Y),sxy=0,sxx=0,syy=0;for(var i=0;i<X.length;i++){sxy+=(X[i]-mx)*(Y[i]-my);sxx+=(X[i]-mx)*(X[i]-mx);syy+=(Y[i]-my)*(Y[i]-my);}return sxy/Math.sqrt(sxx*syy);}
 /* fixed points for the r explorer: 30 symmetric x-values and one fixed noise sample */
 var NX=[],i;for(i=0;i<30;i++)NX.push(-2.4+4.8*i/29);
 var NZ=[-1.09,0.78,-0.38,0.30,0.34,-1.95,0.50,-0.97,-1.24,1.12,-1.61,-1.59,-0.84,1.41,0.92,-0.17,1.81,-0.76,-1.80,0.67,0.22,0.35,-1.10,0.56,0.31,-1.25,0.54,0.28,1.42,-0.40];
 function stdz(a){var m=mean(a),s=0;a.forEach(function(v){s+=(v-m)*(v-m);});s=Math.sqrt(s/a.length);return a.map(function(v){return (v-m)/s;});}
 var XS=stdz(NX);
 function orth(a){var m=mean(a),b=a.map(function(v){return v-m;}),k=0,kk=0;for(var j=0;j<b.length;j++){k+=b[j]*XS[j];kk+=XS[j]*XS[j];}return stdz(b.map(function(v,j){return v-k/kk*XS[j];}));}
 var ZS=orth(NZ),QS=orth(NX.map(function(v){return v*v;}));
 function band(r){var a=Math.abs(r),dir=r>0?"positive":"negative";
  if(a===1)return "perfect "+dir+" linear correlation";
  if(a>0.8)return "strong "+dir+" linear correlation";
  if(a>=0.5)return "moderate "+dir+" linear correlation";
  if(a>=0.1)return "weak "+dir+" linear correlation";
  if(a===0)return "no linear correlation";
  return "very weak: almost no linear correlation";}
 function line(m,p){return m===0?I("y")+" = "+fx(p,1):I("y")+" = "+fx(m,2)+I("x")+" + "+fx(p,1);}
 return {
 meanpt:{aria:"interactive scatter diagram of hours of revision and test scores with a ninth student and the mean point G",
  frame:{xmin:0,xmax:9,ymin:40,ymax:100,xlab:1,ylab:10,ystep:10,xname:"hours",yname:"score"},
  sliders:[{id:"h",label:"hours",min:0,max:9,step:.5,value:2,dec:1},{id:"s",label:"score",min:40,max:100,step:1,value:85,dec:0}],
  fix:function(P,set){set("h",Math.round(P.h*2)/2);set("s",Math.round(P.s));},
  tour:function(){return [{to:{h:2,s:85}},{to:{h:8,s:45},ms:1800},{to:{h:6,s:73},ms:1600},{to:{h:0,s:47}},{to:{h:2,s:85},ms:1600}];},
  draw:function(F,P){var h=P.h,s=P.s,j;
   for(j=0;j<8;j++)F.dot(HX[j],HY[j],"g-dot",3.6);
   F.dot(h,s,"g-dot2",4.6);F.label(h,s,"new",'g-readB',7,-5);
   var nx=36+h,ny=532+s,gx=nx/9,gy=ny/9;
   F.dot(4.5,66.5,"g-open",3.2);
   F.dot(gx,gy,"g-dot2",2.2);var c=F.dot(gx,gy,"g-open",6);
   F.label(gx,gy,"G","g-readB",-16,-6);
   var out=Math.abs(s-(RM*h+RP))>10;
   var xe=ex2(gx)?" = ":" ≈ ",ye=ex2(gy)?" = ":" ≈ ";
   var txt=out?"The new point is far from the line that the other points follow: it is an <b>outlier</b>.":"The new point follows the trend of the others: the points still rise close to a line.";
   return {box:"G("+fx(gx,2).replace(/\.?0+$/,"")+", "+fx(gy,2).replace(/\.?0+$/,"")+")"+(out?"    the new point is an outlier":""),
    html:"Ninth student: <b>"+fx(h,1).replace(/\.0$/,"")+(h===1?" hour":" hours")+", score "+s+"</b><br>"+I("x̄")+" = (36 + "+fx(h,1).replace(/\.0$/,"")+")/9"+xe+fx(gx,2).replace(/\.?0+$/,"")+"<br>"+I("ȳ")+" = (532 + "+s+")/9"+ye+fx(gy,2).replace(/\.?0+$/,"")+"<br>Mean point <b>G("+fx(gx,2).replace(/\.?0+$/,"")+", "+fx(gy,2).replace(/\.?0+$/,"")+")</b>. With the 8 students it was (4.5, 66.5), the open circle.<br>"+txt};}},

 corr:{aria:"interactive scatter diagram of 30 points with a chosen correlation coefficient r",
  frame:{xmin:-2.7,xmax:2.7,ymin:-2.7,ymax:2.7,xlab:10,ylab:10},
  sliders:[{id:"r",min:-1,max:1,step:.05,value:.6,dec:2}],
  choice:{id:"mode",label:"pattern",options:["points near a line","points on a curve"],value:"points near a line"},
  fix:function(P,set){set("r",Math.round(P.r*20)/20);},
  tour:function(){return [{to:{r:.9}},{to:{r:.6}},{to:{r:.3}},{to:{r:0}},{to:{r:-.6},ms:1600},{to:{r:-1}},{to:{r:.6},ms:1800}];},
  draw:function(F,P){var t=P.r,c=Math.sqrt(Math.max(0,1-t*t)),curve=P.mode==="points on a curve";
   var Y=XS.map(function(v,j){return t*v+c*(curve?QS[j]:ZS[j]);});
   var r=pear(NX,Y),rr=Math.round(r*100)/100;if(Math.abs(rr)<1e-9)rr=0;
   if(Math.abs(rr)>=0.1){var sx=Math.sqrt(mean(NX.map(function(v){return v*v;}))-0),b=rr*1/sx;F.line(-2.7,-2.7*b,2.7,2.7*b,"g-curve2");}
   for(var j=0;j<30;j++)F.dot(NX[j],Y[j],"g-dot2",3.2);
   var st=band(rr),extra;
   if(Math.abs(rr)===1)extra="All the points are on a straight line.";
   else if(curve)extra="The points lie exactly on a curve, so the two quantities are linked, but <i>r</i> only measures how close the points are to a straight line.";
   else if(rr===0)extra="The points show no rising or falling trend.";
   else extra="The points "+(rr>0?"rise":"fall")+" from left to right"+(Math.abs(rr)>0.8?", close to a line.":Math.abs(rr)>=0.5?", spread around a line.":Math.abs(rr)>=0.1?", but they are widely spread.":", but only very slightly.");
   return {box:I("r").replace(/<\/?i>/g,"")+" = "+fx(rr,2)+": "+st,html:"<b>"+I("r")+" = "+fx(rr,2)+"</b>: "+st+".<br>"+extra+(Math.abs(rr)>=0.1&&Math.abs(rr)<1?" The dashed line is the regression line.":"")};}},

 fit:{aria:"interactive graph: a line y = m x + p over the revision data, with the vertical distances from the points to the line",
  frame:{xmin:0,xmax:9,ymin:30,ymax:100,xlab:1,ylab:10,ystep:10,xname:"hours",yname:"score"},
  sliders:[{id:"m",min:0,max:8,step:.01,value:3,dec:2},{id:"p",min:20,max:80,step:.1,value:55,dec:1}],
  fix:function(P,set){set("m",Math.round(P.m*100)/100);set("p",Math.round(P.p*10)/10);},
  tour:function(){return [{to:{m:0,p:66.5}},{to:{m:8,p:30.5},ms:1800},{to:{m:3,p:53},ms:1600},{to:{m:4.21,p:47.5},ms:1600},{to:{m:3,p:55}}];},
  draw:function(F,P){var m=P.m,p=P.p,S=0,j;
   F.path(function(x){return RM*x+RP;},"g-curve2");
   F.path(function(x){return m*x+p;},"g-curve");
   for(j=0;j<8;j++){var yl=m*HX[j]+p;S+=(HY[j]-yl)*(HY[j]-yl);F.line(HX[j],HY[j],HX[j],yl,"g-run");}
   for(j=0;j<8;j++)F.dot(HX[j],HY[j],"g-dot",3.6);
   F.dot(4.5,66.5,"g-open",5);F.label(4.5,66.5,"G","g-readB",-14,-6);
   var v=Math.round((4.5*m+p)*1000)/1000,d=Math.round((v-66.5)*1000)/1000;
   var gl=Math.abs(d)<1e-9?"it passes through G(4.5, 66.5).":fx(Math.abs(d),3).replace(/\.?0+$/,"")+(d>0?" above":" below")+" G(4.5, 66.5).";
   var best=(Math.abs(m-4.21)<1e-9&&Math.abs(p-47.5)<1e-9);
   var off=false;for(j=0;j<8;j++){var yy=m*HX[j]+p;if(yy<30||yy>100)off=true;}
   return {box:line(m,p).replace(/<\/?i>/g,"")+"    total of squares = "+fx(S,2),
    html:"<b>Your line: "+line(m,p)+"</b>"+(m===0?" (slope 0: a horizontal line)":"")+"<br>At "+I("x")+" = 4.5 it gives "+fx(v,3).replace(/\.?0+$/,"")+": "+gl+"<br>Total of the squared vertical distances: <b>"+fx(S,2)+"</b>."+(off?" (Part of the line is off the graph.)":"")+"<br>"+
     (best?"This is the <b>regression line</b>, with <i>m</i> and <i>p</i> rounded to 3 significant figures (8.07 with the unrounded values).":"The regression line "+I("y")+" = 4.21"+I("x")+" + 47.5 (dashed) gives 8.07, the smallest total.")};}},

 predict:{aria:"interactive graph: predictions from the regression line y = 4.21x + 47.5, inside and outside the data",
  frame:{xmin:0,xmax:25,ymin:0,ymax:160,xstep:5,xlab:5,ystep:20,ylab:20,xname:"hours",yname:"score"},
  sliders:[{id:"x",min:0,max:25,step:.5,value:5.5,dec:1}],
  fix:function(P,set){set("x",Math.round(P.x*2)/2);},
  tour:function(){return [{to:{x:5.5}},{to:{x:1}},{to:{x:8}},{to:{x:12.5},ms:1600},{to:{x:20},ms:1600},{to:{x:0},ms:1800},{to:{x:5.5}}];},
  draw:function(F,P){var x=P.x,k=Math.round(2*x),Y1000=2105*k+47500,y=Y1000/1000,yr=Math.floor((Y1000+50)/100)/10,j;
   F.line(1,0,8,0,"g-okbar");F.line(0,100,25,100,"g-dash");F.label(25,100,"100","g-lbl",-4,-4,"end");
   F.path(function(t){return 4.21*t+47.5;},"g-curve");
   for(j=0;j<8;j++)F.dot(HX[j],HY[j],"g-dot",3);
   F.line(x,0,x,y,"g-cursor");F.dot(x,y,"g-dot2",4.4);
   var xs=fx(x,1).replace(/\.0$/,""),exact=(Y1000%100===0);
   var calc=I("y")+" = 4.21 × "+xs+" + 47.5 = "+(exact?fx(y,1):String(y).replace(/0+$/,"")+" ≈ "+fx(yr,1));
   var inside=x>=1&&x<=8;
   var com=inside?"<b>Interpolation</b>: "+xs+" is inside the data [1, 8] and "+I("r")+" ≈ 0.995, so the prediction is reliable."
     :"<b>Extrapolation</b>: "+xs+" is outside the data [1, 8], so the prediction is risky: the trend may not continue.";
   if(x===0)com+=" At "+I("x")+" = 0 the line gives the intercept "+I("p")+" = 47.5.";
   if(yr>100)com+=" A score of "+fx(yr,1)+" is impossible for a test out of 100.";
   return {box:"x = "+xs+": y "+(exact?"= ":"≈ ")+fx(yr,1)+"   "+(inside?"interpolation":"extrapolation")+(yr>100?", above 100":""),
    html:I("x")+" = "+xs+(x===1?" hour: ":" hours: ")+calc+" points.<br>"+com};}}
 };
})();
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m3_s1" */
  var mark='[data-s67="s7_m3_s1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
