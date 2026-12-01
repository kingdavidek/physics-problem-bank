/* s7_m5_f4: the graphs of S7_M5_F4, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- F4 helpers ---------- */
function d2(v){return num(v,2);}                    /* a slider value as displayed */
function lin(a,b){ /* "ax + b" as HTML for an exponent */
  var t="";
  if(a!==0){t=(a===1?"":a===-1?MINUS:num(a,1))+I("x");}
  if(b!==0){t+=(t?(b<0?" "+MINUS+" ":" + "):(b<0?MINUS:""))+num(Math.abs(b),1);}
  return t||"0";}
function lnv(v){return Math.abs(v-1)<1e-12?"= 0":"≈ "+fx(Math.log(v),3);}  /* ln of a slider value */
function frac(a,b){return num(a,1)+"/"+num(b,1);}

var EXPLORERS={
 /* Key idea 1: y = e^(ax + b) */
 expgraph:{aria:"interactive graph of y = e to the power a x plus b",frame:{xmin:-3,xmax:3,ymin:-1,ymax:7,xlab:1,ylab:1},
  sliders:[{id:"a",label:"<i>a</i>",min:-2,max:2,step:.5,value:1,dec:1},{id:"b",label:"<i>b</i>",min:-1,max:1.5,step:.5,value:0,dec:1}],
  fix:function(P,set){set("a",Math.min(2,Math.max(-2,snap(P.a,.5))));set("b",Math.min(1.5,Math.max(-1,snap(P.b,.5))));},
  tour:function(){return [{to:{a:1,b:0},ms:400},{to:{b:1}},{to:{b:-1}},{to:{b:0}},{to:{a:0},ms:1600},{to:{a:0},ms:900},{to:{a:-1},ms:1400},{to:{a:-2}},{to:{a:1,b:0}}];},
  draw:function(F,P){var a=P.a,b=P.b,f=function(x){return Math.exp(a*x+b);},y0=Math.exp(b);
   if(!(a===1&&b===0))F.path(Math.exp,"g-ghost");
   F.line(-3,0,3,0,"g-dash");
   F.path(f,"g-curve");F.dot(0,y0,"g-dot",4);
   var ex=lin(a,b),eq=I("y")+" = "+pw("e",ex);
   var yi=b===0?pw("e","0")+" = 1":pw("e",num(b,1))+" ≈ "+fx(y0,2);
   F.label(0,y0,"(0, "+(b===0?"1":fx(y0,2))+")","g-read",6,b>1?14:-6);
   var html="<b>"+eq+"</b>. At "+I("x")+" = 0: "+I("y")+" = "+yi+". This is the "+I("y")+"-intercept.";
   var box,ys=b===0?"1":"≈ "+fx(y0,2);
   if(a===0){html+="<br><b>"+I("a")+" = 0:</b> "+I("y")+" = "+yi+" for every "+I("x")+": a horizontal line, neither increasing nor decreasing.";
     box="a = 0: horizontal line y "+(b===0?"= 1":"≈ "+fx(y0,2));}
   else if(a>0){html+="<br>"+I("a")+" is positive: the function is <b>always increasing</b>. As "+I("x")+" tends to "+MINUS+"∞, "+I("y")+" tends to 0: the "+I("x")+"-axis is a horizontal asymptote <b>on the left</b>.";
     box="y-intercept "+ys+"; increasing; asymptote on the left";}
   else{html+="<br>"+I("a")+" is negative: the function is <b>always decreasing</b>. As "+I("x")+" tends to +∞, "+I("y")+" tends to 0: the "+I("x")+"-axis is a horizontal asymptote <b>on the right</b>.";
     box="y-intercept "+ys+"; decreasing; asymptote on the right";}
   html+="<br>The values are always positive: the graph never touches the "+I("x")+"-axis.";
   if(a!==0&&b!==0)html+=" By the laws of powers, "+pw("e",ex)+" = "+pw("e",num(b,1))+" · "+pw("e",lin(a,0))+": that is why the "+I("y")+"-intercept is "+pw("e",num(b,1))+".";
   if(a!==0&&!(a===1&&b===0))html+=" (Faint curve: "+I("y")+" = "+pw("e",I("x"))+".)";
   return {box:box,html:html};}},

 /* Key idea 2: ln(ab) = ln a + ln b, ln(a/b) = ln a - ln b, and no law for ln(a + b) */
 loglaws:{aria:"interactive graph of y = ln x with the heights ln a and ln b",frame:{xmin:0,xmax:16.5,ymin:-2.5,ymax:3,xstep:1,xlab:2,ystep:.5,ylab:1},
  choice:{id:"m",label:"law",options:["ln(ab)","ln(a/b)","ln(a + b)"],value:"ln(ab)"},
  sliders:[{id:"a",label:"<i>a</i>",min:.5,max:4,step:.5,value:2,dec:1},{id:"b",label:"<i>b</i>",min:.5,max:4,step:.5,value:3,dec:1}],
  fix:function(P,set){set("a",Math.min(4,Math.max(.5,snap(P.a,.5))));set("b",Math.min(4,Math.max(.5,snap(P.b,.5))));},
  tour:function(){return [{to:{a:2,b:3},ms:400},{to:{b:4}},{to:{a:4}},{to:{a:1},ms:1600},{to:{a:1},ms:900},{to:{a:.5}},{to:{a:2,b:3}}];},
  draw:function(F,P){var a=P.a,b=P.b,la=Math.log(a),lb=Math.log(b),as=num(a,1),bs=num(b,1),m=P.m;
   F.path(Math.log,"g-curve",.03,16.5);F.label(16.3,Math.log(16.3),"y = ln x","g-readA",0,-8,"end");
   var dx=(a===b)?.22:0;
   if(a!==1)F.line(a,0,a,la,"g-barA");if(b!==1)F.line(b+dx,0,b+dx,lb,"g-barB");
   F.label(a,la,"ln "+as,"g-readA",-4,la>=0?-6:13,"end");F.label(b+dx,lb,"ln "+bs,"g-readB",5,lb>=0?-6:13);
   var one=(a===1||b===1)?"<br>ln 1 = 0, so there is no bar at "+I("x")+" = 1.":"";
   var head="ln "+as+" "+lnv(a)+" and ln "+bs+" "+lnv(b)+".";
   var X,top,html,box;
   if(m==="ln(ab)"){X=a*b;top=la+lb;var Xs=num(X,2);
     F.line(X-.16,0,X-.16,la,"g-barA");F.line(X+.16,la,X+.16,top,"g-barB");F.dot(X,Math.log(X),"g-dot",4);
     F.label(X,Math.log(X),"x = "+Xs,"g-read",6,top>=0?-8:14);
     html=head+"<br>At "+I("x")+" = "+I("ab")+" = "+as+" × "+bs+" = "+Xs+" the two heights stacked reach ln "+as+" + ln "+bs+" "+(Math.abs(top)<1e-12?"= 0":"≈ "+fx(top,3))+", the height of the graph: ln "+Xs+" "+lnv(X)+".<br><b class='okc'>ln("+I("ab")+") = ln "+I("a")+" + ln "+I("b")+"</b>: ln "+as+" + ln "+bs+" = ln "+Xs+"."+one;
     box="ln "+as+" + ln "+bs+" = ln("+as+" × "+bs+") = ln "+Xs;}
   else if(m==="ln(a/b)"){X=a/b;top=la-lb;
     F.line(X-.16,0,X-.16,la,"g-barA");F.line(X+.16,la,X+.16,top,"g-barB");F.dot(X,Math.log(X),"g-dot",4);
     var qx=isEx(X,3)?"= "+num(X,3):"≈ "+fx(X,2);
     F.label(X,Math.log(X),"x "+qx,"g-read",6,top>=0?-8:14);
     html=head+"<br>At "+I("x")+" = "+I("a")+"/"+I("b")+" = "+frac(a,b)+" "+qx+", take the height ln "+bs+" away from ln "+as+": ln "+as+" "+MINUS+" ln "+bs+" "+(Math.abs(top)<1e-12?"= 0":"≈ "+fx(top,3))+", the height of the graph.<br><b class='okc'>ln("+I("a")+"/"+I("b")+") = ln "+I("a")+" "+MINUS+" ln "+I("b")+"</b>: ln "+as+" "+MINUS+" ln "+bs+" = ln("+frac(a,b)+")."+(a===b?" Here "+I("a")+" = "+I("b")+", so this is ln 1 = 0.":"")+one;
     box="ln "+as+" "+MINUS+" ln "+bs+" = ln("+frac(a,b)+")"+(isEx(X,3)?" = ln "+num(X,3):"");}
   else{X=a+b;top=la+lb;var Ss=num(X,1),ls=Math.log(X);
     F.line(X+.16,0,X+.16,la,"g-barA");F.line(X+.16,la,X+.16,top,"g-barB");F.dot(X,ls,"g-dot",4);
     F.label(X,ls,"ln "+Ss,"g-read",-6,-8,"end");
     var same=Math.abs(a+b-a*b)<1e-9;
     html=head+"<br>ln("+as+" + "+bs+") = ln "+Ss+" ≈ "+fx(ls,3)+" (the dot), and ln "+as+" + ln "+bs+" "+(Math.abs(top)<1e-12?"= 0":"≈ "+fx(top,3))+" (the stacked bars).";
     if(same){html+="<br>Here "+as+" + "+bs+" = "+as+" × "+bs+" = "+Ss+", so the two are equal by chance. Try other values: <b class='noc'>in general there is no law for ln("+I("a")+" + "+I("b")+")</b>."+one;
       box="ln("+as+" + "+bs+") = ln "+Ss+" only because "+as+" + "+bs+" = "+as+" × "+bs;}
     else{html+="<br><b class='noc'>They are not equal: there is no law for ln("+I("a")+" + "+I("b")+").</b> Do not write ln("+I("a")+" + "+I("b")+") = ln "+I("a")+" + ln "+I("b")+"."+one;
       box="ln("+as+" + "+bs+") ≈ "+fx(ls,3)+", but ln "+as+" + ln "+bs+" ≈ "+fx(top,3);}}
   return {box:box,html:html};}},

 /* Key idea 3: ln(x - p) + ln(x + p) = ln c: the domain check */
 logdomain:{aria:"interactive graph of the equation ln(x minus p) plus ln(x plus p) equals ln c",frame:{xmin:-5,xmax:5,ymin:-3,ymax:3,xlab:1,ylab:1},
  choice:{id:"m",label:"equation",options:["after combining","original"],value:"after combining"},
  sliders:[{id:"p",label:"<i>p</i>",min:1,max:3,step:.5,value:2,dec:1},{id:"c",label:"<i>c</i>",min:.5,max:12,step:.5,value:12,dec:1}],
  fix:function(P,set){set("p",Math.min(3,Math.max(1,snap(P.p,.5))));set("c",Math.min(12,Math.max(.5,snap(P.c,.5))));},
  tour:function(){return [{to:{p:2,c:12},ms:400},{to:{c:5}},{to:{c:1}},{to:{p:1}},{to:{p:3},ms:1600},{to:{p:2,c:12}}];},
  draw:function(F,P){var p=P.p,c=P.c,orig=P.m==="original",ps=num(p,1),cs=num(c,1),p2=p*p,p2s=num(p2,2),S=p2+c,Ss=num(S,2),r=Math.sqrt(S);
   var g=function(x){return Math.log(x*x-p2);};
   F.line(p,-3,p,3,"g-dash");F.line(-p,-3,-p,3,"g-dash");
   F.label(p,2.75,"x = "+ps,"g-lbl",3,0);F.label(-p,2.75,"x = "+MINUS+ps,"g-lbl",-3,0,"end");
   F.path(g,"g-curve",p+1e-4,5);F.path(g,orig?"g-ghost":"g-curve",-5,-p-1e-4);
   F.line(-5,Math.log(c),5,Math.log(c),"g-sec");F.label(-4.9,Math.log(c),"y = ln "+cs,"g-readB",0,Math.log(c)>2.4?14:-5);
   var exact=isEx(r,2),rs=exact?num(r,2):fx(r,2),root=exact?rs:"√"+Ss,approx=exact?"":" ≈ ±"+fx(r,2);
   F.dot(r,Math.log(c),"g-dot",4.2);
   if(orig){F.dot(-r,Math.log(c),"g-open",4.2);F.label(-r,Math.log(c),"✗","g-read",0,-9,"middle");}else F.dot(-r,Math.log(c),"g-dot",4.2);
   var eq="ln("+I("x")+" "+MINUS+" "+ps+") + ln("+I("x")+" + "+ps+") = ln "+cs;
   var work="(<i>x</i> "+MINUS+" "+ps+")(<i>x</i> + "+ps+") = <i>x</i>² "+MINUS+" "+p2s+", so <i>x</i>² "+MINUS+" "+p2s+" = "+cs+" and <i>x</i>² = "+Ss+": <b><i>x</i> = ±"+root+approx+"</b>.";
   var pos=exact?rs:root+" ≈ "+fx(r,2),neg=exact?MINUS+rs:MINUS+root+" ≈ "+MINUS+fx(r,2),html,box;
   if(!orig){html="<b>"+eq+"</b><br>After combining: ln(<i>x</i>² "+MINUS+" "+p2s+") = ln "+cs+". "+work+"<br>Both solve the combined equation. Now choose <b>original</b> to check the domain.";
     box="x² − "+p2s+" = "+cs+":  x = ±"+root+approx;}
   else{html="<b>"+eq+"</b><br>"+work+"<br>Domain of the original equation: "+I("x")+" "+MINUS+" "+ps+" &gt; 0 and "+I("x")+" + "+ps+" &gt; 0, so "+I("x")+" &gt; "+ps+". <b class='noc'>Reject "+I("x")+" = "+neg+"</b>: ln of a negative number does not exist. <b class='okc'>The only solution is "+I("x")+" = "+pos+".</b>";
     box="domain x > "+ps+": keep only x "+(exact?"= "+rs:"≈ "+fx(r,2));}
   return {box:box,html:html};}},

 /* Key idea 4: tangent to y = ln x or y = ln(2x - 1), with its slope traced */
 lntangent:{aria:"interactive graph: the tangent to y = ln x or y = ln(2x minus 1) and its slope",frame:{xmin:0,xmax:6,ymin:-2.5,ymax:3.5,xlab:1,ylab:1},
  choice:{id:"f",label:"function",options:["y = ln x","y = ln(2x − 1)"],value:"y = ln x"},
  sliders:[{id:"x",label:"<i>x</i>",min:.2,max:6,step:.05,value:1.5,dec:2}],
  fix:function(P,set){set("x",Math.min(6,Math.max(.2,Math.round(P.x*20)/20)));},
  tour:function(){return [{to:{x:1.5},ms:400},{to:{x:1},ms:1000},{to:{x:1},ms:900},{to:{x:.3},ms:1600},{to:{x:5},ms:2600},{to:{x:1.5}}];},
  draw:function(F,P){var x0=P.x,xs=d2(x0),chain=P.f!=="y = ln x";
   var f=chain?function(x){return Math.log(2*x-1);}:Math.log,s=chain?function(x){return 2/(2*x-1);}:function(x){return 1/x;},lo=chain?.5:0;
   F.path(f,"g-curve",lo+.002,6);F.label(5.9,f(5.9),chain?"y = ln(2x − 1)":"y = ln x","g-readA",0,-8,"end");
   F.path(s,"g-sec",lo+.02,6,null);
   F.label(5.9,s(5.9),chain?"slope 2/(2x − 1)":"slope 1/x","g-readB",0,-6,"end");
   if(chain&&x0<=.5)return {box:"x = "+xs+": not in the domain (2x − 1 must be positive)",
     html:"<b class='noc'>"+I("x")+" = "+xs+" is not in the domain:</b> 2"+I("x")+" "+MINUS+" 1 must be positive, so "+I("x")+" &gt; 0.5. There is no point and no tangent here."};
   var y0=f(x0),m=s(x0);
   F.path(function(x){return y0+m*(x-x0);},"g-tan");F.line(x0,Math.min(y0,m),x0,Math.max(y0,m),"g-cursor");
   F.dot(x0,y0,"g-dot",4);F.dot(x0,m,"g-dot2",3.8);
   var ms=eqs(m,3),off=m>3.5?" (The teal point is above the graph window.)":"",html,box;
   if(!chain){
     var ys=x0===1?"= 0":"≈ "+fx(y0,3);
     html="At "+I("x")+" = "+xs+": ln "+xs+" "+ys+", and the slope of the tangent is 1/"+I("x")+" = 1/"+xs+" <b>"+ms+"</b>."+off;
     if(x0===1)html+="<br><b class='okc'>At (1, 0) the slope is exactly 1: the tangent is "+I("y")+" = "+I("x")+" "+MINUS+" 1.</b>";
     html+="<br>The slope is always positive, because ln "+I("x")+" is always increasing. It gets smaller as "+I("x")+" grows.";
     box="x = "+xs+":  slope of the tangent = 1/"+xs+" "+ms;}
   else{var u=2*x0-1,us=d2(u),ys2=Math.abs(u-1)<1e-12?"= 0":"≈ "+fx(y0,3);
     html="At "+I("x")+" = "+xs+": "+I("y")+" = ln("+us+") "+ys2+". Chain rule: "+I("u")+" = 2"+I("x")+" "+MINUS+" 1, "+I("u")+"′ = 2, so the slope is 2/(2"+I("x")+" "+MINUS+" 1) = 2/"+us+" <b>"+ms+"</b>."+off;
     if(x0===1)html+="<br><b class='okc'>At (1, 0) the slope is 2: the tangent is "+I("y")+" = 2"+I("x")+" "+MINUS+" 2.</b>";
     if(x0===1.5)html+="<br><b class='okc'>Here 2"+I("x")+" "+MINUS+" 1 = 2, so the slope is exactly 1.</b>";
     html+="<br>The slope is positive on the whole domain "+I("x")+" &gt; 0.5.";
     box="x = "+xs+":  slope = 2/(2x − 1) = 2/"+us+" "+ms;}
   return {box:box,html:html};}},

 /* Key idea 5: f(x) = lambda(e^(ax) + e^(-ax)) and the line y = k */
 exppair:{aria:"interactive graph of f(x) = lambda times (e to the a x plus e to the minus a x) and the line y = k",frame:{xmin:-3,xmax:3,ymin:-1,ymax:7,xlab:1,ylab:1},
  choice:{id:"v",label:"view",options:["show both parts","curve only"],value:"show both parts"},
  sliders:[{id:"L",label:"λ",min:.25,max:2,step:.25,value:.5,dec:2},{id:"a",label:"<i>a</i>",min:.5,max:2,step:.5,value:1,dec:1},{id:"k",label:"<i>k</i>",min:0,max:7,step:.25,value:2,dec:2}],
  fix:function(P,set){set("L",Math.min(2,Math.max(.25,snap(P.L,.25))));set("a",Math.min(2,Math.max(.5,snap(P.a,.5))));set("k",Math.min(7,Math.max(0,snap(P.k,.25))));},
  tour:function(){return [{to:{L:.5,a:1,k:2},ms:400},{to:{k:1},ms:1200},{to:{k:1},ms:900},{to:{k:.5}},{to:{k:5},ms:1800},{to:{a:2}},{to:{L:1.5},ms:1600},{to:{L:.5,a:1,k:2}}];},
  draw:function(F,P){var L=P.L,a=P.a,k=P.k,Ls=num(L,2),as=num(a,1),ks=num(k,2),mn=2*L,mns=num(mn,2);
   var f=function(x){return L*(Math.exp(a*x)+Math.exp(-a*x));};
   if(P.v==="show both parts"){F.path(function(x){return L*Math.exp(a*x);},"g-ghost");F.path(function(x){return L*Math.exp(-a*x);},"g-ghost");}
   F.path(f,"g-curve");F.line(-3,k,3,k,"g-sec");F.label(-2.95,k,"y = "+ks,"g-readB",0,k>6.4?14:-5);
   F.dot(0,mn,"g-dot",4);F.label(0,mn,"(0, "+mns+")","g-read",6,13);
   var ax=a===1?I("x"):as+I("x"),fs=I("f")+"("+I("x")+") = "+(L===1?pw("e",ax)+" + "+pw("e",MINUS+ax):Ls+"("+pw("e",ax)+" + "+pw("e",MINUS+ax)+")");
   var head="<b>"+fs+"</b>: "+I("f")+"("+MINUS+I("x")+") = "+I("f")+"("+I("x")+"), so "+I("f")+" is even and the graph is symmetric about the "+I("y")+"-axis. "+I("f")+"′("+I("x")+") = 0 only at "+I("x")+" = 0: the minimum value is "+I("f")+"(0) = 2λ = "+mns+".";
   var html,box;
   if(k<mn-1e-9){html=head+"<br><b class='noc'>"+I("f")+"("+I("x")+") = "+ks+": no solution</b>, because "+ks+" is less than the minimum value "+mns+".";
     box="minimum 2λ = "+mns+"; y = "+ks+": no solution";}
   else if(Math.abs(k-mn)<1e-9){html=head+"<br><b class='okc'>"+I("f")+"("+I("x")+") = "+ks+": one solution, "+I("x")+" = 0</b>: the line touches the graph at its lowest point.";
     box="minimum 2λ = "+mns+"; y = "+ks+": one solution, x = 0";}
   else{var D=Math.sqrt(k*k-4*L*L),X2=(k+D)/(2*L),X1=(k-D)/(2*L),xr=Math.log(X2)/a;
     F.dot(xr,k,"g-dot2",4);F.dot(-xr,k,"g-dot2",4);
     var off=xr>3?" (The two points are outside the graph window.)":"";
     html=head+"<br>"+I("f")+"("+I("x")+") = "+ks+": multiply by "+pw("e",ax)+" and put "+I("X")+" = "+pw("e",ax)+": "+(L===1?"":Ls)+I("X")+"² "+MINUS+" "+(k===1?"":ks)+I("X")+" + "+Ls+" = 0, so "+I("X")+" ≈ "+fx(X2,3)+" or "+I("X")+" ≈ "+fx(X1,3)+". <b>Two solutions: "+I("x")+" ≈ ±"+fx(xr,2)+"</b>, a pair "+I("x")+" and "+MINUS+I("x")+"."+off;
     box="minimum 2λ = "+mns+"; y = "+ks+": x ≈ ±"+fx(xr,2);}
   return {box:box,html:html};}}
};


/* ---------- static figures for problems and solutions ---------- */
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_f4" */
  var mark='[data-s67="s7_m5_f4"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
