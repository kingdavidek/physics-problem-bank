/* s7_m5_q1: the graphs of S7_M5_Q1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- helpers for the sequence explorers (Q1) ---------- */
var SUBD={"0":"₀","1":"₁","2":"₂","3":"₃","4":"₄","5":"₅","6":"₆","7":"₇","8":"₈","9":"₉"};
var SUPD={"0":"⁰","1":"¹","2":"²","3":"³","4":"⁴","5":"⁵","6":"⁶","7":"⁷","8":"⁸","9":"⁹"};
function sb(k){return String(k).split("").map(function(c){return SUBD[c]||c;}).join("");}
function sp(k){return String(k).split("").map(function(c){return SUPD[c]||c;}).join("");}
function U(v,k){return I(v)+sb(k);}
function M(x){return String(x).replace(/-/g,MINUS);}
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a||1;}
function grp(s){/* thin no-break grouping of the integer part when it has 5 or more digits */
  var neg=s.charAt(0)==="-";if(neg)s=s.slice(1);var p=s.split("."),ip=p[0];
  if(ip.length>=5)ip=ip.replace(/\B(?=(\d{3})+(?!\d))/g," ");return (neg?"-":"")+ip+(p.length>1?"."+p[1]:"");}
/* exact fraction p/q -> {s: text, ex: true if the decimal shown is exact} */
function fracTxt(p,q){if(q<0){p=-p;q=-q;}var g=gcd(p,q);p/=g;q/=g;
  if(q===1)return {t:M(grp(String(p))),exact:true,val:p};
  var qq=q,ok=true;while(qq%2===0)qq/=2;while(qq%5===0)qq/=5;ok=(qq===1);
  var v=p/q,d=String(Math.round(v*1e4)/1e4);
  if(ok){var s=String(v);if(s.length<=8)return {t:M(p)+"/"+q+" = "+M(s),exact:true,dec:M(s),val:v};}
  return {t:M(p)+"/"+q+" ≈ "+M(round4(v)),exact:false,dec:M(round4(v)),val:v};}
function round4(v){var r=Math.round(Math.abs(v)*1e4)/1e4;if(r===0)return "0";return (v<0?"-":"")+String(r);}
/* "an + b" with nice signs; v = variable name */
function lin(a,b,v){var s="";if(a!==0)s=(a===1?"":a===-1?MINUS:M(a))+I(v);
  if(b!==0){if(s)s+=(b<0?" "+MINUS+" ":" + ")+Math.abs(b);else s=M(b);}return s||"0";}
/* exact decimals with BigInt: value = X / 10^e */
function bigDec(X,e){var neg=X<0n;if(neg)X=-X;var t=10n**BigInt(e),ip=X/t,fp=X%t;
  var fs=e?fp.toString().padStart(e,"0").replace(/0+$/,""):"";var exact=fs.length<=4,shown;
  if(exact)shown=ip.toString()+(fs?"."+fs:"");
  else{var keep=10n**BigInt(e-4),r=(X+keep/2n)/keep,ip2=r/10000n,f2=(r%10000n).toString().padStart(4,"0").replace(/0+$/,"");shown=ip2.toString()+(f2?"."+f2:"");}
  var isZero=(shown.replace(/[0.]/g,"")==="");
  return {t:(exact?"":"≈ ")+M(grp((neg&&!isZero?"-":"")+shown)),exact:exact,val:(neg?-1:1)*Number(X)/Math.pow(10,e)};}

