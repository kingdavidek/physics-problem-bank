/* s6_m3_f6: the graphs of S6_M3_F6, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* helpers for this lesson */
function cx(m,d,v){v=v||I("x");var r=+num(m,d).replace(MINUS,"-");if(r===1)return v;if(r===-1)return MINUS+v;return num(m,d)+v;}
function lin(m,p,d,plain){ /* "y = mx + p", no "+ 0", no "1x" */
  var mr=+num(m,d).replace(MINUS,"-"),pr=+num(p,d).replace(MINUS,"-"),s;
  if(mr===0)s=num(pr,d);else{s=cx(mr,d);if(pr!==0)s+=(pr<0?" "+MINUS+" ":" + ")+num(Math.abs(pr),d);}
  s=I("y")+" = "+s;return plain?s.replace(/<\/?i>/g,""):s;}
function pt(x,y,d){return "("+num(x,d)+", "+num(y,d)+")";}
function near(a,b){return Math.abs(a-b)<1e-9;}
function plain(s){return s.replace(/<[^>]+>/g,"");}
var TF=function(x){return .5*x*x*x-2*x+1;},TFP=function(x){return 1.5*x*x-2;};
var CUBIC=function(x){return -x*x*x+3*x+1;};
var SIGNF={
 "−x³ + 3x + 1":{f:CUBIC,fp:function(x){return -3*x*x+3;},fpT:MINUS+"3"+I("x")+"² + 3",calc:function(q){return MINUS+"3·"+q+" + 3";},st:[-1,1]},
 "x³ − 3x":{f:function(x){return x*x*x-3*x;},fp:function(x){return 3*x*x-3;},fpT:"3"+I("x")+"² "+MINUS+" 3",calc:function(q){return "3·"+q+" "+MINUS+" 3";},st:[-1,1]},
 "x³/3 + x":{f:function(x){return x*x*x/3+x;},fp:function(x){return x*x+1;},fpT:I("x")+"² + 1",calc:function(q){return q+" + 1";},st:[]},
 "x³":{f:function(x){return x*x*x;},fp:function(x){return 3*x*x;},fpT:"3"+I("x")+"²",calc:function(q){return "3·"+q;},st:[0],lim:1.7}
};
function natureOf(fp,s){var l=fp(s-.5),r=fp(s+.5);if(l>0&&r<0)return "local maximum";if(l<0&&r>0)return "local minimum";return "neither";}
var HILL=function(x){return x*x*(90-x)/10000;},HILLP=function(x){return (180*x-3*x*x)/10000;};

