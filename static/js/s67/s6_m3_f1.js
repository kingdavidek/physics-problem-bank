/* s6_m3_f1: the graphs of S6_M3_F1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- helpers (F1) ---------- */
function r6(v){return Math.round(v*1e6)/1e6;}
function snap(v,st){return Math.round(v/st)*st;}
/* " = 2.25" when the value is exact at d decimals, " ≈ 1.47" otherwise */
function eqs(v,d){if(d==null)d=2;var p=Math.pow(10,d),ok=Math.abs(v*p-Math.round(v*p))<1e-6;return (ok?" = ":" ≈ ")+num(v,d);}
function isExact(v,d){var p=Math.pow(10,d==null?2:d);return Math.abs(v*p-Math.round(v*p))<1e-6;}
function par(v,d){return v<0?"("+num(v,d)+")":num(v,d);}
function Ix(){return I("x");}
/* the cubic of Key ideas 3-5: f(x) = (x³ − 3x² − 9x + 11)/4 on [−2.5, 4.5]; local max (−1, 4), local min (3, −4) */
function cub(x){return (x*x*x-3*x*x-9*x+11)/4;}
function bisect(f,lo,hi,c,inc){for(var i=0;i<200;i++){var m=(lo+hi)/2,v=f(m)-c;if((v<0)===inc)lo=m;else hi=m;}return (lo+hi)/2;}
/* solutions of f(x) = c on monotonic branches [[a,b,inc],...]; equal roots merged */
function branchRoots(f,branches,c){var out=[];branches.forEach(function(br){var a=br[0],b=br[1],fa=r6(f(a)),fb=r6(f(b)),lo=Math.min(fa,fb),hi=Math.max(fa,fb);
  if(c<lo-1e-9||c>hi+1e-9)return;var x;if(Math.abs(c-fa)<1e-9)x=a;else if(Math.abs(c-fb)<1e-9)x=b;else x=bisect(f,a,b,c,br[2]);
  if(!out.some(function(y){return Math.abs(y-x)<1e-7;}))out.push(x);});return out.sort(function(p,q){return p-q;});}
var CUBR=[[-2.5,-1,true],[-1,3,false],[3,4.5,true]];
function cubRoots(c){return branchRoots(cub,CUBR,c);}
/* an x-value to 3 significant figures, with "=" if it is exact and "≈" if not */
/* 4 s.f. when 3 s.f. would look like the domain end −2.5 or 4.5 */
function sf3(x,f,c){var s=Math.abs(x)<1e-12?"0":x.toPrecision(3),v=Number(s);
  if((Math.abs(v+2.5)<1e-9||Math.abs(v-4.5)<1e-9)&&Math.abs(x-v)>1e-9){s=x.toPrecision(4);v=Number(s);}
  var ex=Math.abs(f(v)-c)<1e-9;if(ex)s=String(v);return {t:s.replace("-",MINUS),ex:ex};}
