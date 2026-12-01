/* s6_m5_d1: the graphs of S6_M5_D1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- helpers for the random-variable explorers ---------- */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=b;b=a%b;a=t;}return a;}
function dec3(c,N){var v=c/N,ex=(c*1000)%N===0;return (ex?" = ":" ≈ ")+num(v,3);}
function h100(k){return num(k/100,2);}
function bar(F,x,p,w,cls){if(p<=1e-9)return null;var x0=F.sx(x-w/2),x1=F.sx(x+w/2),y0=F.sy(0),y1=F.sy(p);return el("rect",{"class":cls,x:x0,y:y1,width:x1-x0,height:y0-y1},F.dyn);}
function par(v,d){var s=num(v,d);return v<0?"("+s+")":s;}
/* experiments for Key idea 1 */
var EXPS=(function(){
 var coins=[],pairs=[],ppl=["G1","G2","G3","B1","B2"];
 ["H","T"].forEach(function(a){["H","T"].forEach(function(b){["H","T"].forEach(function(c){var o=a+b+c;coins.push({t:o,v:(o.match(/H/g)||[]).length});});});});
 for(var i=0;i<5;i++)for(var j=i+1;j<5;j++){var t=ppl[i]+" "+ppl[j];pairs.push({t:t,v:(t.match(/G/g)||[]).length});}
 var dice=[];for(var r=1;r<=6;r++)for(var c=1;c<=6;c++)dice.push({r:r,c:c,v:(r===6?1:0)+(c===6?1:0)});
 return {
  "heads in 3 tosses":{o:coins,N:8,max:3,what:"heads in 3 coin tosses",unit:"outcomes",title:"the 8 outcomes"},
  "girls in a pair":{o:pairs,N:10,max:2,what:"girls in a pair chosen from 3 girls (G) and 2 boys (B)",unit:"pairs",title:"the 10 pairs"},
  "sixes with 2 dice":{o:dice,N:36,max:2,what:"sixes when 2 dice are thrown",unit:"cells",title:"the 6 × 6 table",grid:true}
 };})();
var PD=[10,25,30,20,15],FD=[10,35,65,85,100];
function Fk(k){return k<0?0:(k>4?100:FD[k]);}
function sumTerms(lo,hi){var t=[];for(var k=Math.max(0,lo);k<=Math.min(4,hi);k++)t.push(h100(PD[k]));return t.join(" + ");}
function lin(a,b){var s;if(a===0)return num(b,0);if(a===1)s=I("X");else if(a===-1)s=MINUS+I("X");else s=num(a,1)+I("X");
 if(b>0)s+=" + "+b;else if(b<0)s+=" "+MINUS+" "+Math.abs(b);return s;}
