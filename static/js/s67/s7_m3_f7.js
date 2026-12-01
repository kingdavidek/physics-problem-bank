/* s7_m3_f7: the graphs of S7_M3_F7, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
 /* Key idea 1: displacement and distance from a velocity graph */
 disp:{aria:"interactive graph of a velocity v(t) with the area above and below the t-axis shaded up to the end time b",
  frame:{xmin:0,xmax:5.4,ymin:-3,ymax:9,xstep:.5,xlab:1,ystep:1,ylab:1,xname:"t",yname:"v"},
  choice:{id:"f",label:"velocity",options:["v = (t − 1)(t − 4)","v = (t − 2)²","v = 3 − t"],value:"v = (t − 1)(t − 4)"},
  sliders:[{id:"b",label:"end time <i>b</i>",min:0,max:5,step:.1,value:5,dec:1}],
  fix:function(P,set){set("b",Math.min(5,Math.max(0,Math.round(P.b*10)/10)));},
  tour:function(){return [{to:{b:0},ms:400},{to:{b:1},ms:1300},{to:{b:4},ms:2400},{to:{b:5},ms:1100}];},
  draw:function(F,P){var M=DISP[P.f],b=P.b,v=M.v,Fp=M.F;
   F.path(v,"g-curve2",0,5);
   var cuts=[0].concat(M.ch.filter(function(r){return r<b-1e-9;}),[b]),pieces=[],dist=0;
   for(var i=0;i+1<cuts.length;i++){var s0=cuts[i],s1=cuts[i+1];if(s1-s0<1e-9)continue;var d=Fp(s1)-Fp(s0);pieces.push(d);dist+=Math.abs(d);
     shade(F,v,s0,s1,v((s0+s1)/2)>=0?"g-shadeA":"g-shadeAlt");}
   if(b>0)F.path(v,"g-curve",0,b);
   M.ch.forEach(function(r){if(r<=b+1e-9){F.dot(r,0,"g-dot2",3.6);}});
   if(M.touch!=null&&M.touch<=b+1e-9)F.dot(M.touch,0,"g-open",3.6);
   F.line(b,-3,b,9,"g-cursor");F.dot(b,v(b),"g-dot",3.6);
   var disp=Fp(b)-Fp(0),bs=fx(b,1);
   if(b===0)return {box:"b = 0: nothing has happened yet",
     html:"<b>"+M.name+"</b> m/s<br>End time "+I("b")+" = 0: the object has not moved yet. Displacement 0 m, distance travelled 0 m. Move "+I("b")+"."};
   var ch=M.ch.length?"Changes direction at "+M.ch.map(function(r){return I("t")+" = "+r+" s"+(r<b-1e-9?"":r<=b+1e-9?" (exactly now)":" (not reached yet)");}).join(" and "):"It never changes direction";
   var html="<b>"+M.name+"</b> m/s, from "+I("t")+" = 0 to "+I("t")+" = "+bs+" s<br>"+
    "Displacement = "+I("F")+"("+bs+") "+MINUS+" "+I("F")+"(0) "+eqv(disp)+" m<br>"+
    (pieces.length>1?"Pieces between changes of direction: "+pieces.map(function(d){return fx(Math.abs(d),2)+" m "+(d>=0?"forward":"back");}).join(", ")+"<br>":"")+
    "Distance travelled "+eqv(dist)+" m<br>"+ch+".";
   if(Math.abs(v(b))<1e-9)html+="<br>At "+I("t")+" = "+bs+" s the velocity is 0"+(M.touch!=null&&Math.abs(M.touch-b)<1e-9?", but "+I("v")+" does not change sign there: no change of direction.":".");
   else if(M.touch!=null&&M.touch<b)html+="<br>"+I("v")+" = 0 at "+I("t")+" = 2 s, but "+I("v")+" does not change sign: no change of direction.";
   return {box:"displacement "+eqv(disp)+" m   distance "+eqv(dist)+" m",html:html};}},

 /* Key idea 2: thrown upwards, a = -9.8 */
 fall:{aria:"interactive graph of the height s(t) and the velocity v(t) of an object thrown upwards with acceleration -9.8",
  frame:{xmin:0,xmax:4,ymin:-25,ymax:30,xstep:.5,xlab:1,ystep:5,ylab:10,xname:"t",yname:"s, v"},
  sliders:[{id:"v0",label:"<i>v</i>(0)",min:0,max:15,step:1,value:10,dec:0},{id:"s0",label:"<i>s</i>(0)",min:0,max:15,step:1,value:5,dec:0},{id:"t",label:"time <i>t</i>",min:0,max:4,step:.05,value:0,dec:2}],
  fix:function(P,set){set("v0",Math.round(P.v0));set("s0",Math.round(P.s0));var T=landT(P.v0,P.s0),t=Math.round(P.t*20)/20;if(t>T)t=Math.floor(T*20+1e-9)/20;set("t",Math.max(0,t));},
  tour:function(P){return [{to:{t:0},ms:300},{to:{t:4},ms:4200}];},
  draw:function(F,P){var v0=P.v0,s0=P.s0,t=P.t,T=landT(v0,s0),s=function(x){return s0+v0*x-4.9*x*x;},v=function(x){return v0-9.8*x;};
   var sEq=I("s")+"("+I("t")+") = "+(s0?s0+(v0?" + "+v0+I("t"):"")+" "+MINUS+" ":(v0?v0+I("t")+" "+MINUS+" ":MINUS))+"4.9"+I("t")+"²",vEq=I("v")+"("+I("t")+") = "+(v0?v0+" "+MINUS+" ":MINUS)+"9.8"+I("t");
   if(T===0){F.dot(0,0,"g-dot");return {box:"at rest on the ground: it does not move",html:"<b>"+I("v")+"(0) = 0 and "+I("s")+"(0) = 0</b>: the object starts on the ground at rest, so it does not move. Change "+I("v")+"(0) or "+I("s")+"(0)."};}
   F.path(s,"g-curve",0,T);F.path(v,"g-sec",0,T);
   var tv=v0/9.8,top=s(tv);F.dot(tv,top,"g-dot",3.4);F.label(tv,top,"top","g-readA",0,-7,"middle");
   F.label(Math.min(T,3.6),s(Math.min(T,3.6))+2,"s(t)","g-readA",4,0,"start");F.label(T*.6,v(T*.6),"v(t)","g-readB",6,14,"start");
   F.dot(T,0,"g-open",3.6);
   F.line(t,-25,t,30,"g-cursor");F.dot(t,s(t),"g-dot",4.4);F.dot(t,v(t),"g-dot2",4.4);
   var ts=fx(t,2),vt=v(t),st=s(t),dir=Math.abs(vt)<1e-9?"at the highest point":vt>0?"moving up":"moving down";
   var html=I("a")+" = "+MINUS+"9.8 m/s², with “up” positive.<br><b>"+vEq+"</b> and <b>"+sEq+"</b><br>"+
    "At "+I("t")+" = "+ts+" s: "+I("v")+" = "+(v0?v0+" "+MINUS+" ":MINUS)+"9.8 × "+ts+" "+eqv(vt)+" m/s ("+dir+"), height "+I("s")+" "+eqv(st)+" m.<br>"+
    (v0===0?"Dropped (starting velocity 0): it falls from the start, so the highest point is the starting height "+s0+" m.":"Highest point: "+I("v")+" = 0 at "+I("t")+" = "+v0+"/9.8 "+eqv(tv)+" s, height "+eqv(top)+" m.")+
    "<br>It lands (" +I("s")+" = 0) at "+I("t")+" "+eqv(T)+" s.";
   return {box:"v("+ts+") "+eqv(vt)+" m/s   s("+ts+") "+eqv(st)+" m",html:html};}},

 /* Key idea 3: total amount from a rate */
 rate:{aria:"interactive graph of a rate r(t) with the area under it from 0 to b shaded",
  frame:{xmin:0,xmax:40,ymin:0,ymax:44,xstep:5,xlab:10,ystep:5,ylab:10,xname:"t",yname:"r"},
  sliders:[{id:"r0",label:"<i>r</i>(0)",min:5,max:40,step:1,value:30,dec:0},{id:"k",label:"<i>k</i>",min:0,max:.5,step:.01,value:.2,dec:2},{id:"b",label:"end time <i>b</i>",min:0,max:40,step:.5,value:10,dec:1},{id:"A",label:"start amount",min:0,max:100,step:10,value:20,dec:0}],
  fix:function(P,set){set("r0",Math.round(P.r0));set("k",Math.round(P.k*100)/100);set("b",Math.round(P.b*2)/2);set("A",Math.round(P.A/10)*10);},
  tour:function(){return [{to:{b:0},ms:400},{to:{b:30},ms:3200},{to:{k:0},ms:1500},{to:{k:.2,b:10},ms:1500}];},
  draw:function(F,P){var r0=P.r0,k=P.k,b=P.b,A=P.A,r=function(t){return r0*Math.exp(-k*t);};
   if(b>0)shade(F,r,0,b,"g-shadeA");F.path(r,"g-curve");F.line(b,0,b,44,"g-cursor");
   var ks=fx(k,2),bs=fx(b,1),rate=k===0?r0+" (constant)":r0+I("e")+"<sup>"+MINUS+ks+I("t")+"</sup>";
   var tot=k===0?r0*b:r0/k*(1-Math.exp(-k*b));
   var line2=b===0?"End time "+I("b")+" = 0: nothing has flowed in yet, total 0 L.":
     k===0?"Constant rate: total change = "+r0+" × "+bs+" "+eqv(tot,1)+" L (a rectangle).":
     "Total change from 0 to "+bs+" min = shaded area = ∫<sub>0</sub><sup>"+bs+"</sup> "+I("r")+"("+I("t")+") "+I("dt")+" "+eqv(tot,1)+" L.";
   return {box:"total in "+eqv(tot,1)+" L   in the tank "+eqv(A+tot,1)+" L",
    html:"Rate <b>"+I("r")+"("+I("t")+") = "+rate+"</b> litres per minute.<br>"+line2+"<br>Amount in the tank: "+A+" + "+fx(tot,1)+" "+eqv(A+tot,1)+" L.<br>Units: litres per minute × minutes = litres."};}},

 /* Key idea 4: volume of revolution */
 vol:{aria:"interactive side view of the solid made by turning the region under a curve from a to b about the x-axis",
  frame:{xmin:0,xmax:4.5,ymin:-4.5,ymax:4.5,xstep:.5,xlab:1,ystep:1,ylab:1},
  choice:{id:"f",label:"curve",options:["y = √x","y = 0.5x + 1","y = x²/4"],value:"y = √x"},
  sliders:[{id:"a",label:"<i>a</i>",min:0,max:4,step:.5,value:0,dec:1},{id:"b",label:"<i>b</i>",min:0,max:4,step:.5,value:2,dec:1}],
  fix:function(P,set){set("a",Math.round(P.a*2)/2);set("b",Math.round(P.b*2)/2);if(P.a>P.b)set("b",P.a);},
  tour:function(){return [{to:{a:0,b:0},ms:400},{to:{b:4},ms:2600},{to:{a:2},ms:1400},{to:{a:0,b:2},ms:1200}];},
  draw:function(F,P){var M=VOL[P.f],a=P.a,b=P.b,f=M.f;
   if(b>a){var d="M"+F.sx(a).toFixed(1)+","+F.sy(f(a)).toFixed(1);for(var i=1;i<=80;i++){var x=a+(b-a)*i/80;d+=" L"+F.sx(x).toFixed(1)+","+F.sy(f(x)).toFixed(1);}
     for(i=80;i>=0;i--){x=a+(b-a)*i/80;d+=" L"+F.sx(x).toFixed(1)+","+F.sy(-f(x)).toFixed(1);}el("path",{"class":"g-shadeA",d:d+" Z"},F.dyn);
     [a,b].forEach(function(x){var ry=F.sy(0)-F.sy(f(x));if(ry>.5)el("ellipse",{"class":"g-shadeB",cx:F.sx(x),cy:F.sy(0),rx:Math.max(2,ry*.28),ry:ry},F.dyn);});}
   F.path(f,"g-curve",0,4.5);F.path(function(x){return -f(x);},"g-curve2",0,4.5);
   F.dot(a,0,"g-dot2",3.2);F.dot(b,0,"g-dot2",3.2);
   var as=fx(a,1),bs=fx(b,1),I2=M.G(b)-M.G(a),V=Math.PI*I2;
   if(b===a)return {box:"a = b: no width, V = 0",html:"<b>"+M.name+"</b><br>"+I("a")+" = "+I("b")+" = "+as+": the region has no width, so "+I("V")+" = 0. Move "+I("b")+" to the right."};
   return {box:"V = π∫ f(x)² dx from "+as+" to "+bs+" "+eqv(V)+"",
    html:"<b>"+M.name+"</b>, from "+I("x")+" = "+as+" to "+I("x")+" = "+bs+"<br>Step 1: "+M.sq+"<br>Step 2: ∫<sub>"+as+"</sub><sup>"+bs+"</sup> "+I("f")+"("+I("x")+")² "+I("dx")+" "+eqv(I2,3)+"<br>Step 3: "+I("V")+" "+eqv(V)+" cubic units.<br>End circles: radius "+I("f")+"("+as+") "+eqv(f(a))+" and "+I("f")+"("+bs+") "+eqv(f(b))+"."};}},

 /* Key idea 5: arc length and chords */
 arc:{aria:"interactive graph of a curve from x = 0 to x = b with n chords, comparing the chord total with the arc length",
  frame:{xmin:0,xmax:2.2,ymin:0,ymax:4.4,xstep:.25,xlab:.5,ystep:.5,ylab:1},
  choice:{id:"f",label:"graph",options:["y = x²","y = 0.5x + 1"],value:"y = x²"},
  sliders:[{id:"b",label:"end <i>b</i>",min:.5,max:2,step:.5,value:1.5,dec:1},{id:"n",label:"chords <i>n</i>",min:1,max:16,step:1,value:4,dec:0}],
  fix:function(P,set){set("b",Math.round(P.b*2)/2);set("n",Math.max(1,Math.min(16,Math.round(P.n))));},
  tour:function(){return [{to:{n:1},ms:500},{to:{n:16},ms:4000},{to:{n:4},ms:1200}];},
  draw:function(F,P){var M=ARC[P.f],b=P.b,n=P.n,f=M.f,h=b/n,C=0;
   F.path(f,"g-curve2",0,2.2);F.path(f,"g-curve",0,b);
   for(var i=0;i<n;i++){var x0=i*h,x1=(i+1)*h;F.line(x0,f(x0),x1,f(x1),"g-sec");F.dot(x0,f(x0),"g-dot2",2.6);C+=Math.hypot(h,f(x1)-f(x0));}
   F.dot(b,f(b),"g-dot2",2.6);
   var L=M.L(b),bs=fx(b,1),Lr=Math.round(L*1e4)/1e4,Cr=Math.round(C*1e4)/1e4,nn=n+(n===1?" chord":" chords");
   var cmp=M.line?"The graph is a straight line, so every chord lies on it: the chords and the curve have the same length. Pythagoras: √("+bs+"² + "+fx(.5*b,2)+"²) "+eqv(L,4)+".":
     "The chords are "+fx(Lr-Cr,4)+" shorter than the curve. Add more chords to get closer.";
   return {box:nn+": "+fx(Cr,4)+"   arc length L "+eqv(L,4),
    html:"<b>"+M.name+"</b> from "+I("x")+" = 0 to "+I("x")+" = "+bs+"<br>"+M.d+", so "+I("L")+" = ∫<sub>0</sub><sup>"+bs+"</sup> "+M.int+" "+I("dx")+" "+eqv(L,4)+" (GDC)<br>"+nn+": total length "+eqv(C,4)+"<br>"+cmp};}}
};
/* data and helpers for the explorers above */
function rnd(v,d){var p=Math.pow(10,d),r=Math.round(Math.abs(v)*p+1e-7);return (v<0&&r?-r:r)/p;}
function fx(v,d){if(!isFinite(v))return "?";return rnd(v,d).toFixed(d).replace("-",MINUS);}
function eqv(v,d){if(d==null)d=2;var p=Math.pow(10,d);return (Math.abs(v*p-Math.round(v*p))<1e-7?"= ":"≈ ")+fx(v,d);}
function shade(F,f,x0,x1,cls){var d="M"+F.sx(x0).toFixed(1)+","+F.sy(0).toFixed(1);for(var i=0;i<=80;i++){var x=x0+(x1-x0)*i/80;d+=" L"+F.sx(x).toFixed(1)+","+F.sy(f(x)).toFixed(1);}d+=" L"+F.sx(x1).toFixed(1)+","+F.sy(0).toFixed(1)+" Z";return el("path",{"class":cls,d:d},F.dyn);}
function landT(v0,s0){return (v0+Math.sqrt(v0*v0+19.6*s0))/9.8;}
var DISP={
 "v = (t − 1)(t − 4)":{name:"<i>v</i>(<i>t</i>) = (<i>t</i> − 1)(<i>t</i> − 4)",v:function(t){return (t-1)*(t-4);},F:function(t){return t*t*t/3-2.5*t*t+4*t;},ch:[1,4]},
 "v = (t − 2)²":{name:"<i>v</i>(<i>t</i>) = (<i>t</i> − 2)²",v:function(t){return (t-2)*(t-2);},F:function(t){return t*t*t/3-2*t*t+4*t;},ch:[],touch:2},
 "v = 3 − t":{name:"<i>v</i>(<i>t</i>) = 3 − <i>t</i>",v:function(t){return 3-t;},F:function(t){return 3*t-t*t/2;},ch:[3]}
};
var VOL={
 "y = √x":{name:"<i>y</i> = √<i>x</i>",f:function(x){return Math.sqrt(Math.max(0,x));},G:function(x){return x*x/2;},sq:"<i>f</i>(<i>x</i>)² = <i>x</i>"},
 "y = 0.5x + 1":{name:"<i>y</i> = 0.5<i>x</i> + 1",f:function(x){return .5*x+1;},G:function(x){return x*x*x/12+x*x/2+x;},sq:"<i>f</i>(<i>x</i>)² = 0.25<i>x</i>² + <i>x</i> + 1"},
 "y = x²/4":{name:"<i>y</i> = <i>x</i>²/4",f:function(x){return x*x/4;},G:function(x){return Math.pow(x,5)/80;},sq:"<i>f</i>(<i>x</i>)² = <i>x</i><sup>4</sup>/16"}
};
var ARC={
 "y = x²":{name:"<i>y</i> = <i>x</i>²",f:function(x){return x*x;},d:"<i>f</i>′(<i>x</i>) = 2<i>x</i>",int:"√(1 + 4<i>x</i>²)",L:function(b){return b*Math.sqrt(1+4*b*b)/2+Math.asinh(2*b)/4;}},
 "y = 0.5x + 1":{name:"<i>y</i> = 0.5<i>x</i> + 1",f:function(x){return .5*x+1;},d:"<i>f</i>′(<i>x</i>) = 0.5",int:"√1.25",L:function(b){return b*Math.sqrt(1.25);},line:true}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m3_f7" */
  var mark='[data-s67="s7_m3_f7"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
