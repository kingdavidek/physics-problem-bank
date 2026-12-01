/* s6_m3_o2: the graphs of S6_M3_O2, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
function r2(v){return Math.round(v*100)/100;}
function r1(v){return Math.round(v*10)/10;}
function allEq(a){if(!a.length)return false;for(var i=1;i<a.length;i++){if(!isFinite(a[i])||Math.abs(a[i]-a[0])>1e-9)return false;}return isFinite(a[0]);}
function list(a,d){return a.map(function(v){return isFinite(v)?num(v,d==null?3:d):"—";}).join(", ");}
function th(v){/* group thousands with a narrow no-break space */var s=num(v,0),neg=s.charAt(0)===MINUS;if(neg)s=s.slice(1);s=s.replace(/\B(?=(\d{3})+(?!\d))/g," ");return (neg?MINUS:"")+s;}
function poly(F,pts,cls){var d="";pts.forEach(function(p,i){d+=(i?" L":"M")+F.sx(p[0]).toFixed(1)+","+F.sy(p[1]).toFixed(1);});return el("path",{"class":cls,d:d},F.dyn);}

var TABLES={
 "Table A":{y:[12,9.5,7,4.5,2,-0.5,-3],f:function(x){return -2.5*x+12;},eq:I("y")+" = "+MINUS+"2.5"+I("x")+" + 12"},
 "Table B":{y:[5,3.5,3,3.5,5,7.5,11],f:function(x){return 0.5*x*x-2*x+5;},eq:I("y")+" = 0.5"+I("x")+"² "+MINUS+" 2"+I("x")+" + 5"},
 "Table C":{y:[16,8,4,2,1,0.5,0.25],f:function(x){return 16*Math.pow(0.5,x);},eq:I("y")+" = 16·0.5<sup>"+I("x")+"</sup>"},
 "Table D":{y:[6,9,6,3,6,9,6],f:function(x){return 3*Math.sin(Math.PI/2*x)+6;},eq:I("y")+" = 3 sin(π/2 · "+I("x")+") + 6"}
};
/* fitted models (GDC fits, rounded to 3 significant figures; every readout uses these rounded numbers) */
function nw(s){return "<span style='white-space:nowrap'>"+s+"</span>";}
var FITS={
 Linear:{name:"Candle height",x:[0,2,4,6,8,10],y:[24.2,21.1,18.3,14.8,12.1,9.0],
   f:function(x){return -1.52*x+24.2;}},
 Quadratic:{name:"Exhibition visitors",x:[0,2,4,6,8,10],y:[10.2,18.1,23.9,25.8,24.3,19.6],
   f:function(x){return -0.412*x*x+5.08*x+10.0;}},
 Exponential:{name:"Bacteria",x:[0,2,4,6,8,10],y:[1.9,3.0,5.2,8.6,14.9,24.8],
   f:function(x){return 1.84*Math.pow(1.3,x);}}
};
var WEB={x:[1,2,3,4,5,6],y:[3.1,4.0,5.2,6.9,8.8,11.5],x7:7,y7:14.9,
 Linear:{eq:I("y")+" = 1.66"+I("x")+" + 0.773",sub:function(x){return "1.66·"+x+" + 0.773";},f:function(x){return 1.66*x+0.773;}},
 Quadratic:{eq:I("y")+" = 0.211"+I("x")+"² + 0.185"+I("x")+" + 2.74",sub:function(x){return "0.211·"+x+"² + 0.185·"+x+" + 2.74";},f:function(x){return 0.211*x*x+0.185*x+2.74;}},
 Exponential:{eq:I("y")+" = 2.38·1.3<sup>"+I("x")+"</sup>",sub:function(x){return "2.38·1.3<sup>"+x+"</sup>";},f:function(x){return 2.38*Math.pow(1.3,x);}}
};
/* model values and errors from the 2-decimal model values, as a student would write them */
function webErrors(type){var M=WEB[type],out={mod:[],err:[],big:0};
  WEB.x.forEach(function(x,i){var m=r2(M.f(x)),e=r2(WEB.y[i]-m);out.mod.push(m);out.err.push(e);out.big=Math.max(out.big,Math.abs(e));});
  out.p7=r2(M.f(WEB.x7));out.e7=r2(WEB.y7-out.p7);return out;}

