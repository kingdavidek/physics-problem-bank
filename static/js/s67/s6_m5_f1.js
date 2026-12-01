/* s6_m5_f1: the graphs of S6_M5_F1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- lesson helpers (F1: functions, domain and range) ---------- */
function n3(v){return num(v,3);}
function exact2(v){return Math.abs(v*100-Math.round(v*100))<1e-9;}
function eqv(v){return (exact2(v)?"= ":"≈ ")+num(v,2);}
function iv(lo,hi,loIn,hiIn){var L=lo===-Infinity?"]"+MINUS+"∞":(loIn?"[":"]")+n3(lo);var R=hi===Infinity?"+∞[":n3(hi)+(hiIn?"]":"[");return L+", "+R;}
function br(v){return v<0?"("+num(v,1)+")":num(v,1);}
function plain(s){return s.replace(/<\/?[a-z]+[^>]*>/g,"");}
function snap(P,set,k,st){set(k,Math.round(P[k]/st)*st);}

/* ---------- the explorers ---------- */
var EXPLORERS={
 /* Key idea 1: vertical line test */
 vline:{aria:"vertical line test on three graphs",frame:{xmin:-3,xmax:3,ymin:-3,ymax:3,xlab:1,ylab:1},
  sliders:[{id:"a",label:"line <i>x</i> = <i>a</i>",min:-3,max:3,step:.1,value:1,dec:1}],
  choice:{id:"g",label:"graph",options:["y = x² − 2","y = 2/x","y² = x + 1"],value:"y = x² − 2"},
  fix:function(P,set){snap(P,set,"a",.1);},
  tour:function(){return [{to:{a:-3},ms:700},{to:{a:3},ms:3600},{to:{a:1},ms:1000}];},
  draw:function(F,P){var a=P.a,g=P.g,pts=[],html,verdict,A=I("a"),X=I("x"),Y=I("y");
   F.line(a,-3,a,3,"g-sec");
   function pt(x,y){return (exact2(y)?"":"about ")+"("+num(x,1)+", "+num(y,2)+")"+(y>3?" (above the visible graph)":y<-3?" (below the visible graph)":"");}
   var line="The line "+X+" = "+num(a,1);
   if(g==="y = x² − 2"){F.path(function(x){return x*x-2;},"g-curve");var y=a*a-2;pts=[[a,y]];
     html=line+" meets the graph <b>once</b>, at "+pt(a,y)+".";
     verdict="Every vertical line meets this graph exactly once: <b class='okc'>"+Y+" is a function of "+X+"</b>.";}
   else if(g==="y = 2/x"){F.path(function(x){return 2/x;},"g-curve",-3,-0.02);F.path(function(x){return 2/x;},"g-curve",0.02,3);
     if(Math.abs(a)<1e-9){html=line+" does <b>not</b> meet the graph: 2/0 cannot be calculated, so 0 is not in the domain.";}
     else{var y2=2/a;pts=[[a,y2]];html=line+" meets the graph <b>once</b>, at "+pt(a,y2)+".";}
     verdict="Every vertical line meets this graph at most once: <b class='okc'>"+Y+" is a function of "+X+"</b>.";}
   else{var d="M";for(var i=0;i<=200;i++){var yy=-2.2+4.4*i/200;d+=(i?" L":"")+F.sx(yy*yy-1).toFixed(1)+","+F.sy(yy).toFixed(1);}
     el("path",{"class":"g-curve",d:d},F.dyn);
     if(a<-1-1e-9)html=line+" does <b>not</b> meet the graph.";
     else if(Math.abs(a+1)<1e-9){pts=[[-1,0]];html=line+" meets the graph <b>once</b>, at the point (−1, 0). But other vertical lines meet it twice.";}
     else{var r=Math.sqrt(a+1);pts=[[a,r],[a,-r]];html=line+" meets the graph <b>twice</b>, at "+pt(a,r)+" and "+pt(a,-r)+". One input, two outputs.";}
     verdict="Some vertical lines meet this graph twice: <b class='noc'>"+Y+" is not a function of "+X+"</b>.";}
   pts.forEach(function(p){F.dot(p[0],p[1],"g-dot",4);});
   var cnt=pts.length;
   return {box:"x = "+num(a,1)+": "+(cnt===0?"no meeting point":cnt===1?"1 meeting point":"2 meeting points")+(g==="y² = x + 1"?" · not a function":" · a function"),
    html:"<b>"+g.replace(/([xy])/g,"<i>$1</i>")+"</b><br>"+html+"<br>"+verdict};}},

 /* Key idea 2: function machine */
 machine:{aria:"function machine for f(x) = x squared minus 3x",frame:{canvas:true,height:200},
  sliders:[{id:"a",label:"input <i>a</i>",min:-4,max:6,step:1,value:5,dec:0}],
  choice:{id:"m",label:"what goes in",options:["f(a)","f(a + 1)","f(a) + 1"],value:"f(a)"},
  fix:function(P,set){snap(P,set,"a",1);},
  tour:function(){return [{to:{a:-2},ms:1600},{to:{a:5},ms:1600},{to:{a:3},ms:1000},{to:{a:5},ms:900}];},
  draw:function(F,P){var a=P.a,m=P.m;
   function work(v){return (v<0?num(v*v)+" + "+num(-3*v):num(v*v)+" − "+num(3*v))+" = "+num(v*v-3*v);}
   function sub(v){return "f("+num(v)+") = "+br(v)+"² − 3·"+br(v);}
   var inp,outp,l1,l2,html,box;
   if(m==="f(a)"){var fa=a*a-3*a;inp=num(a);outp=num(fa);l1=sub(a);l2="= "+work(a);
     html="<b>"+sub(a)+" = "+work(a)+"</b>";
     if(fa===0)html+="<br>The output is 0, so "+I("x")+" = "+num(a)+" is a solution of "+I("f")+"("+I("x")+") = 0 (the solutions are 0 and 3).";
     var b=3-a;if(b!==a&&b>=-4&&b<=6)html+="<br>"+I("f")+"("+num(b)+") = "+num(b*b-3*b)+" too: two inputs can give the same output. That is allowed.";
     box="input "+num(a)+"  →  output f("+num(a)+") = "+num(fa);}
   else if(m==="f(a + 1)"){var c=a+1;inp="a + 1";outp="a² − a − 2";l1="f(a + 1) = (a + 1)² − 3(a + 1)";l2="= a² + 2a + 1 − 3a − 3 = a² − a − 2";
     var rhs=num(a*a)+(a<0?" + "+num(-a):" − "+num(a))+" − 2";
     html="<b>"+I("f")+"("+I("a")+" + 1) = ("+I("a")+" + 1)² − 3("+I("a")+" + 1) = "+I("a")+"² + 2"+I("a")+" + 1 − 3"+I("a")+" − 3 = "+I("a")+"² − "+I("a")+" − 2</b>"+
       "<br>Check with "+I("a")+" = "+num(a)+": "+sub(c)+" = "+work(c)+", and "+I("a")+"² − "+I("a")+" − 2 = "+rhs+" = "+num(a*a-a-2)+" ✓";
     box="f(a + 1) = a² − a − 2;  a = "+num(a)+": f("+num(c)+") = "+num(c*c-3*c);}
   else{inp="a";outp="a² − 3a + 1";l1="f(a) + 1 = a² − 3a + 1";l2="f(a + 1) = a² − a − 2: not the same";
     var fa1=a*a-3*a+1,fc=(a+1)*(a+1)-3*(a+1);
     html="<b>"+I("f")+"("+I("a")+") + 1 = "+I("a")+"² − 3"+I("a")+" + 1</b>: first apply the rule, then add 1."+
       "<br>With "+I("a")+" = "+num(a)+": "+I("f")+"("+num(a)+") + 1 = "+num(a*a-3*a)+" + 1 = "+num(fa1)+", but "+I("f")+"("+num(a+1)+") = "+num(fc)+". So "+I("f")+"("+I("a")+" + 1) is <b class='noc'>not</b> "+I("f")+"("+I("a")+") + 1.";
     box="a = "+num(a)+": f(a) + 1 = "+num(fa1)+", but f(a + 1) = "+num(fc);}
   /* picture: input token -> machine -> output token */
   F.rect(14,48,74,34,"g-rule",17);F.text(51,70,inp,"g-txt");F.text(51,40,"input","g-lbl");
   F.seg(90,65,112,65,"g-line");el("path",{"class":"g-arrow",d:"M112,60 L120,65 L112,70 Z"},F.dyn);
   F.rect(120,40,104,50,"g-machine",8);F.text(172,61,"rule f","g-lbl");F.text(172,79,"f(x) = x² − 3x","g-txt");
   F.seg(226,65,244,65,"g-line");el("path",{"class":"g-arrow",d:"M244,60 L252,65 L244,70 Z"},F.dyn);
   F.rect(254,48,80,34,"g-rule",17);F.text(294,70,outp,"g-readB");F.text(294,40,"output","g-lbl");
   F.text(170,122,l1,"g-read");F.text(170,144,l2,"g-read");
   return {box:box,html:html};}},

 /* Key idea 3: domain and range from a graph */
 domrange:{aria:"graph of f(x) = x squared over 2 minus 1 between two end points, with its domain and range",frame:{xmin:-3.5,xmax:4,ymin:-2,ymax:6,xlab:1,ylab:1},
  sliders:[{id:"p",label:"left end <i>p</i>",min:-3,max:0,step:.5,value:-2,dec:1},{id:"q",label:"right end <i>q</i>",min:.5,max:3.5,step:.5,value:3,dec:1}],
  choice:{id:"e",label:"end dots: left, right (● filled = included, ○ open = excluded)",options:["● ●","● ○","○ ●","○ ○"],value:"● ●"},
  fix:function(P,set){snap(P,set,"p",.5);snap(P,set,"q",.5);},
  tour:function(){return [{to:{p:0,q:.5},ms:900},{to:{p:-2},ms:1600},{to:{q:3},ms:1600},{to:{p:-3},ms:1200},{to:{p:-2},ms:900}];},
  draw:function(F,P){var p=P.p,q=P.q,lin=P.e.charAt(0)==="●",rin=P.e.charAt(2)==="●",f=function(x){return x*x/2-1;};
   var fp=f(p),fq=f(q),mn,mnIn,mnTxt,mx,mxIn,mxTxt,X=I("x");
   function inc(b){return b?"filled dot, so it is included":"open circle, so it is not reached";}
   if(p<0){mn=-1;mnIn=true;mnTxt="Lowest value <b>−1</b> at "+X+" = 0, in the middle of the graph (reached).";}
   else{mn=fp;mnIn=lin;mnTxt="Lowest value <b>−1</b> at the left end "+X+" = 0: "+inc(lin)+".";}
   if(fq>fp+1e-9){mx=fq;mxIn=rin;mxTxt="Highest value <b>"+n3(fq)+"</b> at the right end "+X+" = "+n3(q)+": "+inc(rin)+".";}
   else if(fp>fq+1e-9){mx=fp;mxIn=lin;mxTxt="Highest value <b>"+n3(fp)+"</b> at the left end "+X+" = "+n3(p)+": "+inc(lin)+".";}
   else{mx=fp;mxIn=lin||rin;mxTxt="Highest value <b>"+n3(fp)+"</b> at both ends, "+X+" = "+n3(p)+" and "+X+" = "+n3(q)+": "+(mxIn?"reached at a filled dot, so it is included.":"both are open circles, so it is not reached.");}
   F.path(f,"g-curve",p,q);
   var yb=-1.6,xb=0.15;
   F.line(p,yb,q,yb,"g-barB");F.line(xb,mn,xb,mx,"g-barA");
   if(p<0)F.line(0,-1,xb,-1,"g-dash");
   F.line(mx===fq?q:p,mx,xb,mx,"g-dash");if(mx===fp&&mx===fq)F.line(q,mx,xb,mx,"g-dash");
   F.dot(p,fp,lin?"g-dot":"g-open",4);F.dot(q,fq,rin?"g-dot":"g-open",4);
   F.dot(p,yb,lin?"g-dot2":"g-open",3.4);F.dot(q,yb,rin?"g-dot2":"g-open",3.4);
   F.dot(xb,mn,mnIn?"g-dot":"g-open",3.4);F.dot(xb,mx,mxIn?"g-dot":"g-open",3.4);
   var D=iv(p,q,lin,rin),R=iv(mn,mx,mnIn,mxIn);
   var ends=lin&&rin?"both ends included":!lin&&!rin?"both ends excluded":lin?"left end included, right end excluded":"left end excluded, right end included";
   var html="Domain: "+X+" from "+n3(p)+" to "+n3(q)+", "+ends+": <b>"+D+"</b>.<br>"+mnTxt+"<br>"+mxTxt+"<br>Range: <b>"+R+"</b>.";
   var lo=Math.min(fp,fq);if(p<0&&mx>lo+1e-9)html+=" The end values alone would give "+n3(lo)+" to "+n3(mx)+", but the graph dips to −1 in between.";
   return {box:"domain "+D+"  ·  range "+R,html:html};}},

 /* Key idea 4: testing x-values in a formula */
 domtest:{aria:"number line test of the domain of a formula",frame:{canvas:true,height:190},
  sliders:[{id:"x",label:"test <i>x</i>",min:-5,max:6,step:.5,value:-4,dec:1}],
  choice:{id:"fn",label:"formula",options:["√(x − 1)","1/(x + 2)","√(x + 2)/(x − 3)","1/√(4 − x)"],value:"√(x + 2)/(x − 3)"},
  fix:function(P,set){snap(P,set,"x",.5);},
  tour:function(){return [{to:{x:-5},ms:600},{to:{x:6},ms:6500}];},
  draw:function(F,P){var x=P.x,fn=P.fn,X=I("x");
   var D={
    "√(x − 1)":{brk:[[1,true]],dom:"[1, +∞[",ok:function(t){return t>=1-1e-9;},
      test:function(t){var u=t-1;if(u<-1e-9)return [false,X+" − 1 = "+num(u,1)+" is negative, so √("+X+" − 1) is not defined."];
        if(Math.abs(u)<1e-9)return [true,X+" − 1 = 0 and √0 = 0, so "+I("f")+"(1) = 0. The end point is included (filled dot)."];
        return [true,I("f")+"("+num(t,1)+") = √"+num(u,1)+" "+eqv(Math.sqrt(u))+"."];}},
    "1/(x + 2)":{brk:[[-2,false]],dom:"]"+MINUS+"∞, "+MINUS+"2[ ∪ ]"+MINUS+"2, +∞[",ok:function(t){return Math.abs(t+2)>1e-9;},
      test:function(t){var d=t+2;if(Math.abs(d)<1e-9)return [false,"the denominator is −2 + 2 = 0: you cannot divide by 0 (open circle)."];
        return [true,I("f")+"("+num(t,1)+") = 1/"+br(d)+" "+eqv(1/d)+"."];}},
    "√(x + 2)/(x − 3)":{brk:[[-2,true],[3,false]],dom:"["+MINUS+"2, 3[ ∪ ]3, +∞[",ok:function(t){return t>=-2-1e-9&&Math.abs(t-3)>1e-9;},
      test:function(t){var u=t+2,d=t-3;if(u<-1e-9)return [false,X+" + 2 = "+num(u,1)+" is negative, so √("+X+" + 2) is not defined."];
        if(Math.abs(d)<1e-9)return [false,"the denominator is 3 − 3 = 0: you cannot divide by 0 (open circle)."];
        if(Math.abs(u)<1e-9)return [true,"√0 / (−5) = 0, so "+I("f")+"(−2) = 0. The end point is included (filled dot)."];
        return [true,I("f")+"("+num(t,1)+") = √"+num(u,1)+" / "+br(d)+" "+eqv(Math.sqrt(u)/d)+"."];}},
    "1/√(4 − x)":{brk:[[4,false]],dom:"]"+MINUS+"∞, 4[",ok:function(t){return t<4-1e-9;},
      test:function(t){var u=4-t;if(u<-1e-9)return [false,"4 − "+X+" = "+num(u,1)+" is negative, so √(4 − "+X+") is not defined."];
        if(Math.abs(u)<1e-9)return [false,"4 − "+X+" = 0, so you would need 1/√0 = 1/0: you cannot divide by 0 (open circle). Here the inside must be &gt; 0, not ≥ 0."];
        return [true,I("f")+"("+num(t,1)+") = 1/√"+num(u,1)+" "+eqv(1/Math.sqrt(u))+"."];}}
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
   return {box:done?"f(x) = "+fn+": domain "+D.dom:"green: allowed  ·  orange: not allowed",html:html};}},

 /* Key idea 5: range from a formula */
 rangeform:{aria:"graph of a basic formula with its range on the y-axis",frame:{xmin:-5,xmax:5,ymin:-5,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"h",min:-3,max:3,step:.5,value:1,dec:1},{id:"k",min:-3,max:3,step:.5,value:-2,dec:1}],
  choice:{id:"t",label:"type of formula",options:["(x − h)² + k","−(x − h)² + k","√(x − h) + k","1/(x − h) + k"],value:"(x − h)² + k"},
  fix:function(P,set){snap(P,set,"h",.5);snap(P,set,"k",.5);},
  tour:function(){return [{to:{h:0,k:0}},{to:{h:2},ms:1200},{to:{k:-2},ms:1200},{to:{h:1},ms:900}];},
  draw:function(F,P){var h=P.h,k=P.k,t=P.t,X=I("x"),Y=I("y"),xb=0.2,R,why,f;
   var inner=h===0?X:"("+X+signed(-h)+")",kk=k?signed(k):"",H=num(h,1),K=num(k,1),eq;
   if(t==="(x − h)² + k"){f=function(x){return (x-h)*(x-h)+k;};F.path(f,"g-curve");F.dot(h,k,"g-dot",4);
     eq=inner+"²"+kk;R=iv(k,Infinity,true);F.line(xb,k,xb,5.2,"g-barA");F.dot(xb,k,"g-dot",3.4);
     why="A square is never negative, so the smallest value is "+I("k")+" = "+K+", at "+X+" = "+H+" (the vertex).";}
   else if(t==="−(x − h)² + k"){f=function(x){return -(x-h)*(x-h)+k;};F.path(f,"g-curve");F.dot(h,k,"g-dot",4);
     eq=MINUS+inner+"²"+kk;R=iv(-Infinity,k,false,true);F.line(xb,-5.2,xb,k,"g-barA");F.dot(xb,k,"g-dot",3.4);
     why=MINUS+inner+"² is never positive, so the largest value is "+I("k")+" = "+K+", at "+X+" = "+H+" (the vertex).";}
   else if(t==="√(x − h) + k"){f=function(x){return Math.sqrt(Math.max(0,x-h))+k;};F.path(f,"g-curve",h,5);F.dot(h,k,"g-dot",4);
     eq="√"+inner+kk;R=iv(k,Infinity,true);F.line(xb,k,xb,5.2,"g-barA");F.dot(xb,k,"g-dot",3.4);
     why="A square root is never negative. It is 0 at "+X+" = "+H+", where the domain starts, and then grows without limit. So "+Y+" starts at "+I("k")+" = "+K+"."+(h!==k?" The range starts at "+K+", not at "+H+".":"");}
   else{f=function(x){return 1/(x-h)+k;};F.line(h,-5,h,5,"g-dash");F.line(-5,k,5,k,"g-dash");
     F.path(f,"g-curve",-5,h-0.01);F.path(f,"g-curve",h+0.01,5);
     eq="1/"+inner+kk;R="]"+MINUS+"∞, "+K+"[ ∪ ]"+K+", +∞[";F.line(xb,-5.2,xb,5.2,"g-barA");F.dot(xb,k,"g-open",3.6);
     why="1/"+inner+" is never 0, so "+Y+" is never "+I("k")+" = "+K+". Every other value is reached. ("+X+" = "+H+" is not in the domain.)";}
   return {box:"y = "+plain(eq)+"  ·  range "+R,html:"<b>"+Y+" = "+eq+"</b><br>"+why+"<br>Range: <b>"+R+"</b>."};}},

 /* Key idea 6: a rectangle with perimeter 12 cm */
 rect:{aria:"area of a rectangle with perimeter 12 cm as a function of one side x",frame:{xmin:-1,xmax:7,ymin:-3,ymax:10,xlab:1,ylab:2,yname:"A"},
  sliders:[{id:"x",label:"side <i>x</i> (cm)",min:0,max:6,step:.1,value:2,dec:1}],
  fix:function(P,set){snap(P,set,"x",.1);},
  tour:function(){return [{to:{x:.5},ms:900},{to:{x:5.5},ms:2800},{to:{x:3},ms:1400}];},
  draw:function(F,P){var x=P.x,w=6-x,A=x*w,X=I("x"),Af=function(t){return t*(6-t);};
   F.path(Af,"g-curve2");F.path(Af,"g-curve",0,6);F.dot(0,0,"g-open",4);F.dot(6,0,"g-open",4);
   var xb=0.12;F.line(xb,0,xb,9,"g-barA");F.dot(xb,0,"g-open",3.4);F.dot(xb,9,"g-dot",3.4);
   var html,box,edge=x<1e-9||w<1e-9;
   if(edge){F.dot(x,0,"g-dot2",4);
     html="<b class='noc'>"+X+" = "+num(x,1)+": one side would be 0 cm, so there is no rectangle.</b> The sides "+X+" and 6 − "+X+" must both be positive, so the domain is <b>]0, 6[</b>.";
     box="x = "+num(x,1)+": no rectangle (a side of 0 cm)";}
   else{F.dot(x,A,"g-dot",4);F.line(x,A,xb,A,"g-dash");
     html="Sides "+num(x,1)+" cm and 6 − "+num(x,1)+" = "+num(w,1)+" cm. Area <b>"+I("A")+" = "+num(x,1)+" × "+num(w,1)+" = "+num(A,2)+" cm²</b>.";
     if(Math.abs(x-3)<1e-9)html+="<br><b class='okc'>Largest area: 3 × 3 = 9 cm² (a square).</b>";
     box="x = "+num(x,1)+"  ·  A = "+num(x,1)+" × "+num(w,1)+" = "+num(A,2)+" cm²";
     /* the rectangle itself, to scale, top right */
     var s=8,rx=270,ry=42;el("rect",{"class":"g-fillA",x:rx,y:ry,width:x*s,height:w*s,stroke:"var(--accent)","stroke-width":1.2},F.top);
     el("text",{"class":"g-lbl",x:rx+x*s/2,y:ry-3,"text-anchor":"middle"},F.top,"x");
     el("text",{"class":"g-lbl",x:rx+x*s+3,y:ry+w*s/2+3},F.top,"6 − x");}
   html+="<br>Domain ]0, 6[. Range <b>]0, 9]</b>: 9 is reached (at "+X+" = 3), 0 is not.";
   return {box:box,html:html};}}
};


/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_f1" */
  var mark='[data-s67="s6_m5_f1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
