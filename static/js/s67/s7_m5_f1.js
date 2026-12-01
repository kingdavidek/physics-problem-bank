/* s7_m5_f1: the graphs of S7_M5_F1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- helpers for this lesson (S7 5P Functions 1: review of functions) ---------- */
/* symmetric rounding to d decimals, so that a value and its opposite always print as opposites */
function r2(v,d){if(d==null)d=2;var m=Math.pow(10,d),r=Math.round(Math.abs(v)*m+1e-7)/m;r=v<0?-r:r;if(Math.abs(r)<1e-12)r=0;return r;}
function nm(v,d){var r=r2(v,d);return String(r).replace("-",MINUS);}
function exactd(v,d){var m=Math.pow(10,d==null?2:d);return Math.abs(v*m-Math.round(v*m))<1e-7;}
function eqv(v,d){if(d==null)d=2;return (exactd(v,d)?"= ":"≈ ")+nm(v,d);}
function br(v){return v<0?"("+nm(v,2)+")":nm(v,2);}
/* value with enough decimals for small numbers */
function eqvS(v){var a=Math.abs(v),d=a>=0.1||a===0?2:a>=0.01?3:4;return eqv(v,d);}
function plain(s){return s.replace(/<\/?[a-z]+[^>]*>/g,"").replace(/&lt;/g,"<").replace(/&gt;/g,">");}
function snap(P,set,k,st){set(k,Math.round(P[k]/st)*st);}
/* "x − 2", "x + 1", "x" */
function fac(v){return v===0?I("x"):I("x")+(v>0?" "+MINUS+" ":" + ")+num(Math.abs(v),1);}
function facP(v,m){var s=v===0?I("x"):"("+fac(v)+")";return s+(m===2?"²":"");}
/* union of the pieces of the real line where a condition holds.
   crit: sorted critical values; pin[i]: piece i (i = 0..n) is in; cin[i]: point crit[i] is in */
function unionText(crit,pin,cin){var n=crit.length,els=[],out=[],i;
  for(i=0;i<=n;i++){els.push({t:"piece",i:i,inn:pin[i]});if(i<n)els.push({t:"pt",i:i,inn:cin[i]});}
  for(i=0;i<els.length;i++){if(!els[i].inn)continue;var j=i;while(j+1<els.length&&els[j+1].inn)j++;
    var A=els[i],B=els[j];
    if(A.t==="pt"&&B.t==="pt"&&i===j){out.push("{"+num(crit[A.i],1)+"}");}
    else{var lo=A.t==="piece"?(A.i===0?-Infinity:crit[A.i-1]):crit[A.i],loIn=A.t==="pt";
      var hi=B.t==="piece"?(B.i===n?Infinity:crit[B.i]):crit[B.i],hiIn=B.t==="pt";
      if(lo===-Infinity&&hi===Infinity)out.push("ℝ");else out.push(interval(lo,hi,loIn,hiIn));}
    i=j;}
  if(!out.length)return "no "+I("x");
  if(out.length===1&&out[0]==="ℝ")return "every "+I("x");
  return "on "+out.join(" ∪ ");}
/* compare two printed values */
function cmpTxt(a,b){if(a===b&&a===0)return "both 0";if(a===b)return "equal";if(a===-b)return "opposite";return "not equal and not opposite";}

