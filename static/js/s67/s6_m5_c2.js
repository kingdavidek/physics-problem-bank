/* s6_m5_c2: the graphs of S6_M5_C2, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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

/* ---------- combinatorics helpers ---------- */
function C(n,k){if(k<0||n<0||k>n)return 0;k=Math.min(k,n-k);var r=1;for(var i=1;i<=k;i++)r=r*(n-k+i)/i;return Math.round(r);}
function Pm(n,k){if(k<0||k>n)return 0;var r=1;for(var i=0;i<k;i++)r*=n-i;return r;}
function fact(k){var r=1;for(var i=2;i<=k;i++)r*=i;return r;}
function fmt(v){var s=String(Math.round(v));if(s.length<5)return s;return s.replace(/\B(?=(\d{3})+(?!\d))/g," ");}
function pl(v,one,many){return fmt(v)+" "+(v===1?one:many);}
function Cs(n,k){return "C("+n+", "+k+")";}
function Ph(n,k){return "<sup>"+n+"</sup>P<sub>"+k+"</sub>";}
function combosOf(arr,k){var out=[];(function rec(st,cur){if(cur.length===k){out.push(cur.slice());return;}for(var i=st;i<arr.length;i++){cur.push(arr[i]);rec(i+1,cur);cur.pop();}})(0,[]);return out;}
function permsOf(arr){if(arr.length<=1)return [arr.slice()];var out=[];arr.forEach(function(x,i){var rest=arr.slice(0,i).concat(arr.slice(i+1));permsOf(rest).forEach(function(p){out.push([x].concat(p));});});return out;}
function niceStep(max){var raw=max/4,e=Math.pow(10,Math.floor(Math.log10(raw))),m=raw/e,s=m<=1?1:m<=2?2:m<=5?5:10;return Math.max(1,s*e);}
var FLAV=["vanilla","chocolate","strawberry","mint","lemon"];

