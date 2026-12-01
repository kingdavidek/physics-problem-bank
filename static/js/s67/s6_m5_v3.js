/* s6_m5_v3: the graphs of S6_M5_V3, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- the explorers (V3 Circles) ---------- */
/* equal axis scales: (xmax - xmin)/294 = (ymax - ymin)/190 */
function circ(F,a,b,r,cls){var k=(F.R-F.L)/(F.o.xmax-F.o.xmin);return el("circle",{"class":cls||"g-curve",cx:F.sx(a),cy:F.sy(b),r:r*k},F.dyn);}
function r2(v){return Math.round(v*100)/100;}
function r4(v){return Math.round(v*10000)/10000;}
/* square root: exact (to 2 d.p.) or approximate */
function root(v){var s=Math.sqrt(v),t=r2(s);return {exact:Math.abs(t*t-v)<1e-9,s:t,raw:s};}
function par(v){return v<0?"("+num(v)+")":num(v);}            /* (−1.8) or 2.4 */
function sub(v,c){return c===0?par(v):"("+num(v)+(c>0?" "+MINUS+" "+num(c):" + "+num(-c))+")";} /* (4.4 − 2) */
function sqb(v,c){var s=sub(v,c);return (s.charAt(0)==="("?s:s)+"²";}
function eqC(a,b,R2,plain){var x=xm(a)+"²",y=(b===0?I("y"):"("+I("y")+signed(-b)+")")+"²",s=x+" + "+y+" = "+num(R2);return plain?s.replace(/<\/?i>/g,""):s;}
function pt(x,y){return "("+num(x)+", "+num(y)+")";}
function lin(k,v){if(k===0)return "";return " "+(k<0?MINUS:"+")+" "+(Math.abs(k)===1?"":num(Math.abs(k)))+I(v);}
function cst(k){if(k===0)return "";return " "+(k<0?MINUS:"+")+" "+num(Math.abs(k));}
var UNIT=[[1,0],[.8,.6],[.6,.8],[0,1],[-.6,.8],[-.8,.6],[-1,0],[-.8,-.6],[-.6,-.8],[0,-1],[.6,-.8],[.8,-.6]];

