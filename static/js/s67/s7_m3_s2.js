/* s7_m3_s2: the graphs of S7_M3_S2, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
 density:{aria:"interactive graph of the density f(x) = k(4 - x) on [0, 4]",frame:{xmin:-0.5,xmax:4.5,ymin:0,ymax:0.9,xstep:.5,xlab:1,ystep:.1,ylab:.2},
  sliders:[{id:"k",min:.05,max:.2,step:.005,value:.1,dec:3},{id:"a",min:0,max:4,step:.1,value:1,dec:1},{id:"b",min:0,max:4,step:.1,value:2.5,dec:1}],
  choice:{id:"m",label:"find",options:["the constant k","a probability"],value:"the constant k"},
  fix:function(P,set){set("k",Math.round(P.k*200)/200);set("a",Math.round(P.a*10)/10);set("b",Math.round(P.b*10)/10);},
  tour:function(){return [{to:{k:.2}},{to:{k:.05},ms:1800},{to:{k:.125},ms:1400},{to:{a:0,b:1},ms:1400},{to:{a:3,b:4},ms:2600},{to:{a:1,b:2.5},ms:1400}];},
  draw:function(F,P){var k=P.k,f=function(x){return (x<0||x>4)?0:k*(4-x);},G=function(x){return 4*x-x*x/2;},tot=8*k,isD=Math.abs(tot-1)<1e-9;
   var lo=Math.min(P.a,P.b),hi=Math.max(P.a,P.b),kk=num(k,3);
   F.line(-0.5,0,0,0,"g-curve");F.line(4,0,4.5,0,"g-curve");
   var head="<i>f</i>(<i>x</i>) = "+kk+"(4 "+MINUS+" <i>x</i>) for 0 ≤ <i>x</i> ≤ 4, and 0 elsewhere.";
   if(P.m==="the constant k"){shade(F,f,0,4,"g-shadeA");F.path(f,"g-curve",0,4);F.line(0,0,0,f(0),"g-curve");
     F.dot(0,f(0),"g-dot");F.label(0,f(0),"(0, "+num(f(0),2)+")","g-readA",6,-4);
     var st=isD?"<b class='okc'>The total area is 1, so k = 0.125 = 1/8 makes f a probability density function.</b>":
       (tot<1?"<b class='noc'>Less than 1: k is too small.</b>":"<b class='noc'>More than 1: k is too large.</b>");
     return {box:"total area = 8k = 8 × "+kk+" = "+num(tot,2)+(isD?": a density":tot<1?" < 1":" > 1"),
       html:head+"<br>Total area = ∫<sub>0</sub><sup>4</sup> "+I("k")+"(4 "+MINUS+" "+I("x")+") d"+I("x")+" = 8"+I("k")+" = 8 × "+kk+" = <b>"+num(tot,2)+"</b>.<br>"+st};}
   if(hi>lo)shade(F,f,lo,hi,"g-shadeA");F.path(f,"g-curve",0,4);F.line(0,0,0,f(0),"g-curve");
   F.line(lo,0,lo,f(lo),"g-dash");F.line(hi,0,hi,f(hi),"g-dash");
   var v=k*(G(hi)-G(lo)),ex=Math.abs(v*1e4-Math.round(v*1e4))<1e-7,vs=ex?"= "+num(v,4):"≈ "+v.toFixed(3);
   var Pt=lo===hi?"P(X = "+num(lo,1)+")":"P("+num(lo,1)+" ≤ X ≤ "+num(hi,1)+")",PtH=Pt.replace(/X/,I("X"));
   if(!isD)return {box:"shaded area "+vs+" (total area "+num(tot,2)+", not 1)",
     html:head+"<br>Shaded area from "+num(lo,1)+" to "+num(hi,1)+" "+vs+".<br><b class='noc'>The total area is "+num(tot,2)+", not 1, so f is not a density function yet: choose k = 0.125 first.</b>"};
   var extra=lo===hi?"<br>One exact value has probability 0, so "+I("P")+"("+I("X")+" &lt; "+I("b")+") = "+I("P")+"("+I("X")+" ≤ "+I("b")+").":(lo===0&&hi===4?"<br>This is the whole area under "+I("f")+".":"");
   return {box:Pt+" "+vs,
     html:head+"<br><b>"+PtH+" "+vs+"</b>"+(lo<hi?", the shaded area = ∫<sub>"+num(lo,1)+"</sub><sup>"+num(hi,1)+"</sup> "+I("f")+"("+I("x")+") d"+I("x")+".":".")+extra};}},

 model:{aria:"interactive graph of a normal curve N(mu, sigma squared) with the empirical rule",frame:{xmin:0,xmax:100,ymin:0,ymax:.21,xstep:10,xlab:20,ystep:.05,ylab:1,xname:"x",yname:" "},
  sliders:[{id:"mu",label:"μ",min:20,max:80,step:1,value:60,dec:0},{id:"s",label:"σ",min:2,max:15,step:.5,value:5,dec:1}],
  choice:{id:"w",label:"shade",options:["μ ± σ","μ ± 2σ","μ ± 3σ"],value:"μ ± 2σ"},
  fix:function(P,set){set("mu",Math.round(P.mu));set("s",Math.round(P.s*2)/2);},
  tour:function(){return [{to:{mu:40},ms:1400},{to:{mu:60},ms:1400},{to:{s:12},ms:1600},{to:{s:3},ms:1600},{to:{s:5},ms:1200}];},
  draw:function(F,P){var mu=P.mu,s=P.s,k=P.w==="μ ± σ"?1:P.w==="μ ± 2σ"?2:3,f=function(x){return npdf(x,mu,s);};
   var lo=mu-k*s,hi=mu+k*s,pct=["68 %","95 %","99.7 %"][k-1],pr=["0.68","0.95","0.997"][k-1],gdc=["0.6827","0.9545","0.9973"][k-1];
   shade(F,f,lo,hi,"g-shadeA");F.path(f,"g-curve");F.line(mu,0,mu,f(mu),"g-dash");
   F.label(mu,f(mu),"μ = "+mu,"g-readA",0,-6,"middle");
   F.label(lo,0,num(lo,1),"g-readB",-3,-5,"end");F.label(hi,0,num(hi,1),"g-readB",3,-5,"start");
   var ks=k===1?"":k+" × ",sw=num(s,1),N="N("+mu+", "+sw+"²)";
   return {box:"P("+num(lo,1)+" ≤ X ≤ "+num(hi,1)+") ≈ "+pr+"   (empirical rule)",
    html:"<b>"+I("X")+" ∼ "+N+"</b>: expected value μ = "+mu+", standard deviation σ = "+sw+".<br>About <b>"+pct+"</b> of the values lie between "+mu+" "+MINUS+" "+ks+sw+" = "+num(lo,1)+" and "+mu+" + "+ks+sw+" = "+num(hi,1)+": "+I("P")+"("+num(lo,1)+" ≤ "+I("X")+" ≤ "+num(hi,1)+") ≈ "+pr+". The GDC gives "+gdc+"."};}},

 prob:{aria:"interactive graph of a normal probability as a shaded area",frame:{xmin:30,xmax:90,ymin:0,ymax:.21,xstep:5,xlab:10,ystep:.05,ylab:1,xname:"x",yname:" "},
  sliders:[{id:"mu",label:"μ",min:45,max:75,step:1,value:60,dec:0},{id:"s",label:"σ",min:2,max:7.5,step:.5,value:5,dec:1},{id:"a",min:30,max:90,step:.5,value:55,dec:1},{id:"b",min:30,max:90,step:.5,value:67,dec:1}],
  choice:{id:"t",label:"probability",options:["P(X ≤ b)","P(X ≥ a)","P(a ≤ X ≤ b)"],value:"P(X ≤ b)"},
  fix:function(P,set){set("mu",Math.round(P.mu));set("s",Math.round(P.s*2)/2);set("a",Math.round(P.a*2)/2);set("b",Math.round(P.b*2)/2);},
  tour:function(){return [{to:{b:50},ms:1600},{to:{b:75},ms:2200},{to:{b:67},ms:1200},{to:{mu:50},ms:1500},{to:{mu:60,s:2.5},ms:1500},{to:{s:5},ms:1200}];},
  draw:function(F,P){var mu=P.mu,s=P.s,t=P.t,f=function(x){return npdf(x,mu,s);},o=F.o,lo,hi,v,low,up,Pt,side="";
   var sw=num(s,1);
   if(t==="P(X ≤ b)"){lo=-Infinity;hi=P.b;v=Phi((hi-mu)/s);low=MINUS+"10⁹⁹";up=num(hi,1);Pt="P(X ≤ "+num(hi,1)+")";
     side=hi<mu?"Less than 0.5: the region lies on one side of μ.":hi>mu?"More than 0.5: the region contains everything below μ.":"Exactly 0.5: b = μ.";}
   else if(t==="P(X ≥ a)"){lo=P.a;hi=Infinity;v=1-Phi((lo-mu)/s);low=num(lo,1);up="10⁹⁹";Pt="P(X ≥ "+num(lo,1)+")";
     side=lo>mu?"Less than 0.5: the region lies on one side of μ.":lo<mu?"More than 0.5: the region contains everything above μ.":"Exactly 0.5: a = μ.";}
   else {lo=Math.min(P.a,P.b);hi=Math.max(P.a,P.b);v=Phi((hi-mu)/s)-Phi((lo-mu)/s);low=num(lo,1);up=num(hi,1);Pt=lo===hi?"P(X = "+num(lo,1)+")":"P("+num(lo,1)+" ≤ X ≤ "+num(hi,1)+")";
     if(lo===hi)side="One exact value has probability 0.";else if(hi<=mu||lo>=mu)side="Less than 0.5: the region lies on one side of μ.";}
   var x0=Math.max(lo,o.xmin),x1=Math.min(hi,o.xmax);if(x1>x0)shade(F,f,x0,x1,"g-shadeA");
   F.path(f,"g-curve");F.line(mu,0,mu,f(mu),"g-dash");F.label(mu,f(mu),"μ","g-readA",0,-6,"middle");
   [lo,hi].forEach(function(x){if(isFinite(x)){F.line(x,0,x,.2,"g-cursor");F.label(x,.2,num(x,1),"g-readB",0,-3,"middle");}});
   var half=(t==="P(X ≤ b)"&&hi===mu)||(t==="P(X ≥ a)"&&lo===mu);
   var vs=lo===hi?"= 0":half?"= 0.5":v<0.00005?"&lt; 0.0001":v>0.99995?"&gt; 0.9999":"≈ "+v.toFixed(4),vb=vs.replace("&lt;","<").replace("&gt;",">");
   return {box:Pt+" "+vb+"   (X ∼ N("+mu+", "+sw+"²))",
    html:"<b>"+Pt.replace("X",I("X"))+" "+vs+"</b>"+(lo===hi?"":", the shaded area")+".<br>GDC: normal cdf, lower "+low+", upper "+up+", μ = "+mu+", σ = "+sw+".<br>"+side};}},

 quant:{aria:"interactive graph of the inverse normal: the value a for a given area",frame:{xmin:30,xmax:90,ymin:0,ymax:.21,xstep:5,xlab:10,ystep:.05,ylab:1,xname:"x",yname:" "},
  sliders:[{id:"k",label:"area",min:.01,max:.99,step:.01,value:.2,dec:2},{id:"mu",label:"μ",min:45,max:75,step:1,value:60,dec:0},{id:"s",label:"σ",min:2,max:7.5,step:.5,value:5,dec:1}],
  choice:{id:"t",label:"where the area is",options:["area to the left","area to the right","middle area"],value:"area to the right"},
  fix:function(P,set){set("k",Math.round(P.k*100)/100);set("mu",Math.round(P.mu));set("s",Math.round(P.s*2)/2);},
  tour:function(){return [{to:{k:.5},ms:1600},{to:{k:.05},ms:2000},{to:{k:.95},ms:2400},{to:{k:.2},ms:1600}];},
  draw:function(F,P){var mu=P.mu,s=P.s,k=P.k,t=P.t,f=function(x){return npdf(x,mu,s);},o=F.o,sw=num(s,1),ks=k.toFixed(2);
   var inv=function(q){return Math.abs(q-.5)<1e-12?mu:mu+s*invPhi(q);},html,box,lines=[];
   F.path(f,"g-curve");
   if(t==="middle area"){var tl=Math.round((1-k)/2*1000)/1000,a1=inv(tl),a2=inv(1-tl),ts=num(tl,3),us=num(1-tl,3);
     shade(F,f,Math.max(a1,o.xmin),Math.min(a2,o.xmax),"g-shadeA");lines=[a1,a2];
     html="Middle area "+ks+": each tail has (1 "+MINUS+" "+ks+")/2 = "+ts+".<br>Inverse normal with the areas "+ts+" and "+us+", μ = "+mu+", σ = "+sw+":<br><b>from ≈ "+a1.toFixed(2)+" to ≈ "+a2.toFixed(2)+"</b>.";
     box="middle "+ks+": from "+a1.toFixed(2)+" to "+a2.toFixed(2);}
   else {var left=t==="area to the left"?k:Math.round((1-k)*100)/100,a=inv(left),ls=left.toFixed(2);
     if(t==="area to the left")shade(F,f,o.xmin,Math.min(Math.max(a,o.xmin),o.xmax),"g-shadeA");else shade(F,f,Math.max(Math.min(a,o.xmax),o.xmin),o.xmax,"g-shadeA");
     lines=[a];var as=a===mu?"= "+mu:"≈ "+a.toFixed(2);
     html=(t==="area to the left"?"Area to the left "+ks+".":"Area to the right "+ks+", so the area to the left is 1 "+MINUS+" "+ks+" = "+ls+".")+
       "<br>Inverse normal ("+ls+", "+mu+", "+sw+") gives <b>"+I("a")+" "+as+"</b>"+(a===mu?": an area of 0.5 gives "+I("a")+" = μ.":", so "+I("P")+"("+I("X")+" ≤ "+I("a")+") = "+ls+".");
     box=(t==="area to the left"?"left "+ks:"right "+ks+" (left "+ls+")")+":  a "+as;}
   F.line(mu,0,mu,f(mu),"g-dash");
   lines.forEach(function(x){if(x>=o.xmin&&x<=o.xmax){F.line(x,0,x,.2,"g-cursor");F.label(x,.2,x.toFixed(2),"g-readB",0,-3,"middle");}});
   return {box:box,html:html};}}
};
function npdf(x,m,s){var z=(x-m)/s;return Math.exp(-z*z/2)/(s*Math.sqrt(2*Math.PI));}
function Phi(z){var a=Math.abs(z),c,b,e;if(a>37)c=0;else{e=Math.exp(-a*a/2);
  if(a<7.07106781186547){b=3.52624965998911e-02*a+0.700383064443688;b=b*a+6.37396220353165;b=b*a+33.912866078383;b=b*a+112.079291497871;b=b*a+221.213596169931;b=b*a+220.206867912376;c=e*b;
   b=8.83883476483184e-02*a+1.75566716318264;b=b*a+16.064177579207;b=b*a+86.7807322029461;b=b*a+296.564248779674;b=b*a+637.333633378831;b=b*a+793.826512519948;b=b*a+440.413735824752;c=c/b;}
  else{b=a+0.65;b=a+4/b;b=a+3/b;b=a+2/b;b=a+1/b;c=e/b/2.506628274631;}}
 return z>0?1-c:c;}
function invPhi(p){var A=[-3.969683028665376e+01,2.209460984245205e+02,-2.759285104469687e+02,1.383577518672690e+02,-3.066479806614716e+01,2.506628277459239e+00],
 B=[-5.447609879822406e+01,1.615858368580409e+02,-1.556989798598866e+02,6.680131188771972e+01,-1.328068155288572e+01],
 C=[-7.784894002430293e-03,-3.223964580411365e-01,-2.400758277161838e+00,-2.549732539343734e+00,4.374664141464968e+00,2.938163982698783e+00],
 D=[7.784695709041462e-03,3.224671290700398e-01,2.445134137142996e+00,3.754408661907416e+00],q,r,x;
 if(p<0.02425){q=Math.sqrt(-2*Math.log(p));x=(((((C[0]*q+C[1])*q+C[2])*q+C[3])*q+C[4])*q+C[5])/((((D[0]*q+D[1])*q+D[2])*q+D[3])*q+1);}
 else if(p>1-0.02425){q=Math.sqrt(-2*Math.log(1-p));x=-(((((C[0]*q+C[1])*q+C[2])*q+C[3])*q+C[4])*q+C[5])/((((D[0]*q+D[1])*q+D[2])*q+D[3])*q+1);}
 else{q=p-.5;r=q*q;x=(((((A[0]*r+A[1])*r+A[2])*r+A[3])*r+A[4])*r+A[5])*q/(((((B[0]*r+B[1])*r+B[2])*r+B[3])*r+B[4])*r+1);}
 for(var i=0;i<2;i++){var e=Phi(x)-p,u=e*Math.sqrt(2*Math.PI)*Math.exp(x*x/2);x=x-u/(1+x*u/2);}
 return x;}
function shade(F,f,x0,x1,cls){if(!(x1>x0))return;var n=120,d="M"+F.sx(x0).toFixed(1)+","+F.sy(0).toFixed(1);
 for(var i=0;i<=n;i++){var x=x0+(x1-x0)*i/n;d+=" L"+F.sx(x).toFixed(1)+","+F.sy(Math.min(f(x),F.o.ymax)).toFixed(1);}
 d+=" L"+F.sx(x1).toFixed(1)+","+F.sy(0).toFixed(1)+" Z";return el("path",{"class":cls,d:d},F.dyn);}

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m3_s2" */
  var mark='[data-s67="s7_m3_s2"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
