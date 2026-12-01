/* s6_m5_f7: the graphs of S6_M5_F7, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- helpers for this lesson (rational functions and inequalities) ---------- */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a||1;}
/* exact fraction p/q of integers, e.g. "−7/2", "3" */
function fr(p,q){if(q<0){p=-p;q=-q;}var g=gcd(p,q);p=p/g;q=q/g;if(p===0)return "0";return q===1?num(p,0):num(p,0)+"/"+q;}
/* "Ax + B" with integer or decimal numbers */
function lin(A,B,dec){dec=dec==null?0:dec;var s="";if(Math.abs(A)>1e-12)s=(A===1?"":A===-1?MINUS:num(A,dec))+I("x");
  if(Math.abs(B)>1e-12)s+=s?(B<0?" "+MINUS+" ":" + ")+num(Math.abs(B),dec):num(B,dec);return s||"0";}
function wrap(s){return /\s/.test(s)?"("+s+")":s;}
function plain(s){return s.replace(/<\/?[a-z]+[^>]*>/g,"");}
function par(v,s){return v<0?"("+s+")":s;}
/* interval from strings: lo/hi null = infinity */
function ivs(lo,hi,loIn,hiIn){return (lo==null?"]"+MINUS+"∞":(loIn?"[":"]")+lo)+", "+(hi==null?"+∞[":hi+(hiIn?"]":"["));}
function sg(v){return v>1e-12?"+":v<-1e-12?MINUS:"0";}
/* draw f on [x0,x1] in green where ok(x) is true, orange where it is false */
function colourCurve(F,f,ok,x0,x1){var n=240,cur=null,segs=[];
  for(var i=0;i<=n;i++){var x=x0+(x1-x0)*i/n,s=ok(x);if(!cur||cur.s!==s){var start=cur?cur.x1:x;cur={s:s,x0:start,x1:x};segs.push(cur);}cur.x1=x;}
  segs.forEach(function(sg_){if(sg_.x1>sg_.x0)F.path(f,sg_.s?"g-up":"g-down",sg_.x0,sg_.x1);});}
function relTest(rel,v){if(Math.abs(v)<1e-9)v=0;return rel==="<"?v<0:rel==="≤"?v<=0:rel===">"?v>0:v>=0;}
function relH(rel){return rel.replace("<","&lt;").replace(">","&gt;");}