function xlist(xs,f,c){var t=xs.map(function(x){var r=sf3(x,f,c);return Ix()+(r.ex?" = ":" ≈ ")+r.t;});return t.length<3?t.join(" and "):t.slice(0,-1).join(", ")+" and "+t[t.length-1];}
function n2(v){var t=(Math.abs(v)<.005?0:v).toFixed(2);return t.replace("-",MINUS);}
function xsBox(xs,f,c){var any=false;var t=xs.map(function(x){var r=sf3(x,f,c);if(!r.ex)any=true;return r.t;}).join(", ");return "x "+(any?"≈ ":"= ")+t;}
/* interval with ends written by a formatter */
function ivl(lo,hi,loIn,hiIn,fmt){if(lo===hi)return "{"+fmt(lo)+"}";return (loIn?"[":"]")+fmt(lo)+", "+fmt(hi)+(hiIn?"]":"[");}
/* the solution set of f(x) REL k on [A, B], given the sorted roots of f(x) = k */
function solveRel(f,A,B,k,roots,rel){
  var pts=[A];roots.forEach(function(x){if(x>A+1e-9&&x<B-1e-9)pts.push(x);});pts.push(B);
  var isRoot=function(x){return roots.some(function(y){return Math.abs(y-x)<1e-7;});};
  var sat=function(v){return rel===">"?v>0:rel==="≥"?v>=0:rel==="<"?v<0:v<=0;};
  var val=function(x){return isRoot(x)?0:f(x)-k;};
  var out=[],cur=null,n=pts.length-1;
  for(var i=0;i<=n;i++){var ps=sat(val(pts[i]));
    if(cur){if(!ps){cur.hi=pts[i];cur.hiIn=false;out.push(cur);cur=null;}}
    else if(ps)cur={lo:pts[i],loIn:true};
    if(i===n){if(cur){cur.hi=pts[n];cur.hiIn=true;out.push(cur);}break;}
    var ss=sat(f((pts[i]+pts[i+1])/2)-k);
    if(cur&&!ss){cur.hi=pts[i];cur.hiIn=true;out.push(cur);cur=null;}
    else if(!cur&&ss)cur={lo:pts[i],loIn:false};}
  return out;}