/* ---------- the explorers ---------- */
var EXPLORERS={
 /* Key idea 1: testing x-values in a formula */
 domtest:{aria:"number line test of the domain of a function",frame:{canvas:true,height:190},
  sliders:[{id:"x",label:"test <i>x</i>",min:-5,max:6,step:.5,value:-5,dec:1}],
  choice:{id:"fn",label:"function",options:["√(2x + 3)","ln(4 − x) / (x + 1)","eˣ / (x² − 1)","1 / √(5 − x)"],value:"ln(4 − x) / (x + 1)"},
  fix:function(P,set){snap(P,set,"x",.5);},
  tour:function(){return [{to:{x:-5},ms:600},{to:{x:6},ms:6500}];},
  draw:function(F,P){var x=P.x,fn=P.fn,X=I("x"),fx=I("f")+"("+num(x,1)+")";
   var D={
    "√(2x + 3)":{brk:[[-1.5,true]],dom:"["+MINUS+"1.5, +∞[",ok:function(t){return t>=-1.5-1e-9;},
      test:function(t){var u=2*t+3;if(u<-1e-9)return [false,"2"+X+" + 3 = "+num(u,1)+" is negative, so √(2"+X+" + 3) is not defined."];
        if(Math.abs(u)<1e-9)return [true,"2"+X+" + 3 = 0 and √0 = 0, so "+fx+" = 0. The end point is included (filled dot)."];
        return [true,fx+" = √"+num(u,1)+" "+eqv(Math.sqrt(u))+"."];}},
    "ln(4 − x) / (x + 1)":{brk:[[-1,false],[4,false]],dom:"]"+MINUS+"∞, "+MINUS+"1[ ∪ ]"+MINUS+"1, 4[",ok:function(t){return t<4-1e-9&&Math.abs(t+1)>1e-9;},
      test:function(t){var u=4-t,d=t+1;if(u<-1e-9)return [false,"4 − "+X+" = "+num(u,1)+" is negative, and ln of a negative number is not defined."];
        if(Math.abs(u)<1e-9)return [false,"4 − "+X+" = 0, and ln 0 is not defined (open dot): ln needs a number &gt; 0."];
        if(Math.abs(d)<1e-9)return [false,"the denominator is "+MINUS+"1 + 1 = 0: you cannot divide by 0 (open dot)."];
        return [true,fx+" = ln "+num(u,1)+" / "+br(d)+" "+eqvS(Math.log(u)/d)+"."];}},
    "eˣ / (x² − 1)":{brk:[[-1,false],[1,false]],dom:"]"+MINUS+"∞, "+MINUS+"1[ ∪ ]"+MINUS+"1, 1[ ∪ ]1, +∞[",ok:function(t){return Math.abs(t*t-1)>1e-9;},
      test:function(t){var d=t*t-1;if(Math.abs(d)<1e-9)return [false,"the denominator is "+br(t)+"² − 1 = 0: you cannot divide by 0 (open dot). The top, e<sup>"+X+"</sup>, can always be calculated."];
        return [true,fx+" = e<sup>"+num(t,1)+"</sup> / "+br(d)+" "+eqvS(Math.exp(t)/d)+"."];}},
    "1 / √(5 − x)":{brk:[[5,false]],dom:"]"+MINUS+"∞, 5[",ok:function(t){return t<5-1e-9;},
      test:function(t){var u=5-t;if(u<-1e-9)return [false,"5 − "+X+" = "+num(u,1)+" is negative, so √(5 − "+X+") is not defined."];
        if(Math.abs(u)<1e-9)return [false,"5 − "+X+" = 0, so you would need 1/√0 = 1/0: you cannot divide by 0 (open dot). Here the inside must be &gt; 0, not ≥ 0."];
        return [true,fx+" = 1/√"+num(u,1)+" "+eqv(1/Math.sqrt(u))+"."];}}
   }[fn];
   var Y0=92,sx=function(v){return 30+(v+5)/11*290;};
   F.text(170,24,"f(x) = "+fn,"g-txt");
   F.seg(sx(-5)-6,Y0,sx(6)+8,Y0,"g-line");
   for(var v=-5;v<=6;v++){F.seg(sx(v),Y0-4,sx(v),Y0+4,"g-tick");F.text(sx(v),Y0+18,num(v),"g-lbl");}
   /* colour the tested part, from −5 up to the cursor */
   var cuts=[-5].concat(D.brk.map(function(b){return b[0];}).filter(function(b){return b>-5&&b<x;})).concat([x]);
   for(var i=0;i+1<cuts.length;i++){var a0=cuts[i],a1=cuts[i+1];if(a1-a0<1e-9)continue;var ok=D.ok((a0+a1)/2);
     F.seg(sx(a0),Y0,sx(a1),Y0,ok?"g-okbar":"g-nobar");}
   D.brk.forEach(function(b){if(b[0]<=x+1e-9){var c=F.circ(sx(b[0]),Y0,5,b[1]?"g-dot":"g-open");c.setAttribute("style",b[1]?"fill:var(--good)":"stroke:var(--warn);stroke-width:2.2");}});
   var r=D.test(x);
   F.seg(sx(x),Y0-26,sx(x),Y0+8,"g-cursor");el("path",{"class":"g-arrow",d:"M"+(sx(x)-5)+","+(Y0-34)+" L"+(sx(x)+5)+","+(Y0-34)+" L"+sx(x)+","+(Y0-26)+" Z"},F.dyn);
   F.text(Math.min(300,Math.max(40,sx(x))),Y0-40,"x = "+num(x,1),"g-readA");
   F.text(170,138,r[0]?"x = "+num(x,1)+" is in the domain ✓":"x = "+num(x,1)+" is not in the domain ✗",r[0]?"g-readG":"g-readW");
   var done=x>=6-1e-9;
   if(done)F.text(170,158,"domain: "+D.dom,"g-read");
   var html="<b>"+X+" = "+num(x,1)+"</b>: "+r[1]+" "+(r[0]?"<b class='okc'>In the domain ✓</b>":"<b class='noc'>Not in the domain ✗</b>");
   html+=done?"<br>Domain: <b>"+D.dom+"</b>.":"<br>Move "+X+" to 6 to see the whole domain.";
   return {box:done?"domain "+D.dom:"green: allowed  ·  orange: not allowed",html:html};}},

 /* Key idea 2: the range, read from the graph */
 range:{aria:"graph of a function with its domain on the x-axis and its range on the y-axis",frame:{xmin:-5,xmax:5,ymin:-4,ymax:8,xlab:1,ylab:2,ystep:1},
  sliders:[{id:"x",min:-5,max:5,step:.1,value:-2,dec:1}],
  choice:{id:"fn",label:"function",options:["5 − 2√(x + 4)","(3x − 1)/(x + 2)","x² − 2 ln x"],value:"5 − 2√(x + 4)"},
  fix:function(P,set){snap(P,set,"x",.1);},
  tour:function(P){return P.fn==="x² − 2 ln x"?[{to:{x:.2},ms:800},{to:{x:1},ms:1800},{to:{x:3},ms:2200},{to:{x:1},ms:1500}]
     :P.fn==="5 − 2√(x + 4)"?[{to:{x:-5},ms:800},{to:{x:-4},ms:900},{to:{x:5},ms:3500},{to:{x:-2},ms:1500}]
     :[{to:{x:-5},ms:800},{to:{x:-2.1},ms:2200},{to:{x:-1.9},ms:600},{to:{x:5},ms:2600}];},
  draw:function(F,P){var x=P.x,fn=P.fn,X=I("x"),o=F.o,f,inD,why,dom,ran,html,key="";
   var xa=0.12,ya=-0.12; /* bars drawn just beside the axes */
   if(fn==="5 − 2√(x + 4)"){f=function(t){return 5-2*Math.sqrt(t+4);};
     F.path(f,"g-curve",-4,o.xmax);
     F.line(-4,ya,o.xmax,ya,"g-barB");F.dot(-4,ya,"g-dot2",3.4);
     F.line(xa,o.ymin,xa,5,"g-barA");F.dot(xa,5,"g-dot",3.4);
     inD=x>=-4-1e-9;dom="["+MINUS+"4, +∞[";ran="]"+MINUS+"∞, 5]";
     why=inD?"":X+" + 4 = "+num(x+4,1)+" is negative, so √("+X+" + 4) is not defined.";
     if(inD){var u=x+4;html=I("f")+"("+num(x,1)+") = 5 − 2√"+num(u,1)+" "+eqv(f(x))+".";
       if(Math.abs(u)<1e-9)key="<b class='okc'>"+X+" = "+MINUS+"4: √0 = 0, so "+I("f")+"("+MINUS+"4) = 5, the largest value.</b> It is reached, so 5 is in the range (closed bracket).";
       else key="√("+X+" + 4) &gt; 0 here, so "+I("f")+"("+X+") &lt; 5. Further right the values keep going down, with no lowest value.";}
   }else if(fn==="(3x − 1)/(x + 2)"){f=function(t){return (3*t-1)/(t+2);};
     F.line(-2,o.ymin,-2,o.ymax,"g-dash");F.line(o.xmin,3,o.xmax,3,"g-dash");
     F.path(f,"g-curve",o.xmin,-2.0001);F.path(f,"g-curve",-1.9999,o.xmax);
     F.line(o.xmin,ya,o.xmax,ya,"g-barB");F.dot(-2,ya,"g-open",3.4);
     F.line(xa,o.ymin,xa,o.ymax,"g-barA");F.dot(xa,3,"g-open",3.4);
     inD=Math.abs(x+2)>1e-9;dom="ℝ ∖ {"+MINUS+"2}";ran="ℝ ∖ {3}";
     why="the denominator is "+MINUS+"2 + 2 = 0: you cannot divide by 0.";
     if(inD){html=I("f")+"("+num(x,1)+") = "+br(r2(3*x-1,1))+" / "+br(r2(x+2,1))+" "+eqv(f(x))+".";
       key="Solving "+I("y")+" = (3"+X+" − 1)/("+X+" + 2) gives "+X+" = ("+MINUS+"1 − 2"+I("y")+")/("+I("y")+" − 3): every "+I("y")+" works except "+I("y")+" = 3. The graph gets close to the line "+I("y")+" = 3 but never reaches it.";}
   }else{f=function(t){return t*t-2*Math.log(t);};
     F.path(f,"g-curve",0.005,o.xmax);
     F.line(0,ya,o.xmax,ya,"g-barB");F.dot(0,ya,"g-open",3.4);
     F.line(xa,1,xa,o.ymax,"g-barA");F.dot(xa,1,"g-dot",3.4);F.dot(1,1,"g-dot",3.4);F.label(1,1,"(1, 1)","g-readA",4,14,"middle");
     inD=x>1e-9;dom="]0, +∞[";ran="[1, +∞[";
     why="ln "+X+" needs "+X+" &gt; 0.";
     if(inD){html=I("f")+"("+num(x,1)+") = "+nm(x*x,2)+" − 2 ln "+num(x,1)+" "+eqv(f(x))+".";
       if(Math.abs(x-1)<1e-9)key="<b class='okc'>Lowest point (1, 1)</b>: "+I("f")+"′("+X+") = 2"+X+" − 2/"+X+" is 0 at "+X+" = 1. "+I("f")+" decreases on ]0, 1] and increases on [1, +∞[, so the smallest value is "+I("f")+"(1) = 1, and it is reached (closed bracket).";
       else key=I("f")+" decreases on ]0, 1] and increases on [1, +∞[ (table of variations), so the smallest value is "+I("f")+"(1) = 1. Close to 0, and for large "+X+", the values of "+I("f")+" are as large as you like: no largest value.";}
   }
   if(inD){var y=f(x),off=y>o.ymax?" (above the window)":y<o.ymin?" (below the window)":"";
     if(!off){F.line(x,y,x,0,"g-dash");F.line(x,y,0,y,"g-dash");F.dot(x,y,"g-dot",4.2);F.dot(0,y,"g-dot2",3);}
     else F.label(x,y>o.ymax?o.ymax:o.ymin,y>o.ymax?"↑":"↓","g-readA",0,y>o.ymax?12:-4,"middle");
     html="<b>"+X+" = "+num(x,1)+"</b>: "+html.replace(/\.$/,off+".")+"<br>"+key;}
   else html="<b>"+X+" = "+num(x,1)+"</b> is <b class='noc'>not in the domain</b>: "+why+" No point is drawn.";
   html+="<br>Domain <b>"+dom+"</b> (bar on the "+X+"-axis). Range <b>"+ran+"</b> (bar on the "+I("y")+"-axis).";
   return {box:"f(x) = "+fn+"  ·  range "+ran,html:html};}},

 /* Key idea 3: even, odd or neither */
 parity:{aria:"interactive graph comparing f(x) and f(-x) for an even, an odd and two other functions",frame:{xmin:-3,xmax:3,ymin:-4,ymax:4,xlab:1,ylab:1},
  sliders:[{id:"x",min:0,max:3,step:.1,value:1.5,dec:1}],
  choice:{id:"fn",label:"function",options:["½(eˣ + e⁻ˣ)","4x/(x² + 1)","x³ − 2x²","x² ln x"],value:"½(eˣ + e⁻ˣ)"},
  fix:function(P,set){snap(P,set,"x",.1);},
  tour:function(){return [{to:{x:0},ms:900},{to:{x:2},ms:2600},{to:{x:1},ms:1500}];},
  draw:function(F,P){var x=P.x,fn=P.fn,X=I("x"),o=F.o,f,kind,dneg=true;
   if(fn==="½(eˣ + e⁻ˣ)"){f=function(t){return (Math.exp(t)+Math.exp(-t))/2;};kind="even";}
   else if(fn==="4x/(x² + 1)"){f=function(t){return 4*t/(t*t+1);};kind="odd";}
   else if(fn==="x³ − 2x²"){f=function(t){return t*t*t-2*t*t;};kind="neither";}
   else{f=function(t){return t*t*Math.log(t);};kind="dom";}
   if(kind==="dom")F.path(f,"g-curve",0.002,o.xmax);else F.path(f,"g-curve");
   var off=function(v){return v>o.ymax?" (above the window)":v<o.ymin?" (below the window)":"";};
   var xs=num(x,1),mxs=num(-x,1),html,box,c;
   if(kind==="dom"){
     if(x<1e-9){html="<b>"+X+" = 0</b> is not in the domain: "+X+"² ln "+X+" needs "+X+" &gt; 0.";box="x = 0 is not in the domain";}
     else{var A=eqv(f(x),3);F.dot(x,f(x),"g-dot",4);F.label(x,f(x),"P","g-readA",6,-6);
       F.dot(-x,f(x),"g-open",3.4);
       html=I("f")+"("+xs+") "+A+off(f(x))+", but <b class='noc'>"+mxs+" is not in the domain</b>: ln needs "+X+" &gt; 0.";box="f("+xs+") "+A+", f("+mxs+") is not defined";}
     html+="<br>The domain ]0, +∞[ is not symmetric, so "+I("f")+" is <b class='noc'>neither</b> even nor odd (Step 1).";
     return {box:box,html:html};}
   var fa=f(x),fb=f(-x),A=r2(fa,3),B=r2(fb,3);
   if(x>1e-9){F.line(x,fa,-x,fa,"g-dash");F.line(x,fa,-x,-fa,"g-dash");F.dot(-x,fa,"g-open",3.4);F.dot(-x,-fa,"g-open",3.4);}
   F.dot(x,fa,"g-dot",4);F.dot(-x,fb,"g-dot2",4);
   F.label(x,fa,"P","g-readA",6,-6);if(x>1e-9)F.label(-x,fb,"Q","g-readB",-6,-6,"end");
   c=cmpTxt(A,B);
   var test=I("f")+"("+xs+") "+eqv(fa,3)+off(fa)+" and "+I("f")+"("+mxs+") "+eqv(fb,3)+off(fb)+": <b>"+c+"</b>.";
   var concl;
   if(x<1e-9)concl=X+" = 0 tells you nothing, because −0 = 0. Move "+X+".";
   else if(kind==="even")concl=I("f")+"(−"+X+") = ½(e<sup>−"+X+"</sup> + e<sup>"+X+"</sup>) = "+I("f")+"("+X+") for every "+X+", so "+I("f")+" is <b class='okc'>even</b>: P and Q are at the same height, and the graph is symmetric about the "+I("y")+"-axis.";
   else if(kind==="odd")concl=I("f")+"(−"+X+") = −4"+X+"/("+X+"² + 1) = −"+I("f")+"("+X+") for every "+X+", so "+I("f")+" is <b class='okc'>odd</b>: P and Q are at opposite heights, and the graph is symmetric about the origin.";
   else concl="Not equal and not opposite for this one number, so "+I("f")+" is <b class='noc'>neither</b> even nor odd (Step 4). Q is not at either open dot.";
   return {box:"f("+xs+") "+eqv(fa,3)+", f("+mxs+") "+eqv(fb,3)+": "+c.replace("not equal and not opposite","neither"),
    html:"<b>"+I("f")+"("+X+") = "+fn.replace(/x/g,X)+"</b><br>"+test+"<br>"+concl};}},

 /* Key idea 4: the sign table of (x − p)(x − q)/(x − r) */
 signTable:{aria:"interactive graph of f(x) = (x - p)(x - q)/(x - r) with its sign table and a cursor",frame:{xmin:-4,xmax:8,ymin:-8,ymax:12,xlab:1,ylab:2,ystep:2},
  sliders:[{id:"p",min:-3,max:5,step:1,value:-1,dec:0},{id:"q",min:-3,max:5,step:1,value:2,dec:0},{id:"r",min:-3,max:5,step:1,value:3,dec:0},{id:"x",label:"cursor <i>x</i>",min:-4,max:8,step:.1,value:0.5,dec:1}],
  fix:function(P,set){["p","q","r"].forEach(function(k){set(k,Math.round(P[k]));});snap(P,set,"x",.1);},
  tour:function(){return [{to:{x:-4},ms:700},{to:{x:8},ms:6500},{to:{x:0.5},ms:1500}];},
  draw:function(F,P){var p=P.p,q=P.q,r=P.r,t=P.x,o=F.o;
   var f=function(x){return (x-p)*(x-q)/(x-r);};
   function sg(x){return (x>p?1:-1)*(x>q?1:-1)*(x>r?1:-1);}
   var crit=[p,q,r].filter(function(v,i,a){return a.indexOf(v)===i;}).sort(function(a,b){return a-b;}),n=crit.length;
   var groups=[];[p,q].sort(function(a,b){return a===0?-1:b===0?1:a-b;}).forEach(function(v){var g=groups.filter(function(G){return G.v===v;})[0];if(g)g.m++;else groups.push({v:v,m:1});});
   var cancel=(r===p||r===q);
   var ptVal=crit.map(function(c){return c===r?"‖":"0";});
   var mids=[];for(var i=0;i<=n;i++){mids.push(i===0?crit[0]-1:i===n?crit[n-1]+1:(crit[i-1]+crit[i])/2);}
   var pieceSg=mids.map(sg);
   /* draw */
   var edges=[o.xmin].concat(crit.filter(function(c){return c>o.xmin&&c<o.xmax;})).concat([o.xmax]);
   if(!cancel)F.line(r,o.ymin,r,o.ymax,"g-dash");
   for(i=0;i+1<edges.length;i++){var lo=edges[i],hi=edges[i+1];if(hi-lo<1e-9)continue;F.path(f,sg((lo+hi)/2)>0?"g-up":"g-down",lo+1e-4,hi-1e-4);}
   var ints=crit.filter(function(c,i){return ptVal[i]==="0";});
   ints.forEach(function(c){F.dot(c,0,"g-dot",4);F.label(c,0,num(c,1),"g-read",0,-8,"middle");});
   if(cancel){var L=r===p?r-q:r-p;F.dot(r,L,"g-open",4);}else F.dot(r,0,"g-open",4);
   /* cursor */
   F.line(t,o.ymin,t,o.ymax,"g-cursor");
   var X=I("x"),ts=num(t,1),cur;
   var facs=[[p,"top"],[q,"top"],[r,"bottom"]];
   if(Math.abs(t-r)<1e-9){cur="<b class='noc'>"+I("f")+" is not defined at "+X+" = "+ts+"</b>: the bottom "+fac(r)+" is 0 (‖ in the table).";}
   else if(Math.abs(t-p)<1e-9||Math.abs(t-q)<1e-9){cur="<b class='okc'>"+I("f")+"("+ts+") = 0</b>: a factor on the top is 0, so "+X+" = "+ts+" is an "+X+"-intercept.";F.dot(t,0,"g-dot2",4.4);}
   else{var neg=0,parts=facs.map(function(fq){var v=r2(t-fq[0],1);if(v<0)neg++;return fac(fq[0])+" "+(v>0?"&gt; 0":"&lt; 0");});
     var y=f(t),off=y>o.ymax?" (above the window)":y<o.ymin?" (below the window)":"";
     if(!off)F.dot(t,y,"g-dot2",4.4);
     cur="At "+X+" = "+ts+": "+parts.join(", ")+". "+(neg===0?"No minus sign":neg===1?"One minus sign":neg===2?"Two minus signs":"Three minus signs")+", so <b>"+I("f")+"("+ts+") "+(neg%2?"&lt; 0":"&gt; 0")+"</b>: "+I("f")+"("+ts+") "+eqv(y)+off+".";}
   /* expression */
   var expr=groups.map(function(G){return facP(G.v,G.m);}).join("")+" / "+(r===0?I("x"):"("+fac(r)+")");
   /* sign table */
   function cell(s){return "<td>"+(s>0?"+":MINUS)+"</td>";}
   var head="<tr><th>"+X+"</th>";crit.forEach(function(c){head+="<td></td><td>"+num(c,1)+"</td>";});head+="<td></td></tr>";
   var rows="";
   groups.forEach(function(G){var row="<tr><th>"+facP(G.v,G.m).replace(/^\((.*)\)$/,"$1")+"</th>";
     for(var i=0;i<=n;i++){row+=cell(Math.pow(mids[i]>G.v?1:-1,G.m));if(i<n)row+=crit[i]===G.v?"<td>0</td>":cell(Math.pow(crit[i]>G.v?1:-1,G.m));}
     rows+=row+"</tr>";});
   var row="<tr><th>"+fac(r)+" (bottom)</th>";for(i=0;i<=n;i++){row+=cell(mids[i]>r?1:-1);if(i<n)row+=crit[i]===r?"<td>0</td>":cell(crit[i]>r?1:-1);}rows+=row+"</tr>";
   var frow="<tr><th>"+I("f")+"("+X+")</th>";for(i=0;i<=n;i++){frow+=cell(pieceSg[i]);if(i<n)frow+="<td>"+ptVal[i]+"</td>";}rows+=frow+"</tr>";
   var tbl="<table class='data mini'>"+head+rows+"</table>";
   function set(want,withZero){return unionText(crit,pieceSg.map(function(s){return s===want;}),ptVal.map(function(v){return withZero&&v==="0";}));}
   var lines=[I("f")+"("+X+") ≥ 0 "+set(1,true),I("f")+"("+X+") &lt; 0 "+set(-1,false)];
   var notes=[];
   notes.push(ints.length?(ints.length>1?X+"-intercepts: ":X+"-intercept: ")+ints.map(function(c){return num(c,1);}).join(" and ")+".":"No "+X+"-intercept.");
   groups.forEach(function(G){if(G.v===r)return;if(G.m===2)notes.push(facP(G.v,2)+" is never negative: at "+X+" = "+num(G.v,1)+" the graph only touches the "+X+"-axis and the sign does not change.");});
   if(cancel)notes.push("The factor "+fac(r)+" is on the top and the bottom, but "+I("f")+" is still not defined at "+X+" = "+num(r,1)+": a hole in the graph (open dot). This "+X+" is never in an answer.");
   else notes.push(I("f")+" is not defined at "+X+" = "+num(r,1)+" (‖): this "+X+" is never in an answer.");
   return {box:"f(x) = "+plain(expr)+",  x ≠ "+num(r,1),html:cur+"<br><b>"+I("f")+"("+X+") = "+expr+"</b>"+tbl+lines.join("<br>")+"<br>"+notes.join(" ")};}}
};

var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_f1" */
  var mark='[data-s67="s7_m5_f1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