/* ---------- the explorers ---------- */
var EXPLORERS={
 rational:{aria:"interactive graph of f(x) = (ax + b)/(cx + d) with its asymptotes and intercepts",frame:{xmin:-6,xmax:6,ymin:-6,ymax:6,xlab:2,ylab:2},
  sliders:[{id:"a",min:-3,max:3,step:1,value:1,dec:0},{id:"b",min:-4,max:4,step:1,value:-1,dec:0},{id:"c",min:1,max:2,step:1,value:1,dec:0},{id:"d",min:-4,max:4,step:1,value:-2,dec:0}],
  fix:function(P,set){["a","b","c","d"].forEach(function(k){set(k,Math.round(P[k]));});},
  tour:function(){return [{to:{a:1,b:-1,c:1,d:-2},ms:600},{to:{d:2},ms:1800},{to:{a:3},ms:1600},{to:{c:2},ms:900},{to:{b:-4},ms:1600},{to:{a:1,b:-1,c:1,d:-2},ms:1800}];},
  draw:function(F,P){var a=P.a,b=P.b,c=P.c,d=P.d,D=a*d-b*c,o=F.o;
   var nm=lin(a,b),dn=lin(c,d),eq=I("f")+"("+I("x")+") = "+wrap(nm)+"/"+(dn===I("x")?dn:"("+dn+")"),xa=-d/c,xaS=fr(-d,c),ya=a/c,yaS=fr(a,c);
   var f=function(x){return (a*x+b)/(c*x+d);};
   if(D===0){
     F.line(o.xmin,ya,xa,ya,"g-curve");F.line(xa,ya,o.xmax,ya,"g-curve");F.dot(xa,ya,"g-open",4);
     var why=(a===0&&b===0)?"The numerator is 0, so ":"The numerator is "+yaS+" times the denominator, so ";
     return {box:plain(eq)+" = "+yaS+" for x ≠ "+xaS,
      html:"<b>"+eq+"</b><br>"+why+I("f")+"("+I("x")+") = "+yaS+" for every "+I("x")+" except "+xaS+".<br>The graph is a horizontal line with a hole at "+I("x")+" = "+xaS+": there are <b>no asymptotes</b>."};}
   F.line(xa,o.ymin,xa,o.ymax,"g-dash");F.line(o.xmin,ya,o.xmax,ya,"g-dash");
   F.path(f,"g-curve",o.xmin,xa-1e-3);F.path(f,"g-curve",xa+1e-3,o.xmax);
   var up=(b*c-a*d)>0; /* right branch above the horizontal asymptote */
   F.label(xa,5.2,"x = "+xaS,"g-readA",up?-5:5,0,up?"end":"start");
   if(up)F.label(-5.9,ya,"y = "+yaS,"g-readA",0,-5,"start");else F.label(5.9,ya,"y = "+yaS,"g-readA",0,-5,"end");
   var lines=["<b>"+eq+"</b>"];
   lines.push("The denominator "+dn+" is 0 at "+I("x")+" = "+xaS+": the domain is every "+I("x")+" except "+xaS+".");
   lines.push("Vertical asymptote <b>"+I("x")+" = "+xaS+"</b>. Horizontal asymptote "+I("y")+" = "+num(a,0)+"/"+c+", so <b>"+I("y")+" = "+yaS+"</b>.");
   var xi,yi;
   if(a!==0){F.dot(-b/a,0,"g-dot2",4);xi="x-intercept: the numerator is 0 at "+I("x")+" = "+fr(-b,a)+", so <b>("+fr(-b,a)+", 0)</b>.";}
   else xi="x-intercept: none, because the numerator "+num(b,0)+" is never 0.";
   if(d!==0){F.dot(0,b/d,"g-dot2",4);yi="y-intercept: "+I("f")+"(0) = "+num(b,0)+"/"+par(d,num(d,0))+" = "+fr(b,d)+", so <b>(0, "+fr(b,d)+")</b>.";}
   else yi="y-intercept: none, because "+I("x")+" = 0 is not in the domain.";
   lines.push(xi+" "+yi);
   return {box:plain(eq).replace("f(x) = ","")+": asymptotes x = "+xaS+", y = "+yaS,html:lines.join("<br>")};}},

 meet:{aria:"interactive graph of the parabola f(x) = x squared - 2x - 1 and the line g(x) = x + p",frame:{xmin:-3,xmax:6,ymin:-3,ymax:10,xlab:1,ylab:2},
  sliders:[{id:"p",min:-5,max:5,step:.25,value:3,dec:2},{id:"x",min:-3,max:6,step:.1,value:2,dec:1}],
  choice:{id:"rel",label:"inequality",options:["f > g","f ≥ g","f < g","f ≤ g"],value:"f > g"},
  fix:function(P,set){set("p",Math.round(P.p*4)/4);set("x",Math.round(P.x*10)/10);},
  tour:function(){return [{to:{x:-3},ms:900},{to:{x:6},ms:4200},{to:{x:1.5},ms:1400},{to:{p:-3.25},ms:1600},{to:{p:-4.5},ms:1200},{to:{p:3,x:2},ms:1600}];},
  draw:function(F,P){var p=P.p,x0=P.x,rel=P.rel.replace("f ","").replace(" g",""),o=F.o;
   var f=function(x){return x*x-2*x-1;},g=function(x){return x+p;};
   F.path(g,"g-curve2");F.path(f,"g-curve");
   F.label(-1.9,f(-1.9),"f","g-readA",8,4,"start");F.label(5.6,g(5.6),"g","g-read",0,14,"end");
   var c0=-1-p,S=solveQ(1,-3,c0),D=S.D,ex=function(v){return Math.abs(v*100-Math.round(v*100))<1e-7;};
   var rs=function(v){return (ex(v)?"":"≈ ")+num(v,2);},f2=function(v){return ex(v)?num(v,2):v.toFixed(2).replace("-",MINUS);};
   S.r.forEach(function(r){F.dot(r,g(r),"g-dot",4);});
   var pts;
   if(D>0)pts="two meeting points, <b>("+f2(S.r[0])+", "+f2(g(S.r[0]))+")</b> and <b>("+f2(S.r[1])+", "+f2(g(S.r[1]))+")</b>"+(ex(S.r[0])?".":", to 2 d.p.");
   else if(D===0)pts="one meeting point, <b>("+num(S.r[0],2)+", "+num(g(S.r[0]),2)+")</b>: the line touches the parabola.";
   else pts="no meeting point: the line is below the parabola everywhere.";
   /* solution set of f(x) - g(x) rel 0, where f - g = (x - r1)(x - r2) opens up */
   var strict=(rel===">"||rel==="<"),pos=(rel===">"||rel==="≥"),ints=[],sol;
   if(D>0){var r1=S.r[0],r2=S.r[1];if(pos){ints=[[-Infinity,r1,false,!strict],[r2,Infinity,!strict,false]];}else ints=[[r1,r2,!strict,!strict]];
     sol=I("x")+" ∈ "+ints.map(function(iv){return ivs(iv[0]===-Infinity?null:f2(iv[0]),iv[1]===Infinity?null:f2(iv[1]),iv[2],iv[3]);}).join(" ∪ ")+(ex(r1)?"":", to 2 d.p.");}
   else if(D===0){var r=S.r[0];
     if(rel===">"){ints=[[-Infinity,r,false,false],[r,Infinity,false,false]];sol="every "+I("x")+" except "+num(r,2);}
     else if(rel==="≥"){ints=[[-Infinity,Infinity,false,false]];sol="every "+I("x");}
     else if(rel==="<"){sol="no "+I("x")+" (no solution)";}
     else {ints=[[r,r,true,true]];sol=I("x")+" = "+num(r,2)+" only";}}
   else {if(pos){ints=[[-Infinity,Infinity,false,false]];sol="every "+I("x");}else sol="no "+I("x")+" (no solution)";}
   ints.forEach(function(iv){var lo=Math.max(iv[0],o.xmin),hi=Math.min(iv[1],o.xmax);if(hi>lo)F.line(lo,0,hi,0,"g-okbar");});
   S.r.forEach(function(r){var inc=ints.some(function(iv){return (r>iv[0]||(r===iv[0]&&iv[2]))&&(r<iv[1]||(r===iv[1]&&iv[3]));});F.dot(r,0,inc?"g-dot":"g-open",4);});
   var dv=Math.round((f(x0)-g(x0))*1e6)/1e6,ok=relTest(rel,dv),where;
   if(dv===0){where="the graphs meet here";F.dot(x0,g(x0),"g-dot2",5);}
   else {where=dv>0?"f is above g":"f is below g";F.line(x0,g(x0),x0,f(x0),ok?"g-up":"g-down");F.dot(x0,f(x0),"g-dot2",3);F.dot(x0,g(x0),"g-dot2",3);}
   var R=I("f")+"("+I("x")+") "+relH(rel)+" "+I("g")+"("+I("x")+")",xs=num(x0,1);
   var cmp=dv>0?" &gt; 0":dv<0?" &lt; 0":"";
   return {box:"x = "+xs+": f − g = "+num(dv,2)+(dv>0?" > 0, f above g":dv<0?" < 0, f below g":", the graphs meet"),
    html:"<b>"+I("f")+"("+I("x")+") = "+quad(1,-2,-1)+"</b> and <b>"+I("g")+"("+I("x")+") = "+lin(1,p,2)+"</b><br>"+
     "They meet where "+quad(1,-3,c0)+" = 0. Δ = 9 "+(c0<0?"+ ":MINUS+" ")+num(Math.abs(4*c0),2)+" = "+num(D,2)+": "+pts+"<br>"+
     "At "+I("x")+" = "+xs+": "+I("f")+" = "+num(f(x0),2)+", "+I("g")+" = "+num(g(x0),2)+", so "+I("f")+" "+MINUS+" "+I("g")+" = "+num(dv,2)+cmp+": "+where+". "+
     "<span class='"+(ok?"okc":"noc")+"'>"+I("x")+" = "+xs+" is "+(ok?"":"not ")+"a solution.</span><br>"+
     "Solution of "+R+": <b>"+sol+"</b>"};}},

 signtab:{aria:"interactive graph for solving (x + p)/(x + q) compared with k using a sign table",frame:{xmin:-8,xmax:8,ymin:-6,ymax:6,xlab:2,ylab:2},
  sliders:[{id:"p",min:-4,max:4,step:1,value:-4,dec:0},{id:"q",min:-4,max:4,step:1,value:1,dec:0},{id:"k",min:-3,max:3,step:1,value:3,dec:0}],
  choice:{id:"rel",label:"inequality",options:["<","≤",">","≥"],value:"≥"},
  fix:function(P,set){["p","q","k"].forEach(function(k){set(k,Math.round(P[k]));});},
  tour:function(){return [{to:{p:-4,q:1,k:3},ms:600},{to:{k:0},ms:2000},{to:{q:-3},ms:1600},{to:{k:1},ms:1200},{to:{p:-4,q:1,k:3},ms:1800}];},
  draw:function(F,P){var p=P.p,q=P.q,k=P.k,rel=P.rel,o=F.o,strict=(rel==="<"||rel===">");
   var top=lin(1,p),bot=lin(1,q),eq=wrap(top)+"/"+wrap(bot)+" "+relH(rel)+" "+num(k,0);
   var A=1-k,B=p-k*q,w=-q,wS=num(w,0),R=function(x){return (A*x+B)/(x+q);};
   var step1=wrap(top)+"/"+wrap(bot)+(k===0?"":" "+(k>0?MINUS:"+")+" "+num(Math.abs(k),0))+" "+relH(rel)+" 0";
   var lines=["<b>Solve "+eq+"</b>","Step 1: "+step1+"."],sol,ints=[],zv=null,zS=null;
   var mq=B-A*q;F.line(w,o.ymin,w,o.ymax,"g-dash");F.label(w,mq<0?-5.2:5.2,"x = "+wS,"g-readA",-5,0,"end");
   if(p===q){
     var v=A,ok=relTest(rel,v);
     F.line(o.xmin,v,w,v,ok?"g-up":"g-down");F.line(w,v,o.xmax,v,ok?"g-up":"g-down");F.dot(w,v,"g-open",4);
     lines.push("Step 2: the numerator and the denominator are the same, so the fraction is 1 for every "+I("x")+" except "+wS+". The left side is 1 "+MINUS+" "+par(k,num(k,0))+" = "+num(v,0)+".");
     if(ok){ints=[[-Infinity,w,false,false],[w,Infinity,false,false]];sol="every "+I("x")+" except "+wS;}else sol="no "+I("x")+" (no solution)";
     lines.push(num(v,0)+" "+relH(rel)+" 0 is "+(ok?"true":"false")+".");
   } else {
     var kb=q===0?I("x"):"("+bot+")",mid=k===0?"":" "+(k>0?MINUS:"+")+" "+(Math.abs(k)===1?(q===0?I("x"):"("+bot+")"):num(Math.abs(k),0)+kb);
     lines.push("Step 2: ("+top+mid+")/"+wrap(bot)+" = <b>"+wrap(lin(A,B))+"/"+wrap(bot)+" "+relH(rel)+" 0</b>.");
     var pts=[{v:w,s:wS,den:true}];
     if(A!==0){zv=-B/A;zS=fr(-B,A);pts.push({v:zv,s:zS,den:false});
       lines.push("Step 3: the numerator is 0 at "+I("x")+" = "+zS+(/\//.test(zS)?" "+(ex2(zv)?"= ":"≈ ")+num(zv,2):"")+", the denominator at "+I("x")+" = "+wS+".");}
     else lines.push("Step 3: the numerator "+num(B,0)+" is never 0; the denominator is 0 at "+I("x")+" = "+wS+".");
     pts.sort(function(u,v2){return u.v-v2.v;});
     var cuts=pts.map(function(t){return t.v;}),tests=[];
     tests.push(cuts[0]-1);if(cuts.length>1)tests.push((cuts[0]+cuts[1])/2);tests.push(cuts[cuts.length-1]+1);
     var Nf=function(x){return A*x+B;},Df=function(x){return x+q;};
     /* sign table */
     var hx="<tr><th>"+I("x")+"</th>",hn="<tr><th>"+lin(A,B)+"</th>",hd="<tr><th>"+bot+"</th>",hq="<tr><th>fraction</th>";
     for(var i=0;i<tests.length;i++){
       hx+="<td></td>";hn+="<td>"+sg(Nf(tests[i]))+"</td>";hd+="<td>"+sg(Df(tests[i]))+"</td>";hq+="<td>"+sg(R(tests[i]))+"</td>";
       if(i<pts.length){var t=pts[i];hx+="<td>"+t.s+"</td>";
         if(t.den){hn+="<td>"+sg(Nf(t.v))+"</td>";hd+="<td>0</td>";hq+="<td>‖</td>";}
         else {hn+="<td>0</td>";hd+="<td>"+sg(Df(t.v))+"</td>";hq+="<td>0</td>";}}}
     lines.push("<table class='data mini'>"+hx+"</tr>"+hn+"</tr>"+hd+"</tr>"+hq+"</tr></table>");
     /* intervals with the right sign */
     var want=(rel==="<"||rel==="≤")?-1:1,bounds=[null].concat(pts).concat([null]),parts=[];
     for(i=0;i<tests.length;i++){var s=R(tests[i])>0?1:-1;if(s!==want)continue;
       var lo=bounds[i],hi=bounds[i+1];
       var loIn=!!(lo&&!lo.den&&!strict),hiIn=!!(hi&&!hi.den&&!strict);
       ints.push([lo?lo.v:-Infinity,hi?hi.v:Infinity,loIn,hiIn]);parts.push(ivs(lo?lo.s:null,hi?hi.s:null,loIn,hiIn));}
     /* a lone zero of the numerator for <= or >= when neither side has the sign */
     if(zv!==null&&!strict&&!ints.some(function(iv){return (iv[0]===zv&&iv[2])||(iv[1]===zv&&iv[3]);})){ints.push([zv,zv,true,true]);parts.push("{"+zS+"}");}
     sol=parts.length?I("x")+" ∈ "+parts.join(" ∪ "):"no "+I("x")+" (no solution)";
     var notes=[];if(zv!==null)notes.push(I("x")+" = "+zS+(strict?" is not included (the fraction is 0 there, and the sign is strict)":" is included (the fraction is 0 there)"));
     notes.push(I("x")+" = "+wS+" is never included (the denominator is 0)");
     lines.push("Step 4: "+notes.join("; ")+".");
     F.line(o.xmin,A,o.xmax,A,"g-dash");
     colourCurve(F,R,function(x){return relTest(rel,R(x));},o.xmin,w-1e-3);colourCurve(F,R,function(x){return relTest(rel,R(x));},w+1e-3,o.xmax);
   }
   ints.forEach(function(iv){var lo=Math.max(iv[0],o.xmin),hi=Math.min(iv[1],o.xmax);if(hi>lo)F.line(lo,0,hi,0,"g-okbar");});
   if(zv!==null)F.dot(zv,0,strict?"g-open":"g-dot",4);
   F.dot(w,0,"g-open",4);
   var off=[];if(zv!==null&&(zv<o.xmin||zv>o.xmax))off.push(I("x")+" = "+zS);
   lines.push("Solution: <b>"+sol+"</b>"+(off.length?" ("+off.join(", ")+" is off the graph)":""));
   return {box:plain(eq).replace("&lt;","<").replace("&gt;",">")+":  "+plain(sol),html:lines.join("<br>")};}},

 vary:{aria:"interactive graph of a quadratic, a hyperbola or a square root function, with its table of variations",frame:{xmin:-4,xmax:6,ymin:-4,ymax:6,xlab:1,ylab:1},
  sliders:[{id:"h",min:-2,max:3,step:1,value:1,dec:0},{id:"k",min:-2,max:4,step:1,value:-1,dec:0},{id:"a",label:"<i>a</i> or <i>m</i>",min:-2,max:2,step:1,value:2,dec:0}],
  choice:{id:"type",label:"type of function",options:["a(x − h)² + k","m/(x − h) + k","a√(x − h) + k"],value:"a(x − h)² + k"},
  fix:function(P,set){["h","k","a"].forEach(function(k){set(k,Math.round(P[k]));});},
  tour:function(){return [{to:{h:1,k:-1,a:2},ms:600},{to:{a:-2},ms:2200},{to:{h:-1},ms:1200},{to:{k:3},ms:1200},{to:{h:1,k:-1,a:2},ms:1800}];},
  draw:function(F,P){var hh=P.h,k=P.k,a=P.a,t=P.type,o=F.o,hS=num(hh,0),kS=num(k,0),tail=k?(k>0?" + ":" "+MINUS+" ")+num(Math.abs(k),0):"";
   var br=hh===0?I("x"):"("+lin(1,-hh)+")",co=a===1?"":a===-1?MINUS:num(a,0),eq,f,tb,txt,dom;
   var T=function(xr,fr_){return "<table class='data mini'><tr><th>"+I("x")+"</th>"+xr.map(function(c){return "<td>"+c+"</td>";}).join("")+"</tr><tr><th>"+I("f")+"</th>"+fr_.map(function(c){return "<td>"+c+"</td>";}).join("")+"</tr></table>";};
   var mi=MINUS+"∞",pi="+∞";
   if(t.charAt(0)==="a"&&t.indexOf("√")<0){ /* quadratic */
     eq=I("f")+"("+I("x")+") = "+(a===0?"":co+br+"²")+(a===0?kS:tail);f=function(x){return a*(x-hh)*(x-hh)+k;};dom="every "+I("x");
     if(a===0){F.path(f,"g-flat");txt=I("a")+" = 0: "+I("f")+"("+I("x")+") = "+kS+" is constant, so it neither increases nor decreases.";tb=T([mi,"",pi],["",kS,""]);}
     else {F.path(f,a>0?"g-down":"g-up",o.xmin,hh);F.path(f,a>0?"g-up":"g-down",hh,o.xmax);F.dot(hh,k,"g-dot",4);
       if(a>0){txt=I("a")+" = "+num(a,0)+" &gt; 0: "+I("f")+" decreases on "+ivs(null,hS,false,true)+", has its <b>minimum "+kS+"</b> at "+I("x")+" = "+hS+", then increases on "+ivs(hS,null,true,false)+".";tb=T([mi,"",hS,"",pi],["","↘",kS,"↗",""]);}
       else {txt=I("a")+" = "+num(a,0)+" &lt; 0: "+I("f")+" increases on "+ivs(null,hS,false,true)+", has its <b>maximum "+kS+"</b> at "+I("x")+" = "+hS+", then decreases on "+ivs(hS,null,true,false)+".";tb=T([mi,"",hS,"",pi],["","↗",kS,"↘",""]);}}
   } else if(t.charAt(0)==="m"){ /* hyperbola */
     eq=I("f")+"("+I("x")+") = "+(a===0?"0/"+br+tail:(a<0?MINUS:"")+num(Math.abs(a),0)+"/"+br+tail);f=function(x){return a/(x-hh)+k;};dom="every "+I("x")+" except "+hS;
     F.line(hh,o.ymin,hh,o.ymax,"g-dash");
     if(a===0){F.line(o.xmin,k,hh,k,"g-flat");F.line(hh,k,o.xmax,k,"g-flat");F.dot(hh,k,"g-open",4);txt=I("m")+" = 0: "+I("f")+"("+I("x")+") = "+kS+" for every "+I("x")+" except "+hS+". It is constant, so it neither increases nor decreases.";tb=T([mi,"",hS,"",pi],["",kS,"‖",kS,""]);}
     else {F.line(o.xmin,k,o.xmax,k,"g-dash");var cl=a>0?"g-down":"g-up";F.path(f,cl,o.xmin,hh-1e-3);F.path(f,cl,hh+1e-3,o.xmax);
       var ar=a>0?"↘":"↗",vb=a>0?"decreases":"increases";
       txt=I("m")+" = "+num(a,0)+(a>0?" &gt; 0":" &lt; 0")+": "+I("f")+" "+vb+" on "+ivs(null,hS,false,false)+" and "+vb+" on "+ivs(hS,null,false,false)+", each branch separately. It is not defined at "+I("x")+" = "+hS+" (vertical asymptote): ‖.";
       tb=T([mi,"",hS,"",pi],["",ar,"‖",ar,""]);}
   } else { /* square root */
     eq=I("f")+"("+I("x")+") = "+(a===0?kS:co+"√"+(hh===0?I("x"):"("+lin(1,-hh)+")")+tail);f=function(x){return a*Math.sqrt(Math.max(0,x-hh))+k;};dom=I("x")+" ≥ "+hS+", that is "+ivs(hS,null,true,false);
     if(a===0){F.path(f,"g-flat",hh,o.xmax);F.dot(hh,k,"g-dot",4);txt=I("a")+" = 0: "+I("f")+"("+I("x")+") = "+kS+" for every "+I("x")+" ≥ "+hS+". It is constant, so it neither increases nor decreases.";tb=T([hS,"",pi],[kS,"",""]);}
     else {F.path(f,a>0?"g-up":"g-down",hh,o.xmax);F.dot(hh,k,"g-dot",4);
       txt=I("a")+" = "+num(a,0)+(a>0?" &gt; 0: "+I("f")+" starts at "+I("f")+"("+hS+") = "+kS+" and increases on ":" &lt; 0: "+I("f")+" starts at "+I("f")+"("+hS+") = "+kS+" and decreases on ")+ivs(hS,null,true,false)+".";
       tb=T([hS,"",pi],[kS,a>0?"↗":"↘",""]);}
   }
   return {box:plain(eq),html:"<b>"+eq+"</b>, domain: "+dom+".<br>"+txt+tb};}}
};
function ex2(v){return Math.abs(v*100-Math.round(v*100))<1e-7;}

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_f7" */
  var mark='[data-s67="s6_m5_f7"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
