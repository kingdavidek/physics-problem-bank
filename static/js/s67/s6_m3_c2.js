/* s6_m3_c2: the graphs of S6_M3_C2, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
function fmt(v){var s=String(Math.round(v));if(s.length<5)return s;return s.replace(/\B(?=(\d{3})+(?!\d))/g," ");}
function pl(v,one,many){return fmt(v)+" "+(v===1?one:many);}
/* n choose k, written as a binomial coefficient in the html readouts */
function B(n,k){return "<span class=\"bn\"><span>"+n+"</span><span>"+k+"</span></span>";}
function sig3(x){if(x===0)return "0";if(x===1)return "1";var d=Math.max(0,2-Math.floor(Math.log10(Math.abs(x))));return x.toFixed(d);}
function gcd(a,b){while(b){var t=a%b;a=b;b=t;}return a;}
function prob(a,b){if(a===0)return "0";if(a===b)return "1";var g=gcd(a,b),s=fmt(a)+"/"+fmt(b);if(g>1)s+=" = "+fmt(a/g)+"/"+fmt(b/g);return s+" ≈ "+sig3(a/b);}
function combosOf(arr,k){var out=[];(function rec(st,cur){if(cur.length===k){out.push(cur.slice());return;}for(var i=st;i<arr.length;i++){cur.push(arr[i]);rec(i+1,cur);cur.pop();}})(0,[]);return out;}
function permsOf(arr){if(arr.length<=1)return [arr.slice()];var out=[];arr.forEach(function(x,i){var rest=arr.slice(0,i).concat(arr.slice(i+1));permsOf(rest).forEach(function(p){out.push([x].concat(p));});});return out;}
function downProd(n,k){if(k===0)return "";var t=[];for(var i=0;i<k;i++)t.push(n-i);return t.join(" × ");}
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
   var word=function(a){return a.length?a.join(""):"none";};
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
   var first;
   if(k===0)first="Choosing 0 letters: there is <b>1</b> way, choose nothing. With 0! = 1, "+B(n,0)+" = 1 ÷ 1 = <b>1</b>.";
   else if(k===1)first="<b>"+n+"</b> ordered choices of 1 letter. Each group has 1! = 1 order, so "+n+" ÷ 1 = "+n+" groups: <b>"+B(n,1)+" = "+n+"</b>.";
   else first="<b>"+downProd(n,k)+" = "+fmt(nP)+"</b> ordered choices. Each group of "+k+" letters appears in "+k+"! = "+pl(kf,"order","orders")+", so "+fmt(nP)+" ÷ "+fmt(kf)+" = "+pl(nc,"group","groups")+": <b>"+B(n,k)+" = "+fmt(nc)+"</b>.";
   var html=first;
   if(k===n)html+="<br>Choosing all "+n+" letters gives exactly 1 group.";
   html+="<br>Highlighted: group "+g+" of "+nc+", "+setTxt+".";
   return {box:pl(nP,"ordered choice","ordered choices")+" ÷ "+k+"! = "+fmt(nP)+" ÷ "+fmt(kf)+" = "+pl(nc,"group","groups"),html:html};}},

 pascal:{aria:"interactive Pascal's triangle: a number is the sum of the two numbers above it",frame:{canvas:true,height:300},
  sliders:[{id:"n",label:"row <i>n</i>",min:0,max:10,step:1,value:6,dec:0},{id:"k",label:"position <i>k</i>",min:0,max:10,step:1,value:2,dec:0}],
  fix:function(P,set){var n=Math.max(0,Math.min(10,Math.round(P.n)));set("n",n);set("k",Math.max(0,Math.min(n,Math.round(P.k))));},
  tour:function(){return [{to:{n:6,k:2},ms:500},{to:{k:6},ms:2400},{to:{n:10,k:5},ms:2000},{to:{k:0},ms:1800},{to:{n:6,k:2},ms:1600}];},
  draw:function(F,P){var n=P.n,k=P.k,m=n-k,N=Math.max(n,6);
   var dx=Math.min(36,270/N),dy=Math.min(34,240/(N+1)),cx=188,y0=18;
   function X(i,j){return cx+(j-i/2)*dx;}function Y(i){return y0+i*dy;}
   var rw=Math.max(16,Math.min(dx-3,26)),rh=Math.min(dy-3,18);
   var par=[];if(n>0){if(k>0)par.push(k-1);if(k<n)par.push(k);}
   par.forEach(function(j){F.seg(X(n-1,j),Y(n-1)+rh/2,X(n,k),Y(n)-rh/2,"g-brB");});
   for(var i=0;i<=N;i++){
     F.text(4,Y(i)+4,"row "+i,i===n?"g-readA":"g-lbl","start");
     for(var j=0;j<=i;j++){
       if(i===n&&j===k)F.rect(X(i,j)-rw/2,Y(i)-rh/2,rw,rh,"g-fillA",4);
       else if(i===n&&j===m)F.rect(X(i,j)-rw/2,Y(i)-rh/2,rw,rh,"g-posring",4);
       else if(i===n-1&&par.indexOf(j)>=0)F.rect(X(i,j)-rw/2,Y(i)-rh/2,rw,rh,"g-fillB",4);
       F.text(X(i,j),Y(i)+4,String(C(i,j)),(i===n&&(j===k||j===m))?"g-readA":(i===n-1&&par.indexOf(j)>=0)?"g-readB":"g-txt");}
   }
   var v=C(n,k),box,html;
   if(n===0){box="Row 0, position 0: 1, the top of the triangle";
     html="Row 0 is just 1: <b>"+B(0,0)+" = 1</b>. This is the top of the triangle, so there is no row above it.";}
   else if(k===0||k===n){box="Row "+n+", position "+k+": 1 (each row "+(k===0?"starts":"ends")+" with 1)";
     html="Row "+n+", position "+k+": <b>"+B(n,k)+" = 1</b>. It is at the "+(k===0?"start":"end")+" of the row, so there is only one number above it: each row starts and ends with 1.";}
   else{var a=C(n-1,k-1),b=C(n-1,k);box="Row "+n+", position "+k+": "+v+" = "+a+" + "+b;
     html="Row "+n+", position "+k+": <b>"+B(n,k)+" = "+fmt(v)+" = "+a+" + "+b+"</b>, the sum of the two numbers above it in row "+(n-1)+".";}
   if(n>0){if(m===k)html+="<br>This is the middle number of row "+n+": it is its own mirror image.";
     else html+="<br>Symmetry: <b>"+B(n,m)+" = "+fmt(v)+"</b> too (outlined). Choosing "+k+" to take is the same as choosing "+m+" to leave.";}
   return {box:box,html:html};}},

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
   var head=pl(k,"scoop","scoops")+" from "+pl(n,"flavour","flavours")+": "+pl(k,"star","stars")+" and "+pl(n-1,"bar","bars")+" in "+pl(sl,"place","places")+", <b>"+B(n+" + "+k+" − 1",k)+" = "+B(sl,k)+" = "+fmt(tot)+"</b>.";
   var extra=k===0?"<br>With 0 scoops there is exactly 1 choice: take nothing.":n===1?"<br>With 1 flavour there are no bars, so there is exactly 1 choice.":"";
   return {box:pl(k,"star","stars")+" and "+pl(n-1,"bar","bars")+" in "+pl(sl,"place","places")+": "+pl(tot,"choice","choices"),
    html:head+extra+"<br>Choice "+c+" of "+fmt(tot)+": "+desc+"."};}},

 atleast:{aria:"interactive bar of all the committees, split by the number of boys, with the committees you count shaded",frame:{canvas:true,height:268},
  sliders:[{id:"g",label:"girls",min:0,max:8,step:1,value:5,dec:0},{id:"b",label:"boys",min:0,max:8,step:1,value:4,dec:0},{id:"r",label:"committee size",min:1,max:16,step:1,value:3,dec:0},{id:"j",label:"number of boys",min:0,max:16,step:1,value:1,dec:0}],
  choice:{id:"t",label:"which committees to count",options:["exactly","at least","at most"],value:"at least"},
  fix:function(P,set){var g=Math.max(0,Math.min(8,Math.round(P.g))),b=Math.max(0,Math.min(8,Math.round(P.b)));if(g+b<1)g=1;set("g",g);set("b",b);
   var r=Math.max(1,Math.min(g+b,Math.round(P.r)));set("r",r);set("j",Math.max(0,Math.min(r,Math.round(P.j))));},
  tour:function(){return [{to:{g:5,b:4,r:3,j:1},ms:500},{to:{j:2},ms:1300},{to:{j:3},ms:1300},{to:{j:0},ms:1600},{to:{j:1},ms:1200}];},
  draw:function(F,P){var g=P.g,b=P.b,r=P.r,j=P.j,t=P.t,all=C(g+b,r),seg=[];
   var want=function(i){return t==="exactly"?i===j:t==="at least"?i>=j:i<=j;};
   for(var i=0;i<=r;i++)seg.push({i:i,cb:C(b,i),cg:C(g,r-i),v:C(b,i)*C(g,r-i)});
   var x0=14,BW=312,y0=44,BH=40,x=x0,lastX=[-99,-99,-99],lvl=0;
   F.text(170,14,"All committees of "+r+" from "+g+" girls and "+b+" boys: "+fmt(all),"g-txt");
   seg.forEach(function(s){if(!s.v)return;var w=BW*s.v/all,on=want(s.i);
     F.rect(x,y0,w,BH,on?"g-shadeA":"g-rule",0);
     if(!on)F.seg(x,y0,x+w,y0+BH,"g-dash");
     var cx=x+w/2;lvl=0;while(lvl<2&&cx-lastX[lvl]<13)lvl++;lastX[lvl]=cx;
     var ly=y0-5-lvl*9;if(w<12)F.seg(cx,y0,cx,ly+2,"g-grid");
     F.text(cx,ly,String(s.i),on?"g-readA":"g-lbl");x+=w;});
   F.text(x0,y0+BH+12,"number of boys (shaded: counted, greyed: not counted)","g-lbl","start");
   var rows=seg.filter(function(s){return s.v>0;}),ly0=118,rh=Math.min(16,116/Math.max(1,rows.length));
   rows.forEach(function(s,idx){var on=want(s.i);
     F.text(x0,ly0+idx*rh,pl(s.i,"boy","boys")+", "+pl(r-s.i,"girl","girls")+": "+fmt(s.cb)+" × "+fmt(s.cg)+" = "+fmt(s.v)+(on?"":"  (not counted)"),on?"g-readA":"g-lbl","start").setAttribute("style","font-size:11px");});
   var keep=seg.filter(function(s){return want(s.i)&&s.v>0;}),res=keep.reduce(function(a,s){return a+s.v;},0);
   var term=function(s){return B(b,s.i)+" × "+B(g,r-s.i);},nums=function(s){return fmt(s.cb)+" × "+fmt(s.cg);};
   var wj=pl(j,"boy","boys"),line,box;
   if(t==="exactly"){var s=seg[j];
     line="Exactly "+wj+" and "+pl(r-j,"girl","girls")+": "+term(s)+" = "+nums(s)+" = <b>"+fmt(s.v)+"</b>.";
     if(s.v===0)line+=" There "+(s.cb===0?(b===1?"is only 1 boy":"are only "+b+" boys"):(g===1?"is only 1 girl":"are only "+g+" girls"))+", so no committee has this make-up.";
     box="Exactly "+wj+": "+fmt(s.cb)+" × "+fmt(s.cg)+" = "+fmt(s.v)+" of "+fmt(all);}
   else if(t==="at least"){var cut=seg.filter(function(s){return s.i<j&&s.v>0;}),cs=cut.reduce(function(a,s){return a+s.v;},0);
     if(j===0){line="At least 0 boys = all the committees = <b>"+fmt(all)+"</b>: nothing is left out.";box="At least 0 boys: all "+fmt(all);}
     else if(!cut.length){line="Every committee has at least "+wj+", so at least "+wj+" = all = <b>"+fmt(all)+"</b>.";box="At least "+wj+": all "+fmt(all);}
     else if(j>b){line=(b===1?"There is only 1 boy":"There are only "+b+" boys")+", so no committee has at least "+wj+": <b>0</b>.";box="At least "+wj+": 0 of "+fmt(all);}
     else{var name=j===1?"none (no boy)":cut.length===1?pl(cut[0].i,"boy","boys"):"("+cut.map(function(s){return pl(s.i,"boy","boys");}).join(" + ")+")";
       line="At least "+wj+" = all − "+name+" = "+fmt(all)+" − "+(cut.length===1?fmt(cs):"("+cut.map(function(s){return fmt(s.v);}).join(" + ")+")")+" = <b>"+fmt(res)+"</b>.";
       line+="<br>Check, adding the cases: "+(keep.length?keep.map(nums).join(" + ")+" = "+fmt(res):"no committee has at least "+wj+", so 0")+".";
       box="At least "+wj+": "+fmt(all)+" − "+fmt(cs)+" = "+fmt(res)+" of "+fmt(all);}}
   else{if(!keep.length){line="No committee has at most "+wj+", so the answer is <b>0</b>.";}
     else if(res===all){line="Every committee has at most "+wj+", so at most "+wj+" = all = <b>"+fmt(all)+"</b>.";}
     else if(keep.length===1){var s1=keep[0];line="At most "+wj+": only the case with "+pl(s1.i,"boy","boys")+" is possible, "+term(s1)+" = "+nums(s1)+" = <b>"+fmt(res)+"</b>.";}
     else line="At most "+wj+": add the cases "+keep.map(function(s){return s.i;}).join(", ")+" boys: "+keep.map(term).join(" + ")+" = "+keep.map(function(s){return fmt(s.v);}).join(" + ")+" = <b>"+fmt(res)+"</b>.";
     box="At most "+wj+": "+fmt(res)+" of "+fmt(all);}
   var html="All committees of "+r+" from "+(g+b)+": <b>"+B(g+b,r)+" = "+fmt(all)+"</b>.<br>"+line+"<br>Chosen at random: P = "+prob(res,all)+".";
   return {box:box,html:html};}}
};

var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_c2" */
  var mark='[data-s67="s6_m3_c2"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
