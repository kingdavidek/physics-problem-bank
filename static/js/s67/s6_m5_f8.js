/* s6_m5_f8: the graphs of S6_M5_F8, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- F8 helpers ---------- */
function grp(s){return s.replace(/^(−?)(\d+)/,function(m,sg,d){return d.length>4?sg+d.replace(/\B(?=(\d{3})+(?!\d))/g," "):m;});}
function nm(v,d){return grp(num(v,d));}
function isEx(v,d){var p=Math.pow(10,d);return Math.abs(v-Math.round(v*p)/p)<1e-9;}
function eqs(v,d){return (isEx(v,d)?"= ":"≈ ")+nm(v,d);}
function snap(v,st){return Math.round(v/st)*st;}
function xminus(c){return c===0?"x":c>0?"x − "+num(c,1):"x + "+num(-c,1);}

/* ---------- the explorers ---------- */
var EXPLORERS={
 /* Key idea 1: a limit at a hole */
 limhole:{aria:"interactive graph: the limit of a fraction at x = 1, where the graph has a hole",frame:{xmin:-1,xmax:3,ymin:-1,ymax:4,xlab:1,ylab:1},
  choice:{id:"f",label:"function",options:["(x² − 1)/(x − 1)","(√x − 1)/(x − 1)"],value:"(x² − 1)/(x − 1)"},
  sliders:[{id:"x",label:"<i>x</i>",min:.5,max:1.5,step:.01,value:.5,dec:2}],
  fix:function(P,set){set("x",Math.round(P.x*100)/100);},
  tour:function(){return [{to:{x:.5},ms:500},{to:{x:.9}},{to:{x:.99}},{to:{x:1.5},ms:1200},{to:{x:1.1}},{to:{x:1.01}}];},
  draw:function(F,P){var sq=P.f.charAt(1)==="√",x=P.x,L=sq?.5:2,Ls=sq?"0.5":"2";
   var f=sq?function(t){return 1/(Math.sqrt(t)+1);}:function(t){return t+1;};
   F.path(f,"g-curve",sq?0:-1,3);
   var simp=sq?"(√"+I("x")+" − 1)/("+I("x")+" − 1) = 1/(√"+I("x")+" + 1), because "+I("x")+" − 1 = (√"+I("x")+" − 1)(√"+I("x")+" + 1)":"("+I("x")+"² − 1)/("+I("x")+" − 1) = ("+I("x")+" − 1)("+I("x")+" + 1)/("+I("x")+" − 1) = "+I("x")+" + 1";
   F.dot(1,L,"g-open",4.4);
   var head,box,d=sq?4:2;
   if(Math.abs(x-1)<1e-9){
    head="<b>"+I("x")+" = 1:</b> putting "+I("x")+" = 1 in gives 0/0, so "+I("f")+"(1) is <b>not defined</b>. The graph has a hole at (1, "+Ls+").";
    box="x = 1: 0/0, f(1) is not defined.   Limit: "+Ls;
   }else{
    var y=sq?(Math.sqrt(x)-1)/(x-1):(x*x-1)/(x-1),xs=num(x,2);
    F.line(x,0,x,y,"g-cursor");F.line(0,y,x,y,"g-cursor");F.dot(x,y,"g-dot2",2.6);
    head="<b>From the "+(x<1?"left":"right")+":</b> "+I("x")+" = "+xs+", so "+I("f")+"("+xs+") "+eqs(y,d)+".";
    box="x = "+xs+" (from the "+(x<1?"left":"right")+"): f(x) "+eqs(y,d)+".   Limit: "+Ls;
   }
   return {box:box,html:head+"<br>For "+I("x")+" ≠ 1: "+simp+".<br>From both sides "+I("f")+"("+I("x")+") gets closer and closer to "+Ls+", so <b>the limit as "+I("x")+" → 1 is "+Ls+"</b>, although "+I("f")+"(1) does not exist."};}},

 /* Key idea 2: one-sided limits and continuity */
 onesided:{aria:"interactive graph: limits from the left and from the right at x = 1 for a function given by two formulas",frame:{xmin:-2,xmax:4,ymin:-1,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"k",label:"<i>k</i>",min:-1,max:2,step:.5,value:0,dec:1},{id:"h",label:"<i>h</i>",min:.01,max:1,step:.01,value:1,dec:2}],
  fix:function(P,set){set("k",snap(P.k,.5));set("h",Math.min(1,Math.max(.01,Math.round(P.h*100)/100)));},
  tour:function(){return [{to:{k:0,h:1},ms:500},{to:{h:.5}},{to:{h:.1}},{to:{h:.01}},{to:{k:1},ms:1600},{to:{h:1},ms:1600}];},
  draw:function(F,P){var k=P.k,h=P.h,R=1+k,cont=Math.abs(k-1)<1e-9;
   var fl=function(t){return .5*t+1.5;},fr=function(t){return (t-2)*(t-2)+k;};
   F.path(fl,"g-curve",-2,1);F.path(fr,"g-curve",1,4);
   if(!cont)F.dot(1,2,"g-open",4.4);F.dot(1,R,"g-dot",4);
   var xl=Math.round((1-h)*100)/100,xr=Math.round((1+h)*100)/100,yl=fl(xl),yr=fr(xr);
   F.dot(xl,yl,"g-dot2",2.6);F.dot(xr,yr,"g-dot2",2.6);
   var ks=k===0?"":k>0?" + "+num(k,1):" − "+num(-k,1);
   var Rs=num(R,1);
   var html=I("f")+"("+I("x")+") = 0.5"+I("x")+" + 1.5 for "+I("x")+" &lt; 1, and "+I("f")+"("+I("x")+") = ("+I("x")+" − 2)²"+ks+" for "+I("x")+" ≥ 1.<br>"+
    "<b>From the left:</b> "+I("f")+"("+num(xl,2)+") "+eqs(yl,4)+". As "+I("x")+" → 1⁻, "+I("f")+"("+I("x")+") → <b>2</b>.<br>"+
    "<b>From the right:</b> "+I("f")+"("+num(xr,2)+") "+eqs(yr,4)+". As "+I("x")+" → 1⁺, "+I("f")+"("+I("x")+") → <b>"+Rs+"</b>. Also "+I("f")+"(1) = "+Rs+".<br>";
   if(cont)html+="<b class='okc'>Both limits are 2 and "+I("f")+"(1) = 2</b>: the limit at 1 exists and is equal to "+I("f")+"(1), so "+I("f")+" is <b>continuous</b> at "+I("x")+" = 1.";
   else html+="<b class='noc'>The limit from the left (2) and the limit from the right ("+Rs+") are different</b>, so the limit at "+I("x")+" = 1 does not exist. "+I("f")+" is not continuous at 1: the graph jumps.";
   return {box:cont?"left limit 2, right limit 2, f(1) = 2: continuous":"left limit 2, right limit "+Rs+", f(1) = "+Rs+": a jump",html:html};}},

 /* Key idea 3: infinite limits and vertical asymptotes */
 vasym:{aria:"interactive graph of f(x) = (x + p)/(x - a) near x = a",frame:{xmin:-4,xmax:6,ymin:-8,ymax:8,xlab:1,ylab:2},
  sliders:[{id:"a",label:"<i>a</i>",min:-2,max:4,step:.5,value:2,dec:1},{id:"p",label:"<i>p</i>",min:-4,max:4,step:.5,value:1,dec:1},{id:"h",label:"<i>h</i>",min:-1,max:1,step:.01,value:.5,dec:2}],
  fix:function(P,set){set("a",snap(P.a,.5));set("p",snap(P.p,.5));set("h",Math.round(P.h*100)/100);},
  tour:function(){return [{to:{a:2,p:1,h:.5},ms:600},{to:{h:.05},ms:1600},{to:{h:.01},ms:900},{to:{h:-.5},ms:1400},{to:{h:-.01},ms:1600},{to:{p:-2,h:.2},ms:1600},{to:{p:1,h:.5},ms:1400}];},
  draw:function(F,P){var a=P.a,p=P.p,h=P.h,x=Math.round((a+h)*100)/100,T=a+p;
   var top=function(t){return t+p;},tn=xminus(-p).replace("x",I("x")),bn=xminus(a).replace("x",I("x")),fn=(p===0?tn:"("+tn+")")+"/"+(a===0?bn:"("+bn+")");
   var as=num(a,1),xs=num(x,2);
   if(Math.abs(T)<1e-9){ /* 0/0: the bracket cancels */
    F.line(-4,1,6,1,"g-curve");F.dot(a,1,"g-open",4.4);
    var hh;
    if(Math.abs(h)<1e-9)hh="<b>"+I("x")+" = "+as+":</b> 0/0, so "+I("f")+"("+as+") is not defined.";
    else{F.dot(x,1,"g-dot2",3);hh="<b>"+I("x")+" = "+xs+":</b> "+I("f")+"("+xs+") = 1.";}
    return {box:"0/0: a hole at ("+as+", 1), no vertical asymptote",
     html:I("f")+"("+I("x")+") = "+fn+"<br>At "+I("x")+" = "+as+" the top is "+as+" + ("+num(p,1)+") = 0 as well: <b>0/0</b>.<br>"+hh+"<br>The bracket cancels: "+I("f")+"("+I("x")+") = 1 for "+I("x")+" ≠ "+as+". The graph is the line "+I("y")+" = 1 with a <b>hole</b> at ("+as+", 1): <b>no vertical asymptote</b>."};}
   var f=function(t){return (t+p)/(t-a);};
   F.path(f,"g-curve",-4,a-.002);F.path(f,"g-curve",a+.002,6);
   F.line(a,-8,a,8,"g-curve2");
   var pos=T>0,rs=pos?"+∞":"−∞",ls=pos?"−∞":"+∞";F.label(a,pos?-7.3:7,"x = "+as,"g-readB",4,0);
   var head;
   if(Math.abs(h)<1e-9)head="<b>"+I("x")+" = "+as+" is not in the domain:</b> putting it in gives "+num(T,1)+"/0.";
   else{var tp=top(x),bt=Math.round((x-a)*100)/100,y=tp/bt;
    var bw=bt>0?"positive":"negative";if(Math.abs(bt)<=.1)bw="small and "+bw;
    head="<b>"+I("x")+" = "+xs+":</b> top = "+nm(tp,2)+", bottom = "+nm(bt,2)+" ("+bw+"), so "+I("f")+"("+xs+") "+eqs(y,2)+".";
    if(y>8||y<-8){head+=" This is off the graph.";F.label(x,y>0?7.2:-7.6,y>0?"↑":"↓","g-readB",0,0,"middle");}
    else F.dot(x,y,"g-dot2",3.2);}
   return {box:"x → "+as+"⁺: "+rs+",  x → "+as+"⁻: "+ls+",  asymptote x = "+as,
    html:I("f")+"("+I("x")+") = "+fn+"<br>"+head+"<br>At "+I("x")+" = "+as+" the top is "+num(T,1)+" ("+(pos?"positive":"negative")+") and the bottom is 0.<br>"+
     "As "+I("x")+" → "+as+"⁺ the bottom is a small positive number, so "+I("f")+"("+I("x")+") → <b>"+rs+"</b>. As "+I("x")+" → "+as+"⁻ it is a small negative number, so "+I("f")+"("+I("x")+") → <b>"+ls+"</b>.<br>"+
     "The two sides are different, so the limit at "+as+" does not exist. The line <b>"+I("x")+" = "+as+"</b> is a vertical asymptote."};}},

 /* Key idea 4: limits at infinity and horizontal asymptotes */
 hasym:{aria:"interactive graph: limits as x tends to plus or minus infinity and horizontal asymptotes",frame:{xmin:-10,xmax:10,ymin:-3,ymax:5,xlab:2,ylab:1},
  choice:{id:"d",label:"degrees",options:["top degree < bottom","equal degrees","top degree > bottom"],value:"equal degrees"},
  sliders:[{id:"a",label:"<i>a</i>",min:-3,max:3,step:.5,value:2,dec:1},{id:"x",label:"<i>x</i>",min:-10,max:10,step:.5,value:2,dec:1}],
  fix:function(P,set){set("a",snap(P.a,.5));set("x",snap(P.x,.5));},
  tour:function(){return [{to:{a:2,x:2},ms:500},{to:{x:5}},{to:{x:10},ms:1600},{to:{x:-2},ms:2000},{to:{x:-5}},{to:{x:-10},ms:1600},{to:{x:2},ms:1600}];},
  draw:function(F,P){var a=P.a,X=P.x,d=P.d,A=num(a,1),xi=I("x");
   var f,fs,L=null,why;
   function lin(c,pw){ /* c x^pw as text, c may be 1 or -1 */ var v=pw===3?xi+"³":pw===2?xi+"²":xi;return c===1?v:c===-1?"−"+v:A+v;}
   if(d.indexOf("<")>=0){f=function(t){return (a*t+1)/(t*t+1);};fs=(a===0?"1":"("+lin(a,1)+" + 1)")+"/("+xi+"² + 1)";L=0;
    why=a===0?"The top is 1 (degree 0) and the bottom has degree 2: top degree smaller, so the limit is <b>0</b>.":"Top degree 1, bottom degree 2: top degree smaller, so the limit is <b>0</b>.";}
   else if(d.indexOf(">")>=0){f=function(t){return (a*t*t*t-1)/(t*t+1);};fs=(a===0?"−1":"("+lin(a,3)+" − 1)")+"/("+xi+"² + 1)";
    if(a===0){L=0;why="With "+I("a")+" = 0 the top is −1 (degree 0), smaller than the bottom degree 2, so the limit is <b>0</b>.";}
    else why="Top degree 3, bottom degree 2: top degree larger. "+I("f")+"("+xi+") behaves like "+lin(a,3)+"/"+xi+"² = "+lin(a,1)+", so "+I("f")+"("+xi+") → <b>"+(a>0?"+∞":"−∞")+"</b> as "+xi+" → +∞ and → <b>"+(a>0?"−∞":"+∞")+"</b> as "+xi+" → −∞. <b>No horizontal asymptote.</b>";}
   else{f=function(t){return (a*t*t-t)/(t*t+1);};fs=(a===0?"−"+xi:"("+lin(a,2)+" − "+xi+")")+"/("+xi+"² + 1)";L=a;
    why=a===0?"With "+I("a")+" = 0 the top is −"+xi+" (degree 1), smaller than the bottom degree 2, so the limit is <b>0</b>.":"Equal degrees (2 and 2): the limit is the ratio of the numbers in front of "+xi+"²: "+A+"/1 = <b>"+A+"</b>.";}
   if(L!==null){F.line(-10,L,10,L,"g-curve2");F.label(-9.8,L,"y = "+num(L,1),"g-readB",0,L>3.5?14:-5);}
   F.path(f,"g-curve");
   var y=f(X),xs=num(X,1),line="<b>"+xi+" = "+xs+":</b> "+I("f")+"("+xs+") "+eqs(y,3)+".",box="x = "+xs+": f(x) "+eqs(y,3);
   if(y>5||y<-3){line+=" This is off the graph.";F.label(X,y>0?4.6:-2.7,y>0?"↑":"↓","g-readA",0,0,"middle");}
   else F.dot(X,y,"g-dot2",3.4);
   if(L!==null){var g=Math.abs(y-L);
    if(g<1e-9){line+=" Here the graph <b>crosses</b> its asymptote "+I("y")+" = "+num(L,1)+": it only has to get closer and closer to it far away.";box+=": on the asymptote";}
    else{line+=" The gap to the asymptote is "+(isEx(g,3)?"":"about ")+nm(g,3)+".";box+=", gap "+eqs(g,3);
     if(y<=5&&y>=-3)F.line(X,L,X,y,"g-sec");}}
   var far="Far away: "+I("f")+"(100) "+eqs(f(100),4)+" and "+I("f")+"(−100) "+eqs(f(-100),4)+".";
   var concl=L!==null?" As "+xi+" → +∞ or −∞ the gap shrinks to 0: <b>"+I("y")+" = "+num(L,1)+" is a horizontal asymptote</b>.":"";
   return {box:box,html:I("f")+"("+xi+") = "+fs+"<br>"+line+"<br>"+far+"<br>"+why+concl};}},

 /* Key idea 5: limits at an end point of the domain */
 endpoint:{aria:"interactive graph of a square root function and of one over a square root, near the end point of the domain",frame:{xmin:-2,xmax:8,ymin:-1,ymax:5,xlab:1,ylab:1},
  choice:{id:"g",label:"function",options:["√(x − c)","1/√(x − c)"],value:"√(x − c)"},
  sliders:[{id:"c",label:"<i>c</i>",min:-1,max:2,step:.5,value:0,dec:1},{id:"x",label:"<i>x</i>",min:-2,max:8,step:.05,value:3,dec:2}],
  fix:function(P,set){set("c",snap(P.c,.5));set("x",Math.round(P.x*20)/20);},
  tour:function(){return [{to:{c:0,x:3},ms:500},{to:{x:1}},{to:{x:.05},ms:1600},{to:{x:-1},ms:1200},{to:{x:.05},ms:1200},{to:{x:8},ms:2200}];},
  draw:function(F,P){var inv=P.g.charAt(0)==="1",c=P.c,x=Math.round(P.x*100)/100,cs=num(c,1),xs=num(x,2),xi=I("x");
   var inside=xminus(c).replace("x",xi),name=inv?"1/√("+inside+")":(c===0?"√"+xi:"√("+inside+")");
   if(inv&&c===0)name="1/√"+xi;
   var nameP=name.replace(/<\/?i>/g,"");
   el("rect",{"class":"g-shadeW",x:F.L,y:F.T,width:Math.max(0,F.sx(c)-F.L),height:F.B-F.T},F.dyn);
   if(c>=0)F.label(c-.1,4.4,"not in the domain","g-lbl",0,0,"end");
   var f=inv?function(t){return 1/Math.sqrt(t-c);}:function(t){return Math.sqrt(t-c);};
   if(inv){F.path(f,"g-curve",c+.0004,8);F.line(c,-1,c,5,"g-curve2");}
   else{F.path(f,"g-curve",c,8);F.dot(c,0,"g-dot",3.6);}
   var dom=inv?"]"+cs+", +∞[":"["+cs+", +∞[",line,box;
   if(x<c-1e-9){line="<b>"+xi+" = "+xs+" is outside the domain</b> ("+inside+" is negative): no value. The domain is "+dom+".";box="x = "+xs+": outside the domain, no value";}
   else if(Math.abs(x-c)<1e-9){
    if(inv){line="<b>"+xi+" = "+cs+":</b> the bottom is √0 = 0, and 1/0 is not defined. The domain is "+dom+".";box="x = "+cs+": 1/0, not defined";}
    else{line="<b>"+xi+" = "+cs+":</b> √0 = 0. This is the end point ("+cs+", 0) of the domain "+dom+".";box="x = "+cs+": √0 = 0, the end point";}}
   else{var y=f(x);line="<b>"+xi+" = "+xs+":</b> "+name.split(xi).join(xs)+" "+eqs(y,3)+".";
    box="x = "+xs+": "+nameP+" "+eqs(y,3);
    if(y>5){line+=" This is off the graph.";F.label(x,4.6,"↑","g-readA",0,0,"middle");}else F.dot(x,y,"g-dot2",3.2);}
   var lim=inv?"As "+xi+" → "+cs+"⁺ (from inside the domain), "+name+" → <b>+∞</b>: <b>vertical asymptote "+xi+" = "+cs+"</b>.<br>As "+xi+" → +∞, "+name+" → <b>0</b>: <b>horizontal asymptote "+I("y")+" = 0</b>."
    :"As "+xi+" → "+cs+"⁺ (from inside the domain), "+name+" → <b>0</b>. There is no limit from the left: "+xi+" &lt; "+cs+" is outside the domain.<br>As "+xi+" → +∞, "+name+" → <b>+∞</b> (slowly): no horizontal asymptote.";
   return {box:box,html:line+"<br>"+lim};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_f8" */
  var mark='[data-s67="s6_m5_f8"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