/* ---------- the explorers ---------- */
var EXPLORERS={
 groups:{aria:"interactive picture: the ordered choices of k letters from n letters, grouped into combinations",frame:{canvas:true,height:268},
  sliders:[{id:"n",label:"letters <i>n</i>",min:2,max:6,step:1,value:5,dec:0},{id:"k",label:"choose <i>k</i>",min:0,max:6,step:1,value:3,dec:0},{id:"g",label:"group no.",min:1,max:20,step:1,value:1,dec:0}],
  fix:function(P,set){var n=Math.max(2,Math.min(6,Math.round(P.n)));set("n",n);var k=Math.max(0,Math.min(n,Math.round(P.k)));set("k",k);set("g",Math.max(1,Math.min(C(n,k),Math.round(P.g))));},
  tour:function(){return [{to:{n:5,k:3,g:1},ms:500},{to:{g:10},ms:4500},{to:{k:2,g:1},ms:900},{to:{g:10},ms:3500},{to:{k:3,g:1},ms:900}];},
  draw:function(F,P){var n=P.n,k=P.k,g=P.g,L="ABCDEF".slice(0,n).split("");
   var gr=combosOf(L,k),nc=gr.length,kf=fact(k),nP=Pm(n,k),sel=gr[g-1];
   F.text(170,15,"Letters "+L.join(", ")+": choose "+k,"g-txt");
   var word=function(a){return a.length?a.join(""):"∅";};
   if(nP<=72){
     var per=Math.min(6,kf),lp=Math.ceil(kf/6),blocks=(nc*lp>10)?2:1,inBlock=Math.ceil(nc/blocks),
         rowH=Math.min(18,184/(inBlock*lp)),W=blocks===2?160:324,top=26;
     gr.forEach(function(grp,idx){var b=Math.floor(idx/inBlock),r=idx%inBlock,x0=8+b*(W+4),y0=top+r*lp*rowH;
       if(idx===g-1)F.rect(x0,y0+1,W,lp*rowH-2,"g-fillA",3);
       F.text(x0+4,y0+rowH*0.72,String(idx+1)+".","g-lbl","start");
       var ws=permsOf(grp),cw=(W-26)/per;
       ws.forEach(function(w,j){var line=Math.floor(j/6),col=j%6;F.text(x0+26+cw*(col+0.5),y0+line*rowH+rowH*0.72,word(w),idx===g-1?"g-readA":"g-txt");});});
   } else {
     var x0=20,y0=26,BW=300,BH=180,sh=BH/nc;
     gr.forEach(function(grp,idx){F.rect(x0,y0+idx*sh,BW,sh,idx===g-1?"g-shadeA":"g-rule",0);});
     if(kf<=24)for(var j=1;j<kf;j++)F.seg(x0+BW*j/kf,y0,x0+BW*j/kf,y0+BH,"g-grid");
     F.text(170,y0+BH+14,"Each row is one group; each cell is one order ("+kf+" per row).","g-lbl");
   }
   var setTxt=k?sel.join(", "):"no letters";
   F.text(170,232,"Group "+g+" of "+nc+": "+setTxt+", in "+pl(kf,"order","orders"),"g-readA");
   var html="<b>"+Ph(n,k)+" = "+fmt(nP)+"</b> "+(nP===1?"ordered choice":"ordered choices")+". Each group of "+pl(k,"letter","letters")+" appears in "+k+"! = "+pl(kf,"order","orders")+", so "+fmt(nP)+" ÷ "+fmt(kf)+" = "+pl(nc,"group","groups")+": <b>"+Cs(n,k)+" = "+fmt(nc)+"</b>.";
   if(k===0)html+="<br>Choosing 0 letters gives exactly 1 group: choose nothing (and 0! = 1).";
   else if(k===n)html+="<br>Choosing all "+n+" letters gives exactly 1 group.";
   else if(k===1)html+="<br>Choosing 1 letter: each group has 1! = 1 order, so "+Cs(n,1)+" = "+n+".";
   html+="<br>Highlighted: group "+g+" of "+nc+", "+setTxt+".";
   return {box:Cs(n,k)+" = "+fmt(nP)+" ÷ "+k+"! = "+fmt(nP)+" ÷ "+fmt(kf)+" = "+fmt(nc),html:html};}},

 symmetry:{aria:"interactive bar chart of C(n, k) for k = 0 to n",frame:{canvas:true,height:268},
  sliders:[{id:"n",min:0,max:20,step:1,value:10,dec:0},{id:"k",min:0,max:20,step:1,value:3,dec:0}],
  fix:function(P,set){var n=Math.max(0,Math.min(20,Math.round(P.n)));set("n",n);set("k",Math.max(0,Math.min(n,Math.round(P.k))));},
  tour:function(){return [{to:{n:10,k:0},ms:600},{to:{k:10},ms:4500},{to:{n:9,k:4},ms:1200},{to:{n:9,k:4},ms:900},{to:{n:10,k:3},ms:1000}];},
  draw:function(F,P){var n=P.n,k=P.k,m=n-k,Lx=48,Rx=322,T=30,B=212,xmin=-0.6,xmax=n+0.6;
   var sx=function(x){return Lx+(x-xmin)/(xmax-xmin)*(Rx-Lx);},mx=C(n,Math.floor(n/2)),st=niceStep(mx),ymax=Math.max(st,Math.ceil(mx/st)*st),sy=function(y){return B-y/ymax*(B-T);};
   for(var y=st;y<=ymax+1e-9;y+=st){F.seg(Lx,sy(y),Rx,sy(y),"g-grid");F.text(Lx-4,sy(y)+3.3,fmt(y),"g-lbl","end");}
   F.text(Lx-4,B+3.3,"0","g-lbl","end");
   var slot=(Rx-Lx)/(xmax-xmin),bw=Math.min(22,slot*0.72);
   for(var i=0;i<=n;i++){var v=C(n,i),hh=Math.max(1.5,B-sy(v)),cls=(i===k)?"g-shadeA":(i===m)?"g-shadeAlt":"g-rule";F.rect(sx(i)-bw/2,B-hh,bw,hh,cls,1);}
   F.seg(Lx,B,Rx+6,B,"g-axis");F.seg(Lx,B,Lx,T-10,"g-axis");
   F.text(Lx+4,T-14,"C("+n+", k)","g-name","start");F.text(Rx+12,B-4,"k","g-name","end");
   var step=n>12?2:1;
   for(i=0;i<=n;i++){var hi=(i===k||i===m);if(!hi){if(i%step)continue;if(slot<16&&(Math.abs(i-k)===1||Math.abs(i-m)===1))continue;}
     F.text(sx(i),B+12,String(i),i===k?"g-readA":i===m?"g-readB":"g-lbl");}
   var v=C(n,k),lab=fmt(v),tw=lab.length*6.2+6,yk=B-Math.max(1.5,B-sy(v))-4;
   if(k===m||Math.abs(sx(k)-sx(m))<tw)F.text((sx(k)+sx(m))/2,yk,lab,"g-read");
   else {F.text(sx(k),yk,lab,"g-readA");F.text(sx(m),yk,lab,"g-readB");}
   var big=n%2===0?"Largest: "+Cs(n,n/2)+" = "+fmt(mx)+".":"Largest: "+Cs(n,(n-1)/2)+" = "+Cs(n,(n+1)/2)+" = "+fmt(mx)+" (two equal values in the middle).";
   var first=k===m?"<b>"+Cs(n,k)+" = "+fmt(v)+"</b>: here <i>k</i> = <i>n</i> − <i>k</i> = "+k+", so this is the middle bar."
     :"<b>"+Cs(n,k)+" = "+fmt(v)+" = "+Cs(n,m)+"</b>, because "+k+" + "+m+" = "+n+".";
   return {box:(k===m?Cs(n,k)+" = "+fmt(v)+"\u00a0\u00a0(k = n − k = "+k+")":Cs(n,k)+" = "+Cs(n,m)+" = "+fmt(v)+"\u00a0\u00a0 ("+k+" + "+m+" = "+n+")"),
    html:first+"<br>"+big};}},

 atleast:{aria:"interactive bar of all the teams, split by the number of boys, with the unwanted part cut off",frame:{canvas:true,height:268},
  sliders:[{id:"g",label:"girls",min:0,max:8,step:1,value:6,dec:0},{id:"b",label:"boys",min:0,max:8,step:1,value:5,dec:0},{id:"r",label:"team size",min:1,max:16,step:1,value:4,dec:0},{id:"m",label:"at least … boys",min:0,max:16,step:1,value:1,dec:0}],
  fix:function(P,set){var g=Math.max(0,Math.min(8,Math.round(P.g))),b=Math.max(0,Math.min(8,Math.round(P.b)));if(g+b<1)g=1;set("g",g);set("b",b);
   var r=Math.max(1,Math.min(g+b,Math.round(P.r)));set("r",r);set("m",Math.max(0,Math.min(r,Math.round(P.m))));},
  tour:function(){return [{to:{g:6,b:5,r:4,m:1},ms:500},{to:{m:2},ms:1300},{to:{m:3},ms:1300},{to:{m:0},ms:1600},{to:{m:1},ms:1200}];},
  draw:function(F,P){var g=P.g,b=P.b,r=P.r,m=P.m,all=C(g+b,r),seg=[];
   for(var i=0;i<=r;i++)seg.push({i:i,cb:C(b,i),cg:C(g,r-i),v:C(b,i)*C(g,r-i)});
   var x0=14,BW=312,y0=44,BH=40,x=x0,lastX=[-99,-99,-99],lvl=0;
   F.text(170,14,"All teams of "+r+" from "+g+" girls and "+b+" boys: "+fmt(all),"g-txt");
   seg.forEach(function(s){if(!s.v)return;var w=BW*s.v/all,want=s.i>=m;
     F.rect(x,y0,w,BH,want?"g-shadeA":"g-rule",0);
     if(!want){F.seg(x,y0,x+w,y0+BH,"g-dash");}
     var cx=x+w/2;lvl=0;while(lvl<2&&cx-lastX[lvl]<13)lvl++;lastX[lvl]=cx;
     var ly=y0-5-lvl*9;if(w<12)F.seg(cx,y0,cx,ly+2,"g-grid");
     F.text(cx,ly,String(s.i),want?"g-readA":"g-lbl");x+=w;});
   F.text(x0,y0+BH+12,"number of boys in the team (shaded: kept, greyed: cut off)","g-lbl","start");
   var rows=seg.filter(function(s){return s.v>0;}),ly0=118,rh=Math.min(16,116/Math.max(1,rows.length));
   rows.forEach(function(s,idx){var want=s.i>=m;
     F.text(x0,ly0+idx*rh,pl(s.i,"boy","boys")+", "+pl(r-s.i,"girl","girls")+": "+Cs(b,s.i)+"·"+Cs(g,r-s.i)+" = "+fmt(s.cb)+"·"+fmt(s.cg)+" = "+fmt(s.v)+(want?"":"  (cut off)"),want?"g-readA":"g-lbl","start").setAttribute("style",want?"font-size:11px":"font-size:11px;font-weight:600");});
   if(!rows.length)F.text(x0,ly0,"No team of "+r+" is possible.","g-lbl","start");
   var cut=seg.filter(function(s){return s.i<m;}),keep=seg.filter(function(s){return s.i>=m&&s.v>0;}),cutSum=cut.reduce(function(a,s){return a+s.v;},0),res=all-cutSum;
   var want=pl(m,"boy","boys"),line;
   if(m===0)line="At least 0 boys = all the teams = <b>"+fmt(all)+"</b>: nothing is cut off.";
   else {var name=m===1?"no boy":m===2?"(no boy + exactly 1 boy)":"("+cut.map(function(s){return s.i;}).join(", ")+" boys)";
     var nums=m===1?fmt(cut[0].v):"("+cut.map(function(s){return fmt(s.v);}).join(" + ")+")";
     line="At least "+want+" = all − "+name+" = "+fmt(all)+" − "+nums+" = <b>"+fmt(res)+"</b>.";}
   var direct="Directly: "+(keep.length?keep.map(function(s){return fmt(s.cb)+"·"+fmt(s.cg);}).join(" + ")+" = "+fmt(res):"no team has at least "+want+", so 0")+".";
   return {box:"At least "+want+": "+(m===0?fmt(all):fmt(all)+" − "+fmt(cutSum)+" = "+fmt(res)),
    html:"All teams of "+r+" from "+(g+b)+": <b>"+Cs(g+b,r)+" = "+fmt(all)+"</b>.<br>"+line+"<br>"+direct};}},

 scoops:{aria:"interactive picture of stars and bars for choosing scoops of ice cream from flavours",frame:{canvas:true,height:268},
  sliders:[{id:"k",label:"scoops <i>k</i>",min:0,max:6,step:1,value:3,dec:0},{id:"n",label:"flavours <i>n</i>",min:1,max:5,step:1,value:4,dec:0},{id:"c",label:"choice no.",min:1,max:210,step:1,value:2,dec:0}],
  fix:function(P,set){var k=Math.max(0,Math.min(6,Math.round(P.k))),n=Math.max(1,Math.min(5,Math.round(P.n)));set("k",k);set("n",n);set("c",Math.max(1,Math.min(C(n+k-1,k),Math.round(P.c))));},
  tour:function(){return [{to:{k:3,n:4,c:1},ms:500},{to:{c:20},ms:6000},{to:{c:2},ms:900}];},
  draw:function(F,P){var k=P.k,n=P.n,c=P.c,sl=n+k-1,tot=C(sl,k);
   var rng=[];for(var q=0;q<sl;q++)rng.push(q);var all=combosOf(rng,k),pos=all[Math.min(c,all.length)-1]||[];
   var isStar=[];for(var i=0;i<sl;i++)isStar.push(pos.indexOf(i)>=0);
   var counts=[],f=0;for(i=0;i<n;i++)counts.push(0);var str="";
   for(i=0;i<sl;i++){if(isStar[i]){counts[f]++;str+="★";}else{f++;str+="|";}}
   F.text(170,15,pl(k,"star","stars")+" (scoops) and "+pl(n-1,"bar","bars")+" in "+pl(sl,"place","places"),"g-txt");
   var cw=30,x0=170-sl*cw/2,y0=26;f=0;
   for(i=0;i<sl;i++){var xx=x0+i*cw;F.rect(xx+1,y0,cw-2,30,"g-slot",3);
     if(isStar[i]){F.text(xx+cw/2,y0+22,"★","g-readA").setAttribute("style","font-size:19px");F.text(xx+cw/2,y0+42,String(f+1),"g-lbl");}
     else{F.seg(xx+cw/2,y0+4,xx+cw/2,y0+26,"g-tan");f++;}}
   if(sl===0)F.text(170,y0+20,"no places: the only choice is to take nothing","g-lbl");
   var colW=Math.min(68,330/n),cx0=170-n*colW/2;
   for(i=0;i<n;i++){var cx=cx0+(i+0.5)*colW;
     for(var s=0;s<counts[i];s++)F.circ(cx,200-s*19,8,"g-token");
     F.text(cx,222,(i+1)+". "+FLAV[i],"g-lbl");F.text(cx,234,"× "+counts[i],counts[i]?"g-readA":"g-lbl");}
   var parts=[];counts.forEach(function(v,i){if(v)parts.push(v+" "+FLAV[i]);});
   var desc=(str||"an empty row")+" = "+(parts.length?parts.join(", "):"no scoops");
   var head=pl(k,"scoop","scoops")+(k===1?" (item)":" (items)")+" from "+pl(n,"flavour","flavours")+(n===1?" (type)":" (types)")+": "+pl(k,"star","stars")+" and "+pl(n-1,"bar","bars")+" in "+pl(sl,"place","places")+", <b>"+Cs(sl,k)+" = "+fmt(tot)+"</b>.";
   var extra=k===0?"<br>With 0 scoops there is exactly 1 choice: take nothing.":n===1?"<br>With 1 flavour there are no bars, so there is exactly 1 choice.":"";
   return {box:"C("+n+" + "+k+" − 1, "+k+") = "+Cs(sl,k)+" = "+fmt(tot),
    html:head+extra+"<br>Choice "+c+" of "+fmt(tot)+": "+desc+"."};}},

 which:{aria:"interactive table: which counting formula to use",frame:{canvas:true,height:268},
  sliders:[{id:"n",min:1,max:10,step:1,value:7,dec:0},{id:"k",min:0,max:8,step:1,value:2,dec:0}],
  choice:{id:"t",label:"type of choice",options:["ordered, repeats","ordered, no repeats","unordered, repeats","unordered, no repeats"],value:"unordered, repeats"},
  fix:function(P,set){var n=Math.max(1,Math.min(10,Math.round(P.n))),k=Math.max(0,Math.min(8,Math.round(P.k)));if(P.t.indexOf("no repeats")>=0&&k>n)k=n;set("n",n);set("k",k);},
  tour:function(){return [{to:{n:7,k:2},ms:500},{to:{k:5},ms:1500},{to:{n:10},ms:1500},{to:{n:7,k:2},ms:1500}];},
  draw:function(F,P){var n=P.n,k=P.k,t=P.t,ord=t.indexOf("unordered")<0,rep=t.indexOf("no repeats")<0;
   var X0=92,CW=120,Y0=40,RH=86;
   F.text(X0+CW/2,30,"repeats allowed","g-txt");F.text(X0+CW*1.5+4,30,"no repeats","g-txt");
   F.text(84,Y0+RH/2-2,"order","g-txt","end");F.text(84,Y0+RH/2+11,"matters","g-txt","end");
   F.text(84,Y0+RH*1.5-2,"order does","g-txt","end");F.text(84,Y0+RH*1.5+11,"not matter","g-txt","end");
   var cells=[[true,true,[["n"],["k","sup"]],"permutations"],[true,false,[["n","sup"],["P"],["k","sub"]],"permutations"],[false,true,[["C(n + k − 1, k)"]],"Key idea 6"],[false,false,[["C(n, k)"]],"Key idea 1"]];
   var rich=function(x,y,parts,cls){var t=F.text(x,y,"",cls),cur=0;parts.forEach(function(p){var sh=p[1]==="sup"?-5:p[1]==="sub"?3:0,a={dy:sh-cur};if(p[1])a["font-size"]="8.5px";F.el("tspan",a,t,p[0]);cur=sh;});return t;};
   var val=ord?(rep?Math.pow(n,k):Pm(n,k)):(rep?C(n+k-1,k):C(n,k));
   cells.forEach(function(c){var on=c[0]===ord&&c[1]===rep,x=X0+(c[1]?0:CW+4),y=Y0+(c[0]?0:RH+4);
     F.rect(x,y,CW,RH,on?"g-shadeA":"g-rule",5);
     rich(x+CW/2,y+26,c[2],on?"g-readA":"g-read");F.text(x+CW/2,y+40,c[3],"g-lbl");
     if(on){var bt=F.text(x+CW/2,y+66,"= "+fmt(val),"g-big");if(fmt(val).length>7)bt.setAttribute("style","font-size:14px");}});
   var ex,form,words;
   if(ord&&rep){words="Order matters, repeats allowed";form=I("n")+"<sup>"+I("k")+"</sup> = "+n+"<sup>"+k+"</sup> = "+fmt(val);ex="e.g. a code of "+pl(k,"character","characters")+", each chosen from "+pl(n,"symbol","symbols");}
   else if(ord){words="Order matters, no repeats";form=Ph(n,k)+" = "+(k>=2?Array.apply(null,Array(k)).map(function(_,i){return n-i;}).join(" × ")+" = ":"")+fmt(val);ex="e.g. "+pl(k,"different prize","different prizes")+" for "+k+" of "+n+(n===1?" person":" people");}
   else if(rep){words="Order does not matter, repeats allowed";form="C("+n+" + "+k+" − 1, "+k+") = "+Cs(n+k-1,k)+" = "+fmt(val);ex="e.g. "+pl(k,"scoop","scoops")+" from "+pl(n,"flavour","flavours");}
   else {words="Order does not matter, no repeats";form=Cs(n,k)+" = "+fmt(val);ex="e.g. a team of "+k+" from "+n+(n===1?" person":" people");}
   if(k===0)ex="choosing nothing: there is exactly 1 way";
   var note=rep?"":"<br>Without repeats, "+I("k")+" cannot be more than "+I("n")+".";
   return {box:(ord?"order: yes":"order: no")+", "+(rep?"repeats: yes":"repeats: no")+"  →  "+fmt(val),
    html:words+": <b>"+form+"</b>.<br>"+ex.charAt(0).toUpperCase()+ex.slice(1)+"."+note};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_c2" */
  var mark='[data-s67="s6_m5_c2"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
