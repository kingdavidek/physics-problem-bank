/* s6_m3_p1: the graphs of S6_M3_P1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- probability helpers ---------- */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a||1;}
/* "a/d", then "= simplified" when it simplifies; 0 and 1 written as numbers */
function fr(a,d){return a+"/"+d;}
function frS(a,d){if(a===0)return "0";if(a===d)return "1";var g=gcd(a,d);return g>1?(a/g)+"/"+(d/g):"";}
function frFull(a,d){var s=fr(a,d),t=frS(a,d);return t?s+" = "+t:s;}
var SUP={"0":"⁰","1":"¹","2":"²","3":"³","4":"⁴","5":"⁵","6":"⁶","7":"⁷","8":"⁸","9":"⁹"};
function sup(n){return String(n).split("").map(function(c){return SUP[c];}).join("");}
/* q^n for q = q100/100, as "= exact" when it has at most 3 significant figures, else "≈ 3 s.f." */
function pow3(q100,n){
  var Q=BigInt(q100)**BigInt(n),dps=2*n,s=Q.toString();while(s.length<=dps)s="0"+s;
  var str=(s.slice(0,s.length-dps)+"."+s.slice(s.length-dps)).replace(/0+$/,"").replace(/\.$/,"");
  var sig=str.replace(".","").replace(/^0+/,"").length,v=Number(str);
  if(sig<=3)return {v:v,t:"= "+str,exact:true};
  if(v<0.001)return {v:v,t:"&lt; 0.001",tb:"< 0.001",exact:false};
  return {v:v,t:"≈ "+v.toPrecision(3),exact:false};
}
function comp3(q100,n){ /* 1 − q^n, rounded to 3 s.f. from the exact value */
  var Q=BigInt(q100)**BigInt(n),D=BigInt(100)**BigInt(n),R=D-Q,dps=2*n,s=R.toString();while(s.length<=dps)s="0"+s;
  var str=(s.slice(0,s.length-dps)+"."+s.slice(s.length-dps)).replace(/0+$/,"").replace(/\.$/,"");
  var sig=str.replace(".","").replace(/^0+/,"").length,v=Number(str);
  if(sig<=3)return {v:v,t:"= "+str,exact:true};
  var r=v.toPrecision(3);if(Number(r)>=1)r="1.00";
  return {v:v,t:"≈ "+r,exact:false,one:Number(r)>=1};
}

