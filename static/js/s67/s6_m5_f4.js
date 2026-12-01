/* s6_m5_f4: the graphs of S6_M5_F4, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
  var W=340,L=30,R=324,T=34,B=224;
  if(o.square)B=T+Math.round((o.ymax-o.ymin)*(R-L)/(o.xmax-o.xmin)); /* F4: equal scale on both axes (reflections in y = x) */
  var H=o.box===false?B+16:B+44;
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
  if(o.box!==false){el("rect",{"class":"g-box",x:8,y:B+18,width:324,height:17,rx:3},svg);this.boxText=el("text",{"class":"g-read",x:12,y:B+30},svg);}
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
 hlt:{aria:"interactive graph of f(x) = (x - 1) squared with a horizontal line y = c, for the horizontal line test",
  frame:{xmin:-2,xmax:5,ymin:-1,ymax:4,square:true,xlab:1,ylab:1},
  sliders:[{id:"c",label:"line <i>y</i> = <i>c</i>",min:-1,max:4,step:.1,value:2.5,dec:1}],
  choice:{id:"d",label:"Domain",options:["all x","x ≥ 1"],value:"all x"},
  fix:function(P,set){set("c",Math.round(P.c*10)/10);},
  tour:function(){return [{to:{c:2.5}},{to:{c:1}},{to:{c:0}},{to:{c:-.5}},{to:{c:4},ms:2200},{to:{c:2.5}}];},
  draw:function(F,P){var c=P.c,all=P.d==="all x",f=function(x){return (x-1)*(x-1);};
   F.line(-2,-2,5,5,"g-tandash");F.label(-1.95,-.6,"y = x","g-lbl",0,0,"start");
   if(all){F.path(f,"g-curve");}
   else{F.path(f,"g-curve2",-2,1);F.path(f,"g-curve",1,5);F.path(function(x){return 1+Math.sqrt(x);},"g-sec",0,5);
     F.dot(0,1,"g-dot2",3);F.label(4.95,3.05,"f⁻¹","g-readB",0,-6,"end");}
   F.label(all?-1.15:3.15,all?3.7:3.7,"f","g-readA",0,0,all?"end":"start");
   F.line(-2,c,5,c,"g-cursor");
   var cs=num(c,1),html,box;
   function root(sg){ /* 1 - sqrt(c) or 1 + sqrt(c), exact or 2 dp */
     var v=1+sg*Math.sqrt(c),r=Math.round(v*100)/100,ex=Math.abs(v-r)<1e-9;
     return {v:v,t:I("x")+" = 1 "+(sg<0?MINUS:"+")+" √"+cs+" "+(ex?"= ":"≈ ")+num(v,2)};}
   if(c<0){
     box="y = "+cs+" does not meet the graph";
     html="The line "+I("y")+" = "+cs+" does not meet the graph: no "+I("x")+"-value gives "+I("y")+" = "+cs+".<br>"+
      (all?"Lines above "+I("y")+" = 0 meet the graph twice, so <b>"+I("f")+" has no inverse</b> on ℝ."
          :cs+" is not in the range of "+I("f")+", so "+I("f")+"⁻¹("+cs+") does not exist. The domain of "+I("f")+"⁻¹ is [0, +∞[.");
   }else if(c===0){
     F.dot(1,0,"g-dot",4);
     box=all?"y = 0 touches the graph only at the vertex":"x ≥ 1: y = 0 meets the graph once";
     html=all?"The line "+I("y")+" = 0 touches the graph only at the vertex, "+I("x")+" = 1.<br>But every line "+I("y")+" = "+I("c")+" with "+I("c")+" &gt; 0 meets the graph twice, so <b>"+I("f")+" has no inverse</b> on ℝ."
       :"On [1, +∞[ the line "+I("y")+" = 0 meets the graph once, at the vertex "+I("x")+" = 1. So "+I("f")+"⁻¹(0) = 1.<br>The point (0, 1) is on the graph of "+I("f")+"⁻¹("+I("x")+") = 1 + √"+I("x")+".";
     if(!all)F.dot(0,1,"g-dot2",4);
   }else{
     var r1=root(-1),r2=root(1);
     if(all){F.dot(r1.v,c,"g-dot",4);F.dot(r2.v,c,"g-dot",4);
       box="all x: y = "+cs+" meets the graph twice, so no inverse";
       html="The line "+I("y")+" = "+cs+" meets the graph twice, at "+r1.t+" and "+r2.t+".<br>Two "+I("x")+"-values give the same "+I("y")+"-value, so <b>"+I("f")+" has no inverse</b> on ℝ.";}
     else{F.dot(r2.v,c,"g-dot",4);F.dot(c,r2.v,"g-dot2",4);F.line(r2.v,c,c,r2.v,"g-run");
       var xs=num(r2.v,2),ex=Math.abs(r2.v-Math.round(r2.v*100)/100)<1e-9;
       box="x ≥ 1: y = "+cs+" meets the graph once";
       html="On [1, +∞[ the line "+I("y")+" = "+cs+" meets the graph once, at "+r2.t+". No line meets it twice, so <b>"+I("f")+" has an inverse</b> there.<br>"+
        I("f")+"⁻¹("+cs+") "+(ex?"= ":"≈ ")+xs+": the mirror point ("+cs+", "+xs+") is on the graph of "+I("f")+"⁻¹("+I("x")+") = 1 + √"+I("x")+".";}
   }
   return {box:box,html:"<b>"+I("f")+"("+I("x")+") = ("+I("x")+" "+MINUS+" 1)²</b>, "+(all?"all "+I("x"):I("x")+" ≥ 1")+"<br>"+html};}},

 machine:{aria:"interactive picture of a number going through the function f and its inverse",
  frame:{canvas:true,height:150},
  sliders:[{id:"x",label:"start <i>x</i>",min:-5,max:5,step:.5,value:3,dec:1}],
  choice:{id:"o",label:"Order",options:["f then f⁻¹","f⁻¹ then f"],value:"f then f⁻¹"},
  fix:function(P,set){set("x",Math.round(P.x*2)/2);},
  tour:function(){return [{to:{x:3}},{to:{x:0}},{to:{x:-2.5}},{to:{x:5},ms:2200},{to:{x:3}}];},
  draw:function(F,P){var x=P.x,first=P.o==="f then f⁻¹";
   function f(v){return 2*v+1;} function g(v){return (v-1)/2;}
   function br(v){return v<0?"("+num(v)+")":num(v);}
   function fT(v){return "2·"+br(v)+" + 1";} function gT(v){return "("+num(v)+" "+MINUS+" 1) ÷ 2";}
   var m=first?f(x):g(x),out=first?g(m):f(m);
   var M1=first?["f","2x + 1"]:["f⁻¹","(x − 1) ÷ 2"],M2=first?["f⁻¹","(x − 1) ÷ 2"]:["f","2x + 1"];
   var Y=70;
   function token(cx,v,cls){F.circ(cx,Y,19,cls||"g-token");F.text(cx,Y+4,num(v),"g-tokentxt");}
   function machine(x0,lab){F.rect(x0,Y-22,86,44,"g-machine",6);F.text(x0+43,Y-29,lab[0],"g-readA");F.text(x0+43,Y+4,lab[1],"g-txt");}
   F.seg(40,Y,50,Y,"g-line");F.seg(136,Y,151,Y,"g-line");F.seg(189,Y,204,Y,"g-line");F.seg(290,Y,299,Y,"g-line");
   machine(50,M1);machine(204,M2);
   token(21,x);token(170,m,"g-ill");token(318,out);
   F.text(21,Y+36,"start","g-lbl");F.text(170,Y+36,"middle","g-lbl");F.text(318,Y+36,"back","g-lbl");
   var xs=num(x),ms=num(m),os=num(out),html;
   if(first)html=I("f")+"("+xs+") = "+fT(x)+" = <b>"+ms+"</b>, then "+I("f")+"⁻¹("+ms+") = "+gT(m)+" = <b>"+os+"</b>: back to "+xs+".<br>"+I("f")+"⁻¹ undoes "+I("f")+": "+I("f")+"⁻¹("+I("f")+"("+I("x")+")) = "+I("x")+".";
   else html=I("f")+"⁻¹("+xs+") = "+gT(x)+" = <b>"+ms+"</b>, then "+I("f")+"("+ms+") = "+fT(m)+" = <b>"+os+"</b>: back to "+xs+".<br>"+I("f")+" undoes "+I("f")+"⁻¹: "+I("f")+"("+I("f")+"⁻¹("+I("x")+")) = "+I("x")+".";
   return {box:first?"f("+xs+") = "+ms+" and f⁻¹("+ms+") = "+os:"f⁻¹("+xs+") = "+ms+" and f("+ms+") = "+os,
    html:"<b>"+I("f")+"("+I("x")+") = 2"+I("x")+" + 1</b> and <b>"+I("f")+"⁻¹("+I("x")+") = ("+I("x")+" "+MINUS+" 1) ÷ 2</b><br>"+html};}},

 reflect:{aria:"interactive graph of f(x) = (x + 1)/(x - 2) and its inverse, reflected in the line y = x",
  frame:{xmin:-3,xmax:6,ymin:-3,ymax:6,square:true,xlab:1,ylab:1},
  sliders:[{id:"p",label:"point <i>p</i>",min:-3,max:6,step:.5,value:5,dec:1}],
  choice:{id:"s",label:"Show",options:["f","f and f⁻¹"],value:"f and f⁻¹"},
  fix:function(P,set){set("p",Math.round(P.p*2)/2);},
  tour:function(){return [{to:{p:5}},{to:{p:3}},{to:{p:0}},{to:{p:-1}},{to:{p:-3},ms:1600},{to:{p:6},ms:2600},{to:{p:5}}];},
  draw:function(F,P){var p=P.p,both=P.s!=="f",f=function(x){return (x+1)/(x-2);},g=function(x){return (2*x+1)/(x-1);};
   F.line(-3,-3,6,6,"g-tandash");F.label(-2.9,-2.2,"y = x","g-lbl",0,0,"start");
   F.line(2,-3,2,6,"g-dash");F.line(-3,1,6,1,"g-dash");
   F.path(f,"g-curve",-3,1.98);F.path(f,"g-curve",2.02,6);F.label(5.9,1.45,"f","g-readA",0,0,"end");
   if(both){F.line(1,-3,1,6,"g-run");F.line(-3,2,6,2,"g-run");F.path(g,"g-sec",-3,.98);F.path(g,"g-sec",1.02,6);F.label(-2.85,1.6,"f⁻¹","g-readB",0,0,"start");}
   var asy=both?"Asymptotes: "+I("x")+" = 2 and "+I("y")+" = 1 of "+I("f")+" become "+I("y")+" = 2 and "+I("x")+" = 1 of "+I("f")+"⁻¹."
                :"Asymptotes of "+I("f")+": "+I("x")+" = 2 and "+I("y")+" = 1.";
   var ps=num(p,1);
   if(p===2)return {box:"p = 2: f(2) is not defined (vertical asymptote)",
     html:"<b>"+I("p")+" = 2</b>: "+I("f")+"(2) = 3 ÷ 0 is not defined, because "+I("x")+" = 2 is the vertical asymptote of "+I("f")+". There is no point P, so no mirror point.<br>"+asy};
   var q=fr(2*p+2,2*p-4),qs=q.t;
   F.dot(p,q.v,"g-dot",4);F.label(p,q.v,"P","g-readA",6,-6);
   if(both){F.dot(q.v,p,"g-dot2",4);F.label(q.v,p,"P′","g-readB",6,-6);F.line(p,q.v,q.v,p,"g-cursor");}
   var calc=I("f")+"("+ps+") = "+br(p+1)+" ÷ "+br(p-2)+" = "+q.long;
   var extra="";
   if(p===-1)extra=" P is the "+I("x")+"-intercept of "+I("f")+", so P′ is the "+I("y")+"-intercept of "+I("f")+"⁻¹.";
   if(p===0)extra=" P is the "+I("y")+"-intercept of "+I("f")+", so P′ is the "+I("x")+"-intercept of "+I("f")+"⁻¹.";
   var off=(q.v<-3||q.v>6)?" (P and P′ are off the visible graph.)":"";
   var html=calc+", so <b>P("+ps+", "+qs+")</b> is on the graph of "+I("f")+".<br>"+
     (both?"Its mirror image in "+I("y")+" = "+I("x")+" is <b>P′("+qs+", "+ps+")</b>, on the graph of "+I("f")+"⁻¹: the coordinates swap."+extra
          :"Choose “f and f⁻¹” to see its mirror image P′("+qs+", "+ps+").")+off+"<br>"+asy;
   return {box:"P("+ps+", "+qs+") on f → P′("+qs+", "+ps+") on f⁻¹",html:html};}},

 own:{aria:"interactive graph of a function that is its own inverse, with a point and its mirror image in y = x",
  frame:{xmin:-3,xmax:6,ymin:-3,ymax:6,square:true,xlab:1,ylab:1},
  sliders:[{id:"a",label:"<i>a</i>",min:-3,max:6,step:.5,value:1,dec:1}],
  choice:{id:"fn",label:"Function",options:["3/x","4 − x","(x + 3)/(x − 1)"],value:"3/x"},
  fix:function(P,set){set("a",Math.round(P.a*2)/2);},
  tour:function(){return [{to:{a:1}},{to:{a:2}},{to:{a:3.5}},{to:{a:-1.5},ms:2000},{to:{a:1}}];},
  draw:function(F,P){var a=P.a,k=P.fn,as=num(a,1),q,pole=null,fs,calc1;
   F.line(-3,-3,6,6,"g-tandash");F.label(-2.9,-2.2,"y = x","g-lbl",0,0,"start");
   if(k==="3/x"){pole=0;fs=I("f")+"("+I("x")+") = 3/"+I("x");var f=function(x){return 3/x;};
     F.path(f,"g-curve",-3,-.02);F.path(f,"g-curve",.02,6);
     if(a!==0){q=fr(6,2*a);calc1="3 ÷ "+br(a);}}
   else if(k==="4 − x"){fs=I("f")+"("+I("x")+") = 4 "+MINUS+" "+I("x");var f=function(x){return 4-x;};F.path(f,"g-curve");
     q=fr(8-2*a,2);calc1="4 "+MINUS+" "+br(a);}
   else{pole=1;fs=I("f")+"("+I("x")+") = ("+I("x")+" + 3)/("+I("x")+" "+MINUS+" 1)";var f=function(x){return (x+3)/(x-1);};
     F.line(1,-3,1,6,"g-dash");F.line(-3,1,6,1,"g-dash");F.path(f,"g-curve",-3,.98);F.path(f,"g-curve",1.02,6);
     if(a!==1){q=fr(2*a+6,2*a-2);calc1=br(a+3)+" ÷ "+br(a-1);}}
   var head="<b>"+fs+"</b>, its own inverse<br>";
   if(pole!==null&&a===pole)return {box:"a = "+as+": f("+as+") is not defined",
     html:head+I("f")+"("+as+") is not defined: "+I("x")+" = "+as+" is "+(pole===0?"not in the domain (you cannot divide by 0)":"the vertical asymptote")+", so there is no point."};
   F.dot(a,q.v,"g-dot",4);
   if(Math.abs(q.v-a)<1e-9){F.label(a,a,"("+as+", "+as+")","g-readA",7,12);
     return {box:"f("+as+") = "+as+": the point is on y = x",
      html:head+I("f")+"("+as+") = "+calc1+" = "+as+". The point ("+as+", "+as+") is on the line "+I("y")+" = "+I("x")+", so it is its own mirror image."};}
   F.dot(q.v,a,"g-dot2",4);F.line(a,q.v,q.v,a,"g-cursor");
   var off=(q.v<-3||q.v>6)?" (These points are off the visible graph.)":"";
   return {box:"f("+as+") = "+q.t+" and f("+q.t+") = "+as,
    html:head+I("f")+"("+as+") = "+calc1+" = "+q.long+", and "+I("f")+"("+q.t+") = "+as+": "+I("f")+"("+I("f")+"("+as+")) = "+as+".<br>So the point ("+as+", "+q.t+") and its mirror image ("+q.t+", "+as+") are both on the graph."+off};}}
};
/* fraction n/d (integers): value, short text (exact decimal or reduced fraction) and long text (fraction ≈ decimal) */
function fr(n,d){if(d<0){n=-n;d=-d;}var a=Math.abs(n),b=d;while(b){var t=a%b;a=b;b=t;}a=a||1;n/=a;d/=a;var v=n/d,r=Math.round(v*100)/100;
 if(d===1||Math.abs(v-r)<1e-9){var s=num(v,2);return {v:v,t:s,long:s};}
 var s=(n<0?MINUS:"")+Math.abs(n)+"/"+d;return {v:v,t:s,long:s+" ≈ "+num(v,2)};}
function br(v){return v<0?"("+num(v,2)+")":num(v,2);}

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_f4" */
  var mark='[data-s67="s6_m5_f4"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
