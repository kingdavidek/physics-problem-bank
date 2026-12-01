/* s7_m5_i4: the graphs of S7_M5_I4, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- helpers ---------- */
function grp(s){return s.replace(/^(−?)(\d+)/,function(m,sg,d){return d.length>4?sg+d.replace(/\B(?=(\d{3})+(?!\d))/g," "):m;});}
function nm(v,d){return grp(num(v,d));}
function isEx(v,d){var p=Math.pow(10,d);return Math.abs(v*p-Math.round(v*p))<1e-7;}
function fx(v,d){return grp(v.toFixed(d).replace("-",MINUS));}
function eqs(v,d){return isEx(v,d)?"= "+nm(v,d):"≈ "+fx(v,d);}
function snap(v,st){return Math.round(v/st)*st;}
function r1(v){return Math.round(v*10)/10;}
var SUP={"0":"⁰","1":"¹","2":"²","3":"³","4":"⁴","5":"⁵","6":"⁶","7":"⁷","8":"⁸","9":"⁹","−":"⁻",".":"·"};
function sup(s){return String(s).split("").map(function(c){return SUP[c]||c;}).join("");}
function pw(base,ex){return base+"<sup>"+ex+"</sup>";}
var EE=Math.E;

/* ---------- the explorers ---------- */
/* ---------- I4 helpers ---------- */
function shade(F,f,x0,x1,cls){var d="M"+F.sx(x0).toFixed(1)+","+F.sy(0).toFixed(1);for(var i=0;i<=120;i++){var x=x0+(x1-x0)*i/120;d+=" L"+F.sx(x).toFixed(1)+","+F.sy(f(x)).toFixed(1);}d+=" L"+F.sx(x1).toFixed(1)+","+F.sy(0).toFixed(1)+" Z";return el("path",{"class":cls,d:d},F.dyn);}
function itg(lo,hi){return "∫<sub>"+lo+"</sub><sup>"+hi+"</sup> ";}
function d1(v){return num(v,1);}
function eqv(v,d){var dd=d;while(dd<6&&v!==0&&Math.abs(v)<Math.pow(10,1-dd))dd++;return eqs(v,dd);} /* at least two significant figures */
var IMP={
 "y = 1/x²":{lo:1,f:function(x){return 1/(x*x);},G:function(b){return 1-1/b;},from:.85,lbl:"y = 1/x²",
  name:"1/"+I("x")+"²",prim:"[−1/"+I("x")+"]",gen:"1 − 1/"+I("b"),at:function(bs){return "1 − 1/"+bs;},lim:1,
  tend:"As "+I("b")+" tends to +∞, 1/"+I("b")+" tends to 0, so the area tends to 1."},
 "y = 1/x":{lo:1,f:function(x){return 1/x;},G:function(b){return Math.log(b);},from:.8,lbl:"y = 1/x",
  name:"1/"+I("x"),prim:"[ln "+I("x")+"]",gen:"ln "+I("b"),at:function(bs){return "ln "+bs;},lim:null,
  tend:"As "+I("b")+" tends to +∞, ln "+I("b")+" tends to +∞: the area keeps growing."},
 "y = e^(−x/4)":{lo:0,f:function(x){return Math.exp(-x/4);},G:function(b){return 4-4*Math.exp(-b/4);},from:0,lbl:"y = e^(−x/4)",
  name:"e<sup>−"+I("x")+"/4</sup>",prim:"[−4e<sup>−"+I("x")+"/4</sup>]",gen:"4 − 4e<sup>−"+I("b")+"/4</sup>",
  at:function(bs,b){return b===0?"4 − 4e<sup>0</sup>":"4 − 4e<sup>"+MINUS+num(b/4,3)+"</sup>";},lim:4,
  tend:"As "+I("b")+" tends to +∞, e<sup>−"+I("b")+"/4</sup> tends to 0, so the area tends to 4."}
};
var VOLS={
 "y = √x":{f:function(x){return Math.sqrt(Math.max(0,x));},name:I("y")+" = √"+I("x"),sq:"(√"+I("x")+")² = "+I("x"),
  prim:"["+I("x")+"²/2]",k:function(b){return b*b/2;},kstr:function(bs){return bs+"²/2";},check:null},
 "y = x/2":{f:function(x){return x/2;},name:I("y")+" = "+I("x")+"/2",sq:"("+I("x")+"/2)² = "+I("x")+"²/4",
  prim:"["+I("x")+"³/12]",k:function(b){return b*b*b/12;},kstr:function(bs){return bs+"³/12";},
  check:function(b){var r=b/2;return "The solid is a cone with radius "+I("r")+" = "+num(r,2)+" and height "+I("h")+" = "+d1(b)+". Check: ⅓π"+I("r")+"²"+I("h")+" = ⅓π × "+num(r,2)+"² × "+d1(b)+" "+eqv(Math.PI*r*r*b/3,2)+" ✓";}},
 "y = 2":{f:function(){return 2;},name:I("y")+" = 2",sq:"2² = 4",
  prim:"[4"+I("x")+"]",k:function(b){return 4*b;},kstr:function(bs){return "4 × "+bs;},
  check:function(b){return "The solid is a cylinder with radius 2 and length "+d1(b)+". Check: π × 2² × "+d1(b)+" "+eqv(4*Math.PI*b,2)+" ✓";}}
};