var EXPLORERS={
 /* Key idea 1: arithmetic sequence, u_n = u_0 + n d, and d from two terms */
 arith:{aria:"points of an arithmetic sequence on a straight line",
  frame:{xmin:-0.5,xmax:10.5,ymin:-40,ymax:40,xstep:1,xlab:2,ystep:10,ylab:10,xname:"n",yname:"uₙ"},
  sliders:[{id:"u0",label:"<i>u</i>₀",min:-10,max:10,step:1,value:-3,dec:0},{id:"d",min:-3,max:3,step:0.5,value:2,dec:1},
           {id:"p",min:0,max:9,step:1,value:2,dec:0},{id:"n",min:0,max:10,step:1,value:6,dec:0}],
  choice:{id:"m",label:"what is given",options:["from u₀ and d","from two terms"],value:"from u₀ and d"},
  fix:function(P,set){set("u0",Math.round(P.u0));set("d",Math.round(P.d*2)/2);set("p",Math.round(P.p));set("n",Math.max(0,Math.min(10,Math.round(P.n))));
   if(P.m.charAt(5)==="t"){if(P.n<1)set("n",1);if(P.p>=P.n)set("p",P.n-1);if(P.p<0)set("p",0);}},
  tour:function(P){return P.m.charAt(5)==="t"?[{to:{p:0,n:1},ms:700},{to:{n:10},ms:2600},{to:{p:6},ms:1600},{to:{p:2,n:7},ms:1400}]:[{to:{n:0},ms:700},{to:{n:10},ms:3000},{to:{d:-1.5},ms:1800},{to:{d:0},ms:1200},{to:{u0:-3,d:2,n:6},ms:1600}];},
  draw:function(F,P){var two=P.m.charAt(5)==="t",u0=P.u0,d=P.d,n=P.n,p=P.p,k,u=function(j){return u0+j*d;};
   showSliders(F,two?[1,1,1,1]:[1,1,0,1]);
   F.line(-0.5,u(-0.5),10.5,u(10.5),"g-dash");
   for(k=0;k<=10;k++)F.dot(k,u(k),"g-dot",3.2);
   var h,bx;
   if(!two){
     if(n<10&&d!==0){F.line(n,u(n),n+1,u(n),"g-run");F.line(n+1,u(n),n+1,u(n+1),d>0?"g-up":"g-down");F.label(n+1,(u(n)+u(n+1))/2,(d>0?"+ ":MINUS+" ")+fx(Math.abs(d),1),"g-lbl",4,3);}
     F.dot(n,u(n),"g-dot2",4.8);
     h=n===0?"<b>"+U("u",0)+" = "+fx(u0,1)+"</b> is the first term.":"<b>"+U("u",n)+" = "+U("u",0)+" + "+(n===1?"":n)+I("d")+"</b> = "+fx(u0,1)+" + "+(n===1?par(d):n+" × "+par(d))+" = <b>"+fx(u(n),1)+"</b>.";
     if(Math.abs(u(n))>40)h+=" (off the graph)";
     h+="<br>"+(d>0?"The terms go up by "+fx(d,1)+" each time: the sequence is increasing.":d<0?"The terms go down by "+fx(-d,1)+" each time: the sequence is decreasing.":I("d")+" = 0: every term is "+fx(u0,1)+" (a constant sequence).");
     bx="uₙ = u₀ + nd with u₀ = "+fx(u0,1)+", d = "+fx(d,1);
   }else{
     var s=n-p;F.dot(p,u(p),"g-dot2",4.8);F.dot(n,u(n),"g-dot2",4.8);
     F.line(p,u(p),n,u(p),"g-run");F.line(n,u(p),n,u(n),d>0?"g-up":d<0?"g-down":"g-run");
     h="From "+U("u",p)+" to "+U("u",n)+" there are "+n+" "+MINUS+" "+p+" = "+s+(s===1?" step":" steps")+": "+(s===1?"":s)+I("d")+" = "+U("u",n)+" "+MINUS+" "+U("u",p)+" = "+fx(u(n),1)+" "+MINUS+" "+par(u(p))+" = "+fx(s*d,1)+(s===1?".":", so <b>"+I("d")+" = "+fx(d,1)+"</b>.");
     if(s===1)h+=" So <b>"+I("d")+" = "+fx(d,1)+"</b>.";
     h+="<br>Back to the first term: "+(p===0?U("u",0)+" = "+fx(u0,1)+" is one of the given terms.":U("u",0)+" = "+U("u",p)+" "+MINUS+" "+(p===1?"":p)+I("d")+" = "+fx(u(p),1)+" "+MINUS+" "+(p===1?par(d):p+" × "+par(d))+" = <b>"+fx(u0,1)+"</b>.");
     if(Math.abs(u(n))>40||Math.abs(u(p))>40)h+=" (A given term is off the graph.)";
     bx="u"+sb(p)+" to u"+sb(n)+": "+s+(s===1?" step, d = "+fx(d,1):" steps, "+s+"d = "+fx(s*d,1)+", d = "+fx(d,1));
   }
   return {box:bx,html:h};}
 },
 /* Key idea 2: geometric sequence u_n = u_0 q^n */
 geom:{aria:"points of a geometric sequence",
  frame:{xmin:-0.5,xmax:8.5,ymin:-60,ymax:60,xstep:1,xlab:1,ystep:10,ylab:20,xname:"n",yname:"uₙ"},
  sliders:[{id:"u0",label:"<i>u</i>₀",min:1,max:10,step:1,value:2,dec:0},{id:"q",min:-2,max:2,step:0.1,value:1.5,dec:1},{id:"n",min:0,max:8,step:1,value:4,dec:0}],
  fix:function(P,set){set("u0",Math.round(P.u0));set("q",Math.round(P.q*10)/10);set("n",Math.max(0,Math.min(8,Math.round(P.n))));},
  tour:function(){return [{to:{n:0},ms:600},{to:{n:8},ms:3000},{to:{q:0.7},ms:1600},{to:{q:-0.8},ms:1600},{to:{q:1.5,n:4},ms:1600}];},
  draw:function(F,P){var u0=P.u0,Q=Math.round(P.q*10),q=Q/10,n=P.n,k;
   var X=function(j){return BigInt(u0)*BigInt(Q)**BigInt(j);},val=function(j){return u0*Math.pow(q,j);};
   if(Q>0)F.path(function(x){return u0*Math.pow(q,x);},"g-curve2",0,8.5);
   for(k=0;k<=8;k++)F.dot(k,val(k),"g-dot",3.2);
   if(n>=1)F.line(n-1,val(n-1),n,val(n),"g-sec");
   F.dot(n,val(n),"g-dot2",4.8);
   var qs=Q<0?"("+fx(q,1)+")":fx(q,1),h;
   if(n===0)h="<b>"+U("u",0)+" = "+u0+"</b> is the first term.";
   else{var v=bigDec(X(n),n);h="<b>"+U("u",n)+" = "+U("u",0)+" × "+I("q")+sp(n)+"</b> = "+u0+" × "+qs+sp(n)+" "+(v.exact?"= ":"")+"<b>"+v.t+"</b>.";if(Math.abs(val(n))>60)h+=" (off the graph)";}
   var pc=Q*10-100;
   if(Q>10)h+="<br>Each term is "+fx(q,1)+" times the one before: an increase of "+pc+" % each step.";
   else if(Q===10)h+="<br>"+I("q")+" = 1: every term is "+u0+" (a constant sequence, 0 % change).";
   else if(Q>0)h+="<br>Each term is "+fx(q,1)+" times the one before: a decrease of "+(-pc)+" % each step.";
   else if(Q===0)h+="<br>"+I("q")+" = 0: every term after "+U("u",0)+" is 0.";
   else if(Q===-10)h+="<br>"+I("q")+" = "+MINUS+"1: the terms alternate between "+u0+" and "+MINUS+u0+".";
   else h+="<br>"+I("q")+" is negative: the sign changes at each step, so the points are not on one curve.";
   return {box:"uₙ = "+u0+" × "+qs+"ⁿ",html:h};}
 },
 /* Key idea 3: limits of u_0 + n d and of a + b q^n */
 limits:{aria:"terms of a sequence for large n and its limit",
  frame:{xmin:-1,xmax:31,ymin:-10,ymax:10,xstep:5,xlab:5,ystep:2,ylab:4,xname:"n",yname:"uₙ"},
  sliders:[{id:"u0",label:"<i>u</i>₀",min:-5,max:5,step:1,value:2,dec:0},{id:"d",min:-2,max:2,step:0.5,value:-0.5,dec:1},
           {id:"a",min:-4,max:4,step:1,value:1,dec:0},{id:"b",min:-4,max:4,step:1,value:3,dec:0},{id:"q",min:-1.5,max:1.5,step:0.1,value:0.7,dec:1},
           {id:"N",label:"last <i>n</i>",min:1,max:30,step:1,value:30,dec:0}],
  choice:{id:"t",label:"type of sequence",options:["arithmetic u₀ + nd","geometric a + b qⁿ"],value:"geometric a + b qⁿ"},
  fix:function(P,set){["u0","a","b"].forEach(function(id){set(id,Math.round(P[id]));});set("d",Math.round(P.d*2)/2);set("q",Math.round(P.q*10)/10);set("N",Math.max(1,Math.min(30,Math.round(P.N))));},
  tour:function(P){return P.t.charAt(0)==="a"?[{to:{N:1},ms:600},{to:{N:30},ms:3000},{to:{d:0.5},ms:1600},{to:{d:0},ms:1200},{to:{d:-0.5},ms:1200}]:[{to:{N:1},ms:600},{to:{N:30},ms:3000},{to:{q:-0.7},ms:1600},{to:{q:1.2},ms:1800},{to:{q:-1.2},ms:1800},{to:{q:0.7},ms:1400}];},
  draw:function(F,P){var ar=P.t.charAt(0)==="a",N=P.N,k,h,bx,off=null,lin=-1;
   showSliders(F,ar?[1,1,0,0,0,1]:[0,0,1,1,1,1]);
   if(ar){var u0=P.u0,d=P.d,u=function(j){return u0+j*d;};
     for(k=0;k<=N;k++){if(Math.abs(u(k))>10){if(off===null)off=k;continue;}lin=k;F.dot(k,u(k),k===N?"g-dot2":"g-dot",k===N?4.4:2.8);}
     if(d===0)F.line(-1,u0,31,u0,"g-dash");
     var form=linr(u0,d);
     h="<b>"+I("u")+"ₙ = "+form+"</b><br>"+U("u",N)+" = "+fx(u0,1)+" + "+N+" × "+par(d)+" = "+fx(u(N),1)+".<br>";
     if(d>0){h+=I("d")+" = "+fx(d,1)+" &gt; 0: the terms grow without bound. No finite limit: "+I("u")+"ₙ <b>tends to +∞</b>.";bx="uₙ = "+strip(form)+": d > 0, tends to +∞";}
     else if(d<0){h+=I("d")+" = "+fx(d,1)+" &lt; 0: the terms go down without bound. No finite limit: "+I("u")+"ₙ <b>tends to "+MINUS+"∞</b>.";bx="uₙ = "+strip(form)+": d < 0, tends to −∞";}
     else{h+=I("d")+" = 0: every term is "+fx(u0,1)+", so the limit is <b>"+fx(u0,1)+"</b>.";bx="uₙ = "+fx(u0,1)+": d = 0, limit "+fx(u0,1);}
   }else{
     var a=P.a,b=P.b,Q=Math.round(P.q*10),q=Q/10,w=function(j){return a+b*Math.pow(q,j);};
     var qs=Q<0?"("+fx(q,1)+")":fx(q,1);
     var form=b===0?fx(a,1):(a!==0?fx(a,1)+(b<0?" "+MINUS+" ":" + "):(b<0?MINUS:""))+(Math.abs(b)===1?"":Math.abs(b)+" × ")+qs+"ⁿ";
     for(k=0;k<=N;k++){if(Math.abs(w(k))>10){if(off===null)off=k;continue;}lin=k;F.dot(k,w(k),k===N?"g-dot2":"g-dot",k===N?4.4:2.8);}
     var lim=null;if(b===0)lim=a;else if(Q===10)lim=a+b;else if(Q>-10&&Q<10)lim=a;
     if(lim!==null)F.line(-1,lim,31,lim,"g-dash");
     /* exact u_N = (a 10^N + b Q^N)/10^N */
     var XN=BigInt(a)*10n**BigInt(N)+BigInt(b)*BigInt(Q)**BigInt(N),v=bigDec(XN,N),vt;
     if(v.exact)vt="= "+v.t;else{var dd=4,fv=w(N);while(dd<8&&Number.isInteger(Math.round(fv*Math.pow(10,dd))/Math.pow(10,dd)))dd++;vt="≈ "+fx(fv,dd);}
     h="<b>"+I("u")+"ₙ = "+form+"</b><br>"+U("u",N)+" "+vt+".<br>";
     if(b===0){h+=I("b")+" = 0: every term is "+fx(a,1)+", so the limit is <b>"+fx(a,1)+"</b>.";bx="uₙ = "+fx(a,1)+": limit "+fx(a,1);}
     else if(Q>10){var pos=b>0;h+=I("q")+" = "+fx(q,1)+" &gt; 1, so "+I("q")+"ⁿ tends to +∞. "+I("b")+" = "+fx(b,1)+" is "+(pos?"positive":"negative")+", so the terms "+(pos?"grow":"go down")+" without bound. No finite limit: "+I("u")+"ₙ <b>tends to "+(pos?"+∞":MINUS+"∞")+"</b>.";bx="uₙ = "+strip(form)+": tends to "+(pos?"+∞":"−∞");}
     else if(Q===10){h+=I("q")+" = 1: every term is "+I("a")+" + "+I("b")+" = "+fx(a+b,1)+". The limit is <b>"+fx(a+b,1)+"</b>.";bx="uₙ = "+strip(form)+" = "+fx(a+b,1)+": limit "+fx(a+b,1);}
     else if(Q===0){h+=I("q")+" = 0: from "+U("u",1)+" on, every term is "+I("a")+" = "+fx(a,1)+". The limit is <b>"+fx(a,1)+"</b>.";bx="uₙ = "+strip(form)+": limit "+fx(a,1);}
     else if(Q>-10&&Q<10){h+=I("q")+" = "+fx(q,1)+" is between "+MINUS+"1 and 1, so "+I("q")+"ⁿ tends to 0 and "+I("u")+"ₙ tends to "+I("a")+". The limit is <b>"+fx(a,1)+"</b>."+(Q<0?" The terms jump above and below "+fx(a,1)+" as they close in.":"");bx="uₙ = "+strip(form)+": limit "+fx(a,1);}
     else if(Q===-10){h+=I("q")+" = "+MINUS+"1: the terms alternate between "+I("a")+" + "+I("b")+" = "+fx(a+b,1)+" and "+I("a")+" "+MINUS+" "+I("b")+" = "+fx(a-b,1)+": <b>no limit</b>.";bx="uₙ = "+strip(form)+": alternates, no limit";}
     else{h+=I("q")+" = "+fx(q,1)+" ≤ "+MINUS+"1: the terms change sign and grow in size: <b>no limit</b>.";bx="uₙ = "+strip(form)+": no limit";}
   }
   /* the first index after the last term inside the window: a term can come back inside when q < −1 */
   if(off!==null)h+=(lin<N?"<br>From "+U("u",lin+1)+" on, all the terms are outside the window.":"<br>Some terms are outside the window.");
   return {box:bx,html:h};}
 },
 /* Key idea 4: simple and compound interest */
 interest:{aria:"simple and compound capital year by year",
  frame:{xmin:-1,xmax:41,ymin:0,ymax:20,xstep:5,xlab:10,ystep:2.5,ylab:5,xname:"n",yname:"thousand €"},
  sliders:[{id:"C",label:"<i>C</i>₀ (€)",min:1000,max:5000,step:500,value:3000,dec:0},{id:"t",label:"<i>t</i> (%)",min:0.5,max:8,step:0.5,value:6,dec:1},{id:"n",min:0,max:40,step:1,value:10,dec:0}],
  fix:function(P,set){set("C",Math.round(P.C/500)*500);set("t",Math.round(P.t*2)/2);set("n",Math.max(0,Math.min(40,Math.round(P.n))));},
  tour:function(){return [{to:{n:0},ms:600},{to:{n:40},ms:4000},{to:{t:3},ms:1600},{to:{t:6,n:10},ms:1600}];},
  draw:function(F,P){var C=P.C,T2=Math.round(P.t*2),t=T2/2,n=P.n,k,q=(200+T2)/200;
   var S=function(j){return C*(200+j*T2)/200;},Cc=function(j){return C*Math.pow(q,j);};
   var Ns=Math.ceil(200/T2-1e-12),exactS=(200%T2===0);
   var Nc=0,A=1n,B=1n,qn=BigInt(200+T2);while(A<2n*B){A*=qn;B*=200n;Nc++;}
   F.line(-1,2*C/1000,41,2*C/1000,"g-dash");F.label(0.2,2*C/1000,"2"+"×"+"C₀ = "+money(2*C)+" €","g-lbl",0,-4);
   for(k=0;k<=40;k++){
     if(k===Ns)F.dot(k,S(k)/1000,"g-open",6.5);if(k===Nc)F.dot(k,Cc(k)/1000,"g-open",6.5);
     F.dot(k,S(k)/1000,"g-dot2",k===n?4.4:2.3);F.dot(k,Cc(k)/1000,"g-dot",k===n?4.4:2.3);}
   F.label(32,S(32)/1000,"simple","g-readB",0,14,"middle");F.label(26,Cc(26)/1000,"compound","g-readA",-4,-8,"end");
   var td=fx(t/100,4),qs=fx(q,4);
   /* 3 decimals when the value is close to a whole number, so the rounding up shows */
   var lnq=function(v){return fx(v,Math.abs(v-Math.round(v))<0.01?3:2);};
   var h="<b>Year "+n+"</b>: simple "+(n===0?money(C)+" €":C+"(1 + "+n+" × "+td+") = <b>"+money(S(n))+" €</b>")+"; compound "+(n===0?money(C)+" €":C+" × "+qs+sp(n)+" ≈ <b>"+money2(Cc(n))+" €</b>")+".";
   if(Cc(n)>20000||S(n)>20000)h+=" (A point is off the graph.)";
   h+="<br>Doubled (at least "+money(2*C)+" €): simple after <b>"+Ns+" years</b> ("+I("n")+" ≥ 1/"+td+(exactS?" = "+Ns+", exactly double":(Math.abs(20000/T2-Math.round(20000/T2))<1e-9?" = ":" ≈ ")+fx(200/T2,2))+")"+(Ns>40?" (off the graph)":"")+"; compound after <b>"+Nc+" years</b> ("+I("n")+" ≥ ln 2 / ln "+qs+" ≈ "+lnq(Math.log(2)/Math.log(q))+", rounded up)"+(Nc>40?" (off the graph)":"")+".";
   if(n===Nc&&n===Ns)h+="<br><span class=\"okc\">Year "+n+": both capitals have just doubled.</span>";
   else if(n===Nc)h+="<br><span class=\"okc\">Year "+n+" is the first year the compound capital has doubled.</span>";
   else if(n===Ns)h+="<br><span class=\"okc\">Year "+n+" is the first year the simple capital has doubled.</span>";
   return {box:"C₀ = "+money(C)+" €, t = "+fx(t,1)+" %: d = "+money(C*T2/200)+" €, q = "+qs,html:h};}
 },
 /* Key idea 5: growth and decay, first n past a level, half-life */
 decay:{aria:"a quantity that grows or decays by a percentage each period, and a level",
  frame:{xmin:-1,xmax:41,ymin:0,ymax:320,xstep:5,xlab:10,ystep:50,ylab:100,xname:"n",yname:"uₙ"},
  sliders:[{id:"t",label:"<i>t</i> (%)",min:0.5,max:30,step:0.5,value:8,dec:1},{id:"L",label:"level <i>L</i>",min:10,max:300,step:10,value:50,dec:0}],
  choice:{id:"m",label:"change",options:["decrease of t %","increase of t %"],value:"decrease of t %"},
  fix:function(P,set){set("t",Math.round(P.t*2)/2);set("L",Math.round(P.L/10)*10);},
  tour:function(){return [{to:{t:2},ms:1600},{to:{t:20},ms:2400},{to:{L:150},ms:1600},{to:{t:8,L:50},ms:1600}];},
  draw:function(F,P){var dec=P.m.charAt(0)==="d",T2=Math.round(P.t*2),t=T2/2,L=P.L,top=dec?200-T2:200+T2,q=top/200,k;
   var val=function(j){return 100*Math.pow(q,j);};
   /* first n with u_n < L (decrease) or u_n > L (increase), exact with BigInt: top^n*100 vs L*200^n */
   var first=null,A=100n,B=BigInt(L),tb=BigInt(top);
   for(k=0;k<=5000;k++){if(dec?A<B:A>B){first=k;break;}A*=tb;B*=200n;}
   F.line(-1,L,41,L,"g-dash");F.label(40.5,L,"L = "+L,"g-lbl",0,-4,"end");
   for(k=0;k<=40;k++){if(k===first)F.dot(k,val(k),"g-open",6.5);F.dot(k,val(k),k===first?"g-dot2":"g-dot",k===first?3.6:2.6);}
   var qs=fx(q,4),r=L/100,rs=fx(r,2),x=Math.log(r)/Math.log(q);
   var exactX=function(y,num,den){var kk=Math.round(y);if(kk<0||Math.abs(y-kk)>1e-6)return false;return BigInt(top)**BigInt(kk)*BigInt(den)===BigInt(num)*200n**BigInt(kk);};
   var h="<b>"+I("q")+" = 1 "+(dec?MINUS:"+")+" "+fx(t/100,4)+" = "+qs+"</b>, so "+I("u")+"ₙ = 100 × "+qs+"ⁿ.<br>";
   var word=dec?"below":"above",sym=dec?"&lt;":"&gt;";
   if(first===0){h+=U("u",0)+" = 100 is already "+word+" "+I("L")+" = "+L+" at "+I("n")+" = 0.";}
   else{var ex=exactX(x,L,100);
     h+=word.charAt(0).toUpperCase()+word.slice(1)+" "+I("L")+" = "+L+" when "+qs+"ⁿ "+sym+" "+rs+". Take ln and divide by ln "+qs+(dec?" &lt; 0 (the inequality reverses)":" &gt; 0")+": "+I("n")+" &gt; ln "+rs+" / ln "+qs+" "+(ex?"= "+Math.round(x):"≈ "+fx(x,2))+". First whole "+I("n")+": <b>"+first+"</b>"+(first>40?" (off the graph)":"")+".";}
   var hl=Math.log(dec?0.5:2)/Math.log(q),exh=dec?exactX(hl,1,2):exactX(hl,2,1);
   if(hl<=40)F.line(hl,0,hl,dec?50:200,"g-sec");
   h+="<br>"+(dec?"Half-life: "+qs+"ⁿ = 1/2 gives "+I("n")+" = ln 0.5 / ln "+qs:"Doubling time: "+qs+"ⁿ = 2 gives "+I("n")+" = ln 2 / ln "+qs)+" "+(exh?"= "+Math.round(hl):"≈ "+fx(hl,2))+" periods.";
   var bx="uₙ = 100 × "+qs+"ⁿ: "+(first===0?word+" "+L+" at n = 0":word+" "+L+" from n = "+first);
   return {box:bx,html:h};}
 }
};
/* helpers for these explorers */
function fx(v,d){var p=Math.pow(10,d==null?2:d),r=Math.round(v*p)/p;if(Math.abs(r)<1e-12)r=0;var s=String(r);if(/e/.test(s))s=r.toFixed(d);return M(grp(s));}
function par(v){return v<0?"("+fx(v,1)+")":fx(v,1);}
function strip(s){return s.replace(/<\/?i>/g,"");}
function linr(c0,c1){var s=c0!==0?fx(c0,1):"";if(c1!==0){var m=Math.abs(c1)===1?"":fx(Math.abs(c1),1);s+=(s?(c1<0?" "+MINUS+" ":" + "):(c1<0?MINUS:""))+m+I("n");}return s||"0";}
function money(v){var r=Math.round(v*100)/100;return Math.abs(r-Math.round(r))<1e-9?M(grp(String(Math.round(r)))):M(grp(r.toFixed(2)));}
function money2(v){return M(grp((Math.round(v*100)/100).toFixed(2)));}
function showSliders(F,use){var ctr=F.svg.parentNode&&F.svg.parentNode.querySelector(".ctrls");if(!ctr)return;for(var i=0;i<use.length;i++)for(var j=0;j<3;j++){var e=ctr.children[3*i+j];if(e)e.style.display=use[i]?"":"none";}}

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m5_q1" */
  var mark='[data-s67="s7_m5_q1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