var EXPLORERS={
 fnTest:{aria:"interactive graph: reading f(a), solving f(x) = k, and the vertical-line test",frame:{xmin:-3,xmax:6,ymin:-4,ymax:7,xlab:1,ylab:2},
  sliders:[{id:"a",label:"input <i>a</i>",min:-2,max:5,step:.1,value:3,dec:1},{id:"k",label:"value <i>k</i>",min:-4,max:6,step:.1,value:1,dec:1}],
  choice:{id:"c",label:"curve",options:["graph of f","sideways curve"],value:"graph of f"},
  fix:function(P,set){set("a",r6(snap(P.a,.1)));set("k",r6(snap(P.k,.1)));},
  tour:function(){return [{to:{a:-1,k:1},ms:700},{to:{a:5},ms:3200},{to:{a:3},ms:1200},{to:{k:-4},ms:2000},{to:{k:-3},ms:900},{to:{k:-3},ms:700},{to:{k:6},ms:2400},{to:{k:1},ms:1200}];},
  draw:function(F,P){var a=P.a,k=P.k,o=F.o;
   if(P.c==="graph of f"){var f=function(x){return x*x-4*x+1;},fa=r6(f(a));
    F.path(f,"g-curve");F.label(2,6.3,"y = f(x)","g-readA",0,0,"middle");
    F.line(a,o.ymin,a,o.ymax,"g-cursor");F.line(o.xmin,k,o.xmax,k,"g-sec");
    var off=fa>o.ymax||fa<o.ymin;
    if(!off){F.dot(a,fa,"g-dot",4.2);F.label(a,fa,"("+num(a,1)+", "+num(fa,2)+")","g-readA",a>2?-7:7,-7,a>2?"end":"start");}
    var s=k+3,pre,box,xs=[];
    if(s<-1e-9){pre="the line "+I("y")+" = "+num(k,1)+" does not meet the graph (its lowest point is (2, "+MINUS+"3)), so there is <b>no solution</b>.";box="f(x) = "+num(k,1)+": no solution";}
    else if(Math.abs(s)<1e-9){xs=[2];pre="the line "+I("y")+" = "+MINUS+"3 meets the graph only at its lowest point, so there is <b>one solution</b>, "+Ix()+" = 2.";box="f(x) = −3 only at x = 2";}
    else {var q=Math.sqrt(s);xs=[2-q,2+q];var e=isExact(xs[0],2)&&isExact(xs[1],2),sg=e?" = ":" ≈ ";
     var w0=e?num(xs[0],2):n2(xs[0]),w1=e?num(xs[1],2):n2(xs[1]);
     pre="solve "+I("x")+"² "+MINUS+" 4"+Ix()+" + 1 = "+num(k,1)+". The line "+I("y")+" = "+num(k,1)+" meets the graph twice: <b>"+Ix()+sg+w0+"</b> and <b>"+Ix()+sg+w1+"</b>"+(e?"":" (to 2 decimal places)")+". Two inputs give the same output.";
     box="f(x) = "+num(k,1)+" at x"+sg+w0+" and x"+sg+w1;}
    xs.forEach(function(x){F.line(x,k,x,0,"g-dash");F.dot(x,k,"g-dot2",4);F.dot(x,0,"g-dot2",2.6);});
    var sub="("+num(a,1)+")² "+MINUS+" 4·"+par(a,1)+" + 1";if(a>=0)sub=num(a,1)+"² "+MINUS+" 4·"+num(a,1)+" + 1";
    return {box:"f("+num(a,1)+") = "+num(fa,2)+";  "+box,
     html:"<b>"+I("f")+"("+Ix()+") = "+Ix()+"² "+MINUS+" 4"+Ix()+" + 1</b><br>Value: "+I("f")+"("+num(a,1)+") = "+sub+" = <b>"+num(fa,2)+"</b>"+(off?" (off the graph)":"")+". The vertical line meets the graph once.<br>"+Ix()+"-values where "+I("f")+"("+Ix()+") = "+num(k,1)+": "+pre};}
   /* sideways curve x = (y − 1)² − 1 */
   F.path(function(x){return 1+Math.sqrt(Math.max(0,x+1));},"g-curve",-1,o.xmax);F.path(function(x){return 1-Math.sqrt(Math.max(0,x+1));},"g-curve",-1,o.xmax);
   F.label(5.9,5.3,"x = (y − 1)² − 1","g-readA",0,0,"end");
   F.line(a,o.ymin,a,o.ymax,"g-cursor");
   var t,bx,ip="This curve is <b>not the graph of a function</b>.";
   if(a<-1-1e-9){t=Ix()+" = "+num(a,1)+": the vertical line does not meet the curve. But every vertical line to the right of "+Ix()+" = "+MINUS+"1 meets it twice. "+ip;bx="x = "+num(a,1)+": no point";}
   else if(Math.abs(a+1)<1e-9){F.dot(-1,1,"g-dot2",4.2);t=Ix()+" = "+MINUS+"1: the vertical line meets the curve once, at its tip ("+MINUS+"1, 1). But every vertical line to the right of it meets the curve twice. "+ip;bx="x = −1: one point, the tip (−1, 1)";}
   else {var w=Math.sqrt(a+1),y1=1-w,y2=1+w,ex=isExact(y1,2),sg=ex?" = ":" ≈ ";F.dot(a,y1,"g-dot2",4.2);F.dot(a,y2,"g-dot2",4.2);
    var v1=ex?num(y1,2):n2(y1),v2=ex?num(y2,2):n2(y2);F.label(a,y2,"("+num(a,1)+", "+v2+")","g-readB",7,-6,"start");F.label(a,y1,"("+num(a,1)+", "+v1+")","g-readB",7,13,"start");
    t=Ix()+" = "+num(a,1)+": the vertical line meets the curve twice, at "+I("y")+sg+v1+" and "+I("y")+sg+v2+". One input has two outputs, so "+ip.charAt(0).toLowerCase()+ip.slice(1);
    bx="x = "+num(a,1)+": two points, so not a function";}
   return {box:bx,html:"<b>Sideways curve "+Ix()+" = ("+I("y")+" "+MINUS+" 1)² "+MINUS+" 1</b><br>"+t+"<br>(The slider "+I("k")+" is used with the graph of "+I("f")+".)"};}},

 domRange:{aria:"interactive graph: domain and range with filled and open end dots",frame:{xmin:-3,xmax:3,ymin:-2,ymax:4,xlab:1,ylab:1},
  sliders:[{id:"p",label:"left end <i>p</i>",min:-2.3,max:0,step:.1,value:-2,dec:1},{id:"q",label:"right end <i>q</i>",min:.5,max:2.3,step:.1,value:2,dec:1}],
  choice:{id:"e",label:"end dots",options:["both ends filled","left end open","right end open","both ends open"],value:"both ends filled"},
  fix:function(P,set){set("p",r6(snap(P.p,.1)));set("q",r6(snap(P.q,.1)));},
  tour:function(){return [{to:{p:-.5,q:2},ms:700},{to:{p:-2},ms:2200},{to:{q:.5},ms:1800},{to:{q:2.3},ms:2400},{to:{p:-2.3},ms:1200},{to:{p:-2,q:2},ms:1400}];},
  draw:function(F,P){var p=P.p,q=P.q,f=function(x){return .5*x*x*x-1.5*x+1;};
   var pIn=P.e==="both ends filled"||P.e==="right end open",qIn=P.e==="both ends filled"||P.e==="left end open";
   var c=[{x:p,v:r6(f(p)),inc:pIn,end:true},{x:q,v:r6(f(q)),inc:qIn,end:true}];
   [-1,1].forEach(function(t){if(t>p+1e-9&&t<q-1e-9)c.push({x:t,v:r6(f(t)),inc:true,end:false});});
   c.sort(function(A,B){return A.x-B.x;});
   var m=Math.min.apply(null,c.map(function(z){return z.v;})),M=Math.max.apply(null,c.map(function(z){return z.v;}));
   function info(val,word){var at=c.filter(function(z){return Math.abs(z.v-val)<1e-9&&z.inc;}),miss=c.filter(function(z){return Math.abs(z.v-val)<1e-9&&!z.inc;});
     var s;
     if(at.length)s=word+" value <b>"+num(val,4)+"</b>, reached at "+at.map(function(z){return Ix()+" = "+num(z.x,1)+(z.end?" (an end)":"");}).join(" and ")+".";
     else s="The graph comes "+(word==="Lowest"?"down":"up")+" close to <b>"+num(val,4)+"</b> at "+Ix()+" = "+num(miss[0].x,1)+", but that end is open, so <b>"+num(val,4)+" is not reached</b>.";
     return {s:s,inc:at.length>0};}
   var lo=info(m,"Lowest"),hi=info(M,"Highest");
   F.path(f,"g-curve",p,q);
   F.line(p,0,q,0,"g-barA");F.line(0,m,0,M,"g-barB");
   c.forEach(function(z){if(Math.abs(z.v-m)<1e-9||Math.abs(z.v-M)<1e-9)F.line(z.x,z.v,0,z.v,"g-dash");});
   F.dot(p,f(p),pIn?"g-dot":"g-open",4);F.dot(q,f(q),qIn?"g-dot":"g-open",4);
   F.dot(p,0,pIn?"g-dot":"g-open",3.2);F.dot(q,0,qIn?"g-dot":"g-open",3.2);
   F.dot(0,m,lo.inc?"g-dot2":"g-open",3.2);F.dot(0,M,hi.inc?"g-dot2":"g-open",3.2);
   var f4=function(v){return num(v,4);},f1=function(v){return num(v,1);};
   var D=ivl(p,q,pIn,qIn,f1),R=ivl(m,M,lo.inc,hi.inc,f4);
   return {box:"domain "+D+"    range "+R,
    html:"Domain: <b>"+D+"</b> (the green bar).<br>"+lo.s+"<br>"+hi.s+"<br>Range: <b>"+R+"</b> (the purple bar)."};}},

 variations:{aria:"interactive graph: where f increases and decreases, and its maximum and minimum",frame:{xmin:-3,xmax:5.5,ymin:-5,ymax:6,xlab:1,ylab:2},
  sliders:[{id:"x",label:"point <i>x</i>",min:-2.5,max:5.2,step:.1,value:-2.5,dec:1},{id:"b",label:"right end <i>b</i>",min:3.5,max:5.2,step:.1,value:4.5,dec:1}],
  fix:function(P,set){var b=r6(snap(P.b,.1));set("b",b);set("x",Math.min(b,r6(snap(P.x,.1))));},
  tour:function(){return [{to:{x:-2.5,b:4.5},ms:600},{to:{x:4.5},ms:5200},{to:{b:5.2,x:5.2},ms:2000},{to:{b:4.5,x:4.5},ms:1400}];},
  draw:function(F,P){var x=P.x,b=P.b,A=-2.5,fx=r6(cub(x)),fb=r6(cub(b)),fA=r6(cub(A));
   F.path(cub,"g-curve2",A,b);
   if(x>A)F.path(cub,"g-up",A,Math.min(x,-1));
   if(x>-1)F.path(cub,"g-down",-1,Math.min(x,3));
   if(x>3)F.path(cub,"g-up",3,x);
   F.dot(A,fA,"g-dot",3.6);F.dot(b,fb,"g-dot",3.6);
   if(x>=-1){F.dot(-1,4,"g-dot",4);F.label(-1,4,"local maximum 4","g-readG",0,-8,"middle");}
   if(x>=3){F.dot(3,-4,"g-dot",4);F.label(3,-4,"local minimum −4","g-readW",0,15,"middle");}
   F.line(x,F.o.ymin,x,F.o.ymax,"g-cursor");F.dot(x,fx,"g-dot2",4.6);
   var st,bs,v=I("f")+"("+num(x,1)+")"+eqs(fx,2)+". ";
   if(Math.abs(x-A)<1e-9){st="<b>End point</b>: "+v+"From here "+I("f")+" is increasing.";bs="x = −2.5: end point";}
   else if(Math.abs(x-b)<1e-9){st="<b>End point</b>: "+v+"Here the graph stops.";bs="x = "+num(b,1)+": end point";}
   else if(Math.abs(x+1)<1e-9){st="<b>Turning point</b>: the local maximum is 4, at "+Ix()+" = "+MINUS+"1.";bs="x = −1: local maximum 4";}
   else if(Math.abs(x-3)<1e-9){st="<b>Turning point</b>: the local minimum is "+MINUS+"4, at "+Ix()+" = 3.";bs="x = 3: local minimum −4";}
   else if(x<-1){st=Ix()+" = "+num(x,1)+": "+v+I("f")+" is <b class='okc'>increasing</b> here (it rises to the local maximum at "+Ix()+" = "+MINUS+"1).";bs="x = "+num(x,1)+": increasing";}
   else if(x<3){st=Ix()+" = "+num(x,1)+": "+v+I("f")+" is <b class='noc'>decreasing</b> here (between the local maximum at "+Ix()+" = "+MINUS+"1 and the local minimum at "+Ix()+" = 3).";bs="x = "+num(x,1)+": decreasing";}
   else {st=Ix()+" = "+num(x,1)+": "+v+I("f")+" is <b class='okc'>increasing</b> here (after the local minimum at "+Ix()+" = 3).";bs="x = "+num(x,1)+": increasing";}
   var tb="<table class='data mini'><tr><th>"+Ix()+"</th><td>"+MINUS+"2.5</td><td></td><td>"+MINUS+"1</td><td></td><td>3</td><td></td><td>"+num(b,1)+"</td></tr><tr><th>"+I("f")+"("+Ix()+")</th><td>≈ "+MINUS+"0.22</td><td>↗</td><td>4</td><td>↘</td><td>"+MINUS+"4</td><td>↗</td><td>"+(isExact(fb,2)?"":"≈ ")+num(fb,2)+"</td></tr></table>";
   var mx;
   if(Math.abs(fb-4)<1e-9)mx="4, at "+Ix()+" = "+MINUS+"1 and at the end point "+Ix()+" = 5";
   else if(fb>4)mx=num(fb,2).replace(/^/,isExact(fb,2)?"":"≈ ")+", at the end point "+Ix()+" = "+num(b,1)+" (higher than the local maximum 4)";
   else mx="4, at "+Ix()+" = "+MINUS+"1";
   var D="[−2.5, "+num(b,1)+"]";
   return {box:bs+(fb>4+1e-9?"   max at the end x = "+num(b,1):""),
    html:st+tb+"Increasing on [−2.5, −1] and [3, "+num(b,1)+"]; decreasing on [−1, 3].<br>On "+D+": maximum <b>"+mx+"</b>; minimum <b>"+MINUS+"4, at "+Ix()+" = 3</b>."};}},

 levelK:{aria:"interactive graph: solving f(x) = k and f(x) > k with a horizontal line",frame:{xmin:-3,xmax:5,ymin:-5,ymax:5,xlab:1,ylab:2},
  sliders:[{id:"k",label:"line <i>y</i> = <i>k</i>",min:-5,max:5,step:.05,value:0,dec:2}],
  choice:{id:"rel",label:"equation or inequality",options:["= k","> k","≥ k","< k","≤ k"],value:"= k"},
  fix:function(P,set){set("k",r6(snap(P.k,.05)));},
  tour:function(){var s=[{to:{k:-5},ms:900}];[-4,-2,0,2,4].forEach(function(v){s.push({to:{k:v},ms:1100});s.push({to:{k:v},ms:700});});s.push({to:{k:5},ms:700},{to:{k:0},ms:1400});return s;},
  draw:function(F,P){var k=P.k,rel=P.rel.charAt(0),A=-2.5,B=4.5,o=F.o,xs=cubRoots(k);
   F.line(o.xmin,k,o.xmax,k,"g-sec");
   F.path(cub,"g-curve",A,B);F.dot(A,cub(A),"g-dot",3.4);F.dot(B,cub(B),"g-dot",3.4);
   var K=num(k,2),head=I("f")+"("+Ix()+") "+rel.replace(">","&gt;").replace("<","&lt;")+" "+K,html,box;
   var fmt=function(x){if(Math.abs(x-A)<1e-9||Math.abs(x-B)<1e-9)return num(x,1);return sf3(x,cub,k).t;};
   var approx=xs.some(function(x){return !sf3(x,cub,k).ex;});
   var near=xs.some(function(x){return (Math.abs(x+2.5)<.005||Math.abs(x-4.5)<.005)&&Math.abs(x+2.5)>1e-9&&Math.abs(x-4.5)>1e-9;}),NOTE=" (Values to 3 significant figures"+(near?"; 4 next to an end of the domain":"")+".)";
   if(rel==="="){
    xs.forEach(function(x){F.line(x,k,x,0,"g-dash");F.dot(x,k,"g-dot2",4);});
    var n=xs.length,touch=Math.abs(Math.abs(k)-4)<1e-9;
    if(!n){html="<b>"+head+": no solution.</b> The line "+I("y")+" = "+K+" does not meet the graph.";box="f(x) = "+K+": no solution";}
    else {html="<b>"+head+": "+n+" solution"+(n>1?"s":"")+"</b>, "+xlist(xs,cub,k)+(touch?". The line touches the graph at the turning point, so there is only one solution.":".")+(approx?NOTE:"");
     box="f(x) = "+K+": "+n+" solution"+(n>1?"s":"")+", "+xsBox(xs,cub,k);}
    if(Math.abs(k)<1e-9){html="<b>"+I("f")+"("+Ix()+") = 0: 3 solutions</b>, the x-intercepts "+xlist(xs,cub,0)+". (Values to 3 significant figures.)"+
      "<table class='data mini'><tr><th>"+Ix()+"</th><td>"+MINUS+"2.5</td><td></td><td>"+MINUS+"2.46</td><td></td><td>1</td><td></td><td>4.46</td><td></td><td>4.5</td></tr><tr><th>sign</th><td></td><td>"+MINUS+"</td><td>0</td><td>+</td><td>0</td><td>"+MINUS+"</td><td>0</td><td>+</td><td></td></tr></table>";}
    return {box:box,html:html};}
   var iv=solveRel(cub,A,B,k,xs,rel),up=rel===">"||rel==="≥";
   iv.forEach(function(z){if(z.hi>z.lo)F.path(cub,up?"g-up":"g-down",z.lo,z.hi);F.line(z.lo,0,z.hi,0,"g-okbar");
     F.dot(z.lo,0,z.loIn?"g-dot":"g-open",3.4);F.dot(z.hi,0,z.hiIn?"g-dot":"g-open",3.4);});
   xs.forEach(function(x){F.dot(x,k,"g-dot2",3.6);});
   var sol;
   if(!iv.length)sol="no solution";
   else if(iv.length===1&&iv[0].lo===iv[0].hi)sol="only "+Ix()+" = "+fmt(iv[0].lo);
   else if(iv.length===1&&Math.abs(iv[0].lo-A)<1e-9&&Math.abs(iv[0].hi-B)<1e-9&&iv[0].loIn&&iv[0].hiIn)sol="every "+Ix()+" in [−2.5, 4.5]";
   else sol=Ix()+" ∈ "+iv.map(function(z){return ivl(z.lo,z.hi,z.loIn,z.hiIn,fmt);}).join(" ∪ ");
   var where=up?"above":"below",incl=!xs.length?"":(rel==="≥"||rel==="≤")?" The points where the line meets the graph are included.":" The points where the line meets the graph are not included.";
   return {box:"f(x) "+rel+" "+K+": "+sol.replace(/<\/?i>/g,""),
    html:"<b>"+head+"</b>: find the "+Ix()+"-values where the graph is "+where+" the line "+I("y")+" = "+K+((rel==="≥"||rel==="≤")?" or on it":"")+".<br>Solution: <b>"+sol+"</b>."+incl+(approx&&iv.length?NOTE:"")};}},

 absF:{aria:"interactive graph: the graph of |f| and the solutions of |f(x)| = k",frame:{xmin:-3,xmax:5,ymin:-5,ymax:6,xlab:1,ylab:2},
  sliders:[{id:"r",label:"flip <i>r</i>",min:0,max:1,step:.05,value:1,dec:2},{id:"x",label:"point <i>x</i>",min:-2.5,max:4.5,step:.1,value:3,dec:1},{id:"k",label:"line <i>y</i> = <i>k</i>",min:-1,max:5,step:.05,value:2,dec:2}],
  choice:{id:"fn",label:"function",options:["f in the text","f(x) = 3 − x"],value:"f in the text"},
  fix:function(P,set){set("r",r6(snap(P.r,.05)));set("x",r6(snap(P.x,.1)));set("k",r6(snap(P.k,.05)));},
  tour:function(){return [{to:{r:0,x:3,k:2},ms:600},{to:{r:0},ms:600},{to:{r:1},ms:2600},{to:{x:-2.5},ms:1500},{to:{x:4.5},ms:3000},{to:{k:0},ms:1200},{to:{k:0},ms:600},{to:{k:4},ms:1800},{to:{k:4},ms:600},{to:{k:2,x:3},ms:1200}];},
  draw:function(F,P){var r=P.r,x=P.x,k=P.k,A=-2.5,B=4.5,o=F.o,cubic=P.fn==="f in the text";
   var f=cubic?cub:function(t){return 3-t;},g=function(t){var v=f(t);return v>=0?v:(1-2*r)*v;};
   var roots=cubic?cubRoots:function(c){var t=3-c;return (t>=A-1e-9&&t<=B+1e-9)?[t]:[];};
   var rng=cubic?{lo:-4,hi:4}:{lo:-1.5,hi:5.5},absHi=Math.max(Math.abs(rng.lo),Math.abs(rng.hi));
   F.path(f,"g-curve2",A,B);F.path(g,"g-curve",A,B);F.dot(A,g(A),"g-dot",3.4);F.dot(B,g(B),"g-dot",3.4);
   if(k>=o.ymin)F.line(o.xmin,k,o.xmax,k,"g-sec");
   var fx=r6(f(x)),afx=Math.abs(fx),cur;
   F.dot(x,fx,"g-dot2",3.2);if(fx<0){F.line(x,fx,x,afx,"g-dash");}F.dot(x,g(x),"g-dot2",4.6);
   var fn=I("f")+"("+num(x,1)+")",X=num(x,1);
   if(Math.abs(fx)<1e-9)cur=Ix()+" = "+X+": "+fn+" = 0, an x-intercept of "+I("f")+" and of |"+I("f")+"|. The graph of |"+I("f")+"| has a corner here.";
   else if(fx>0)cur=Ix()+" = "+X+": "+fn+eqs(fx,2)+" &gt; 0, so |"+fn+"|"+eqs(afx,2)+": this part is <b>kept</b>.";
   else cur=Ix()+" = "+X+": "+fn+eqs(fx,2)+" &lt; 0, so |"+fn+"| = "+MINUS+fn+eqs(afx,2)+": this part is <b>reflected</b>.";
   var sol,box,K=num(k,2),all=[];
   if(k<-1e-9){sol="|"+I("f")+"("+Ix()+")| = "+K+": <b>no solution</b>, because |"+I("f")+"("+Ix()+")| is never negative.";box="|f(x)| = "+K+": no solution";}
   else if(Math.abs(k)<1e-9){all=roots(0);sol="|"+I("f")+"("+Ix()+")| = 0 means "+I("f")+"("+Ix()+") = 0: <b>"+all.length+" solution"+(all.length>1?"s":"")+"</b>, "+xlist(all,f,0)+".";box="|f(x)| = 0: "+all.length+(all.length>1?" solutions (the x-intercepts)":" solution (the x-intercept)");}
   else {var s1=roots(k),s2=roots(-k);all=s1.concat(s2);var n=all.length;
    var d=function(xs,c){return xs.length?xlist(xs,f,c):"no solution";};
    sol="|"+I("f")+"("+Ix()+")| = "+K+": "+I("f")+"("+Ix()+") = "+K+" gives "+d(s1,k)+"; "+I("f")+"("+Ix()+") = "+MINUS+K+" gives "+d(s2,-k)+". <b>"+(n?n:"No")+" solution"+(n===1?"":"s")+"</b>.";
    box="|f(x)| = "+K+": "+(n?n:"no")+" solution"+(n===1?"":"s");}
   all.forEach(function(t){F.dot(t,k,"g-dot2",3.6);});
   var R="Range of "+I("f")+": ["+num(rng.lo,1)+", "+num(rng.hi,1)+"]. Range of |"+I("f")+"|: <b>[0, "+num(absHi,1)+"]</b>.";
   var head=cubic?"<b>"+I("f")+" from Key ideas 3 and 4, on [−2.5, 4.5]</b>":"<b>"+I("f")+"("+Ix()+") = 3 "+MINUS+" "+Ix()+" on [−2.5, 4.5]</b>";
   var flip=r<1e-9?"<br>"+I("r")+" = 0: this is the graph of "+I("f")+". Move "+I("r")+" to flip the parts below the "+Ix()+"-axis.":r<1-1e-9?"<br>"+I("r")+" = "+num(r,2)+": the parts below the "+Ix()+"-axis are being flipped. At "+I("r")+" = 1 the graph is |"+I("f")+"|.":"<br>"+I("r")+" = 1: this is the graph of |"+I("f")+"|.";
   return {box:box,html:head+flip+"<br>"+cur+"<br>"+R+"<br>"+sol};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_f1" */
  var mark='[data-s67="s6_m3_f1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