var EXPLORERS={
 /* Key idea 1: the equation from the centre and the radius */
 circle_eq:{aria:"interactive graph of a circle with centre (a, b) and radius r, with a point P on it",
  frame:{xmin:-8,xmax:8,ymin:-5.170,ymax:5.170,xlab:2,ylab:2},
  sliders:[{id:"a",min:-3,max:3,step:1,value:2,dec:0},{id:"b",min:-2,max:2,step:1,value:1,dec:0},{id:"r",min:1,max:3,step:.5,value:3,dec:1},
   {id:"p",label:"point <i>P</i>",min:1,max:12,step:1,value:2,dec:0}],
  fix:function(P,set){set("a",Math.round(P.a));set("b",Math.round(P.b));set("r",Math.round(P.r*2)/2);set("p",Math.min(12,Math.max(1,Math.round(P.p))));},
  tour:function(){return [{to:{a:2,b:1,r:3,p:1},ms:600},{to:{p:12},ms:4200},{to:{a:-1,b:-1},ms:1600},{to:{r:2},ms:1200},{to:{p:4},ms:2000},{to:{a:0,b:0,r:2.5},ms:1600},{to:{a:2,b:1,r:3,p:2},ms:1600}];},
  draw:function(F,P){var a=P.a,b=P.b,r=P.r,R2=r4(r*r),u=UNIT[P.p-1],dx=r2(r*u[0]),dy=r2(r*u[1]),xp=r2(a+dx),yp=r2(b+dy);
   circ(F,a,b,r,"g-curve");
   F.line(a,b,xp,b,"g-dash");F.line(xp,b,xp,yp,"g-dash");F.line(a,b,xp,yp,"g-sec");
   F.dot(a,b,"g-dot",4);F.label(a,b,"C("+num(a)+", "+num(b)+")","g-readA",dx>0?-6:6,dy>0?14:-7,dx>0?"end":"start");
   F.dot(xp,yp,"g-dot2",4.2);F.label(xp,yp,"P","g-readB",dx>=0?7:-7,dy>=0?-5:13,dx>=0?"start":"end");
   var s1=r4(dx*dx),s2=r4(dy*dy),sum=r4(s1+s2);
   var origin=(a===0&&b===0)?" This circle is centred at the origin.":"";
   var tr=[];if(a<0)tr.push(xm(a)+"² means the centre has "+I("x")+" = "+num(a));if(b<0)tr.push("("+I("y")+signed(-b)+")² means the centre has "+I("y")+" = "+num(b));
   var trap=tr.length?"<br>Watch the signs: "+tr.join("; ")+".":"";
   return {box:eqC(a,b,R2,true)+"  ·  C("+num(a)+", "+num(b)+"), r = "+num(r),
    html:"<b>"+eqC(a,b,R2)+"</b><br>Centre C("+num(a)+", "+num(b)+"), radius "+I("r")+" = "+num(r)+", so "+I("r")+"² = "+num(R2)+"."+origin+trap+
     "<br>P"+pt(xp,yp)+": "+(dx>0?num(dx)+" right":dx<0?num(-dx)+" left":"0 across")+" and "+(dy>0?num(dy)+" up":dy<0?num(-dy)+" down":"0 up")+" from C.<br>"+sqb(xp,a)+" + "+sqb(yp,b)+((a!==0||b!==0)?" = "+par(dx)+"² + "+par(dy)+"²":"")+" = "+num(s1,4)+" + "+num(s2,4)+" = "+num(sum,4)+" = "+I("r")+"², so P is on the circle."};}},

 /* Key idea 2: where a circle cuts the axes */
 circle_axes:{aria:"interactive graph of a circle and the points where it cuts the x-axis and the y-axis",
  frame:{xmin:-8,xmax:8,ymin:-5.170,ymax:5.170,xlab:2,ylab:2},
  sliders:[{id:"a",min:-3,max:3,step:1,value:1,dec:0},{id:"b",min:-2,max:2,step:1,value:-2,dec:0},{id:"r",min:.5,max:3.5,step:.5,value:2.5,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a));set("b",Math.round(P.b));set("r",Math.max(.5,Math.round(P.r*2)/2));},
  tour:function(){return [{to:{a:1,b:-2,r:2.5},ms:500},{to:{r:2},ms:1500},{to:{r:1.5},ms:1300},{to:{b:-1},ms:1300},{to:{a:0,r:3},ms:1600},{to:{a:1,b:-2,r:2.5},ms:1500}];},
  draw:function(F,P){var a=P.a,b=P.b,r=P.r,R2=r4(r*r);
   circ(F,a,b,r,"g-curve");F.dot(a,b,"g-dot",3.6);F.label(a,b,"C","g-readA",6,-6);
   function axis(isX){ /* isX: the x-axis, put y = 0 */
    var c=isX?a:b,o=isX?b:a,v=isX?"x":"y",w=isX?"y":"x",k=r4(R2-o*o),pts=[],t;
    var left=(c===0?I(v)+"²":"("+I(v)+signed(-c)+")²"),head="Put "+I(w)+" = 0: ";
    if(o!==0)t=head+left+" + "+num(r4(o*o))+" = "+num(R2)+", so "+left+" = "+num(k)+". ";else t=head+left+" = "+num(R2)+". ";
    if(k<0){t+="This is impossible (a square is never negative): <b>no point</b> on the "+I(v)+"-axis.";}
    else if(k===0){pts=[c];t+="So "+I(v)+" = "+num(c)+": <b>one point</b>, the circle touches the "+I(v)+"-axis at "+(isX?pt(c,0):pt(0,c))+".";}
    else{var q=root(k),v1=c-q.raw,v2=c+q.raw;pts=[v1,v2];var lhs=(c===0?I(v):I(v)+signed(-c));
     if(q.exact)t+=lhs+" = ±"+num(q.s)+", so "+I(v)+" = "+num(r2(v1))+" or "+I(v)+" = "+num(r2(v2))+": <b>two points</b> "+(isX?pt(r2(v1),0)+" and "+pt(r2(v2),0):pt(0,r2(v1))+" and "+pt(0,r2(v2)))+".";
     else t+=lhs+" = ±√"+num(k)+", so "+I(v)+" ≈ "+num(v1)+" or "+I(v)+" ≈ "+num(v2)+": <b>two points</b>.";}
    pts.forEach(function(z){if(isX){F.dot(z,0,"g-dot2",4);}else{F.dot(0,z,"g-dot2",4);}});
    return {t:t,n:pts.length};}
   var X=axis(true),Y=axis(false);
   function word(n){return n===2?"2 points":n===1?"1 point":"no point";}
   return {box:"x-axis: "+word(X.n)+"  ·  y-axis: "+word(Y.n),
    html:"<b>"+eqC(a,b,R2)+"</b><br>"+I("x")+"-axis: "+X.t+"<br>"+I("y")+"-axis: "+Y.t};}},

 /* Key idea 3: completing the square */
 circle_square:{aria:"interactive graph of the circle x squared + y squared + D x + E y + F = 0 after completing the square",
  frame:{xmin:-9,xmax:9,ymin:-5.816,ymax:5.816,xlab:2,ylab:2,xstep:1,ystep:1},
  sliders:[{id:"D",label:"<i>D</i>",min:-8,max:8,step:2,value:2,dec:0},{id:"E",label:"<i>E</i>",min:-8,max:8,step:2,value:-4,dec:0},{id:"F",label:"<i>F</i>",min:-20,max:20,step:1,value:-4,dec:0}],
  fix:function(P,set){var D=Math.round(P.D/2)*2,E=Math.round(P.E/2)*2,F=Math.round(P.F),mx=D*D/4+E*E/4-1;if(F>mx)F=mx;set("D",D);set("E",E);set("F",F);},
  tour:function(){return [{to:{D:2,E:-4,F:-4},ms:500},{to:{D:-6},ms:1600},{to:{E:4},ms:1600},{to:{F:-11},ms:1600},{to:{F:8},ms:1800},{to:{D:2,E:-4,F:-4},ms:1600}];},
  draw:function(F,P){var D=P.D,E=P.E,Fc=P.F,h=-D/2,k=-E/2,K=D*D/4+E*E/4-Fc,q=root(K);
   F.line(h,F.o.ymin,h,F.o.ymax,"g-dash");F.line(F.o.xmin,k,F.o.xmax,k,"g-dash");
   circ(F,h,k,q.raw,"g-curve");F.dot(h,k,"g-dot",4);F.label(h,k,"("+num(h)+", "+num(k)+")","g-readA",6,-6);
   var eq=I("x")+"² + "+I("y")+"²"+lin(D,"x")+lin(E,"y")+cst(Fc)+" = 0";
   var lx=D===0?"There is no "+I("x")+" term, so "+I("x")+"² stays as it is.":I("x")+"²"+lin(D,"x")+" = "+xm(h)+"² "+MINUS+" "+num(h*h)+".";
   var ly=E===0?"There is no "+I("y")+" term, so "+I("y")+"² stays as it is.":I("y")+"²"+lin(E,"y")+" = ("+I("y")+signed(-k)+")² "+MINUS+" "+num(k*k)+".";
   var terms=[];if(D!==0)terms.push(num(h*h));if(E!==0)terms.push(num(k*k));
   var rhs=terms.join(" + ");if(Fc!==0)rhs+=(rhs?(Fc<0?" + ":" "+MINUS+" "):(Fc<0?"":MINUS))+num(Math.abs(Fc));
   var left=xm(h)+"² + "+(k===0?I("y"):"("+I("y")+signed(-k)+")")+"²";
   var sum=(terms.length+(Fc!==0?1:0))>1?rhs+" = "+num(K):num(K);
   var rad=q.exact?"√"+num(K)+" = "+num(q.s):"√"+num(K)+" ≈ "+num(q.raw);
   return {box:"centre ("+num(h)+", "+num(k)+"), radius "+(q.exact?num(q.s):"√"+num(K)+" ≈ "+num(q.raw)),
    html:"<b>"+eq+"</b><br>"+lx+"<br>"+ly+"<br>So "+left+" = "+sum+".<br>Centre <b>("+num(h)+", "+num(k)+")</b>, radius <b>"+rad+"</b>."};}},

 /* Key idea 4: a circle, one point or no points */
 circle_k:{aria:"interactive graph of x squared + y squared - 4x - 2y + F = 0: a circle, a single point or no points",
  frame:{xmin:-3,xmax:7,ymin:-2.231,ymax:4.231,xlab:1,ylab:1},
  sliders:[{id:"F",label:"<i>F</i>",min:-4,max:7,step:.5,value:1,dec:1}],
  fix:function(P,set){set("F",Math.round(P.F*2)/2);},
  tour:function(){return [{to:{F:-4},ms:900},{to:{F:4},ms:3000},{to:{F:5},ms:900},{to:{F:5},ms:1200},{to:{F:7},ms:1400},{to:{F:1},ms:1800}];},
  draw:function(F,P){var Fc=P.F,K=r2(5-Fc),eq=I("x")+"² + "+I("y")+"² "+MINUS+" 4"+I("x")+" "+MINUS+" 2"+I("y")+cst(Fc)+" = 0",st,box;
   var kl=I("k")+" = 5 "+MINUS+" "+par(Fc)+" = "+num(K);
   if(K>0){var q=root(K);circ(F,2,1,q.raw,"g-curve");F.dot(2,1,"g-dot",3);
     st=kl+" &gt; 0: <b class='okc'>a circle</b>, centre (2, 1), radius √"+num(K)+(q.exact?" = "+num(q.s):" ≈ "+num(q.raw))+".";box="k = "+num(K)+" > 0: a circle, radius "+(q.exact?num(q.s):"≈ "+num(q.raw));}
   else if(K===0){F.dot(2,1,"g-dot",5.5);F.label(2,1,"(2, 1)","g-readA",8,-7);
     st=kl+": <b class='okc'>only the point (2, 1)</b>. A sum of two squares is 0 only when both are 0.";box="k = 0: only the point (2, 1)";}
   else{F.label(-2.8,3.8,"no points","g-readW",0,0);
     st=kl+" &lt; 0: <b class='noc'>no points</b>. A sum of squares is never negative.";box="k = "+num(K)+" < 0: no points";}
   return {box:box,html:"<b>"+eq+"</b><br>Completing the square: ("+I("x")+" "+MINUS+" 2)² + ("+I("y")+" "+MINUS+" 1)² = 5 "+MINUS+" "+I("F")+" = "+I("k")+".<br>"+st};}},

 /* Key idea 5: inside, on or outside */
 circle_pos:{aria:"interactive graph of the circle with centre C(1, 1) and radius 2.5 and a point P that you move",
  frame:{xmin:-3,xmax:7,ymin:-2.232,ymax:4.232,xlab:1,ylab:1},
  sliders:[{id:"x",label:"<i>x</i> of <i>P</i>",min:-3,max:7,step:.5,value:5,dec:1},{id:"y",label:"<i>y</i> of <i>P</i>",min:-2,max:4,step:.5,value:3,dec:1}],
  fix:function(P,set){set("x",Math.round(P.x*2)/2);set("y",Math.round(P.y*2)/2);},
  tour:function(){return [{to:{x:5,y:3},ms:500},{to:{x:3,y:2.5},ms:1600},{to:{x:3,y:2.5},ms:900},{to:{x:2,y:1.5},ms:1300},{to:{x:-1,y:-0.5},ms:1800},{to:{x:-1,y:-0.5},ms:900},{to:{x:-2.5,y:-1.5},ms:1200},{to:{x:5,y:3},ms:1800}];},
  draw:function(F,P){var x=P.x,y=P.y,dx=x-1,dy=y-1,s1=r2(dx*dx),s2=r2(dy*dy),S=r2(s1+s2),R2=6.25;
   circ(F,1,1,2.5,"g-curve");F.dot(1,1,"g-dot",3.6);F.label(1,1,"C","g-readA",-6,-6,"end");
   F.line(1,1,x,y,"g-sec");F.dot(x,y,"g-dot2",4.2);F.label(x,y,"P"+pt(x,y),"g-readB",x>3?-7:7,y>3.5?14:-6,x>3?"end":"start");
   var calc=sqb(x,1)+" + "+sqb(y,1)+" = "+num(s1)+" + "+num(s2)+" = "+num(S),st,box;
   if(Math.abs(S-R2)<1e-9){st=calc+" = "+I("r")+"²: <b class='okc'>P is on the circle</b> (CP = "+I("r")+").";box="= 6.25 = r²: P is on the circle";}
   else if(S<R2){st=calc+" &lt; 6.25 = "+I("r")+"²: <b class='okc'>P is inside</b> (CP &lt; "+I("r")+")"+(S===0?". P is the centre.":".");box=num(S)+" < 6.25: P is inside";}
   else{st=calc+" &gt; 6.25 = "+I("r")+"²: <b class='noc'>P is outside</b> (CP &gt; "+I("r")+").";box=num(S)+" > 6.25: P is outside";}
   return {box:box,html:"<b>("+I("x")+" "+MINUS+" 1)² + ("+I("y")+" "+MINUS+" 1)² = 6.25</b> (centre C(1, 1), radius 2.5)<br>P"+pt(x,y)+": "+st};}},

 /* Key idea 6: a line and a circle */
 circle_line:{aria:"interactive graph of the line x + 2y = c and the circle x squared + y squared = 5",
  frame:{xmin:-4,xmax:4,ymin:-2.585,ymax:2.585,xlab:1,ylab:1},
  sliders:[{id:"c",label:"<i>c</i>",min:-7,max:7,step:.5,value:3,dec:1}],
  fix:function(P,set){set("c",Math.round(P.c*2)/2);},
  tour:function(){return [{to:{c:3},ms:500},{to:{c:5},ms:1800},{to:{c:5},ms:1200},{to:{c:7},ms:1000},{to:{c:-5},ms:4200},{to:{c:-5},ms:1200},{to:{c:3},ms:2600}];},
  draw:function(F,P){var c=P.c,B=-4*c,C0=r2(c*c-5),D=r2(B*B-20*C0);
   circ(F,0,0,Math.sqrt(5),"g-curve");F.path(function(x){return (c-x)/2;},"g-sec");
   var sub1=(c===0?"("+MINUS+"2"+I("y")+")":"("+num(c)+" "+MINUS+" 2"+I("y")+")")+"² + "+I("y")+"² = 5";
   var qe=quad(5,B,C0,"y")+" = 0",dl="Δ = "+par(B)+"² "+MINUS+" 4·5·"+par(C0)+" = "+num(D),st,box;
   if(D>0){var s=Math.sqrt(D),ex=Math.abs(Math.round(s)-s)<1e-9,y1=(-B+s)/10,y2=(-B-s)/10,x1=c-2*y1,x2=c-2*y2,eqs=ex?" = ":" ≈ ";
     [[x1,y1],[x2,y2]].forEach(function(p){F.dot(p[0],p[1],"g-dot2",4);});
     F.label(x1,y1,pt(r2(x1),r2(y1)),"g-readB",6,-6,"start");F.label(x2,y2,pt(r2(x2),r2(y2)),"g-readB",6,-6,"start");
     st=dl+" &gt; 0: two solutions, "+I("y")+eqs+num(y1)+" or "+I("y")+eqs+num(y2)+".<br><b class='okc'>Two points</b>"+(ex?" "+pt(r2(x1),r2(y1))+" and "+pt(r2(x2),r2(y2)):" "+pt(r2(x1),r2(y1)).replace("(","≈ (")+" and "+pt(r2(x2),r2(y2)).replace("(","≈ ("))+": the line cuts the circle.";
     box="Δ = "+num(D)+" > 0: two points";}
   else if(D===0){var y0=-B/10,x0=c-2*y0;F.line(0,0,x0,y0,"g-dash");F.dot(0,0,"g-dot",3);F.dot(x0,y0,"g-dot2",4.6);F.label(x0,y0,pt(x0,y0),"g-readB",x0<0?-7:7,x0<0?13:-6,x0<0?"end":"start");
     st=dl+": one solution, "+I("y")+" = "+num(y0)+", so "+I("x")+" = "+num(x0)+".<br><b class='okc'>One point "+pt(x0,y0)+"</b>: the line is a tangent.";box="Δ = 0: one point "+pt(x0,y0).replace(/<\/?i>/g,"")+", a tangent";}
   else{st=dl+" &lt; 0: no solution.<br><b class='noc'>No point</b>: the line and the circle do not meet.";box="Δ = "+num(D)+" < 0: no point";}
   return {box:box,html:"<b>"+I("x")+" + 2"+I("y")+" = "+num(c)+"</b> and <b>"+I("x")+"² + "+I("y")+"² = 5</b><br>Put "+I("x")+" = "+(c===0?MINUS+"2"+I("y"):num(c)+" "+MINUS+" 2"+I("y"))+" into the circle: "+sub1+", so <b style='white-space:nowrap'>"+qe+".</b><br>"+st};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_v3" */
  var mark='[data-s67="s6_m5_v3"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