var EXPLORERS={
 /* Key idea 1: the 6 × 6 grid of two dice */
 dice:{aria:"interactive grid of the 36 outcomes when two dice are thrown, with the cells of an event shaded",frame:{canvas:true,height:268},
  sliders:[{id:"s",label:"sum <i>s</i>",min:2,max:12,step:1,value:8,dec:0}],
  choice:{id:"ev",label:"event",options:["sum = s","sum ≥ s","both even","at least one 6"],value:"sum = s"},
  fix:function(P,set){set("s",Math.max(2,Math.min(12,Math.round(P.s))));},
  tour:function(){return [{to:{s:8},ms:400},{to:{s:12},ms:1800},{to:{s:12},ms:700},{to:{s:9},ms:1400},{to:{s:8},ms:900}];},
  draw:function(F,P){var s=P.s,ev=P.ev,X=78,Y=38,W=36,H=30,cnt=0;
   function inEv(a,b){if(ev==="sum = s")return a+b===s;if(ev==="sum ≥ s")return a+b>=s;if(ev==="both even")return a%2===0&&b%2===0;return a===6||b===6;}
   F.text(X+3*W,14,"first die","g-lbl");F.el("text",{"class":"g-lbl",x:0,y:0,"text-anchor":"middle",transform:"translate(40,"+(Y+3*H)+") rotate(-90)"},F.dyn,"second die");
   for(var a=1;a<=6;a++){F.text(X+(a-.5)*W,Y-6,String(a),"g-read");F.text(X-8,Y+(a-.5)*H+4,String(a),"g-read","end");}
   for(var b=1;b<=6;b++)for(a=1;a<=6;a++){var on=inEv(a,b);if(on)cnt++;
     F.rect(X+(a-1)*W+1,Y+(b-1)*H+1,W-2,H-2,on?"g-shadeA":"g-rule",2);F.text(X+(a-.5)*W,Y+(b-.5)*H+4,String(a+b),on?"g-txt":"g-lbl");}
   var name=ev==="sum = s"?"sum = "+s:ev==="sum ≥ s"?"sum ≥ "+s:ev,Pn="P("+name+")";
   var res=cnt===0?"0":cnt===36?"36/36 = 1":frFull(cnt,36);
   var box=Pn+" = "+res;
   if(ev==="sum = s"&&s===7)return {box:"P(sum = 7): count the shaded cells, divide by 36",html:"<b>Sum = 7</b>: this is question 2(a) of the practice. Count the shaded cells yourself and divide by 36."};
   var html="<b>"+name.charAt(0).toUpperCase()+name.slice(1)+"</b>: "+cnt+" favourable "+(cnt===1?"outcome":"outcomes")+" out of 36, so <b>"+Pn+" = "+res+"</b>.";
   if(cnt===36)html+=" Every outcome is in the event: it is certain.";
   else if(cnt===1)html+=" Only one pair gives this.";
   if(ev==="both even")html+=" Both dice even: 3 × 3 = 9 cells. (The slider is not used for this event.)";
   if(ev==="at least one 6")html+=" Column 6 and row 6, with (6, 6) counted once: 6 + 6 − 1 = 11 cells. (The slider is not used for this event.)";
   return {box:box,html:html};}},

 /* Key idea 2: Venn diagram */
 venn:{aria:"interactive Venn diagram of two groups A and B inside a total",frame:{canvas:true,height:268},
  sliders:[{id:"N",label:"total",min:10,max:60,step:1,value:30,dec:0},{id:"a",label:"<i>A</i>: football",min:0,max:60,step:1,value:12,dec:0},{id:"b",label:"<i>B</i>: music",min:0,max:60,step:1,value:15,dec:0},{id:"k",label:"both",min:0,max:60,step:1,value:5,dec:0}],
  choice:{id:"ev",label:"region",options:["A or B","A and B","not A","neither","A but not B"],value:"A or B"},
  fix:function(P,set){var N=Math.max(10,Math.min(60,Math.round(P.N))),a=Math.max(0,Math.min(N,Math.round(P.a))),b=Math.max(0,Math.min(N,Math.round(P.b))),k=Math.round(P.k);
   k=Math.max(Math.max(0,a+b-N),Math.min(k,Math.min(a,b)));set("N",N);set("a",a);set("b",b);set("k",k);},
  tour:function(){return [{to:{N:30,a:12,b:15,k:5},ms:400},{to:{k:0},ms:1500},{to:{k:0},ms:800},{to:{k:12},ms:1600},{to:{N:30,a:12,b:15,k:5},ms:1400}];},
  draw:function(F,P){var N=P.N,a=P.a,b=P.b,k=P.k,ao=a-k,bo=b-k,u=a+b-k,ne=N-u,ev=P.ev;
   var cy=118,c1=128,c2=212,r=72,hh=Math.sqrt(r*r-42*42),T="170,"+(cy-hh),B="170,"+(cy+hh),A=" "+r+" "+r+" 0 ";
   var lens="M"+T+" A"+A+"0 1 "+B+" A"+A+"0 1 "+T+" Z",aonly="M"+T+" A"+A+"1 0 "+B+" A"+A+"0 1 "+T+" Z",
       uni="M"+T+" A"+A+"1 0 "+B+" A"+A+"1 0 "+T+" Z",rect="M14,26 H326 V214 H14 Z",
       circA="M"+(c1-r)+","+cy+" a"+r+","+r+" 0 1 0 "+(2*r)+",0 a"+r+","+r+" 0 1 0 "+(-2*r)+",0 Z";
   var sh=ev==="A or B"?uni:ev==="A and B"?lens:ev==="not A"?rect+" "+circA:ev==="neither"?rect+" "+uni:aonly;
   F.el("path",{"class":"g-fillA",d:sh,"fill-rule":"evenodd"},F.dyn);
   F.rect(14,26,312,188,"g-frame",4);F.circ(c1,cy,r,"g-venn");F.circ(c2,cy,r,"g-venn");
   F.text(20,20,"all "+N+" students","g-lbl","start");
   F.text(c1-30,cy-r-5,"A: football","g-readA g-halo");F.text(c2+30,cy-r-5,"B: music","g-readB g-halo");
   F.text(c1-34,cy+5,String(ao),"g-read");F.text(170,cy+5,String(k),"g-read");F.text(c2+34,cy+5,String(bo),"g-read");F.text(306,206,String(ne),"g-read","end");
   F.text(c1-34,cy+20,"A only","g-lbl");F.text(170,cy+20,"both","g-lbl");F.text(c2+34,cy+20,"B only","g-lbl");F.text(306,192,"neither","g-lbl","end");
   F.text(170,232,"A: "+a+" · B: "+b+" · both: "+k+" · total: "+N,"g-lbl");
   var box,html,cnt="Regions: A only "+ao+", both "+k+", B only "+bo+", neither "+ne+".<br>";
   if(ev==="A or B"){
     if(k===0){box="P(A or B) = "+fr(a,N)+" + "+fr(b,N)+" = "+fr(u,N);
       html=cnt+"Nobody is in both groups, so A and B are <b>mutually exclusive</b>: just add. <b>P(A or B) = "+fr(a,N)+" + "+fr(b,N)+" = "+frFull(u,N)+"</b>.";}
     else{box="P(A or B) = "+fr(a,N)+" + "+fr(b,N)+" − "+fr(k,N)+" = "+fr(u,N);
       html=cnt+"<b>P(A or B) = "+fr(a,N)+" + "+fr(b,N)+" − "+fr(k,N)+" = "+frFull(u,N)+"</b>.<br>The "+k+" in the overlap are in both circles, so they are subtracted once.";}
     if(u===N)html+=" Everyone is in at least one group.";}
   else if(ev==="A and B"){box="P(A and B) = "+frFull(k,N);
     html=cnt+(k===0?"Nobody is in both groups: <b>P(A and B) = 0</b>, so A and B are mutually exclusive.":"<b>P(A and B) = "+frFull(k,N)+"</b>: "+(k===1?"1 student is":k+" students are")+" in both groups (the overlap).");}
   else if(ev==="not A"){box="P(not A) = 1 − "+fr(a,N)+" = "+frFull(N-a,N);
     html=cnt+"The complement: everyone outside circle A. <b>P(not A) = 1 − "+fr(a,N)+" = "+frFull(N-a,N)+"</b>."+(a===0?" Nobody is in A, so “not A” is certain.":a===N?" Everyone is in A, so “not A” is impossible.":"");}
   else if(ev==="neither"){box="P(neither) = 1 − "+fr(u,N)+" = "+frFull(ne,N);
     html=cnt+"<b>P(neither) = 1 − P(A or B) = 1 − "+fr(u,N)+" = "+frFull(ne,N)+"</b>."+(ne===0?" Everyone is in at least one group.":"");}
   else{box="P(A but not B) = "+fr(a,N)+" − "+fr(k,N)+" = "+frFull(ao,N);
     html=cnt+"Take the overlap away from A: <b>P(A but not B) = "+fr(a,N)+" − "+fr(k,N)+" = "+frFull(ao,N)+"</b>."+(a>0&&k===a?" Here every student in A is also in B: A lies inside B.":"");}
   return {box:box,html:html};}},

 /* Key idea 3: two draws from a bag, tree diagram */
 draws:{aria:"interactive tree diagram for two balls taken from a bag of red and blue balls",frame:{canvas:true,height:268},
  sliders:[{id:"r",label:"red balls",min:1,max:8,step:1,value:5,dec:0},{id:"b",label:"blue balls",min:1,max:8,step:1,value:3,dec:0}],
  choice:{id:"rep",label:"replacement",options:["without replacement","with replacement"],value:"without replacement"},
  fix:function(P,set){set("r",Math.max(1,Math.min(8,Math.round(P.r))));set("b",Math.max(1,Math.min(8,Math.round(P.b))));},
  tour:function(){return [{to:{r:5,b:3},ms:400},{to:{r:1},ms:1600},{to:{r:1},ms:900},{to:{r:6,b:2},ms:1600},{to:{r:5,b:3},ms:1200}];},
  draw:function(F,P){var r=P.r,b=P.b,n=r+b,wo=P.rep==="without replacement",m=wo?n-1:n,D=n*m;
   /* second-stage counts: [red after red, blue after red, red after blue, blue after blue] */
   var rr=wo?r-1:r,rb=b,br=r,bb=wo?b-1:b;
   var x0=14,y0=122,x1=94,x2=170,yR=62,yB=182;
   var leaves=[[yR,30,"R","R",r,rr],[yR,94,"R","B",r,rb],[yB,150,"B","R",b,br],[yB,214,"B","B",b,bb]];
   function blab(xa,ya,xb,yb,t,cls,up){F.text((xa+xb)/2,(ya+yb)/2+(up?-5:12),t,cls+" g-halo");}
   F.seg(x0,y0,x1,yR,"g-line");F.seg(x0,y0,x1,yB,"g-line");
   F.circ(x0,y0,3.5,"g-cell");F.circ(x1,yR,3.5,"g-dot");F.circ(x1,yB,3.5,"g-dot2");
   blab(x0,y0,x1,yR,fr(r,n),"g-readA",true);blab(x0,y0,x1,yB,fr(b,n),"g-readB",false);
   F.text(x1-2,yR-10,"red","g-lbl","end");F.text(x1-2,yB+18,"blue","g-lbl","end");
   var cells=[];
   leaves.forEach(function(L){var c2=L[3]==="R";F.seg(x1,L[0],x2,L[1],"g-line");F.circ(x2,L[1],3,c2?"g-dot":"g-dot2");
     blab(x1,L[0],x2,L[1],fr(L[5],m),c2?"g-readA":"g-readB",L[1]<L[0]);
     var num1=L[4]*L[5];cells.push(num1);
     F.text(x2+7,L[1]+4,L[2]+L[3]+": "+fr(L[4],n)+" × "+fr(L[5],m)+" = "+(num1===0?"0":fr(num1,D)),"g-txt","start");});
   F.text(170,236,(wo?"without replacement: one ball fewer at the second stage":"with replacement: the second stage is the same as the first"),"g-lbl");
   var RR=cells[0],one=cells[1]+cells[2],same=cells[0]+cells[3];
   var box="P(both red) = "+fr(r,n)+" × "+fr(rr,m)+" = "+(RR===0?"0":frFull(RR,D));
   var html="<b>Both red</b> (path RR): "+fr(r,n)+" × "+fr(rr,m)+" = <b>"+(RR===0?"0":frFull(RR,D))+"</b>."+(RR===0?" There is only 1 red ball, so after a red no red is left.":"")+"<br>"+
     "<b>One of each</b> (paths RB and BR): "+fr(cells[1],D)+" + "+fr(cells[2],D)+" = <b>"+frFull(one,D)+"</b>.<br>"+
     "<b>Same colour</b> (paths RR and BB): "+(cells[0]===0?"0":fr(cells[0],D))+" + "+(cells[3]===0?"0":fr(cells[3],D))+" = <b>"+(same===0?"0":frFull(same,D))+"</b>."+(cells[3]===0?" There is only 1 blue ball, so BB cannot happen.":"")+"<br>"+
     "Check: the four paths add up to ("+cells.join(" + ")+")/"+D+" = "+D+"/"+D+" = 1.";
   return {box:box,html:html};}},

 /* Key idea 4: at least one success in n tries */
 atleast:{aria:"interactive graph of the probability of at least one success in n tries",frame:{xmin:0,xmax:10,ymin:0,ymax:1,xstep:1,ystep:.25,xlab:1,ylab:.25,xname:"n",yname:"P(at least one)"},
  sliders:[{id:"p",label:"<i>p</i> (one try)",min:.05,max:.95,step:.05,value:.1,dec:2},{id:"n",label:"tries <i>n</i>",min:1,max:10,step:1,value:5,dec:0}],
  fix:function(P,set){set("p",Math.max(.05,Math.min(.95,Math.round(P.p*20)/20)));set("n",Math.max(1,Math.min(10,Math.round(P.n))));},
  tour:function(){return [{to:{p:.1,n:5},ms:400},{to:{n:10},ms:1600},{to:{n:1},ms:1600},{to:{p:.5},ms:1400},{to:{n:6},ms:1400},{to:{p:.1,n:5},ms:1400}];},
  draw:function(F,P){var p20=Math.round(P.p*20),p100=p20*5,q100=100-p100,n=P.n,ps=num(p100/100,2),qs=num(q100/100,2);
   F.line(0,1,10,1,"g-cursor");
   for(var k=1;k<=10;k++){var v=1-Math.pow(q100/100,k);F.line(k,0,k,v,k===n?"g-barA":"g-barB");}
   var c=comp3(q100,n),z=pow3(q100,n),vn=1-Math.pow(q100/100,n);
   F.dot(n,vn,"g-dot",4.2);F.label(n,vn,c.t.replace("&lt;","<"),"g-readA",n>7?-8:6,-8,n>7?"end":"start");
   var box,html;
   if(n===1){box="P(at least one) = p = "+ps;
     html="With one try, “at least one” is just that try: <b>P(at least one) = p = "+ps+"</b>. (Check: 1 − "+qs+" = "+ps+".)";}
   else{box="P(at least one) = 1 − "+qs+sup(n)+" "+c.t.replace("&lt;","<");
     html="Each try fails with probability 1 − <i>p</i> = "+qs+". None in "+n+" tries: P(none) = "+qs+"<sup>"+n+"</sup> "+z.t+".<br>"+
       "<b>P(at least one) = 1 − "+qs+"<sup>"+n+"</sup> "+c.t+"</b>."+(c.one?" Almost certain, but not certain: P(none) is not 0.":"");}
   return {box:box,html:html};}}
};

/* ---------- static figures ---------- */
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_p1" */
  var mark='[data-s67="s6_m3_p1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
