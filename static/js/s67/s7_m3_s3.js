/* s7_m3_s3: the graphs of S7_M3_S3, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
    (def.sliders||[]).forEach(function(s){outs[s.id].textContent=s.fmt?s.fmt(P[s.id]):num(P[s.id],s.dec==null?2:s.dec);});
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
var EXPLORERS=(function(){
 function combF(n,k){if(k<0||k>n)return 0;if(k>n-k)k=n-k;var r=1;for(var i=1;i<=k;i++)r=r*(n-k+i)/i;return r;}
 function pmf(n,p,k){if(k<0||k>n)return 0;return combF(n,k)*Math.pow(p,k)*Math.pow(1-p,n-k);}
 /* P(X <= k) and P(X >= k), each summed from its own tail so small tails stay accurate */
 function le(n,p,k){if(k<0)return 0;if(k>=n)return 1;var s=0;for(var i=0;i<=k;i++)s+=pmf(n,p,i);return Math.min(1,s);}
 function ge(n,p,k){if(k<=0)return 1;if(k>n)return 0;var s=0;for(var i=k;i<=n;i++)s+=pmf(n,p,i);return Math.min(1,s);}
 function dec(intNum,d){var s=String(intNum);while(s.length<=d)s="0"+s;var a=s.slice(0,s.length-d),b=s.slice(s.length-d).replace(/0+$/,"");return b?a+"."+b:a;}
 function I(s){return "<i>"+s+"</i>";}
 var H0="H₀",H1="H₁",P0="<i>p</i>₀";
 /* a probability as printed: "= 1", "< 0.0001", "≈ 0.0154"; with 6 d.p. when 4 d.p. would make a comparison with L look wrong */
 function digits(v,L){if(L==null)return 4;var r=Math.round(v*1e4)/1e4;if(Math.abs(r-L)<1e-12&&Math.abs(v-L)>1e-12)return 6;if((r<=L+1e-12)!==(v<=L+1e-12))return 6;return 4;}
 function pv(v,L){if(v>=1-1e-12)return {rel:"=",s:"1"};if(v<5e-5)return {rel:"<",s:"0.0001"};if(v>0.99995)return {rel:">",s:"0.9999"};var d=digits(v,L);return {rel:"≈",s:v.toFixed(d)};}
 function eq(v,L){var o=pv(v,L);return o.rel+" "+o.s;}
 function cmp(v,L){return v<=L+1e-12?"≤":">";}
 function lvS(pc){return dec(pc,2);}          /* 5 -> "0.05" */
 function halfS(pc){return dec(pc*5,3);}      /* 5 -> "0.025" */
 function px(s){return s.replace(/\bX\b/g,"<i>X</i>").replace(/</g,"&lt;").replace(/&lt;(\/?)(i|b)>/g,"<$1$2>");}
 function snap(P,set,nmin,nmax){var n=Math.max(nmin,Math.min(nmax,Math.round(P.n)));set("n",n);var P100=Math.max(5,Math.min(95,Math.round(P.p*20)*5));set("p",P100/100);if(P.k!=null)set("k",Math.max(0,Math.min(n,Math.round(P.k))));return {n:n,P100:P100,p:P100/100};}
 /* bar chart of B(n, p0) in canvas mode */
 var X0=48,X1=330,YT=30,YB=206;
 function niceMax(m){var L=[0.05,0.1,0.15,0.2,0.25,0.3,0.4,0.5,0.6,0.8,1];for(var i=0;i<L.length;i++)if(m<=L[i]+1e-12)return L[i];return 1;}
 function chart(F,n,P100,cls,mark){
  var p=P100/100,vals=[];for(var k=0;k<=n;k++)vals.push(pmf(n,p,k));
  var ym=niceMax(Math.max.apply(null,vals)),st=ym<=0.2?0.05:(ym<=0.6?0.1:0.2),w=(X1-X0)/(n+1);
  function sy(v){return YB-v/ym*(YB-YT);}
  for(var t=0;t<=ym+1e-9;t+=st){var yy=sy(t);F.seg(X0-6,yy,X1,yy,"g-grid");F.text(X0-9,yy+3.3,(Math.round(t*100)/100).toString(),"g-lbl","end");}
  F.seg(X0-6,YB,X1+4,YB,"g-axis");F.seg(X0-6,YB,X0-6,YT-10,"g-axis");
  F.text(8,16,"P(X = k)","g-name","start");F.text(X1+6,YB+26,"k","g-name","end");
  var every=n<=15?1:(n<=30?2:(n<=50?5:10));
  for(var k2=0;k2<=n;k2++){var cx=X0+w*(k2+0.5),bw=Math.max(2,w*0.72),hgt=Math.max(0,YB-sy(vals[k2]));
   F.rect(cx-bw/2,YB-hgt,bw,hgt,cls(k2)+(mark===k2?" g-barMax":""),0);
   if(k2%every===0||k2===mark)F.text(cx,YB+12,String(k2),mark===k2?"g-readB":"g-lbl","middle");}
  var e=n*p,xl=X0+w*(e+0.5);F.seg(xl,YT-4,xl,YB,"g-dash");
  F.text(330,16,"B("+n+", "+dec(P100,2)+")","g-readA","end");
  return {sx:function(k){return X0+w*(k+0.5);},sy:sy,vals:vals};
 }
 function off(){return "g-barOff";}
 var hyp={">":"&gt;","<":"&lt;","≠":"≠"};
 function opOf(c){return c.indexOf(">")>=0?">":(c.indexOf("<")>=0?"<":"≠");}
 var pSl={id:"p",label:P0,min:.05,max:.95,step:.05,value:.5,dec:2};

 /* two-tailed p-value: double the smaller tail */
 function twoTail(n,p,k){var lo=le(n,p,k),hi=ge(n,p,k);return lo<hi?{side:"≤",t:lo}:{side:"≥",t:hi};}
 function dbl(t,L){/* p-value = 2 × the unrounded tail, rounded once (the tail is printed with one more decimal) */
  if(t<5e-5)return {tS:"< 0.0001",pS:"< 0.0002",pval:2*t,tiny:true,line:"2 × (less than 0.0001) < 0.0002"};
  var d=4;if(Math.abs(2*t-L)<5e-5)d=6;
  var ps=(2*t).toFixed(d);
  return {tS:"≈ "+t.toFixed(d),pS:"≈ "+ps,pval:2*t,line:"2 × "+t.toFixed(d+1)+" ≈ "+ps};}

 return {
 /* ---------- Key idea 1: H0, H1 and the test statistic ---------- */
 test_setup:{aria:"interactive bar chart of the binomial distribution B(n, p0) of the test statistic if H0 is true, with the values that count as evidence against H0 shaded",frame:{canvas:true,height:268},
  sliders:[{id:"n",label:I("n"),min:5,max:40,step:1,value:18,dec:0},{id:"p",label:P0,min:.05,max:.95,step:.05,value:.5,dec:2}],
  choice:{id:"h",label:"alternative hypothesis H₁",options:["p > p₀","p < p₀","p ≠ p₀"],value:"p > p₀"},
  fix:function(P,set){snap(P,set,5,40);},
  tour:function(){return [{to:{n:18,p:.5}},{to:{p:.3},ms:1600},{to:{n:30},ms:1600},{to:{p:.8},ms:2000},{to:{n:18,p:.5},ms:1600}];},
  draw:function(F,P){var n=P.n,P100=Math.round(P.p*100),ps=dec(P100,2),op=opOf(P.h),E=n*P100;
   var e=E/100,Es=dec(E,2);
   var on=op===">"?function(k){return k>e+1e-9;}:op==="<"?function(k){return k<e-1e-9;}:function(k){return Math.abs(k-e)>1e-9;};
   chart(F,n,P100,function(k){return on(k)?"g-barOn":"g-barOff";});
   var tail=op==="≠"?"two-tailed":"one-tailed";
   var side=op===">"?"<b>Large values</b> of "+I("X")+" (above "+Es+") are evidence against "+H0+": the further right, the stronger the evidence."
    :op==="<"?"<b>Small values</b> of "+I("X")+" (below "+Es+") are evidence against "+H0+": the further left, the stronger the evidence."
    :"<b>Small and large values</b> of "+I("X")+" (far from "+Es+" on either side) are evidence against "+H0+".";
   var html="Null hypothesis "+H0+": "+I("p")+" = "+ps+". Alternative hypothesis "+H1+": "+I("p")+" "+hyp[op]+" "+ps+" ("+tail+").<br>Test statistic "+I("X")+" = number of successes in "+n+" trials. If "+H0+" is true, "+I("X")+" ~ B("+n+", "+ps+"), with expected value "+I("n")+P0+" = "+n+" × "+ps+" = "+Es+".<br>"+side;
   return {box:"H₀: p = "+ps+", H₁: p "+op+" "+ps+" ("+tail+")",html:html};}},

 /* ---------- Key idea 2: the p-value ---------- */
 p_value:{aria:"interactive bar chart of B(n, p0) with the observed value outlined and the tail that gives the p-value shaded",frame:{canvas:true,height:268},
  sliders:[{id:"n",label:I("n"),min:5,max:50,step:1,value:18,dec:0},{id:"p",label:P0,min:.05,max:.95,step:.05,value:.5,dec:2},{id:"k",label:"observed "+I("k"),min:0,max:50,step:1,value:14,dec:0}],
  choice:{id:"h",label:"alternative hypothesis H₁",options:["p > p₀","p < p₀"],value:"p > p₀"},
  fix:function(P,set){snap(P,set,5,50);},
  tour:function(){return [{to:{n:18,p:.5,k:11}},{to:{k:12}},{to:{k:13}},{to:{k:14}},{to:{k:15}},{to:{k:14},ms:1000}];},
  draw:function(F,P){var n=P.n,P100=Math.round(P.p*100),p=P100/100,ps=dec(P100,2),k=P.k,op=opOf(P.h),E=n*P100,Es=dec(E,2);
   var up=op===">",v=up?ge(n,p,k):le(n,p,k);
   chart(F,n,P100,function(j){return (up?j>=k:j<=k)?"g-barOn":"g-barOff";},k);
   var sym=up?"P(X ≥ "+k+")":"P(X ≤ "+k+")",calc=up?(k>=1?" = 1 − P(X ≤ "+(k-1)+")":""):"";
   var html=H0+": "+I("p")+" = "+ps+", "+H1+": "+I("p")+" "+hyp[op]+" "+ps+". If "+H0+" is true, "+I("X")+" ~ B("+n+", "+ps+"), expected value "+Es+".<br>";
   html+="Observed "+I("k")+" = "+k+": <b>p-value = "+px(sym+calc)+" "+eq(v)+"</b>.<br>";
   [5,1].forEach(function(pc){var L=pc/100,r=v<=L+1e-12;
    html+="At the "+pc+" % level: p-value "+eq(v,L).replace("<","&lt;").replace(">","&gt;")+" "+(r?"≤":"&gt;")+" "+lvS(pc)+", so <b>"+(r?"reject "+H0+"</b> (the result is significant at "+pc+" %)":"accept "+H0+"</b> (not enough evidence against it)")+".<br>";});
   var wrong=up?(k*100<=E):(k*100>=E);
   if(!wrong)html=html.replace(/<br>$/,"");
   if(wrong)html+="The observed value is not "+(up?"above":"below")+" the expected value "+Es+", so these data give no evidence for "+H1+".";
   var o5=pv(v,0.05);
   return {box:"p-value = "+sym+" "+o5.rel+" "+o5.s+(v<=0.05+1e-12?": reject H₀ at 5 %":": accept H₀ at 5 %"),html:html};}},

 /* ---------- Key idea 3: critical region and critical value ---------- */
 critical_region:{aria:"interactive bar chart of B(n, p0) with the critical region shaded for the chosen significance level",frame:{canvas:true,height:268},
  sliders:[{id:"n",label:I("n"),min:5,max:50,step:1,value:18,dec:0},{id:"p",label:P0,min:.05,max:.95,step:.05,value:.5,dec:2},{id:"L",label:"level",min:1,max:10,step:1,value:5,dec:0,fmt:function(v){return Math.round(v)+" %";}}],
  choice:{id:"h",label:"alternative hypothesis H₁",options:["p > p₀","p < p₀"],value:"p > p₀"},
  fix:function(P,set){snap(P,set,5,50);set("L",Math.max(1,Math.min(10,Math.round(P.L))));},
  tour:function(){return [{to:{n:18,p:.5,L:5}},{to:{L:1},ms:1600},{to:{L:10},ms:2200},{to:{L:5},ms:1400}];},
  draw:function(F,P){var n=P.n,P100=Math.round(P.p*100),p=P100/100,ps=dec(P100,2),pc=P.L,L=pc/100,Ls=lvS(pc),op=opOf(P.h),up=op===">";
   var c=null,j;
   if(up){for(j=1;j<=n;j++){if(ge(n,p,j)<=L+1e-12){c=j;break;}}}
   else{for(j=n-1;j>=0;j--){if(le(n,p,j)<=L+1e-12){c=j;break;}}}
   var g=chart(F,n,P100,function(k){return c===null?"g-barOff":((up?k>=c:k<=c)?"g-barOn":"g-barOff");});
   var html=H0+": "+I("p")+" = "+ps+", "+H1+": "+I("p")+" "+hyp[op]+" "+ps+", significance level "+pc+" %. If "+H0+" is true, "+I("X")+" ~ B("+n+", "+ps+").<br>",box;
   if(c===null){
    var vEnd=up?ge(n,p,n):le(n,p,0),sEnd=up?"P(X ≥ "+n+")":"P(X ≤ 0)";
    html+="<b>No critical region</b>: even "+px(sEnd)+" "+eq(vEnd,L)+" &gt; "+Ls+", so "+H0+" can never be rejected with "+n+" trials at this level.";
    box="no critical region at this level";
   } else {
    var inS=up?"P(X ≥ "+c+")":"P(X ≤ "+c+")",outS=up?"P(X ≥ "+(c-1)+")":"P(X ≤ "+(c+1)+")";
    var vin=up?ge(n,p,c):le(n,p,c),vout=up?ge(n,p,c-1):le(n,p,c+1);
    F.text(g.sx(c),Math.max(YT+6,g.sy(g.vals[c])-6),"c = "+c,"g-readA g-halo",g.sx(c)>300?"end":(g.sx(c)<70?"start":"middle"));
    html+=px(outS)+" "+eq(vout,L)+" &gt; "+Ls+", too large; "+px(inS)+" "+eq(vin,L)+" "+cmp(vin,L)+" "+Ls+".<br><b>Critical region "+px(up?"X ≥ "+c:"X ≤ "+c)+"</b>; critical value "+c+"; actual significance level "+eq(vin)+".";
    box="critical region "+(up?"X ≥ ":"X ≤ ")+c+", actual level "+eq(vin);
   }
   return {box:box,html:html};}},

 /* ---------- Key idea 4: two-tailed tests ---------- */
 two_tailed:{aria:"interactive bar chart of B(n, p0) with both parts of a two-tailed critical region shaded and the observed value outlined",frame:{canvas:true,height:268},
  sliders:[{id:"n",label:I("n"),min:10,max:60,step:1,value:50,dec:0},{id:"p",label:P0,min:.05,max:.95,step:.05,value:.3,dec:2},{id:"k",label:"observed "+I("k"),min:0,max:60,step:1,value:22,dec:0}],
  choice:{id:"lv",label:"significance level",options:["5 %","1 %"],value:"5 %"},
  fix:function(P,set){snap(P,set,10,60);},
  tour:function(){return [{to:{n:50,p:.3,k:22}},{to:{k:24},ms:1400},{to:{k:9},ms:2200},{to:{k:7},ms:1200},{to:{k:22},ms:1800}];},
  draw:function(F,P){var n=P.n,P100=Math.round(P.p*100),p=P100/100,ps=dec(P100,2),k=P.k,pc=P.lv.charAt(0)==="5"?5:1,L=pc/100,h=L/2,hS=halfS(pc),Ls=lvS(pc);
   var a=null,b=null,j;
   for(j=0;j<=n;j++){if(le(n,p,j)<=h+1e-12)a=j;else break;}
   for(j=n;j>=0;j--){if(ge(n,p,j)<=h+1e-12)b=j;else break;}
   chart(F,n,P100,function(x){return ((a!==null&&x<=a)||(b!==null&&x>=b))?"g-barOn":"g-barOff";},k);
   var html=H0+": "+I("p")+" = "+ps+", "+H1+": "+I("p")+" ≠ "+ps+". At the "+pc+" % level, each tail may hold at most "+hS+".<br>";
   if(a===null)html+="No lower part: even "+px("P(X ≤ 0)")+" "+eq(le(n,p,0),h)+" &gt; "+hS+".<br>";
   else html+="Lower part: "+px("P(X ≤ "+a+")")+" "+eq(le(n,p,a),h)+" ≤ "+hS+", but "+px("P(X ≤ "+(a+1)+")")+" "+eq(le(n,p,a+1),h)+" &gt; "+hS+", so "+px("X ≤ "+a)+".<br>";
   if(b===null)html+="No upper part: even "+px("P(X ≥ "+n+")")+" "+eq(ge(n,p,n),h)+" &gt; "+hS+".<br>";
   else html+="Upper part: "+px("P(X ≥ "+b+")")+" "+eq(ge(n,p,b),h)+" ≤ "+hS+", but "+px("P(X ≥ "+(b-1)+")")+" "+eq(ge(n,p,b-1),h)+" &gt; "+hS+", so "+px("X ≥ "+b)+".<br>";
   var reg=(a!==null?"X ≤ "+a:"")+(a!==null&&b!==null?" or ":"")+(b!==null?"X ≥ "+b:""),box;
   if(a===null&&b===null){html+="<b>No critical region</b> at this level.<br>";box="no critical region at "+pc+" %";}
   else{var tot=(a!==null?le(n,p,a):0)+(b!==null?ge(n,p,b):0);
    html+="<b>Critical region "+px(reg)+"</b>; actual significance level "+px((a!==null?"P(X ≤ "+a+")":"")+(a!==null&&b!==null?" + ":"")+(b!==null?"P(X ≥ "+b+")":""))+" "+eq(tot)+".<br>";
    box="critical region "+reg;}
   var tt=twoTail(n,p,k);
   if(tt.t>=0.5){html+="Observed "+I("k")+" = "+k+" is close to the expected value "+dec(n*P100,2)+": both tails are above 0.5, so there is no evidence against "+H0+". <b>Accept "+H0+"</b>.";}
   else{var d=dbl(tt.t,L),r=d.pval<=L+1e-12;
    html+="Observed "+I("k")+" = "+k+": the smaller tail is "+px("P(X "+tt.side+" "+k+")")+" "+d.tS+"; <b>p-value "+(d.tiny?"&lt; 0.0002":"= "+d.line)+"</b> "+(r?"≤ ":"&gt; ")+Ls+", so <b>"+(r?"reject":"accept")+" "+H0+"</b> ("+k+(r?" is":" is not")+" in the critical region).";}
   return {box:box,html:html};}},

 /* ---------- Key idea 5: the five steps ---------- */
 full_test:{aria:"interactive bar chart of B(n, p0) with the tail of the p-value shaded and the five steps of the test written out",frame:{canvas:true,height:268},
  sliders:[{id:"n",label:I("n"),min:5,max:50,step:1,value:25,dec:0},{id:"p",label:P0,min:.05,max:.95,step:.05,value:.8,dec:2},{id:"k",label:"observed "+I("k"),min:0,max:50,step:1,value:16,dec:0}],
  choice:{id:"h",label:"alternative hypothesis H₁",options:["p > p₀","p < p₀","p ≠ p₀"],value:"p < p₀"},
  fix:function(P,set){snap(P,set,5,50);},
  tour:function(){return [{to:{n:25,p:.8,k:16}},{to:{k:18},ms:1400},{to:{k:14},ms:1800},{to:{k:16},ms:1200}];},
  draw:function(F,P){var n=P.n,P100=Math.round(P.p*100),p=P100/100,ps=dec(P100,2),k=P.k,op=opOf(P.h),L=0.05;
   var html="<b>Step 1:</b> "+I("p")+" = probability of a success. "+H0+": "+I("p")+" = "+ps+", "+H1+": "+I("p")+" "+hyp[op]+" "+ps+".<br><b>Step 2:</b> if "+H0+" is true, "+I("X")+" ~ B("+n+", "+ps+").<br>";
   var v,step3,shade,p4,bx;
   if(op==="≠"){var tt=twoTail(n,p,k);
    if(tt.t>=0.5){v=1;p4="= 1";step3="both tails are above 0.5 ("+k+" is close to the expected value "+dec(n*P100,2)+"), so the p-value is 1.";}
    else{var d=dbl(tt.t,L);v=d.pval;p4=d.pS;step3="the smaller tail is "+px("P(X "+tt.side+" "+k+")")+" "+d.tS+"; p-value "+(d.tiny?"&lt; 0.0002":"= "+d.line)+".";}
    shade=function(j){return tt.t<0.5&&(tt.side==="≥"?j>=k:j<=k);};bx="two-tailed p-value "+p4;}
   else{var up=op===">";v=up?ge(n,p,k):le(n,p,k);var sym=up?"P(X ≥ "+k+")":"P(X ≤ "+k+")";p4=eq(v,L);step3="p-value = "+px(sym)+(up&&k>=1?" = 1 − "+px("P(X ≤ "+(k-1)+")"):"")+" "+p4+".";bx="p-value = "+sym+" "+p4;
    shade=function(j){return up?j>=k:j<=k;};}
   chart(F,n,P100,function(j){return shade(j)?"g-barOn":"g-barOff";},k);
   var r=v<=L+1e-12;
   html+="<b>Step 3:</b> "+step3+"<br><b>Step 4:</b> p-value "+p4.replace("<","&lt;").replace(">","&gt;")+" "+(r?"≤":"&gt;")+" 0.05, so <b>"+(r?"reject":"accept")+" "+H0+"</b>.<br><b>Step 5:</b> there is "+(r?"":"not ")+"enough evidence at the 5 % level that "+I("p")+" "+hyp[op]+" "+ps+".";
   return {box:bx+(r?": reject H₀":": accept H₀"),html:html};}}
 };
})();

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s7_m3_s3" */
  var mark='[data-s67="s7_m3_s3"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