var EXPLORERS={
 tangentEq:{aria:"interactive graph of a tangent to y = one half x cubed minus 2x plus 1",
  frame:{xmin:-2.5,xmax:2.5,ymin:-3,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"a",min:-2,max:2,step:.1,value:1,dec:1},{id:"m",label:"slope <i>m</i>",min:-3,max:4,step:.5,value:1,dec:1}],
  choice:{id:"mode",label:"which tangent",options:["tangent at x = a","tangent with slope m"],value:"tangent at x = a"},
  fix:function(P,set){set("a",Math.round(P.a*10)/10);set("m",Math.round(P.m*2)/2);},
  tour:function(){return [{to:{a:1},ms:600},{to:{a:-2},ms:3000},{to:{a:0},ms:2000},{to:{a:2},ms:2400},{to:{a:1},ms:1400}];},
  draw:function(F,P){
   F.path(TF,"g-curve");F.label(-2.45,4.5,"y = ½x³ − 2x + 1","g-lbl",0,0);
   if(P.mode==="tangent at x = a"){
    var a=P.a,fa=TF(a),m=TFP(a),p=1-a*a*a; /* p = f(a) - a f'(a) = 1 - a³, exact on the 0.1 grid */
    F.path(function(x){return m*(x-a)+fa;},"g-tan");F.dot(a,fa,"g-dot2",4.4);
    var A=num(a,1);
    var s4=function(k){return (k<0?" "+MINUS+" ":" + ")+num(Math.abs(k),4);};
    var full=cx(m,4,"("+I("x")+s4(-a)+")")+(near(fa,0)?"":s4(fa));
    var html="<b>"+I("a")+" = "+A+"</b><br>Step 1: point of contact ("+A+", "+I("f")+"("+A+")) = <b>"+pt(a,fa,4)+"</b>.<br>"+
     "Step 2: slope "+I("f")+"′("+A+") = 1.5·"+num(a*a,2)+" "+MINUS+" 2 = <b>"+num(m,4)+"</b>.<br>"+
     "Step 3: "+(near(a,0)?"<b>"+lin(m,p,4)+"</b>.":I("y")+" = "+full+", so <b>"+lin(m,p,4)+"</b>.");
    return {box:"tangent at a = "+A+":  "+lin(m,p,4,true),html:html};}
   var mm=P.m,M=num(mm,1);
   if(mm<-2-1e-9){F.label(0,-2.4,"no point has slope "+M,"g-readW",0,0,"middle");
    return {box:"slope "+M+": no tangent, because f′(x) ≥ −2",html:"<b>Slope "+I("m")+" = "+M+"</b><br>"+I("f")+"′("+I("x")+") = 1.5"+I("x")+"² "+MINUS+" 2 is never less than "+MINUS+"2, so <b>no point</b> of the graph has slope "+M+"."};}
   var j=Math.round(2*(mm+2)),x2=j/3,r=Math.sqrt(x2),exact=near(r*10,Math.round(r*10));
   var x2t=(j%3===0)?num(x2,0):j+"/3";
   var xs=near(r,0)?[0]:[-r,r],lines=[];
   xs.forEach(function(x){var y=TF(x),p=1-x*x*x;F.path(function(t){return mm*(t-x)+y;},"g-tan");F.dot(x,y,"g-dot2",4.4);
     lines.push(exact?lin(mm,p,4):lin(mm,p,2).replace(" = "," ≈ "));});
   var head="<b>Slope "+I("m")+" = "+M+"</b><br>"+I("f")+"′("+I("x")+") = 1.5"+I("x")+"² "+MINUS+" 2 = "+M+" gives "+I("x")+"² = "+x2t;
   var html,box;
   if(xs.length===1){html=head+", so "+I("x")+" = 0. One point, (0, 1).<br>Tangent: <b>"+lines[0]+"</b>.";box="slope "+M+": one point, x = 0:  "+plain(lines[0]);}
   else{var xt=exact?"±"+num(r,1):"±√"+(j%3===0?x2t:"("+x2t+")")+" ≈ ±"+num(r,2);
    html=head+", so "+I("x")+" = "+xt+".<br>Two points: "+(exact?pt(-r,TF(-r),4)+" and "+pt(r,TF(r),4):"("+MINUS+num(r,2)+", "+num(TF(-r),2)+") and ("+num(r,2)+", "+num(TF(r),2)+") (rounded)")+".<br>Tangents: <b>"+lines[0]+"</b> and <b>"+lines[1]+"</b>."+
     (near(mm,0)?"<br>Slope 0: these are the <b>horizontal tangents</b>, at the stationary points.":"");
    box="slope "+M+": two points, x "+(exact?"= ±"+num(r,1):"≈ ±"+num(r,2));}
   return {box:box,html:html};}},

 signTable:{aria:"interactive graph of a function coloured by the sign of its derivative, with its table of variations",
  frame:{xmin:-2.2,xmax:2.2,ymin:-5,ymax:5,xlab:1,ylab:1},
  sliders:[{id:"x",min:-2,max:2,step:.1,value:-1.5,dec:1}],
  choice:{id:"fn",label:"function",options:["−x³ + 3x + 1","x³ − 3x","x³/3 + x","x³"],value:"−x³ + 3x + 1"},
  fix:function(P,set){var x=Math.round(P.x*10)/10,L=SIGNF[P.fn].lim;if(L&&Math.abs(x)>L)x=x<0?-L:L;set("x",x);},
  tour:function(){return [{to:{x:-2},ms:700},{to:{x:2},ms:7000}];},
  draw:function(F,P){var S=SIGNF[P.fn],f=S.f,fp=S.fp,x=P.x,o=F.o,n=220,i;
   /* curve coloured by the sign of f' */
   var cur=null,x0=o.xmin;
   for(i=0;i<=n;i++){var xx=o.xmin+(o.xmax-o.xmin)*i/n,s=fp(xx)>=0?"g-up":"g-down";if(cur===null)cur=s;if(s!==cur||i===n){F.path(f,cur,x0,xx);x0=xx;cur=s;}}
   S.st.forEach(function(s){var nat=natureOf(fp,s),y=f(s);F.dot(s,y,"g-dot",4);
     F.label(s,y,nat==="neither"?"neither":nat.replace("imum",""),"g-readA",0,nat==="local maximum"?-9:16,"middle");});
   var y=f(x),m=fp(x);F.line(x-.45,y-.45*m,x+.45,y+.45*m,"g-tan");F.line(x,o.ymin,x,o.ymax,"g-cursor");F.dot(x,y,"g-dot2",4.4);
   var X=num(x,1),q=num(x*x,2),val=num(m,2),st,boxt;
   var isSt=S.st.some(function(s){return near(s,x);});
   if(isSt){var nat=natureOf(fp,x),l=fp(x-.5)>0?"+":MINUS,r=fp(x+.5)>0?"+":MINUS;
     st=I("f")+"′("+X+") = "+S.calc(q)+" = 0: a <b>stationary point</b>. "+
      (nat==="neither"?"But "+I("f")+"′ does not change sign (+ 0 +): <b>neither</b> a local maximum nor a local minimum. "+I("f")+"("+X+") = "+num(f(x),3)+".":
       I("f")+"′ changes from "+l+" to "+r+", so it is a <b>"+nat+"</b>, "+I("f")+"("+X+") = "+num(f(x),3)+".");
     boxt="f′("+X+") = 0: stationary point, "+nat;}
   else{var pos=m>0;st=I("f")+"′("+X+") = "+S.calc(q)+" = "+val+(pos?" &gt; 0":" &lt; 0")+", so "+I("f")+" is <b>"+(pos?"increasing":"decreasing")+"</b> here.";
     boxt="f′("+X+") = "+val+(pos?" > 0: f increasing":" < 0: f decreasing");}
   if(!S.st.length)st+="<br>"+I("f")+"′("+I("x")+") = "+S.fpT+" &gt; 0 for every "+I("x")+": "+I("f")+" is increasing everywhere and has no stationary point.";
   if(S.lim&&Math.abs(x)>=S.lim-1e-9)st+=" (For this function the cursor stops at ± "+num(S.lim,1)+", where the graph leaves the picture.)";
   /* table of variations: columns = intervals and stationary points; a cell fills when the cursor has reached it */
   var cols=[],pts=S.st;
   if(!pts.length)cols.push({iv:true,lo:-Infinity,hi:Infinity});
   else{cols.push({iv:true,lo:-Infinity,hi:pts[0]});pts.forEach(function(s,k){cols.push({iv:false,s:s});cols.push({iv:true,lo:s,hi:k+1<pts.length?pts[k+1]:Infinity});});}
   var r1="<tr><th>"+I("x")+"</th>",r2="<tr><th>"+I("f")+"′("+I("x")+")</th>",r3="<tr><th>"+I("f")+"("+I("x")+")</th>";
   cols.forEach(function(c){
     if(c.iv){var filled=c.lo===-Infinity||x>c.lo+1e-9,mid=c.lo===-Infinity?(c.hi===Infinity?0:c.hi-1):(c.hi===Infinity?c.lo+1:(c.lo+c.hi)/2),sg=fp(mid)>0;
       r1+="<td></td>";r2+="<td>"+(filled?(sg?"+":MINUS):"")+"</td>";r3+="<td>"+(filled?(sg?"↗":"↘"):"")+"</td>";}
     else{var fl=x>=c.s-1e-9;r1+="<td>"+num(c.s,0)+"</td>";r2+="<td>"+(fl?"0":"")+"</td>";r3+="<td>"+(fl?num(f(c.s),3):"")+"</td>";}});
   var tbl="<table class='data mini'>"+r1+"</tr>"+r2+"</tr>"+r3+"</tr></table>";
   return {box:boxt,html:"<b>"+I("f")+"("+I("x")+") = "+P.fn.replace(/x/g,I("x"))+"</b>, "+I("f")+"′("+I("x")+") = "+S.fpT+"<br>"+I("x")+" = "+X+": "+st+tbl};}},

 closedInterval:{aria:"interactive graph of the greatest and least values of -x cubed + 3x + 1 on an interval",
  frame:{xmin:-2.5,xmax:2.5,ymin:-6,ymax:8,xlab:1,ylab:2},
  sliders:[{id:"a",label:"left end <i>a</i>",min:-2.4,max:.5,step:.1,value:-1.8,dec:1},{id:"b",label:"right end <i>b</i>",min:-.5,max:2.4,step:.1,value:2.2,dec:1}],
  fix:function(P,set){var a=Math.round(P.a*10)/10,b=Math.round(P.b*10)/10;if(b<a+.5-1e-9){b=Math.round((a+.5)*10)/10;}set("a",a);set("b",b);},
  tour:function(){return [{to:{a:-1.8,b:2.2},ms:600},{to:{b:2},ms:1800},{to:{b:2.2},ms:1200},{to:{a:-2},ms:1800},{to:{a:-.5},ms:2200},{to:{a:-1.8},ms:1600}];},
  draw:function(F,P){var a=P.a,b=P.b,f=CUBIC;
   F.path(f,"g-curve2");F.path(f,"g-curve",a,b);
   F.line(a,-6,a,8,"g-dash");F.line(b,-6,b,8,"g-dash");
   var cand=[{x:a,t:"end point"},{x:b,t:"end point"}],out=[];
   [-1,1].forEach(function(s){
     if(s>a+1e-9&&s<b-1e-9)cand.push({x:s,t:"stationary point"});
     else if(near(s,a)||near(s,b))cand.forEach(function(c){if(near(c.x,s))c.t="end point and stationary point";});
     else out.push(s);});
   cand.sort(function(u,v){return u.x-v.x;});
   cand.forEach(function(c){c.y=f(c.x);});
   var hi=Math.max.apply(null,cand.map(function(c){return c.y;})),lo=Math.min.apply(null,cand.map(function(c){return c.y;}));
   var H=cand.filter(function(c){return near(c.y,hi);}),L=cand.filter(function(c){return near(c.y,lo);});
   cand.forEach(function(c){F.dot(c.x,c.y,c.t==="end point"?"g-dot2":"g-dot",4);});
   H.forEach(function(c){F.dot(c.x,c.y,"g-posring",8);F.label(c.x,c.y,"greatest "+num(hi,3),"g-readG",0,F.sy(c.y)-14<F.T?22:-12,"middle");});
   L.forEach(function(c){F.dot(c.x,c.y,"g-posring",8);F.label(c.x,c.y,"least "+num(lo,3),"g-readW",0,F.sy(c.y)+24>F.B?-12:22,"middle");});
   var where=function(G){return G.map(function(c){return I("x")+" = "+num(c.x,1)+(c.t==="end point"?" (end point)":"");}).join(" and at ");};
   var iv="["+num(a,1)+", "+num(b,1)+"]";
   var html="<b>"+I("f")+"("+I("x")+") = "+MINUS+I("x")+"³ + 3"+I("x")+" + 1 on "+iv+"</b><br>Candidates: "+cand.map(function(c){return I("f")+"("+num(c.x,1)+") = "+num(c.y,3)+" ("+c.t+")";}).join(", ")+".";
   out.forEach(function(s){html+="<br>"+I("x")+" = "+num(s,0)+" is not in "+iv+": not a candidate.";});
   if(!cand.some(function(c){return c.t!=="end point";}))html+="<br>No stationary point inside: the greatest and least values are at the end points.";
   html+="<br>Greatest value <b>"+num(hi,3)+"</b> at "+where(H)+"; least value <b>"+num(lo,3)+"</b> at "+where(L)+".";
   return {box:"on "+iv+":  greatest "+num(hi,3)+",  least "+num(lo,3),html:html};}},

 rectOpt:{aria:"interactive graph of a rectangle under the parabola y = 9 - x squared and its area",
  frame:{xmin:-3.5,xmax:3.5,ymin:-1,ymax:10,xlab:1,ylab:2},
  sliders:[{id:"x",min:0,max:3,step:.01,value:1,dec:2}],
  fix:function(P,set){var x=Math.round(P.x*100)/100;if(Math.abs(x-Math.sqrt(3))<.006)x=Math.sqrt(3);set("x",x);},
  tour:function(){return [{to:{x:.2},ms:900},{to:{x:Math.sqrt(3)},ms:3200},{to:{x:Math.sqrt(3)},ms:900},{to:{x:2.9},ms:2400},{to:{x:1},ms:1800}];},
  draw:function(F,P){var x=P.x,hgt=9-x*x,A=2*x*hgt,Ap=18-6*x*x,isMax=near(x,Math.sqrt(3));
   F.path(function(t){return 9-t*t;},"g-curve");
   if(x>0&&x<3)el("polygon",{"class":"g-shadeA",points:[[-x,0],[x,0],[x,hgt],[-x,hgt]].map(function(q){return F.sx(q[0])+","+F.sy(q[1]);}).join(" ")},F.dyn);
   F.dot(x,hgt,"g-dot2",4);F.dot(-x,hgt,"g-dot2",4);
   F.label(0,0,"2x","g-readB",0,23,"middle");
   if(x>0&&x<3){if(x<.9)F.label(x,hgt/2,"9 − x²","g-readA",5,4,"start");else if(hgt>=1.4)F.label(0,hgt/2,"9 − x²","g-readA",0,4,"middle");else F.label(0,hgt,"9 − x²","g-readA",0,-6,"middle");}
   /* area bar on the right, scale: 1 unit of y = 2.3 units of area */
   var k=2.3,bx=3.2;F.line(bx,0,bx,A/k,"g-barA",F.top);var tk=12*Math.sqrt(3)/k;F.line(bx-.18,tk,bx+.18,tk,"g-tick",F.top);
   F.label(bx,tk,"20.8","g-lbl",-6,3,"end");F.label(bx,Math.max(A/k,0),"A","g-readA",0,-6,"middle");
   var X=isMax?"√3":num(x,2),q=num(x*x,4),Av=Math.round(A*100)/100,eqA=near(A,Av)?" = ":" ≈ ";
   var l1="<b>"+I("x")+" = "+(isMax?"√3 ≈ 1.73":X)+"</b>: width 2"+I("x")+" = "+(isMax?"2√3":num(2*x,2))+", height 9 "+MINUS+" "+I("x")+"² = "+(isMax?"6":num(hgt,4))+".";
   if(x<=1e-9||x>=3-1e-9)return {box:"x = "+X+":  A = 0, no rectangle",html:l1+"<br>Area "+I("A")+" = 0: <b>no rectangle</b>. "+I("x")+" = "+X+" is an end of 0 &lt; "+I("x")+" &lt; 3, so it is not allowed."};
   if(isMax)return {box:"x = √3:  A′ = 0, largest area 12√3 ≈ 20.78",html:l1+"<br>"+I("A")+"′(√3) = 18 "+MINUS+" 6·3 = <b>0</b>: this is the <b>maximum</b>. Largest area "+I("A")+" = 2√3·6 = <b>12√3 ≈ 20.78</b>."};
   var l2="Area "+I("A")+" = 2·"+X+"·(9 "+MINUS+" "+q+")"+eqA+"<b>"+num(A,2)+"</b>.";
   var l3=I("A")+"′("+X+") = 18 "+MINUS+" 6·"+q+" = "+num(Ap,4)+(Ap>0?" &gt; 0: the area is still <b>increasing</b>.":" &lt; 0: the area is <b>decreasing</b>.");
   return {box:"x = "+X+":  A"+eqA+num(A,2)+",  A′"+(Ap>0?" > 0, increasing":" < 0, decreasing"),html:l1+"<br>"+l2+"<br>"+l3};}},

 hillGradient:{aria:"interactive graph of a walker on a hill with the tangent showing the gradient",
  frame:{xmin:0,xmax:100,ymin:0,ymax:12,xstep:10,xlab:10,ystep:2,ylab:2,xname:"x (m)",yname:"h (m)"},
  sliders:[{id:"x",label:"walker <i>x</i>",min:0,max:90,step:1,value:30,dec:0}],
  fix:function(P,set){set("x",Math.round(P.x));},
  tour:function(){return [{to:{x:0},ms:900},{to:{x:30},ms:2000},{to:{x:30},ms:900},{to:{x:60},ms:2000},{to:{x:60},ms:900},{to:{x:90},ms:2000},{to:{x:30},ms:1800}];},
  draw:function(F,P){var x=P.x,h=HILL(x),s=HILLP(x),i,pts=[];
   for(i=0;i<=90;i++)pts.push(F.sx(i)+","+F.sy(HILL(i)));
   el("polygon",{"class":"g-shadeA",points:F.sx(0)+","+F.sy(0)+" "+pts.join(" ")+" "+F.sx(90)+","+F.sy(0)},F.dyn);
   F.dot(30,5.4,"g-dot",3);F.label(30,5.4,"steepest","g-readA",-6,-4,"end");
   F.dot(60,10.8,"g-dot",3);F.label(60,10.8,"summit (60, 10.8)","g-readA",0,-8,"middle");
   F.line(x-12,h-12*s,x+12,h+12*s,"g-tan");F.dot(x,h,"g-dot2",5);
   var X=num(x,0),hv=Math.round(h*100)/100,hEq=near(h,hv)?" = ":" ≈ ",pc=num(s*100,2);
   var word=near(s,0)?"flat":s>0?"uphill":"downhill";
   var l1="<b>"+I("x")+" = "+X+" m</b>: height "+I("h")+"("+X+")"+hEq+num(h,2)+" m.";
   var l2="Slope "+I("h")+"′("+X+") = (180·"+X+" "+MINUS+" 3·"+num(x*x,0)+")/10\u202f000 = <b>"+num(s,4)+"</b> m per m";
   var note="";
   if(near(s,0)&&x===0)note="<br><b>Flat start</b>: "+I("h")+"′(0) = 0.";
   else if(near(s,0))note="<br><b>Summit</b>: "+I("h")+"′ = 0, the highest point, 10.8 m.";
   else if(x===30)note="<br>This is the <b>steepest</b> climb: "+I("h")+"′ is largest here, at the vertex of the parabola "+I("h")+"′.";
   else if(x===90)note="<br>The end point: the steepest descent on the path.";
   l2+=near(s,0)?", a gradient of 0\u00a0% (<b>flat</b>).":", a gradient of <b>"+pc+"\u00a0%</b> ("+word+").";
   return {box:"x = "+X+" m:  h"+hEq+num(h,2)+" m,  gradient "+pc+"\u00a0% ("+word+")",html:l1+"<br>"+l2+note};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_f6" */
  var mark='[data-s67="s6_m3_f6"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