var EXPLORERS={
 /* Key idea 1: the area from the lower end to b, as b grows */
 improper:{aria:"interactive graph: the area under a curve from its lower end to b, and what happens as b tends to plus infinity",
  frame:{xmin:0,xmax:20,ymin:0,ymax:1.25,xstep:1,xlab:5,ystep:.25,ylab:.5},
  choice:{id:"f",label:"function",options:["y = 1/x²","y = 1/x","y = e^(−x/4)"],value:"y = 1/x²"},
  sliders:[{id:"b",label:"upper end <i>b</i>",min:0,max:20,step:.5,value:4,dec:1}],
  fix:function(P,set){var lo=IMP[P.f].lo;set("b",Math.min(20,Math.max(lo,snap(P.b,.5))));},
  tour:function(P){var lo=IMP[P.f].lo;return [{to:{b:lo},ms:500},{to:{b:20},ms:5200},{to:{b:4},ms:1400}];},
  draw:function(F,P){var M=IMP[P.f],b=P.b,lo=M.lo,f=M.f,bs=d1(b),G=M.G(b);
   if(b>lo)shade(F,f,lo,b,"g-shadeA");
   F.path(f,"g-curve",M.from,20);F.label(19.8,f(19.8)+.12,M.lbl,"g-readA",0,0,"end");
   F.line(b,0,b,f(b),"g-cursor");F.dot(b,f(b),"g-dot",4);
   if(lo===1)F.label(1,0,"1","g-lbl",0,12,"middle");
   var head="<b>"+itg(lo,I("b"))+M.name+" "+I("dx")+" = "+M.prim+"<sub>"+lo+"</sub><sup>"+I("b")+"</sup> = "+M.gen+"</b>";
   var end=M.lim===null?"<br><b class='noc'>The integral diverges</b>: it has no finite value, even though 1/"+I("x")+" tends to 0."
     :"<br><b class='okc'>The integral converges, and its value is "+M.lim+"</b>: "+itg(lo,"+∞")+M.name+" "+I("dx")+" = "+M.lim+".";
   if(b===lo)return {box:"b = "+bs+": both ends are equal, so the area is 0",
     html:head+"<br>At "+I("b")+" = "+bs+" the two ends are equal, so the area is 0. Move "+I("b")+" to the right.<br>"+M.tend+end};
   var v=eqs(G,3);
   var html=head+"<br>At "+I("b")+" = "+bs+": "+M.at(bs,b)+" "+v+". This is the shaded area.<br>"+M.tend+end;
   var box="area from "+lo+" to "+bs+" "+v+(M.lim===null?"; it keeps growing":"; it tends to "+M.lim);
   return {box:box,html:html};}},

 /* Key idea 2: volume of the solid made by turning the region from 0 to b about the x-axis */
 volume:{aria:"interactive side view of the solid made by turning the region under a curve from 0 to b about the x-axis",
  frame:{xmin:0,xmax:4.5,ymin:-2.5,ymax:2.5,xstep:.5,xlab:1,ystep:.5,ylab:1},
  choice:{id:"f",label:"curve",options:["y = √x","y = x/2","y = 2"],value:"y = √x"},
  sliders:[{id:"b",label:"end <i>b</i>",min:0,max:4,step:.1,value:3,dec:1}],
  fix:function(P,set){set("b",Math.min(4,Math.max(0,Math.round(P.b*10)/10)));},
  tour:function(){return [{to:{b:0},ms:500},{to:{b:4},ms:4200},{to:{b:3},ms:1200}];},
  draw:function(F,P){var M=VOLS[P.f],b=P.b,f=M.f,bs=d1(b);
   if(b>0){var d="M"+F.sx(0).toFixed(1)+","+F.sy(f(0)).toFixed(1),i,x;for(i=1;i<=100;i++){x=b*i/100;d+=" L"+F.sx(x).toFixed(1)+","+F.sy(f(x)).toFixed(1);}
     for(i=100;i>=0;i--){x=b*i/100;d+=" L"+F.sx(x).toFixed(1)+","+F.sy(-f(x)).toFixed(1);}el("path",{"class":"g-shadeA",d:d+" Z"},F.dyn);
     [0,b].forEach(function(xx){var ry=F.sy(0)-F.sy(f(xx));if(ry>.5)el("ellipse",{"class":"g-shadeB",cx:F.sx(xx),cy:F.sy(0),rx:Math.max(2,ry*.28),ry:ry},F.dyn);});}
   F.path(f,"g-curve",0,4.5);F.path(function(x){return -f(x);},"g-curve2",0,4.5);
   F.dot(b,0,"g-dot2",3.4);F.label(b,0,"b","g-readB",4,12);
   if(b===0)return {box:"b = 0: no solid yet, V = 0",html:"<b>"+M.name+"</b>, turned about the "+I("x")+"-axis from "+I("x")+" = 0 to "+I("x")+" = "+I("b")+".<br>"+I("b")+" = 0: the region has no width, so there is no solid yet: "+I("V")+" = 0. Move "+I("b")+" to the right."};
   var k=M.k(b),V=Math.PI*k,ks=isEx(k,3)?nm(k,3):null;
   var vstr=ks!==null?ks+"π "+eqv(V,2):"π × "+M.kstr(bs)+" "+eqv(V,2);
   var html="<b>"+M.name+"</b>, turned about the "+I("x")+"-axis from "+I("x")+" = 0 to "+I("x")+" = "+bs+".<br>"+
    "Step 1: square "+I("f")+"("+I("x")+"): "+M.sq+".<br>"+
    "Step 2: "+itg(0,bs)+M.sq.split(" = ")[1]+" "+I("dx")+" = "+M.prim+"<sub>0</sub><sup>"+bs+"</sup> = "+M.kstr(bs)+" "+eqv(k,3)+".<br>"+
    "Step 3: multiply by π: <b>"+I("V")+" = "+vstr+"</b> cubic units.";
   if(M.check)html+="<br>"+M.check(b);
   return {box:"V from 0 to "+bs+" = "+vstr,html:html};}}
};


/* ---------- static figures for problems and solutions ---------- */
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_i4" */
  var mark='[data-s67="s7_m5_i4"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
