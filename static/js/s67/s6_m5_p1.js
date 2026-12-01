/* s6_m5_p1: the graphs of S6_M5_P1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- the explorers (P1 Probability) ---------- */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=b;b=a%b;a=t;}return a;}
var NNB=" ";
function grp(n){var s=String(n);return n>=10000?s.replace(/\B(?=(\d{3})+(?!\d))/g,NNB):s;}
/* exact decimal of an integer count of 10^-d units, trailing zeros trimmed */
function dx(n,d){return num(n/Math.pow(10,d),d);}
/* c/N, simplified, then "= 0.25" or "≈ 0.278" */
function fr(c,N){var s=grp(c)+"/"+grp(N),g=gcd(c,N);if(c===0)return s+" = 0";if(c===N)return s+" = 1";
 if(g>1)s+=" = "+(c/g)+"/"+(N/g);var ex=(c*1000)%N===0;return s+(ex?" = ":" ≈ ")+num(c/N,3);}
function frShort(c,N){var g=gcd(c,N);if(c===0)return "0";if(c===N)return "1";return g>1?(c/g)+"/"+(N/g):c+"/"+N;}
function snap(v,st){return Math.round(v/st)*st;}
function circD(cx,cy,r){return "M"+(cx-r)+","+cy+" a"+r+","+r+" 0 1,0 "+(2*r)+",0 a"+r+","+r+" 0 1,0 "+(-2*r)+",0 Z";}
function uid(){return "c"+Math.random().toString(36).slice(2,8);}
var EXPLORERS={
 dice36:{aria:"the 36 equally likely outcomes of two dice, with the outcomes of the chosen event shaded",
  frame:{canvas:true,height:268},
  sliders:[{id:"k",label:I("k"),min:1,max:12,step:1,value:9,dec:0}],
  choice:{id:"e",label:"event",options:["sum = k","sum ≥ k","at least one k"],value:"sum ≥ k"},
  fix:function(P,set){var k=Math.round(P.k);if(P.e==="at least one k")k=Math.max(1,Math.min(6,k));else k=Math.max(2,Math.min(12,k));set("k",k);},
  tour:function(){return [{to:{k:2},ms:600},{to:{k:12},ms:4200}];},
  draw:function(F,P){var k=P.k,x0=46,y0=46,s=26,c=0,r,q;
   F.text(x0+3*s,20,"1st die","g-lbl");
   F.el("text",{"class":"g-lbl",x:14,y:y0+3*s,"text-anchor":"middle",transform:"rotate(-90 14 "+(y0+3*s)+")"},F.dyn,"2nd die");
   for(r=1;r<=6;r++){F.text(x0+(r-0.5)*s,y0-7,String(r),"g-lbl");F.text(x0-7,y0+(r-0.5)*s+3,String(r),"g-lbl","end");}
   for(r=1;r<=6;r++)for(q=1;q<=6;q++){var sum=r+q,on=P.e==="sum = k"?sum===k:(P.e==="sum ≥ k"?sum>=k:(r===k||q===k));if(on)c++;
     F.rect(x0+(q-1)*s,y0+(r-1)*s,s-2,s-2,on?"g-shadeB":"g-rule",2);
     F.text(x0+(q-1)*s+(s-2)/2,y0+(r-1)*s+16.5,String(sum),on?"g-txt":"g-lbl");}
   var ev=P.e.replace("k",String(k));
   F.text(272,74,ev,"g-txt");F.text(272,98,c+" of 36","g-readA");F.text(272,120,"outcomes","g-lbl");
   F.text(272,150,"P = "+c+"/36","g-txt");
   var g=frShort(c,36);if(g!==c+"/36")F.text(272,170,"= "+g,"g-txt");
   if(c>0&&c<36){var ex=(c*1000)%36===0;F.text(272,190,(ex?"= ":"≈ ")+num(c/36,3),"g-lbl");}
   F.text(x0+3*s,y0+6*s+14,"each cell shows the sum of the two dice","g-lbl");
   var html="Event: <b>"+ev+"</b>. "+c+" of the 36 equally likely outcomes "+(c===1?"is":"are")+" shaded, so <b>P("+ev+") = "+fr(c,36)+"</b>.";
   if(c===36)html+=" The event is certain.";
   return {box:ev+": "+c+" of 36 outcomes, so P = "+c+"/36",html:html};}},

 venn:{aria:"a Venn diagram of two events A and B with the probability of each region; the chosen region is shaded",
  frame:{canvas:true,height:268},
  sliders:[{id:"a",label:I("P")+"("+I("A")+")",min:0.05,max:0.95,step:0.05,value:0.55},
           {id:"b",label:I("P")+"("+I("B")+")",min:0.05,max:0.95,step:0.05,value:0.4},
           {id:"i",label:I("P")+"("+I("A")+" ∩ "+I("B")+")",min:0,max:0.95,step:0.05,value:0.15}],
  choice:{id:"r",label:"region",options:["A ∪ B","A ∩ B","only A","exactly one","neither"],value:"A ∪ B"},
  fix:function(P,set){var a=snap(P.a*100,5),b=snap(P.b*100,5),i=snap(P.i*100,5);P._note="";
   var lo=Math.max(0,a+b-100),hi=Math.min(a,b);
   if(i>hi){P._note="P(A ∩ B) cannot be larger than "+(a<=b?"P(A)":"P(B)")+", so it was set to "+num(hi/100,2)+".";i=hi;}
   if(i<lo){P._note="P(A) + P(B) is more than 1, so P(A ∩ B) must be at least "+num(lo/100,2)+".";i=lo;}
   set("a",a/100);set("b",b/100);set("i",i/100);},
  tour:function(){return [{to:{a:0.55,b:0.4,i:0},ms:900},{to:{i:0.4},ms:2400},{to:{i:0.15},ms:1200}];},
  draw:function(F,P){var a=Math.round(P.a*100),b=Math.round(P.b*100),i=Math.round(P.i*100),oa=a-i,ob=b-i,u=a+b-i,ne=100-u;
   if(!F._id)F._id=uid();var id=F._id,R=70,cA=126,cB=214,cy=122;
   var dA=circD(cA,cy,R),dB=circD(cB,cy,R);
   var defs=F.el("defs",{},F.dyn);var ca=F.el("clipPath",{id:id+"a"},defs);F.el("path",{d:dA},ca);var cb=F.el("clipPath",{id:id+"b"},defs);F.el("path",{d:dB},cb);
   F.rect(20,30,300,190,"g-frame",4);
   var r=P.r;
   if(r==="A ∪ B")F.el("path",{"class":"g-fillA",d:dA+" "+dB},F.dyn);
   else if(r==="A ∩ B")F.el("path",{"class":"g-fillA",d:dA,"clip-path":"url(#"+id+"b)"},F.dyn);
   else if(r==="only A")F.el("path",{"class":"g-fillA",d:dA+" "+dB,"fill-rule":"evenodd","clip-path":"url(#"+id+"a)"},F.dyn);
   else if(r==="exactly one")F.el("path",{"class":"g-fillA",d:dA+" "+dB,"fill-rule":"evenodd"},F.dyn);
   else {F.rect(20,30,300,190,"g-fillA",4);F.el("path",{d:dA+" "+dB,style:"fill:var(--paper)"},F.dyn);}
   F.el("path",{"class":"g-venn",d:dA},F.dyn);F.el("path",{"class":"g-venn",d:dB},F.dyn);
   F.text(cA-48,cy-58,"A","g-name");F.text(cB+48,cy-58,"B","g-name");
   F.text(cA-30,cy+4,num(oa/100,2),"g-txt");F.text((cA+cB)/2,cy+4,num(i/100,2),"g-txt");F.text(cB+30,cy+4,num(ob/100,2),"g-txt");
   F.text(28,212,"neither: "+num(ne/100,2),"g-txt","start");F.text(312,44,"total 1","g-lbl","end");
   var h=function(v){return num(v/100,2);},line,box;
   if(r==="A ∪ B"){line="P(A ∪ B) = "+h(a)+" + "+h(b)+" − "+h(i)+" = "+h(u);box=line;}
   else if(r==="A ∩ B"){line="P(A ∩ B) = "+h(i)+": the overlap";box=line;}
   else if(r==="only A"){line="P(A but not B) = "+h(a)+" − "+h(i)+" = "+h(oa);box=line;}
   else if(r==="exactly one"){line="exactly one = ("+h(a)+" − "+h(i)+") + ("+h(b)+" − "+h(i)+") = "+h(oa)+" + "+h(ob)+" = "+h(oa+ob);box="exactly one = "+h(oa)+" + "+h(ob)+" = "+h(oa+ob);}
   else {line="neither = 1 − P(A ∪ B) = 1 − "+h(u)+" = "+h(ne);box=line;}
   var html="<b>"+line+"</b>.";
   if(i===0)html+="<br>P(A ∩ B) = 0: A and B are mutually exclusive (they cannot happen together), so P(A ∪ B) = P(A) + P(B) = "+h(u)+".";
   else if(i===a&&i===b)html+="<br>P(A ∩ B) = P(A) = P(B): here A and B are the same event.";
   else if(i===a)html+="<br>P(A ∩ B) = P(A): A lies inside B, so “only A” is 0.";
   else if(i===b)html+="<br>P(A ∩ B) = P(B): B lies inside A, so “only B” is 0.";
   if(ne===0)html+="<br>Neither = 0: at least one of A and B always happens.";
   if(P._note)html+="<br>"+P._note;
   return {box:box,html:html};}},

 twoway:{aria:"a two-way table of 200 students by transport and arrival; the row or column of the known event is shaded",
  frame:{canvas:true,height:268},
  sliders:[{id:"lb",label:"late, bus",min:0,max:40,step:1,value:18,dec:0},{id:"lw",label:"late, walk",min:0,max:40,step:1,value:12,dec:0}],
  choice:{id:"q",label:"probability",options:["P(late)","P(late | bus)","P(bus | late)","P(late | walk)"],value:"P(late | bus)"},
  fix:function(P,set){set("lb",Math.max(0,Math.min(40,Math.round(P.lb))));set("lw",Math.max(0,Math.min(40,Math.round(P.lw))));},
  tour:function(){return [{to:{lb:0},ms:900},{to:{lb:40},ms:2600},{to:{lb:18},ms:1200}];},
  draw:function(F,P){var lb=P.lb,lw=P.lw,BUS=80,WALK=120,T=200,lt=lb+lw;
   var cols=[20,98,178,258,330],rows=[34,64,104,144,184];
   var cell=[["","late","on time","total"],["bus",lb,BUS-lb,BUS],["walk",lw,WALK-lw,WALK],["total",lt,T-lt,T]];
   var cond={},want={},q=P.q;
   function mark(o,list){list.forEach(function(rc){o[rc[0]+","+rc[1]]=1;});}
   if(q==="P(late)"){mark(cond,[[3,3]]);mark(want,[[3,1]]);}
   else if(q==="P(late | bus)"){mark(cond,[[1,1],[1,2],[1,3]]);mark(want,[[1,1]]);}
   else if(q==="P(late | walk)"){mark(cond,[[2,1],[2,2],[2,3]]);mark(want,[[2,1]]);}
   else {mark(cond,[[1,1],[2,1],[3,1]]);mark(want,[[1,1]]);}
   for(var r=0;r<4;r++)for(var c=0;c<4;c++){var key=r+","+c,x=cols[c],y=rows[r],w=cols[c+1]-x-2,hh=rows[r+1]-y-2;
     if(r>0&&c>0)F.rect(x,y,w,hh,want[key]?"g-shadeB":(cond[key]?"g-shadeA":"g-rule"),3);
     F.text(x+w/2,y+hh/2+4,String(cell[r][c]),(r===0||c===0)?"g-lbl":"g-txt");}
   var num1,den,given,what;
   if(q==="P(late)"){num1=lt;den=T;}
   else if(q==="P(late | bus)"){num1=lb;den=BUS;given="bus";what="late";}
   else if(q==="P(late | walk)"){num1=lw;den=WALK;given="walk";what="late";}
   else {num1=lb;den=lt;given="late";what="came by bus";}
   var html,box;
   if(den===0){html="Nobody is late, so only 0 students count: <b>P(bus | late) cannot be calculated</b> (you cannot divide by 0).";box="nobody is late: P(bus | late) cannot be found";}
   else if(q==="P(late)"){html="All "+T+" students count. "+lt+" of them are late, so <b>P(late) = "+fr(lt,T)+"</b>.";box="P(late) = "+lt+"/"+T;}
   else {html="Given "+given+": only the "+den+" "+(given==="late"?"late students":(given==="bus"?"students who come by bus":"students who walk"))+" count. "+num1+" of them "+(what==="late"?"are late":"came by bus")+", so <b>"+q+" = "+fr(num1,den)+"</b>.";box=q+" = "+num1+"/"+den;}
   F.text(20,214,"shaded: the students who count","g-lbl","start");F.text(20,228,"dark: the cell you divide","g-lbl","start");
   return {box:box,html:html};}},

 indep:{aria:"a unit square split into A and not A; the shaded part is B; a dashed line shows P(B)",
  frame:{canvas:true,height:268},
  sliders:[{id:"pa",label:I("P")+"("+I("A")+")",min:0.1,max:0.9,step:0.1,value:0.4,dec:1},
           {id:"ba",label:I("P")+"("+I("B")+" | "+I("A")+")",min:0,max:1,step:0.05,value:0.8},
           {id:"bn",label:I("P")+"("+I("B")+" | not "+I("A")+")",min:0,max:1,step:0.05,value:0.3}],
  fix:function(P,set){set("pa",snap(P.pa*10,1)/10);set("ba",snap(P.ba*100,5)/100);set("bn",snap(P.bn*100,5)/100);},
  tour:function(){return [{to:{ba:0.3},ms:1800},{to:{ba:0.8,bn:0.3},ms:1800}];},
  draw:function(F,P){var A=Math.round(P.pa*100),BA=Math.round(P.ba*100),BN=Math.round(P.bn*100);
   var PAB=A*BA,PB=A*BA+(100-A)*BN,PAPB=A*PB; /* units: 1e-4, 1e-4, 1e-6 */
   var x0=30,y0=44,S=168,wA=S*A/100;
   F.rect(x0,y0,S,S,"g-rule",0);
   var hA=S*BA/100,hN=S*BN/100;
   if(hA>0)F.rect(x0,y0+S-hA,wA,hA,"g-shadeB",0);
   if(hN>0)F.rect(x0+wA,y0+S-hN,S-wA,hN,"g-shadeA",0);
   F.seg(x0+wA,y0,x0+wA,y0+S,"g-line");F.rect(x0,y0,S,S,"g-frame",0);
   var yB=y0+S-S*PB/10000;F.seg(x0,yB,x0+S+4,yB,"g-cursor");F.text(x0-3,yB+3,"P(B)","g-lbl","end");
   F.text(x0+wA/2,y0-6,"A","g-name");F.text(x0+wA+(S-wA)/2,y0-6,"not A","g-name");
   F.text(x0+S/2,y0+S+14,"shaded: B","g-lbl");
   var h2=function(v){return num(v/100,2);},X=236;
   F.text(X,60,"P(B | A) = "+h2(BA),"g-txt","start");F.text(X,78,"P(B | not A) = "+h2(BN),"g-txt","start");
   F.text(X,104,"P(B) = "+dx(PB,4),"g-txt","start");F.text(X,130,"P(A ∩ B) = "+dx(PAB,4),"g-txt","start");F.text(X,148,"P(A) × P(B) = "+dx(PAPB,6),"g-txt","start");
   var indep=(PAB*100===PAPB);
   F.text(X,176,indep?"independent":"not independent",indep?"g-readG":"g-readW","start");
   var a=num(A/100,1),na=num(1-A/100,1);
   var html="P(B) = "+a+" × "+h2(BA)+" + "+na+" × "+h2(BN)+" = "+dx(A*BA,4)+" + "+dx((100-A)*BN,4)+" = "+dx(PB,4)+".<br>"+
     "P(A ∩ B) = "+a+" × "+h2(BA)+" = "+dx(PAB,4)+". P(A) × P(B) = "+a+" × "+dx(PB,4)+" = "+dx(PAPB,6)+".<br>",box;
   if(indep){html+="<b>P(A ∩ B) = P(A) × P(B): A and B are independent.</b> B takes the same share of A as of not A.";box="P(A ∩ B) = P(A) × P(B) = "+dx(PAPB,6)+": independent";}
   else {html+="<b>"+dx(PAB,4)+" ≠ "+dx(PAPB,6)+": A and B are not independent.</b>";box="P(A ∩ B) = "+dx(PAB,4)+" ≠ P(A) × P(B) = "+dx(PAPB,6);}
   if(BA===0&&BN>0)html+="<br>P(A ∩ B) = 0: A and B cannot happen together (mutually exclusive), so they are not independent.";
   if(PB===0)html+="<br>P(B) = 0: B never happens.";
   return {box:box,html:html};}},

 tree2:{aria:"a two-stage tree diagram: machine M or not M, then defective D or good G, with the products at the ends of the paths",
  frame:{canvas:true,height:268},
  sliders:[{id:"m",label:I("P")+"("+I("M")+")",min:0,max:1,step:0.05,value:0.7},
           {id:"d1",label:I("P")+"("+I("D")+" | "+I("M")+")",min:0,max:0.2,step:0.01,value:0.04},
           {id:"d2",label:I("P")+"("+I("D")+" | not "+I("M")+")",min:0,max:0.2,step:0.01,value:0.1}],
  choice:{id:"r",label:"result",options:["defective","good"],value:"defective"},
  fix:function(P,set){set("m",snap(P.m*100,5)/100);set("d1",Math.round(P.d1*100)/100);set("d2",Math.round(P.d2*100)/100);},
  tour:function(){return [{to:{m:0.3},ms:1600},{to:{d1:0.15},ms:1400},{to:{m:0.7,d1:0.04},ms:1600}];},
  draw:function(F,P){var M=Math.round(P.m*100),D1=Math.round(P.d1*100),D2=Math.round(P.d2*100),N=100-M;
   var ends=[{f:"M",s:"D",p1:M,p2:D1},{f:"M",s:"G",p1:M,p2:100-D1},{f:"not M",s:"D",p1:N,p2:D2},{f:"not M",s:"G",p1:N,p2:100-D2}];
   var want=P.r==="defective"?"D":"G",root=[24,130],nodes={"M":[100,74],"not M":[100,186]},ys=[44,104,156,216];
   F.text(70,20,"1st stage","g-lbl");F.text(178,20,"2nd stage","g-lbl");F.text(300,20,"path","g-lbl");
   ["M","not M"].forEach(function(k,j){var n=nodes[k],on=ends.some(function(e){return e.f===k&&e.s===want;});
     F.seg(root[0],root[1],n[0],n[1],"g-brA");
     var p=j?N:M;F.text((root[0]+n[0])/2-6,(root[1]+n[1])/2+(j?14:-6),num(p/100,2),"g-txt","end");});
   var tot=0,terms=[],prods=[];
   ends.forEach(function(e,j){var n=nodes[e.f],y=ys[j],hit=e.s===want,pr=e.p1*e.p2;
     F.seg(n[0]+38,n[1],222,y,hit?"g-brA":"g-line");
     F.text(180,(n[1]+y)/2+(j%2?13:-4),num(e.p2/100,2),"g-lbl","middle");
     F.text(232,y+4,e.s,"g-name","start");
     F.text(318,y+4,dx(pr,4),hit?"g-readA":"g-txt","end");
     prods.push(dx(pr,4));if(hit){tot+=pr;terms.push({a:num(e.p1/100,2),b:num(e.p2/100,2),p:dx(pr,4)});}});
   F.text(root[0]-2,root[1]+4,"●","g-lbl","middle");
   ["M","not M"].forEach(function(k){var n=nodes[k];F.text(n[0]+4,n[1]+4,k,"g-name","start");});
   var nm=want==="D"?"D":"G",line="P("+nm+") = "+terms.map(function(t){return t.a+" × "+t.b;}).join(" + ")+" = "+terms.map(function(t){return t.p;}).join(" + ")+" = "+dx(tot,4);
   var html="<b>"+line+"</b>.<br>Check: the four ends add up to "+prods.join(" + ")+" = 1.";
   if(M===0)html+="<br>P(M) = 0: the paths through M cannot happen.";
   if(M===100)html+="<br>P(M) = 1: the paths through not M cannot happen.";
   if(want==="D"&&tot===0)html+="<br>P(D) = 0: no item is defective.";
   return {box:"P("+nm+") = "+terms.map(function(t){return t.p;}).join(" + ")+" = "+dx(tot,4),html:html};}},

 bayes:{aria:"10 000 squares, one for each person, sorted into ill and healthy, positive and negative; a frame holds everyone who tests positive",
  frame:{canvas:true,height:300},
  sliders:[{id:"i",label:"ill (%)",min:1,max:10,step:1,value:5,dec:0},
           {id:"s",label:"positive if ill (%)",min:80,max:100,step:5,value:90,dec:0},
           {id:"f",label:"positive if healthy (%)",min:1,max:20,step:1,value:10,dec:0}],
  fix:function(P,set){set("i",Math.round(P.i));set("s",snap(P.s,5));set("f",Math.round(P.f));},
  tour:function(){return [{to:{i:1},ms:1400},{to:{i:10},ms:2400},{to:{i:5},ms:1200}];},
  draw:function(F,P){var i=P.i,s=P.s,f=P.f,ILL=100*i,IP=i*s,IN=ILL-IP,HE=10000-ILL,HP=(100-i)*f,HN=HE-HP,POS=IP+HP;
   var x0=10,y0=30,c=2.2;
   function run(st,len,cls){if(len<=0)return;var e=st+len;var r0=Math.floor(st/100),q0=st%100,r1=Math.floor(e/100),q1=e%100;
     if(r0===r1){F.rect(x0+q0*c,y0+r0*c,(q1-q0)*c,c,cls,0);return;}
     if(q0>0){F.rect(x0+q0*c,y0+r0*c,(100-q0)*c,c,cls,0);r0++;}
     if(r1>r0)F.rect(x0,y0+r0*c,100*c,(r1-r0)*c,cls,0);
     if(q1>0)F.rect(x0,y0+r1*c,q1*c,c,cls,0);}
   run(0,IP,"g-ill");run(IP,HP,"g-token");run(POS,IN,"g-shadeA");run(POS+IN,HN,"g-cell");
   if(POS>0){var r=Math.floor(POS/100),q=POS%100,X=function(k){return x0+k*c;},Y=function(k){return y0+k*c;},pts;
     if(r===0)pts=[[0,0],[q,0],[q,1],[0,1]];else if(q===0)pts=[[0,0],[100,0],[100,r],[0,r]];
     else pts=[[0,0],[100,0],[100,r],[q,r],[q,r+1],[0,r+1]];
     F.el("polygon",{points:pts.map(function(p){return X(p[0]).toFixed(1)+","+Y(p[1]).toFixed(1);}).join(" "),style:"fill:none;stroke:var(--ink);stroke-width:1.6"},F.dyn);}
   F.text(x0,20,"10"+NNB+"000 people (one square = one person)","g-lbl","start");
   var L=[["g-ill","ill, positive",IP],["g-token","healthy, positive",HP],["g-shadeA","ill, negative",IN],["g-cell","healthy, negative",HN]],X0=238;
   L.forEach(function(l,k){var y=44+k*34;F.rect(X0,y-8,9,9,l[0],0);F.text(X0+13,y,l[1],"g-lbl","start");F.text(X0+13,y+13,grp(l[2]),"g-txt","start");});
   F.el("rect",{x:X0,y:186,width:9,height:9,style:"fill:none;stroke:var(--ink);stroke-width:1.6"},F.dyn);F.text(X0+13,194,"frame:","g-lbl","start");F.text(X0+13,207,"all positives","g-lbl","start");
   var t1=dx(i*s,4),t2=dx((100-i)*f,4),tp=dx(POS,4);
   var html="Out of 10"+NNB+"000 people: "+ILL+" are ill and "+IP+" of them test positive; "+HE+" are healthy and "+HP+" of them test positive.<br>"+
     "In the frame: "+IP+" + "+HP+" = "+POS+" positives, and "+IP+" of them are ill, so <b>P(ill | positive) = "+fr(IP,POS)+"</b>.<br>"+
     "Tree: path ill, positive = "+num(i/100,2)+" × "+num(s/100,2)+" = "+t1+"; P(positive) = "+t1+" + "+t2+" = "+tp+"; "+t1+" ÷ "+tp+(((IP*1000)%POS===0)?" = ":" ≈ ")+num(IP/POS,3)+".";
   if(POS===0)html="Nobody tests positive, so P(ill | positive) cannot be calculated.";
   return {box:"P(ill | positive) = "+IP+"/"+POS+(((IP*1000)%POS===0)?" = ":" ≈ ")+num(IP/POS,3),html:html};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_p1" */
  var mark='[data-s67="s6_m5_p1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