var EXPLORERS={
 rv_dist:{aria:"the equally likely outcomes of an experiment, with those giving X = x highlighted, and the bar chart of the distribution of X",
  frame:{canvas:true,height:268},
  sliders:[{id:"x",label:I("x"),min:0,max:3,step:1,value:1,dec:0}],
  choice:{id:"e",label:"experiment",options:["heads in 3 tosses","girls in a pair","sixes with 2 dice"],value:"heads in 3 tosses"},
  fix:function(P,set){var E=EXPS[P.e],x=Math.round(P.x);set("x",Math.max(0,Math.min(E.max,x)));},
  tour:function(){return [{to:{x:0},ms:600},{to:{x:3},ms:3600}];},
  draw:function(F,P){var E=EXPS[P.e],x=P.x,N=E.N,cnt=[],i,v;
   for(v=0;v<=E.max;v++)cnt.push(0);E.o.forEach(function(o){cnt[o.v]++;});
   F.text(80,22,E.title+" (equally likely)","g-lbl");
   var hits=[];
   if(E.grid){var x0=34,y0=48,s=18;
     for(i=1;i<=6;i++){F.text(x0+(i-0.5)*s,y0-5,String(i),"g-lbl");F.text(x0-6,y0+(i-0.5)*s+3,String(i),"g-lbl","end");}
     F.text(x0+3*s,y0+6*s+14,"first die along the top","g-lbl");F.text(x0+3*s,y0+6*s+26,"second die down the side","g-lbl");
     E.o.forEach(function(o){var on=o.v===x;F.rect(x0+(o.c-1)*s,y0+(o.r-1)*s,s-2,s-2,on?"g-shadeB":"g-rule",2);
       F.text(x0+(o.c-1)*s+(s-2)/2,y0+(o.r-1)*s+12.5,String(o.v),on?"g-txt":"g-lbl");});}
   else{var rows=Math.ceil(E.o.length/2),hgt=E.o.length>8?28:34;
     E.o.forEach(function(o,k){var col=k<rows?0:1,row=k%rows,X=14+col*70,Y=34+row*hgt,on=o.v===x;
       F.rect(X,Y,60,22,on?"g-shadeB":"g-rule",4);F.text(X+30,Y+15,o.t,on?"g-txt":"g-lbl");
       if(on)hits.push(o.t);});}
   /* bar chart */
   var L=182,R=330,B=214,T=52,sc=(B-T)/0.75,gap=E.max===3?36:46;
   F.seg(L,B,R,B,"g-axis");F.seg(L,B,L,T-10,"g-axis");
   [0.25,0.5,0.75].forEach(function(y){F.seg(L-3,B-y*sc,L,B-y*sc,"g-axis");F.text(L-5,B-y*sc+3,num(y,2),"g-lbl","end");});
   F.text(R,B-5,"x","g-name","end");F.text(L+5,T-12,"P(X = x)","g-name","start");
   var tot=0,terms=[];
   for(v=0;v<=E.max;v++){var p=cnt[v]/N,cx=L+24+v*gap,cls=v<x?"g-shadeA":(v===x?"g-shadeB":"g-frame");
     F.rect(cx-12,B-p*sc,24,p*sc,cls,0);F.text(cx,B+13,String(v),"g-lbl");
     F.text(cx,B-p*sc-4,cnt[v]+"/"+N,v<=x?"g-txt":"g-lbl");
     if(v<=x){tot+=cnt[v];terms.push(cnt[v]+"/"+N);}}
   var c=cnt[x],who;
   if(E.grid)who=(x===0?"the "+c+" cells with no six":(x===1?"the "+c+" cells with exactly one six":"the "+c+" cell with two sixes (6, 6)"));
   else who=hits.join(", ");
   var line1=I("X")+" = number of "+E.what+".<br><b>"+I("X")+" = "+x+"</b> for "+who+": "+c+" of the "+N+" "+E.unit+", so <b>"+I("P")+"("+I("X")+" = "+x+") = "+c+"/"+N+dec3(c,N)+"</b>.";
   var line2;
   if(x===E.max)line2="Total of all the bars: "+terms.join(" + ")+" = "+tot+"/"+N+" = 1. The probabilities add up to 1.";
   else if(terms.length===1)line2="Total of the bars so far: "+terms[0]+". The other values of "+I("X")+" still have to come.";
   else line2="Total of the bars so far: "+terms.join(" + ")+" = "+tot+"/"+N+". The other values of "+I("X")+" still have to come.";
   return {box:"X = "+x+": "+c+" of "+N+" "+E.unit+", so P(X = "+x+") = "+c+"/"+N,html:line1+"<br>"+line2};}},

 cdf_step:{aria:"bar chart of a distribution with values 0 to 4 and the staircase graph of its cumulative distribution function F",
  frame:{xmin:-1,xmax:5,ymin:0,ymax:1.1,xstep:1,xlab:1,ystep:0.1,ylab:0.2,xname:"x",yname:"F(x)"},
  sliders:[{id:"x",label:I("x"),min:-1,max:5,step:0.1,value:2.4,dec:1},{id:"a",label:I("a"),min:0,max:4,step:1,value:1,dec:0},{id:"b",label:I("b"),min:0,max:4,step:1,value:3,dec:0}],
  choice:{id:"m",label:"question",options:["F(x)","P(X ≤ b)","P(X < b)","P(X ≥ a)","P(X > a)","P(a ≤ X ≤ b)"],value:"F(x)"},
  fix:function(P,set){set("x",Math.max(-1,Math.min(5,Math.round(P.x*10)/10)));set("a",Math.max(0,Math.min(4,Math.round(P.a))));set("b",Math.max(0,Math.min(4,Math.round(P.b))));},
  tour:function(){return [{to:{x:-1},ms:700},{to:{x:5},ms:5200}];},
  draw:function(F,P){var m=P.m,a=P.a,b=P.b,x10=Math.round(P.x*10),x=x10/10,k;
   var inEv=function(v){return m==="P(X ≤ b)"?v<=b:m==="P(X < b)"?v<b:m==="P(X ≥ a)"?v>=a:m==="P(X > a)"?v>a:m==="P(a ≤ X ≤ b)"?(v>=a&&v<=b):false;};
   for(k=0;k<=4;k++)bar(F,k,PD[k]/100,0.26,inEv(k)?"g-shadeB":"g-shadeA");
   F.line(-1,0,0,0,"g-curve");
   for(k=0;k<=4;k++){F.line(k,Fk(k)/100,k<4?k+1:5,Fk(k)/100,"g-curve");F.line(k,Fk(k-1)/100,k,Fk(k)/100,"g-curve2");}
   for(k=0;k<=4;k++){F.dot(k,Fk(k-1)/100,"g-open",3.4);F.dot(k,Fk(k)/100,"g-dot",3.4);}
   F.label(4.15,1.03,"F = 1","g-readA",0,0,"start");
   var html,box,used=[],xs=num(x,1);
   function sh(j){used.push(j);}
   if(m==="F(x)"){
     F.line(x,0,x,1.1,"g-cursor");
     k=Math.floor((x10+1e-9)/10);var isVal=(x10%10===0)&&k>=0&&k<=4,Fx=Fk(Math.min(k,4))/100;if(x<0)Fx=0;
     if(x>=0)F.line(-1,Fx,x,Fx,"g-run");F.dot(x,Fx,"g-dot2",4.6);
     if(x<0){html=I("x")+" = "+xs+" is to the left of the smallest value of "+I("X")+", 0. No value of "+I("X")+" is at most "+xs+", so <b>"+I("F")+"("+xs+") = 0</b>.";box="F("+xs+") = P(X ≤ "+xs+") = 0";}
     else if(isVal&&k===0){html=I("x")+" = 0 is the smallest value of "+I("X")+": <b>"+I("F")+"(0) = "+I("P")+"("+I("X")+" = 0) = 0.1</b>. Just to the left of 0, "+I("F")+" is 0 (open dot).";box="F(0) = P(X = 0) = 0.1";}
     else if(isVal&&k===4){html=I("x")+" = 4 is the largest value of "+I("X")+": <b>"+I("F")+"(4) = "+sumTerms(0,4)+" = 1</b>. From the largest value on, "+I("F")+" = 1.";box="F(4) = P(X ≤ 4) = 1";}
     else if(isVal){html=I("x")+" = "+k+" is a value of "+I("X")+", so "+I("F")+" jumps here and the value "+k+" is included (filled dot): <b>"+I("F")+"("+k+") = "+I("P")+"("+I("X")+" ≤ "+k+") = "+sumTerms(0,k)+" = "+h100(Fk(k))+"</b>.";box="F("+k+") = P(X ≤ "+k+") = "+h100(Fk(k));}
     else if(x>4){html="Every value of "+I("X")+" is at most "+xs+", so <b>"+I("F")+"("+xs+") = 1</b>. From the largest value on, "+I("F")+" = 1.";box="F("+xs+") = P(X ≤ "+xs+") = 1";}
     else{var vals=[];for(var j=0;j<=k;j++)vals.push(j);
       html="The values of "+I("X")+" at most "+xs+" are "+vals.join(", ")+", so <b>"+I("F")+"("+xs+") = "+I("P")+"("+I("X")+" ≤ "+k+") = "+sumTerms(0,k)+(k>0?" = "+h100(Fk(k)):"")+"</b>. "+I("F")+" stays flat until the next value of "+I("X")+", "+(k+1)+".";
       box="F("+xs+") = P(X ≤ "+k+") = "+h100(Fk(k));}
   }else if(m==="P(X ≤ b)"){sh(b);html="<b>"+I("P")+"("+I("X")+" ≤ "+b+") = "+I("F")+"("+b+") = "+sumTerms(0,b)+(b>0?" = "+h100(Fk(b)):"")+"</b>.";box="P(X ≤ "+b+") = F("+b+") = "+h100(Fk(b));}
   else if(m==="P(X < b)"){
     if(b===0){html="No value of "+I("X")+" is less than 0, so <b>"+I("P")+"("+I("X")+" &lt; 0) = 0</b>.";box="P(X < 0) = 0";}
     else{sh(b-1);html="For whole numbers, "+I("X")+" &lt; "+b+" means "+I("X")+" ≤ "+(b-1)+": <b>"+I("P")+"("+I("X")+" &lt; "+b+") = "+I("F")+"("+(b-1)+") = "+sumTerms(0,b-1)+(b>1?" = "+h100(Fk(b-1)):"")+"</b>.";box="P(X < "+b+") = F("+(b-1)+") = "+h100(Fk(b-1));}}
   else if(m==="P(X ≥ a)"){
     if(a===0){html="Every value of "+I("X")+" is at least 0, so <b>"+I("P")+"("+I("X")+" ≥ 0) = 1</b>.";box="P(X ≥ 0) = 1";}
     else{sh(a-1);html=I("X")+" ≥ "+a+" is the opposite of "+I("X")+" ≤ "+(a-1)+": <b>"+I("P")+"("+I("X")+" ≥ "+a+") = 1 "+MINUS+" "+I("F")+"("+(a-1)+") = 1 "+MINUS+" "+h100(Fk(a-1))+" = "+h100(100-Fk(a-1))+"</b>. Check: "+sumTerms(a,4)+(a<4?" = "+h100(100-Fk(a-1)):"")+".";box="P(X ≥ "+a+") = 1 − F("+(a-1)+") = "+h100(100-Fk(a-1));}}
   else if(m==="P(X > a)"){sh(a);
     if(a===4){html="No value of "+I("X")+" is more than 4: <b>"+I("P")+"("+I("X")+" &gt; 4) = 1 "+MINUS+" "+I("F")+"(4) = 1 "+MINUS+" 1 = 0</b>.";box="P(X > 4) = 1 − F(4) = 0";}
     else{html=I("X")+" &gt; "+a+" is the opposite of "+I("X")+" ≤ "+a+": <b>"+I("P")+"("+I("X")+" &gt; "+a+") = 1 "+MINUS+" "+I("F")+"("+a+") = 1 "+MINUS+" "+h100(Fk(a))+" = "+h100(100-Fk(a))+"</b>.";box="P(X > "+a+") = 1 − F("+a+") = "+h100(100-Fk(a));}}
   else{
     if(a>b){html=I("a")+" = "+a+" is larger than "+I("b")+" = "+b+": no whole number lies from "+a+" to "+b+", so the probability is <b>0</b>.";box="a > b: P("+a+" ≤ X ≤ "+b+") = 0";}
     else if(a===0){sh(b);html="Nothing lies below 0, so <b>"+I("P")+"(0 ≤ "+I("X")+" ≤ "+b+") = "+I("F")+"("+b+") = "+h100(Fk(b))+"</b>.";box="P(0 ≤ X ≤ "+b+") = F("+b+") = "+h100(Fk(b));}
     else{sh(b);sh(a-1);var r=Fk(b)-Fk(a-1);html="The value "+a+" must be included, so subtract "+I("F")+"("+(a-1)+"): <b>"+I("P")+"("+a+" ≤ "+I("X")+" ≤ "+b+") = "+I("F")+"("+b+") "+MINUS+" "+I("F")+"("+(a-1)+") = "+h100(Fk(b))+" "+MINUS+" "+h100(Fk(a-1))+" = "+h100(r)+"</b>."+(b>a?" Check: "+sumTerms(a,b)+" = "+h100(r)+".":"");box="P("+a+" ≤ X ≤ "+b+") = F("+b+") − F("+(a-1)+") = "+h100(r);}}
   used.forEach(function(j){F.line(-1,Fk(j)/100,j,Fk(j)/100,"g-run");F.dot(j,Fk(j)/100,"g-dot2",4.6);});
   return {box:box,html:"Values 0, 1, 2, 3, 4 with probabilities 0.1, 0.25, 0.3, 0.2, 0.15.<br>"+html};}},

 expected_gain:{aria:"bar chart of the prize in a game, with the expected value E(X) and the stake marked",
  frame:{xmin:-0.0001,xmax:22,ymin:0,ymax:0.6,xstep:1,xlab:100,ystep:0.1,ylab:0.1,xname:"prize (€)",yname:"probability"},
  sliders:[{id:"w",label:I("w")+" (€)",min:4,max:20,step:1,value:10,dec:0},{id:"s",label:I("s")+" (€)",min:0,max:6,step:0.1,value:3,dec:1}],
  fix:function(P,set){set("w",Math.max(4,Math.min(20,Math.round(P.w))));set("s",Math.max(0,Math.min(6,Math.round(P.s*10)/10)));},
  tour:function(){return [{to:{w:10,s:0},ms:900},{to:{s:6},ms:3600},{to:{s:2.6},ms:1200},{to:{w:20},ms:1600}];},
  draw:function(F,P){var w=P.w,s10=Math.round(P.s*10),E10=6+2*w,g10=E10-s10,E=E10/10,s=s10/10;
   for(var v=0;v<=20;v+=2)el("text",{"class":"g-lbl",x:F.sx(v+1),y:F.B+12,"text-anchor":"middle"},F.top,String(v));
   var lo=Math.min(E,s)+1,hi=Math.max(E,s)+1;
   if(g10!==0)el("rect",{"class":g10>0?"g-shadeG":"g-shadeW",x:F.sx(lo),y:F.T,width:F.sx(hi)-F.sx(lo),height:F.B-F.T,style:"opacity:.55"},F.dyn);
   [[0,0.5,"0.5"],[2,0.3,"0.3"],[w,0.2,"0.2"]].forEach(function(b){bar(F,b[0]+1,b[1],0.8,"g-shadeA");F.label(b[0]+1,b[1],b[2],"g-lbl",0,-4,"middle");});
   F.line(E+1,0,E+1,0.6,"g-sec");F.line(s+1,0,s+1,0.6,"g-cursor");
   var eR=E<14,sR=s<14;
   F.label(E+1,0.6,"E(X) = "+num(E,1)+" €","g-readB",eR?4:-4,10,eR?"start":"end");
   F.label(s+1,0.6,"stake "+num(s,1)+" €","g-read",sR?4:-4,24,sR?"start":"end");
   var gs=num(g10/10,1);
   var line1="<b>"+I("E")+"("+I("X")+") = 0 × 0.5 + 2 × 0.3 + "+w+" × 0.2 = "+num(E,1)+" €</b>.";
   if(E10!==0&&E10!==20&&E10!==10*w)line1+=" This is not one of the prizes: it is the average prize over many games.";
   else line1+=" Here it happens to be one of the prizes.";
   var line2="Stake "+num(s,1)+" €: expected gain <b>"+I("E")+"("+I("G")+") = "+num(E,1)+" "+MINUS+" "+num(s,1)+" = "+gs+" €</b> per game. ";
   var verdict,line3;
   if(g10===0){verdict="fair";line2+="The game is <b>fair</b>: the stake equals "+I("E")+"("+I("X")+").";line3="Over 100 games, the total gain is about 0 €.";}
   else if(g10>0){verdict="favourable";line2+="<b>Favourable</b> to the player: on average the player wins "+num(g10/10,1)+" € per game.";
     line3="Over 100 games, the player gains about 100 × "+num(g10/10,1)+" = "+num(g10*10,0)+" €, and the organiser loses that much.";}
   else{verdict="unfavourable";line2+="<b>Unfavourable</b> to the player: on average the player loses "+num(-g10/10,1)+" € per game.";
     line3="Over 100 games, the player’s total gain is about 100 × ("+gs+") = "+num(g10*10,0)+" €, so the organiser gains about "+num(-g10*10,0)+" €.";}
   line1=line1.replace(/ €/g,"&nbsp;€");line2=line2.replace(/ €/g,"&nbsp;€");line3=line3.replace(/ €/g,"&nbsp;€");
   return {box:"E(X) = "+num(E,1)+" €, stake "+num(s,1)+" €: E(G) = "+gs+" €, "+verdict,
    html:"Prizes 0 €, 2 € and "+w+" € with probabilities 0.5, 0.3 and 0.2.<br>"+line1+"<br>"+line2+"<br>"+line3};}},

 spread:{aria:"bar chart of three values 5 - d, 5 and 5 + d, with the band from E(X) - sigma to E(X) + sigma shaded",
  frame:{xmin:0,xmax:10,ymin:0,ymax:1,xstep:1,xlab:1,ystep:0.1,ylab:0.2,xname:"x",yname:"P(X = x)"},
  sliders:[{id:"d",label:I("d"),min:1,max:4,step:1,value:2,dec:0},{id:"q",label:I("q"),min:0,max:0.5,step:0.05,value:0.25,dec:2}],
  choice:{id:"m",label:"method",options:["Σ (x − E(X))² · P","E(X²) − (E(X))²"],value:"E(X²) − (E(X))²"},
  fix:function(P,set){set("d",Math.max(1,Math.min(4,Math.round(P.d))));set("q",Math.max(0,Math.min(0.5,Math.round(P.q*20)/20)));},
  tour:function(){return [{to:{d:1,q:0.1},ms:900},{to:{q:0.5},ms:2200},{to:{d:4},ms:2200},{to:{q:0},ms:2200}];},
  draw:function(F,P){var d=P.d,q20=Math.round(P.q*20),qh=q20*5,mh=100-2*qh,V10=q20*d*d,V=V10/10;
   var sg=Math.sqrt(V),sr=Math.round(sg*100)/100,exact=Math.abs(sr*sr-V)<1e-9;
   var lo=5-d,hi=5+d,qs=h100(qh),ms=h100(mh);
   if(V>0)el("rect",{"class":"g-shadeAlt",x:F.sx(5-sr),y:F.T,width:F.sx(5+sr)-F.sx(5-sr),height:F.B-F.T},F.dyn);
   F.line(5,0,5,1,"g-sec");
   [[lo,qh],[5,mh],[hi,qh]].forEach(function(b){if(b[1]>0){bar(F,b[0],b[1]/100,0.5,"g-shadeA");F.label(b[0],b[1]/100,h100(b[1]),"g-lbl",0,-4,"middle");}});
   F.label(5,1,"E(X) = 5","g-readB",4,10,"start");
   var sig=V===0?"σ(X) = 0":"σ(X) = √"+num(V,1)+(exact?" = ":" ≈ ")+num(sr,2);
   var Vs;
   if(P.m.charAt(0)==="Σ")Vs="Var("+I("X")+") = ("+lo+" "+MINUS+" 5)² × "+qs+" + (5 "+MINUS+" 5)² × "+ms+" + ("+hi+" "+MINUS+" 5)² × "+qs+" = <b>"+num(V,1)+"</b>.";
   else Vs=I("E")+"("+I("X")+"²) = "+lo+"² × "+qs+" + 5² × "+ms+" + "+hi+"² × "+qs+" = "+num(25+V,1)+".<br>Var("+I("X")+") = "+num(25+V,1)+" "+MINUS+" 5² = <b>"+num(V,1)+"</b>.";
   var html="Values "+lo+", 5, "+hi+" with probabilities "+qs+", "+ms+", "+qs+".<br>"+I("E")+"("+I("X")+") = "+lo+" × "+qs+" + 5 × "+ms+" + "+hi+" × "+qs+" = 5.<br>"+Vs+"<br><b>"+sig+"</b>. ";
   if(q20===0)html+="All the probability is on the value 5: "+I("X")+" is always 5, so there is no spread.";
   else{html+="The shaded band goes from "+I("E")+"("+I("X")+") "+MINUS+" σ = "+num(5-sr,2)+" to "+I("E")+"("+I("X")+") + σ = "+num(5+sr,2)+".";
     if(mh===0)html+=" The value 5 has probability 0: "+I("E")+"("+I("X")+") = 5 is not a possible value, and "+I("X")+" is always "+d+" away from 5, so σ("+I("X")+") = "+d+".";}
   return {box:"E(X) = 5,  Var(X) = "+num(V,1)+",  "+sig,html:html};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_d1" */
  var mark='[data-s67="s6_m5_d1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
