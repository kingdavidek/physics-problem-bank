/* s6_m5_f3: the graphs of S6_M5_F3, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
 /* ---- helpers for this lesson (combining functions) ---- */
 function q(v){return Math.round(v*2)/2;}                 /* snap to the 0.5 step */
 function par(v){return v<0?"("+num(v)+")":num(v);}       /* negative numbers in brackets when substituted */
 function exact(v){return Math.abs(Math.round(v*100)/100-v)<1e-9;}
 function eqv(v){return (exact(v)?" = ":" ≈ ")+num(v);}   /* "= 3" or "≈ 2.12" */
 function plain(s){return s.replace(/<\/?[a-z]+[^>]*>/g,"");}
 var X=I("x");
 function nw(t){return "<span style=\"white-space:nowrap\">"+t+"</span>";}
 function arrow(F,x1,x2,y){F.seg(x1,y,x2-4,y,"g-line");el("path",{"class":"g-arrow",d:"M"+(x2-6)+","+(y-4)+" L"+x2+","+y+" L"+(x2-6)+","+(y+4)+" Z"},F.dyn);}
 function token(F,x,y,t,cls){var w=Math.max(26,t.length*6.5+10);F.rect(x-w/2,y-11,w,22,cls||"g-token",11);F.text(x,y+4,t,"g-tokentxt");}
 function machine(F,x,y,w,h,name,rule,formula,state){
   F.rect(x,y,w,h,"g-machine",7);
   F.text(x+w/2,y+17,name,"g-readA");F.text(x+w/2,y+32,rule,"g-txt");if(formula)F.text(x+w/2,y+46,formula,"g-lbl");
   if(state==="no")F.text(x+w/2,y+h+15,"✗ not defined","g-readW");}
 /* one row: input -> machine 1 -> middle -> machine 2 -> output. m1/m2 = [name, rule, formula].
    stop: 0 = passes both, 1 = stuck before machine 1, 2 = stuck before machine 2 */
 function row(F,y,inp,m1,mid,m2,out,stop){
   var mh=56,my=y-28;
   token(F,24,y,inp);
   if(stop!==1)arrow(F,45,60,y);
   machine(F,60,my,80,mh,m1[0],m1[1],m1[2],stop===1?"no":"");
   if(stop!==1){arrow(F,140,156,y);token(F,176,y,mid);}
   if(stop===0)arrow(F,196,210,y);
   machine(F,210,my,80,mh,m2[0],m2[1],m2[2],stop===2?"no":"");
   if(stop===0){arrow(F,290,298,y);token(F,318,y,out,"g-token");}
 }
 /* KI2 functions */
 var FN={f:{name:"f",rule:"double, −1",formula:"2x − 1",ev:function(v){return 2*v-1;},
            show:function(v){return "2·"+par(v)+" "+MINUS+" 1";}},
         g:{name:"g",rule:"square",formula:"x²",ev:function(v){return v*v;},
            show:function(v){return par(v)+"²";}}};
 var FORM={"f∘g":I("f")+"("+I("g")+"("+X+")) = 2"+X+"² "+MINUS+" 1","g∘f":I("g")+"("+I("f")+"("+X+")) = (2"+X+" "+MINUS+" 1)²",
           "f∘f":I("f")+"("+I("f")+"("+X+")) = 2(2"+X+" "+MINUS+" 1) "+MINUS+" 1 = 4"+X+" "+MINUS+" 3","g∘g":I("g")+"("+I("g")+"("+X+")) = ("+X+"²)² = "+X+"⁴"};
 return {

 /* ---------- Key idea 1: domain of f + g, f · g, f / g, g / f ---------- */
 domainOverlap:{aria:"interactive graph of f(x) = root of (x + p), g(x) = root of (q - x) and their combination, with the two domains and their overlap",
  frame:{xmin:-4,xmax:5,ymin:-1,ymax:4,xlab:1,ylab:1},
  sliders:[{id:"p",min:-3,max:3,step:.5,value:1,dec:1},{id:"q",min:-3,max:4,step:.5,value:3,dec:1}],
  choice:{id:"op",label:"combination",options:["f + g","f · g","f / g","g / f"],value:"f + g"},
  fix:function(P,set){set("p",q(P.p));set("q",q(P.q));},
  tour:function(){return [{to:{p:1,q:-3},ms:900},{to:{q:-1},ms:1600},{to:{q:-1},ms:900},{to:{q:4},ms:2600},{to:{p:1,q:3},ms:1200}];},
  draw:function(F,P){
   var p=P.p,qq=P.q,a=-p,b=qq,op=P.op,o=F.o;
   var f=function(x){return x+p>=-1e-6?Math.sqrt(Math.max(0,x+p)):NaN;},g=function(x){return qq-x>=-1e-6?Math.sqrt(Math.max(0,qq-x)):NaN;};
   var fs="√("+X+(p>0?" + "+num(p,1):p<0?" "+MINUS+" "+num(-p,1):"")+")",fsb=p===0?"√"+X:fs;
   var gs="√("+(qq===0?MINUS+X:num(qq,1)+" "+MINUS+" "+X)+")";
   /* the two curves (thin) */
   if(a<o.xmax)F.path(f,"g-curve2",Math.max(a,o.xmin),o.xmax);
   if(b>o.xmin)F.path(g,"g-curve2",o.xmin,Math.min(b,o.xmax));
   /* domain bars below the tick labels: f (blue) from a to +inf, g (orange) from -inf to b */
   var yA=-0.55,yB=-0.82;
   var xa=Math.max(a,o.xmin),xb=Math.min(b,o.xmax);
   F.line(xa,yA,o.xmax-0.08,yA,"g-barA");F.dot(a,yA,"g-dot",3.4);
   el("path",{"class":"g-dot",d:"M"+(F.sx(o.xmax)-1)+","+(F.sy(yA)-5)+" L"+(F.sx(o.xmax)+6)+","+F.sy(yA)+" L"+(F.sx(o.xmax)-1)+","+(F.sy(yA)+5)+" Z"},F.top);
   F.line(o.xmin+0.08,yB,xb,yB,"g-barB");F.dot(b,yB,"g-dot2",3.4);
   el("path",{"class":"g-dot2",d:"M"+(F.sx(o.xmin)+1)+","+(F.sy(yB)-5)+" L"+(F.sx(o.xmin)-6)+","+F.sy(yB)+" L"+(F.sx(o.xmin)+1)+","+(F.sy(yB)+5)+" Z"},F.top);
   F.label(o.xmax,yA,"f","g-readA",-14,4,"end");F.label(o.xmin,yB,"g","g-readB",10,4,"start");
   if(a<=o.xmax-0.6)F.label(Math.min(a+0.25,4.2),f(Math.min(a+0.25,4.2))+0.05,"f","g-readA",2,-6);
   if(b>=o.xmin+0.6)F.label(Math.max(b-0.25,-3.8),g(Math.max(b-0.25,-3.8))+0.05,"g","g-readB",-2,-6,"end");
   var head="<b>"+I("f")+"("+X+") = "+fsb+"</b>, <b>"+I("g")+"("+X+") = "+gs+"</b><br>"+I("f")+" is defined for "+X+" ≥ "+num(a,1)+", "+I("g")+" for "+X+" ≤ "+num(b,1)+". ";
   var opH=op.replace("f",I("f")).replace("g",I("g"));
   if(a>b){
     return {box:"The domains do not overlap: "+op+" is not defined",
       html:head+"<br><b class='noc'>The domains do not overlap</b>: no "+X+" is in both, so "+opH+" is not defined for any "+X+"."};}
   /* overlap shading */
   el("rect",{"class":"g-shadeG",x:F.sx(a),y:F.T,width:Math.max(0.01,F.sx(b)-F.sx(a)),height:F.sy(0)-F.T,opacity:.5},F.dyn);
   if(a===b){
     var one="The domains meet only at "+X+" = "+num(a,1)+".";
     if(op==="f + g"||op==="f · g"){F.dot(a,0,"g-dot",4.2);
       return {box:"domain of "+op+": only x = "+num(a,1),
        html:head+"<br>"+one+" There "+I("f")+"("+num(a,1)+") = 0 and "+I("g")+"("+num(a,1)+") = 0, so the domain of "+opH+" is just the one value "+X+" = <b>"+num(a,1)+"</b>."};}
     return {box:op+" is not defined for any x",
       html:head+"<br>"+one+" There the denominator is "+(op==="f / g"?I("g"):I("f"))+"("+num(a,1)+") = 0, so <b class='noc'>"+opH+" is not defined for any "+X+"</b>."};}
   /* a < b: the combination on its domain */
   var h,lo=a,hi=b,loIn=true,hiIn=true,extra="";
   if(op==="f + g")h=function(x){return f(x)+g(x);};
   else if(op==="f · g")h=function(x){return f(x)*g(x);};
   else if(op==="f / g"){h=function(x){return f(x)/g(x);};hiIn=false;extra="Also remove "+X+" = "+num(b,1)+": there the denominator is "+I("g")+"("+num(b,1)+") = √0 = 0. ";}
   else {h=function(x){return g(x)/f(x);};loIn=false;extra="Also remove "+X+" = "+num(a,1)+": there the denominator is "+I("f")+"("+num(a,1)+") = √0 = 0. ";}
   var x0=Math.max(lo,o.xmin)+(loIn?0:0.002),x1=Math.min(hi,o.xmax)-(hiIn?0:0.002);
   if(x1>x0)F.path(h,"g-curve",x0,x1);
   F.line(Math.max(lo,o.xmin),0,Math.min(hi,o.xmax),0,"g-okbar");
   F.dot(lo,0,loIn?"g-dot":"g-open",4);F.dot(hi,0,hiIn?"g-dot":"g-open",4);
   var mx=Math.min(Math.max((a+b)/2,o.xmin+0.3),o.xmax-0.6),my=h(mx);
   if(isFinite(my)&&my<3.6)F.label(mx,my,op,"g-read",4,-8);
   var dom=interval(lo,hi,loIn,hiIn);
   return {box:"overlap ["+num(a,1)+", "+num(b,1)+"];  domain of "+op+": "+dom,
     html:head+"Both are defined on the overlap <b>["+num(a,1)+", "+num(b,1)+"]</b>.<br>"+extra+"Domain of "+opH+": <b>"+dom+"</b>."};}},

 /* ---------- Key idea 2: composition, two machines ---------- */
 compose:{aria:"two function machines: a number goes through the inner function first, then the outer function",
  frame:{canvas:true,height:200},
  sliders:[{id:"n",label:"input <i>x</i>",min:-3,max:4,step:1,value:3,dec:0}],
  choice:{id:"op",label:"order",options:["f∘g","g∘f","f∘f","g∘g"],value:"f∘g"},
  fix:function(P,set){set("n",Math.round(P.n));},
  tour:function(){return [{to:{n:-3},ms:900},{to:{n:4},ms:4200},{to:{n:3},ms:900}];},
  draw:function(F,P){var n=P.n,op=P.op,outer=FN[op.charAt(0)],inner=FN[op.charAt(2)];
   var m=inner.ev(n),r=outer.ev(m),io=I(outer.name),ii=I(inner.name);
   F.text(170,20,"("+op+")("+num(n,0)+") = "+outer.name+"("+inner.name+"("+num(n,0)+"))","g-read");
   F.text(100,58,"1st: inner","g-lbl");F.text(250,58,"2nd: outer","g-lbl");
   row(F,95,num(n,0),[inner.name,inner.rule,inner.formula],num(m,0),[outer.name,outer.rule,outer.formula],num(r,0),0);
   var html="<b>("+io+"∘"+ii+")("+num(n,0)+") = "+io+"("+ii+"("+num(n,0)+"))</b><br>"+ii+" is the inner function: it acts first. "+ii+"("+num(n,0)+") = "+inner.show(n)+" = "+num(m,0)+".<br>"+
     "Then "+io+": "+io+"("+num(m,0)+") = "+outer.show(m)+" = <b>"+num(r,0)+"</b>.<br>Formula: "+FORM[op]+".";
   if(op==="f∘g"||op==="g∘f"){var other=op==="f∘g"?"g∘f":"f∘g",oo=FN[other.charAt(0)],oi=FN[other.charAt(2)],r2=oo.ev(oi.ev(n));
     var oh="("+I(other.charAt(0))+"∘"+I(other.charAt(2))+")("+num(n,0)+")";
     html+="<br>Other order: "+oh+" = "+num(r2,0)+". "+(r2===r?"<b>Same value at this "+X+"</b>, but the two formulas are different functions.":"<b class='noc'>Different</b>: the order matters.");}
   return {box:"("+op+")("+num(n,0)+") = "+outer.name+"("+num(m,0)+") = "+num(r,0),html:html};}},

 /* ---------- Key idea 3: the domain of a composite ---------- */
 composeDomain:{aria:"two function machines and a number line: an input is in the domain of the composite only if it passes both machines",
  frame:{canvas:true,height:236},
  sliders:[{id:"x",label:"input <i>x</i>",min:-2,max:10,step:.5,value:7,dec:1}],
  choice:{id:"op",label:"composite",options:["f∘g","g∘f"],value:"f∘g"},
  fix:function(P,set){set("x",q(P.x));},
  tour:function(){return [{to:{x:-2},ms:900},{to:{x:10},ms:5200},{to:{x:7},ms:1000}];},
  draw:function(F,P){var x=P.x,op=P.op,xs=num(x,1),fg=op==="f∘g";
   var html,box,stop,mid="",out="",ok;
   var m1=fg?["g","subtract 3","x − 3"]:["f","square root","√x"],m2=fg?["f","square root","√x"]:["g","square, +1","x² + 1"];
   if(fg){var gx=x-3;
     if(gx<0){stop=2;ok=false;mid=num(gx,1);
       html=I("g")+"("+xs+") = "+xs+" "+MINUS+" 3 = "+num(gx,1)+", then "+I("f")+"("+num(gx,1)+") = √("+num(gx,1)+") is <b class='noc'>not defined</b> ✗<br>So "+xs+" is <b class='noc'>not</b> in the domain of "+I("f")+"∘"+I("g")+": "+I("g")+"("+X+") must be ≥ 0.";
       box="x = "+xs+": g("+xs+") = "+num(gx,1)+", √("+num(gx,1)+") not defined ✗";}
     else{stop=0;ok=true;var r=Math.sqrt(gx);mid=num(gx,1);out=num(r);
       html=I("g")+"("+xs+") = "+xs+" "+MINUS+" 3 = "+num(gx,1)+", then "+I("f")+"("+num(gx,1)+") = √"+num(gx,1)+eqv(r)+" ✓"+(gx===0?" (end point included)":"")+"<br>So "+xs+" <b class='okc'>is</b> in the domain of "+I("f")+"∘"+I("g")+".";
       box="x = "+xs+": g("+xs+") = "+num(gx,1)+", f("+num(gx,1)+")"+eqv(r)+" ✓";}}
   else{
     if(x<0){stop=1;ok=false;
       html=I("f")+"("+xs+") = √("+xs+") is <b class='noc'>not defined</b> ✗: the input is stuck at the first machine.<br>The simplified formula "+X+" + 1 = "+num(x+1,1)+" can be calculated, but "+xs+" is <b class='noc'>not</b> in the domain of "+I("g")+"∘"+I("f")+".";
       box="x = "+xs+": f("+xs+") = √("+xs+") not defined ✗";}
     else{stop=0;ok=true;var s=Math.sqrt(x),ex=exact(s);mid=ex?num(s):"√"+xs;out=num(x+1,1);
       html=I("f")+"("+xs+") = √"+xs+(ex?" = "+num(s):"")+", then "+I("g")+"("+(ex?num(s):"√"+xs)+") = "+(ex?num(s)+"²":"(√"+xs+")²")+" + 1 = "+num(x+1,1)+" ✓"+(x===0?" (end point included)":"")+"<br>So "+xs+" <b class='okc'>is</b> in the domain of "+I("g")+"∘"+I("f")+". (The simplified formula is "+X+" + 1.)";
       box="x = "+xs+": f("+xs+") = "+(ex?num(s):"√"+xs)+", g(f("+xs+")) = "+num(x+1,1)+" ✓";}}
   F.text(170,18,(fg?"(f∘g)(x) = √(x − 3)":"(g∘f)(x) = (√x)² + 1")+":  "+(fg?"g":"f")+" acts first","g-read");
   row(F,70,xs,m1,mid,m2,out,stop);
   /* number line */
   var L=28,R=318,sx=function(v){return L+(v+2)/12*(R-L);},y=168,bd=fg?3:0;
   F.seg(L-6,y,R+8,y,"g-line");
   for(var k=-2;k<=10;k++){F.seg(sx(k),y-3,sx(k),y+3,"g-line");F.text(sx(k),y+15,num(k,0),"g-lbl");}
   F.seg(sx(-2),y,sx(bd),y,"g-nobar");F.seg(sx(bd),y,R,y,"g-okbar");F.circ(sx(bd),y,4.2,"g-dot");
   F.text(sx(bd)+4,y-12,"domain of "+op+": ["+bd+", +∞[","g-readG","start");
   F.circ(sx(x),y,5.5,ok?"g-dot2":"g-open");
   html+="<br>Domain of "+I(op.charAt(0))+"∘"+I(op.charAt(2))+": <b>"+(fg?X+" "+MINUS+" 3 ≥ 0, so [3, +∞[":X+" ≥ 0 (for √"+X+"), so [0, +∞[")+"</b>.";
   return {box:box,html:html};}},

 /* ---------- Key idea 4: writing a function as f(g(x)) ---------- */
 decompose:{aria:"a function split into an inner and an outer machine",
  frame:{canvas:true,height:200},
  sliders:[{id:"x",label:"<i>x</i>",min:-2,max:3,step:.5,value:2,dec:1}],
  choice:{id:"h",label:"function",options:["(2x − 1)³","√(5 − x)","cos(3x)","1/(x + 4)"],value:"(2x − 1)³"},
  fix:function(P,set){set("x",q(P.x));},
  tour:function(){return [{to:{x:-2},ms:900},{to:{x:3},ms:4000},{to:{x:2},ms:900}];},
  draw:function(F,P){var x=P.x,xs=num(x,1),hn=P.h,D;
   if(hn==="(2x − 1)³")D={in:"2x − 1",out:"x³",ir:"double, −1",or:"cube",gi:function(v){return 2*v-1;},gs:function(v){return "2·"+par(v)+" "+MINUS+" 1";},fo:function(u){return u*u*u;},fs:function(u){return par(u)+"³";},hs:"(2·"+par(x)+" "+MINUS+" 1)³"};
   else if(hn==="√(5 − x)")D={in:"5 − x",out:"√x",ir:"5 minus x",or:"square root",gi:function(v){return 5-v;},gs:function(v){return "5 "+MINUS+" "+par(v);},fo:function(u){return Math.sqrt(u);},fs:function(u){return "√"+num(u,1);},hs:"√(5 "+MINUS+" "+par(x)+")"};
   else if(hn==="cos(3x)")D={in:"3x",out:"cos x",ir:"triple",or:"cosine",gi:function(v){return 3*v;},gs:function(v){return "3·"+par(v);},fo:function(u){return Math.cos(u);},fs:function(u){return "cos("+num(u,1)+")";},hs:"cos(3·"+par(x)+")"};
   else D={in:"x + 4",out:"1/x",ir:"add 4",or:"one over",gi:function(v){return v+4;},gs:function(v){return par(v)+" + 4";},fo:function(u){return 1/u;},fs:function(u){return "1/"+num(u,1);},hs:"1/("+par(x)+" + 4)"};
   var u=D.gi(x),r=D.fo(u);if(Math.abs(r)<1e-12)r=0;
   F.text(170,20,"h(x) = "+hn+" = f(g(x))","g-read");
   F.text(100,58,"inner g(x) = "+D.in,"g-lbl");F.text(250,58,"outer f(x) = "+D.out,"g-lbl");
   row(F,95,xs,["g",D.ir,D.in],num(u,1),["f",D.or,D.out],num(r),0);
   var html="<b>"+I("h")+"("+X+") = "+hn.replace(/x/g,X)+"</b>: inner <b>"+I("g")+"("+X+") = "+D.in.replace(/x/,X)+"</b>, outer <b>"+I("f")+"("+X+") = "+D.out.replace(/x/,X)+"</b>.<br>"+
     X+" = "+xs+": inner "+I("g")+"("+xs+") = "+D.gs(x)+" = "+num(u,1)+", then outer "+I("f")+"("+num(u,1)+") = "+D.fs(u)+eqv(r)+".<br>"+
     "Check: "+I("h")+"("+xs+") = "+D.hs+eqv(r)+" ✓"+(hn==="cos(3x)"?" (calculator in radians)":"");
   return {box:"x = "+xs+": g("+xs+") = "+num(u,1)+", f("+num(u,1)+")"+eqv(r),html:html};}},

 /* ---------- Key idea 5: a function and its inverse undo each other ---------- */
 undo:{aria:"two rows of function machines: f after g and g after f, to test whether g is the inverse of f",
  frame:{canvas:true,height:250},
  sliders:[{id:"n",label:"input <i>x</i>",min:-3,max:4,step:1,value:3,dec:0}],
  choice:{id:"g",label:"choice of g",options:["g(x) = (x − 4)/2","g(x) = x/2 − 4"],value:"g(x) = (x − 4)/2"},
  fix:function(P,set){set("n",Math.round(P.n));},
  tour:function(){return [{to:{n:-3},ms:900},{to:{n:4},ms:4000},{to:{n:3},ms:900}];},
  draw:function(F,P){var n=P.n,good=P.g==="g(x) = (x − 4)/2",ns=num(n,0);
   var f=function(v){return 2*v+4;},g=good?function(v){return (v-4)/2;}:function(v){return v/2-4;};
   var fsh=function(v){return "2·"+par(v)+" + 4";},gsh=good?function(v){return "("+num(v)+" "+MINUS+" 4)/2";}:function(v){return par(v)+"/2 "+MINUS+" 4";};
   var gr=good?"−4, then halve":"halve, −4",gf=good?"(x − 4)/2":"x/2 − 4";
   var a1=g(n),r1=f(a1),a2=f(n),r2=g(a2);
   F.text(170,18,"f(x) = 2x + 4   and   "+P.g,"g-read");
   F.text(170,42,"f(g("+ns+")): g first, then f "+(r1===n?"✓":"✗"),r1===n?"g-readG":"g-readW");
   row(F,82,ns,["g",gr,gf],num(a1),["f","double, +4","2x + 4"],num(r1),0);
   F.text(170,134,"g(f("+ns+")): f first, then g "+(r2===n?"✓":"✗"),r2===n?"g-readG":"g-readW");
   row(F,174,ns,["f","double, +4","2x + 4"],num(a2),["g",gr,gf],num(r2),0);
   var line1=I("f")+"("+I("g")+"("+ns+")) = "+I("f")+"("+num(a1)+") = "+fsh(a1)+" = <b>"+num(r1)+"</b> "+(r1===n?"<b class='okc'>✓ back to "+ns+"</b>":"<b class='noc'>✗ not "+ns+"</b>");
   var line2=I("g")+"("+I("f")+"("+ns+")) = "+I("g")+"("+num(a2)+") = "+gsh(a2)+" = <b>"+num(r2)+"</b> "+(r2===n?"<b class='okc'>✓ back to "+ns+"</b>":"<b class='noc'>✗ not "+ns+"</b>");
   var forms=good?"For every "+X+": "+nw(I("f")+"("+I("g")+"("+X+")) = 2·("+X+" "+MINUS+" 4)/2 + 4 = "+X)+" and "+nw(I("g")+"("+I("f")+"("+X+")) = (2"+X+" + 4 "+MINUS+" 4)/2 = "+X+".")+"<br><b class='okc'>Both give back "+X+": "+I("g")+" is the inverse of "+I("f")+".</b>"
     :"For every "+X+": "+nw(I("f")+"("+I("g")+"("+X+")) = 2("+X+"/2 "+MINUS+" 4) + 4 = "+X+" "+MINUS+" 4")+" and "+nw(I("g")+"("+I("f")+"("+X+")) = (2"+X+" + 4)/2 "+MINUS+" 4 = "+X+" "+MINUS+" 2.")+"<br><b class='noc'>Neither gives back "+X+": this "+I("g")+" is not the inverse of "+I("f")+".</b>";
   return {box:good?"f(g("+ns+")) = "+num(r1)+" and g(f("+ns+")) = "+num(r2)+": both give "+ns+" ✓":"f(g("+ns+")) = "+num(r1)+", g(f("+ns+")) = "+num(r2)+": not "+ns+" ✗",
     html:line1+"<br>"+line2+"<br>"+forms};}}
 };
})();

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_f3" */
  var mark='[data-s67="s6_m5_f3"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