var EXPLORERS={
 tables:{aria:"interactive graph: testing a table of values for a linear, quadratic, exponential or periodic model",frame:{xmin:0,xmax:6.5,ymin:-4,ymax:18,xlab:1,ystep:2,ylab:4},
  sliders:[{id:"s",label:"step",min:1,max:4,step:1,value:1,dec:0}],
  choice:{id:"t",label:"table",options:["Table A","Table B","Table C","Table D"],value:"Table A"},
  fix:function(P,set){var s=Math.round(P.s);if(s<1)s=1;if(s>4)s=4;if(s!==P.s)set("s",s);},
  tour:function(){return [{to:{s:1},ms:600},{to:{s:2},ms:1300},{to:{s:3},ms:1300},{to:{s:4},ms:1300}];},
  draw:function(F,P){var T=TABLES[P.t],y=T.y,n=y.length,s=P.s,i;
   var d1=[],d2=[],rt=[];for(i=1;i<n;i++){d1.push(y[i]-y[i-1]);rt.push(y[i-1]===0?NaN:y[i]/y[i-1]);}for(i=1;i<d1.length;i++)d2.push(d1[i]-d1[i-1]);
   var per=0;for(var p=2;p<=n-3&&!per;p++){var ok=true;for(i=0;i+p<n;i++){if(Math.abs(y[i+p]-y[i])>1e-9){ok=false;break;}}if(ok)per=p;}
   var found=per?1:allEq(d1)?2:allEq(d2)?3:(rt.every(isFinite)&&allEq(rt))?4:0;
   var names={1:"periodic",2:"linear",3:"quadratic",4:"exponential"};
   var lines=[],box="";
   for(var k=1;k<=s;k++){
    if(found&&k>found){lines.push("<span style='color:var(--faint)'>Step "+k+": not needed, the model is already found.</span>");continue;}
    var L="Step "+k+": ";
    if(k===1){if(per){var mx=Math.max.apply(null,y),mn=Math.min.apply(null,y),bs=(per%2===0)?(per===2?"π":"π/"+(per/2)):"2π/"+per;
       L+="the values repeat every "+per+" x-values: <b class='okc'>periodic</b>, period "+per+", so "+nw(I("b")+" = 2π ÷ "+per+" = "+bs+",")+" "+nw(I("a")+" = ("+num(mx,3)+" "+MINUS+" "+num(mn,3)+") ÷ 2 = "+num((mx-mn)/2,3))+" and "+nw(I("d")+" = ("+num(mx,3)+" + "+num(mn,3)+") ÷ 2 = "+num((mx+mn)/2,3)+".");}
     else L+="no repeating pattern.";}
    if(k===2){L+="differences "+list(d1)+(found===2?": all equal, <b class='okc'>linear</b>, "+nw(I("m")+" = "+num(d1[0],3)+"."):": not all equal.");}
    if(k===3){L+="second differences "+list(d2)+(found===3?": all equal, <b class='okc'>quadratic</b>, "+nw(I("a")+" = "+num(d2[0],3)+" ÷ 2 = "+num(d2[0]/2,3)+"."):": not all equal.");}
    if(k===4){L+="ratios "+list(rt)+(found===4?": all equal, <b class='okc'>exponential</b>, "+nw(I("b")+" = "+num(rt[0],3)+"."):": not all equal.");}
    lines.push(L);
   }
   var done=found&&s>=found;
   if(done)lines.push("Model: <b>"+nw(T.eq)+"</b>");else if(s<4)lines.push("Go on to Step "+(s+1)+".");else lines.push("No test gives equal values: use a GDC fit (Key idea 2).");
   if(done)F.path(T.f,"g-curve",0,6);
   y.forEach(function(v,j){F.dot(j,v,"g-dot2",4);});
   box=P.t+", step "+s+": "+(done?names[found]+" model":"no model found yet");
   var tbl="<table class='data mini'><tr><th>"+I("x")+"</th>"+y.map(function(v,j){return "<td>"+j+"</td>";}).join("")+"</tr><tr><th>"+I("y")+"</th>"+y.map(function(v){return "<td>"+num(v,3)+"</td>";}).join("")+"</tr></table>";
   return {box:box,html:"<b>"+P.t+"</b>"+tbl+lines.join("<br>")};}},

 fit:{aria:"interactive graph of a GDC fit through data points, with the meaning of its numbers",frame:{xmin:0,xmax:12.5,ymin:0,ymax:45,xstep:1,xlab:2,ystep:5,ylab:10},
  sliders:[{id:"x",min:0,max:12,step:0.5,value:3,dec:1}],
  choice:{id:"type",label:"type of fit",options:["Linear","Quadratic","Exponential"],value:"Linear"},
  fix:function(P,set){var v=Math.round(P.x*2)/2;if(v!==P.x)set("x",v);},
  tour:function(){return [{to:{x:0},ms:700},{to:{x:12},ms:4200},{to:{x:3},ms:1600}];},
  draw:function(F,P){var M=FITS[P.type],x=P.x,y=M.f(x),yr=r2(y),exact=Math.abs(y-yr)<1e-9,eq,mean,val,box,unit,yw;
   M.x.forEach(function(xx,i){F.dot(xx,M.y[i],"g-dot2",3.6);});
   F.path(M.f,"g-curve",0,12.5);
   F.line(x,0,x,y,"g-cursor");F.dot(x,y,"g-dot",4.6);
   if(x<1)F.label(x,y,num(yr,2),"g-readA",6,-9,"start");else F.label(x,y,num(yr,2),"g-readA",0,-9,"middle");
   var xs=num(x,1),eqs=exact?" = ":" ≈ ";
   if(P.type==="Linear"){eq=I("y")+" = "+MINUS+"1.52"+I("x")+" + 24.2";unit="x in hours, y in cm";yw=" cm";
     mean=I("m")+" = "+MINUS+"1.52: the slope, the candle gets 1.52 cm shorter each hour.<br>"+I("p")+" = 24.2: the starting value, the candle is 24.2 cm tall at "+nw(I("x")+" = 0.");
     val=nw(I("y")+" = "+MINUS+"1.52·"+xs+" + 24.2"+eqs+"<b>"+num(yr,2)+" cm</b>");box="y = −1.52x + 24.2; at x = "+xs+", y"+eqs+num(yr,2)+" cm";}
   else if(P.type==="Quadratic"){eq=I("y")+" = "+MINUS+"0.412"+I("x")+"² + 5.08"+I("x")+" + 10.0";unit="x in weeks, y in hundreds of visitors";
     var vx=-5.08/(2*-0.412);
     mean=I("c")+" = 10.0: the starting value, about 1 000 visitors in week 0.<br>"+I("a")+" = "+MINUS+"0.412 is negative, so the parabola opens down: the vertex, at "+nw(I("x")+" = "+MINUS+"5.08 ÷ (2·("+MINUS+"0.412)) ≈ "+num(vx,2)+",")+" gives the week with the most visitors.";
     val=nw(I("y")+" = "+MINUS+"0.412·"+xs+"² + 5.08·"+xs+" + 10.0"+eqs+"<b>"+num(yr,2)+" hundred</b>");box="y = −0.412x² + 5.08x + 10.0; at x = "+xs+", y"+eqs+num(yr,2);}
   else {eq=I("y")+" = 1.84·1.3<sup>"+I("x")+"</sup>";unit="x in hours, y in thousands";
     mean=I("a")+" = 1.84: the starting value, about 1 840 bacteria at "+nw(I("x")+" = 0.")+"<br>"+I("b")+" = 1.3: the factor, the number is multiplied by 1.3 each hour, so +"+num((1.3-1)*100,1)+" % per hour.";
     val=nw(I("y")+" = 1.84·1.3<sup>"+xs+"</sup>"+eqs+"<b>"+num(yr,2)+" thousand</b>");box="y = 1.84·1.3ˣ; at x = "+xs+", y"+eqs+num(yr,2)+" thousand";}
   var inside=x>=M.x[0]&&x<=M.x[M.x.length-1];
   return {box:box,html:"<b>"+M.name+": "+nw(eq)+"</b> ("+unit+")<br>"+mean+"<br>At "+nw(I("x")+" = "+xs+":")+" "+val+(inside?".":", outside the data (see Key idea 4).")};}},

 errors:{aria:"interactive graph of three fits to weekly website visitors, with the error in each week",frame:{xmin:0,xmax:8,ymin:0,ymax:16,xlab:1,ystep:1,ylab:2,xname:"week"},
  sliders:[{id:"k",label:"week",min:1,max:7,step:1,value:1,dec:0}],
  choice:{id:"type",label:"type of fit",options:["Linear","Quadratic","Exponential"],value:"Linear"},
  fix:function(P,set){var k=Math.round(P.k);if(k<1)k=1;if(k>7)k=7;if(k!==P.k)set("k",k);},
  tour:function(){return [{to:{k:1},ms:500},{to:{k:7},ms:4500}];},
  draw:function(F,P){var M=WEB[P.type],E=webErrors(P.type),k=P.k,i=k-1,isNew=k===7;
   F.path(M.f,"g-curve",0,8);
   WEB.x.forEach(function(x,j){F.line(x,WEB.y[j],x,M.f(x),j===i?"g-sec":"g-run");F.dot(x,WEB.y[j],j===i?"g-dot":"g-dot2",j===i?4.6:3.6);});
   F.line(7,WEB.y7,7,M.f(7),isNew?"g-sec":"g-run");F.dot(7,WEB.y7,isNew?"g-dot":"g-open",isNew?4.6:3.6);
   var yk=isNew?WEB.y7:WEB.y[i],mk=isNew?E.p7:E.mod[i],ek=isNew?E.e7:E.err[i];
   F.label(k,Math.max(yk,M.f(k)),"error "+num(ek,2),"g-readB",k>=6?-4:0,-9,k>=6?"end":"middle");
   var all=["Linear","Quadratic","Exponential"].map(function(t){var w=webErrors(t);return {t:t.toLowerCase(),big:w.big,e7:Math.abs(w.e7),p7:w.p7};});
   var bestBig=all.reduce(function(a,b){return b.big<a.big?b:a;}),best7=all.reduce(function(a,b){return b.e7<a.e7?b:a;});
   var line1=isNew?"Week 7 (new value, not used for the fit): data "+num(WEB.y7,2)+", prediction "+nw(M.sub(7)+" ≈ "+num(mk,2)):"Week "+k+": data "+num(yk,2)+", model "+nw(M.sub(k)+" ≈ "+num(mk,2));
   var cmp="Largest error: "+all.map(function(a){return nw(a.t+" "+num(a.big,2));}).join(", ")+". Week 7 prediction: "+all.map(function(a){return nw(a.t+" "+num(a.p7,2));}).join(", ")+".";
   var concl=bestBig.t===best7.t?"The "+bestBig.t+" fit has the smallest largest error and the closest prediction for week 7: it fits best.":"The "+bestBig.t+" fit has the smallest largest error; the "+best7.t+" fit has the closest prediction for week 7.";
   return {box:P.type+" fit: largest error "+num(E.big,2)+"; week 7 error "+num(E.e7,2),
    html:"<b>"+P.type+" fit: "+nw(M.eq)+"</b> (fitted to weeks 1 to 6)<br>"+line1+"<br>"+nw("error = "+num(yk,2)+" "+MINUS+" "+num(mk,2)+" = <b>"+num(ek,2)+"</b>")+"<br>Errors in weeks 1 to 6: "+list(E.err,2)+"; largest error (without its sign) <b>"+num(E.big,2)+"</b>.<br>All three fits. "+cmp+" "+concl};}},

 extrap:{aria:"interactive graph of a linear and a quadratic fit to sunflower heights, used for predictions",frame:{xmin:0,xmax:20.5,ymin:0,ymax:320,xstep:2,xlab:4,ystep:40,ylab:80,xname:"week",yname:"cm"},
  sliders:[{id:"x",min:0,max:20,step:0.5,value:5,dec:1}],
  fix:function(P,set){var v=Math.round(P.x*2)/2;if(v!==P.x)set("x",v);},
  tour:function(){return [{to:{x:4},ms:700},{to:{x:20},ms:4500},{to:{x:5},ms:1500}];},
  draw:function(F,P){var x=P.x,L=function(t){return 11.2*t+6.56;},Q=function(t){return 0.275*t*t+8.97*t+9.12;};
   el("rect",{"class":"g-shadeA",x:F.sx(0),y:F.sy(320),width:F.sx(8)-F.sx(0),height:F.sy(0)-F.sy(320),style:"stroke:none"},F.dyn);
   var ys=[10,18,27,38,50,61,74,85,98];
   F.path(L,"g-sec",0,20.5);F.path(Q,"g-curve",0,20.5);
   ys.forEach(function(v,j){var c=F.dot(j,v,"g-dot2",3.2);if(c)c.setAttribute("style","fill:var(--ink)");});
   var a=r1(L(x)),b=r1(Q(x)),d=r1(Math.abs(a-b));
   F.line(x,0,x,Math.max(a,b),"g-cursor");F.dot(x,a,"g-dot2",4.2);F.dot(x,b,"g-dot",4.2);
   var inside=x<=8;
   var xs=num(x,1);
   return {box:"x = "+xs+": linear "+num(a,1)+" cm, quadratic "+num(b,1)+" cm",
    html:nw(I("x")+" = "+xs)+" weeks: "+(inside?"<b class='okc'>inside the data</b> (0 to 8 weeks).":"<b class='noc'>outside the data</b> (0 to 8 weeks).")+
     "<br>Linear fit (purple line), "+nw(I("y")+" = 11.2"+I("x")+" + 6.56:")+" <b>"+num(a,1)+" cm</b><br>Quadratic fit (green curve), "+nw(I("y")+" = 0.275"+I("x")+"² + 8.97"+I("x")+" + 9.12:")+" <b>"+num(b,1)+" cm</b><br>The predictions differ by "+num(d,1)+" cm. "+(inside?"Inside the data the two fits differ by only a few cm.":"The further from the data, the more they differ, and a real sunflower stops growing: both predictions are less reliable.")};}},

 virus:{aria:"interactive graph of new cases and total cases of a virus for a reproduction number R",frame:{canvas:true,height:268},
  sliders:[{id:"R",min:0.6,max:1.4,step:0.1,value:1.2,dec:1},{id:"n",label:"generation <i>n</i>",min:0,max:6,step:1,value:3,dec:0}],
  fix:function(P,set){var R=Math.round(P.R*10)/10,n=Math.round(P.n);if(R!==P.R)set("R",R);if(n!==P.n)set("n",n);},
  tour:function(){return [{to:{n:6},ms:900},{to:{R:1.4},ms:1500},{to:{R:1},ms:1800},{to:{R:1},ms:700},{to:{R:0.6},ms:1800},{to:{R:1.2,n:3},ms:1500}];},
  draw:function(F,P){var R=P.R,n=P.n,N=[],tot=[],s=0,k;
   for(k=0;k<=6;k++){N.push(100*Math.pow(R,k));s+=N[k];tot.push(s);}
   /* the cases axis follows R, so that the bars stay visible when R is less than 1 */
   var scales=[[300,50,100],[400,50,100],[600,100,200],[800,100,200],[1000,125,250],[1500,250,500],[2000,250,500],[2500,250,500]],sc=scales[scales.length-1];
   for(k=0;k<scales.length;k++){if(scales[k][0]>=tot[6]*1.04){sc=scales[k];break;}}
   var ymax=sc[0],Lx=34,Rx=324,Ty=34,By=224,sx=function(v){return Lx+v/6.5*(Rx-Lx);},sy=function(v){return By-v/ymax*(By-Ty);};
   var v;
   for(v=0;v<=ymax+1e-9;v+=sc[1])F.seg(Lx,sy(v),Rx,sy(v),"g-grid");
   for(k=0;k<=6;k++)F.seg(sx(k),By,sx(k),Ty,"g-grid");
   F.seg(Lx,By,Rx+8,By,"g-axis");F.el("path",{"class":"g-axis",d:"M"+(Rx+3)+","+(By-3)+" L"+(Rx+8)+","+By+" L"+(Rx+3)+","+(By+3),fill:"none"},F.dyn);
   F.seg(Lx,By,Lx,Ty-8,"g-axis");F.el("path",{"class":"g-axis",d:"M"+(Lx-3)+","+(Ty-3)+" L"+Lx+","+(Ty-8)+" L"+(Lx+3)+","+(Ty-3),fill:"none"},F.dyn);
   F.text(Rx+10,By-5,"n","g-name","end");F.text(Lx+6,Ty-4,"cases","g-name","start");
   for(k=0;k<=6;k++)F.text(sx(k),By+12,String(k),"g-lbl","middle");
   for(v=sc[2];v<=ymax+1e-9;v+=sc[2])F.text(Lx-4,sy(v)+3.3,th(v),"g-lbl","end");
   for(k=0;k<=6;k++)F.seg(sx(k),By,sx(k),sy(N[k]),k===n?"g-barA":"g-barB");
   var d="";tot.forEach(function(t,j){d+=(j?" L":"M")+sx(j).toFixed(1)+","+sy(t).toFixed(1);});F.el("path",{"class":"g-curve",d:d},F.dyn);
   tot.forEach(function(t,j){F.circ(sx(j),sy(t),j===n?4.4:3.2,j===n?"g-dot":"g-open");});
   F.text(sx(n)+(n>3?-6:6),sy(tot[n])-8,"total "+th(tot[n]),"g-readA g-halo",n>3?"end":"start");
   var one=Math.abs(R-1)<1e-9,pc=num(Math.abs(R-1)*100,0),Rs=num(R,1),st;
   if(one)st="<b class='okc'>R = 1</b>: 100 new cases in every generation, so the total goes up by 100 each time: a <b>linear</b> model, "+nw("total = 100("+I("n")+" + 1).");
   else if(R>1)st="<b class='noc'>R &gt; 1</b>: new cases are multiplied by "+Rs+" each generation (+"+pc+" %): <b>exponential growth</b>.";
   else st="<b class='okc'>R &lt; 1</b>: new cases are multiplied by "+Rs+" each generation ("+MINUS+pc+" %): <b>exponential decay</b>, the outbreak dies down.";
   var Nn=N[n],exact=Math.abs(Nn-Math.round(Nn))<1e-9;
   return {box:"R = "+Rs+", generation "+n+": "+th(Nn)+" new, "+th(tot[n])+" in total",
    html:"New cases in generation "+n+": "+nw(I("N")+" = 100·"+Rs+"<sup>"+n+"</sup> "+(exact?"= <b>"+th(Nn)+"</b>":"≈ <b>"+th(Nn)+"</b>"))+"<br>"+(n?"Total in generations 0 to "+n+": ":"Total so far: ")+(one&&n?nw("100·"+(n+1)+" = <b>"+th(tot[n])+"</b>"):(Math.abs(tot[n]-Math.round(tot[n]))<1e-9?"":"≈ ")+"<b>"+th(tot[n])+"</b>")+"<br>"+st};}}
};

/* ---------- static figures for problems and solutions ---------- */
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_o2" */
  var mark='[data-s67="s6_m3_o2"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
