/* s6_m3_b1: the graphs of S6_M3_B1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
 var TS=" ";
 function comb(n,k){return Math.round(combF(n,k));}
 function combF(n,k){if(k<0||k>n)return 0;if(k>n-k)k=n-k;var r=1;for(var i=1;i<=k;i++)r=r*(n-k+i)/i;return r;}
 function pmf(n,p,k){if(k<0||k>n)return 0;if(p===0)return k===0?1:0;if(p===1)return k===n?1:0;return combF(n,k)*Math.pow(p,k)*Math.pow(1-p,n-k);}
 function cdf(n,p,k){if(k<0)return 0;if(k>=n)return 1;var s=0;for(var i=0;i<=k;i++)s+=pmf(n,p,i);return Math.min(1,s);}
 function grp(v){var s=String(v);return s.length>3?s.replace(/\B(?=(\d{3})+(?!\d))/g,TS):s;}
 /* exact decimal from an integer numerator over 10^d, trailing zeros trimmed */
 function dec(intNum,d){var s=String(intNum);while(s.length<=d)s="0"+s;var a=s.slice(0,s.length-d),b=s.slice(s.length-d).replace(/0+$/,"");return b?a+"."+b:a;}
 function nd(s){var i=s.indexOf(".");return i<0?0:s.length-i-1;}
 /* 4 d.p. as an integer count of 0.0001 */
 function q4(v){return Math.round(v*1e4+1e-9);}
 function p4(i){var s=String(i);while(s.length<5)s="0"+s;return s.slice(0,s.length-4)+"."+s.slice(s.length-4);} /* always 4 decimals */
 function pstr(P100){return dec(P100,2);} /* p from whole hundredths */
 var SUP=["","","²","³","⁴","⁵","⁶","⁷","⁸","⁹"];
 function pw(b,e){return e===0?"":(e===1?b:b+SUP[e]);}
 function bn(n,k){return "<span class=\"bn\"><span><span>"+n+"</span><span>"+k+"</span></span></span>";}
 function I(s){return "<i>"+s+"</i>";}
 /* bar chart drawn in canvas mode: y-axis left of the k = 0 bar, labelled P(X = k) */
 var X0=46,X1=330,YT=30,YB=206;
 function niceMax(m){var L=[0.05,0.1,0.15,0.2,0.25,0.3,0.4,0.5,0.6,0.8,1];for(var i=0;i<L.length;i++)if(m<=L[i]+1e-12)return L[i];return 1;}
 function chart(F,n,vals,on,ymaxIn){
  var ym=ymaxIn||niceMax(Math.max.apply(null,vals)),st=ym<=0.2?0.05:(ym<=0.6?0.1:0.2),w=(X1-X0)/(n+1);
  function sy(v){return YB-v/ym*(YB-YT);}
  for(var t=0;t<=ym+1e-9;t+=st){var yy=sy(t);F.seg(X0-4,yy,X1,yy,"g-grid");F.text(X0-7,yy+3.3,(Math.round(t*100)/100).toString(),"g-lbl","end");}
  F.seg(X0-4,YB,X1+4,YB,"g-axis");F.seg(X0-4,YB,X0-4,YT-10,"g-axis");
  F.text(6,16,"P(X = k)","g-name","start");F.text(X1+6,YB+26,"k","g-name","end");
  var every=n<=15?1:(n<=20?2:5);
  for(var k=0;k<=n;k++){var cx=X0+w*(k+0.5),bw=Math.max(2,w*0.72),hgt=Math.max(0,YB-sy(vals[k]));
   F.rect(cx-bw/2,YB-hgt,bw,hgt,on&&on(k)?"g-barOn":"g-barOff",0);
   if(k%every===0)F.text(cx,YB+12,String(k),"g-lbl","middle");}
  return {sx:function(k){return X0+w*(k+0.5);},sy:sy,w:w};
 }
 function binVals(n,p){var v=[];for(var k=0;k<=n;k++)v.push(pmf(n,p,k));return v;}

 return {
 /* ---------- Key idea 1: the tree ---------- */
 binom_tree:{aria:"interactive tree diagram of n independent trials with the paths that have exactly k successes highlighted",frame:{canvas:true,height:268},
  sliders:[{id:"n",min:1,max:4,step:1,value:3,dec:0},{id:"p",min:.05,max:.95,step:.05,value:.3,dec:2},{id:"k",min:0,max:4,step:1,value:2,dec:0}],
  fix:function(P,set){var n=Math.max(1,Math.min(4,Math.round(P.n)));set("n",n);set("p",Math.max(5,Math.min(95,Math.round(P.p*20)*5))/100);set("k",Math.max(0,Math.min(n,Math.round(P.k))));},
  tour:function(){return [{to:{n:3,p:.3,k:2}},{to:{k:0}},{to:{k:3}},{to:{n:4,k:2},ms:1600},{to:{p:.5}},{to:{n:3,p:.3,k:2},ms:1600}];},
  draw:function(F,P){var n=P.n,P100=Math.round(P.p*100),Q100=100-P100,k=P.k,p=P100/100,ps=pstr(P100),qs=pstr(Q100);
   var L=1<<n,top=10,span=214,s=span/L,xs=function(j){return 16+j*(222/n);};
   function yNode(j,i){return top+s*Math.pow(2,n-j)*(i+0.5);}
   function cnt(i){var c=0;for(var b=0;b<n;b++)if(((i>>(n-1-b))&1)===0)c++;return c;}
   function word(i){var w="";for(var b=0;b<n;b++)w+=((i>>(n-1-b))&1)===0?"S":"F";return w;}
   var hi=[],segsHi=[];
   for(var j=0;j<n;j++){var m=1<<j,sep=s*Math.pow(2,n-j-1);
    for(var i=0;i<m;i++){var x0=xs(j),y0=yNode(j,i),x1=xs(j+1),yS=yNode(j+1,2*i),yF=yNode(j+1,2*i+1);
     F.seg(x0,y0,x1,yS,"g-line");F.seg(x0,y0,x1,yF,"g-line");
     if(sep>=24){F.text((x0+x1)/2-2,(y0+yS)/2-3,ps,"g-lbl g-halo","middle");F.text((x0+x1)/2-2,(y0+yF)/2+10,qs,"g-lbl g-halo","middle");}}}
   var pathNum=Math.pow(P100,k)*Math.pow(Q100,n-k),pathS=dec(pathNum,2*n);
   for(var i2=0;i2<L;i2++){var c=cnt(i2),y=yNode(n,i2),isOn=(c===k);
    if(isOn){hi.push(word(i2));var ii=i2;for(var jj=n;jj>0;jj--){var par=ii>>1;segsHi.push([xs(jj-1),yNode(jj-1,par),xs(jj),yNode(jj,ii)]);ii=par;}}
    var lp=Math.pow(P100,c)*Math.pow(Q100,n-c),lps=dec(lp,2*n);if(nd(lps)>4)lps=p4(q4(lp/Math.pow(10,2*n)));
    F.text(xs(n)+6,y+3.5,word(i2),isOn?"g-readB":"g-txt","start");
    if(n<=3||isOn)F.text(xs(n)+(n===4?38:32),y+3.5,lps,isOn?"g-readB":"g-lbl","start");}
   segsHi.forEach(function(g){F.seg(g[0],g[1],g[2],g[3],"g-sec");});
   F.circ(xs(0),yNode(0,0),3,"g-dot");
   var cnk=comb(n,k),tot=cnk*pathNum,totS=dec(tot,2*n),approx=nd(totS)>4,totR=approx?p4(q4(tot/Math.pow(10,2*n))):totS;
   var one=(k===0?"":pw(ps,k))+(k>0&&n-k>0?" × ":"")+(n-k===0?"":pw(qs,n-k));
   var pathWord=cnk===1?"1 path":cnk+" paths";
   var lst=hi.join(", ");
   var html="S = success, F = failure. <b>"+pathWord+"</b> with exactly "+k+" success"+(k===1?"":"es")+": "+lst+".<br>Number of paths: "+bn(n,k)+" = "+cnk+".<br>One path: "+one+(one===pathS?"":" = "+pathS)+"."+
    "<br><b>P("+I("X")+" = "+k+") = "+cnk+" × "+pathS+(approx?" ≈ ":" = ")+totR+"</b>"+(P100===50?"<br>With "+I("p")+" = 0.5 every path of the tree has the same probability.":"");
   return {box:"n = "+n+", k = "+k+": "+pathWord+", P(X = "+k+")"+(approx?" ≈ ":" = ")+totR,html:html};}},

 /* ---------- Key idea 2: pdf, cdf and the table ---------- */
 binom_cdf:{aria:"interactive bar chart of a binomial distribution with the bars of an event shaded",frame:{canvas:true,height:268},
  sliders:[{id:"n",min:1,max:20,step:1,value:12,dec:0},{id:"p",min:.05,max:.95,step:.05,value:.35,dec:2},{id:"a",label:"<i>a</i>",min:0,max:20,step:1,value:4,dec:0},{id:"b",label:"<i>b</i> (between)",min:0,max:20,step:1,value:7,dec:0}],
  choice:{id:"q",label:"question",value:"at least a",options:["exactly a","at most a","fewer than a","at least a","more than a","between a and b"]},
  fix:function(P,set){var n=Math.max(1,Math.min(20,Math.round(P.n)));set("n",n);set("p",Math.max(5,Math.min(95,Math.round(P.p*20)*5))/100);
   var a=Math.max(0,Math.min(n,Math.round(P.a)));set("a",a);set("b",Math.max(a,Math.min(n,Math.round(P.b))));},
  tour:function(){return [{to:{n:12,p:.35,a:4,b:7}},{to:{a:2}},{to:{p:.6},ms:1600},{to:{n:20,a:10,b:14},ms:1800},{to:{n:12,p:.35,a:4,b:7},ms:1600}];},
  draw:function(F,P){var n=P.n,P100=Math.round(P.p*100),p=P100/100,a=P.a,b=P.b,q=P.q,vals=binVals(n,p);
   var on,sym,calc,val,words,expl="";
   var C=function(k){return q4(cdf(n,p,k));};
   var nn=String(n);
   if(q==="exactly a"){words="exactly "+a;sym="X = "+a;on=function(k){return k===a;};val=q4(pmf(n,p,a));calc="pdf at "+a;expl="P(X = "+a+") ≈ "+p4(val);}
   else if(q==="at most a"){words="at most "+a;sym="X ≤ "+a;on=function(k){return k<=a;};
    if(a===n){val=10000;calc="certain";expl="P(X ≤ "+nn+") = 1: X can never be more than n = "+nn+".";}else{val=C(a);calc="cdf at "+a;expl="P(X ≤ "+a+") ≈ "+p4(val);}}
   else if(q==="fewer than a"){words="fewer than "+a;
    if(a===0){sym="X < 0";on=function(){return false;};val=0;calc="impossible";expl="Fewer than 0 successes is impossible: the probability is 0.";}
    else{sym="X ≤ "+(a-1);on=function(k){return k<=a-1;};val=C(a-1);calc="cdf at "+(a-1);expl="P(X ≤ "+(a-1)+") ≈ "+p4(val);}}
   else if(q==="at least a"){words="at least "+a;sym="X ≥ "+a;on=function(k){return k>=a;};
    if(a===0){val=10000;calc="certain";expl="P(X ≥ 0) = 1: X is never negative.";}
    else{var c1=C(a-1);val=10000-c1;calc="1 − cdf at "+(a-1);expl="P(X ≥ "+a+") = 1 − P(X ≤ "+(a-1)+") ≈ 1 − "+p4(c1)+" = "+p4(val);}}
   else if(q==="more than a"){words="more than "+a;
    if(a===n){sym="X > "+nn;on=function(){return false;};val=0;calc="impossible";expl="More than n = "+nn+" successes is impossible: the probability is 0.";}
    else{sym="X ≥ "+(a+1);on=function(k){return k>=a+1;};var c2=C(a);val=10000-c2;calc="1 − cdf at "+a;expl="P(X ≥ "+(a+1)+") = 1 − P(X ≤ "+a+") ≈ 1 − "+p4(c2)+" = "+p4(val);}}
   else{words="between "+a+" and "+b+" (both included)";sym=a+" ≤ X ≤ "+b;on=function(k){return k>=a&&k<=b;};
    if(a===0&&b===n){val=10000;calc="certain";expl="P(0 ≤ X ≤ "+nn+") = 1: every value of X is included.";}
    else if(a===0){val=C(b);calc="cdf at "+b;expl="P(0 ≤ X ≤ "+b+") = P(X ≤ "+b+") ≈ "+p4(val);}
    else{var cb=C(b),ca=C(a-1);val=cb-ca;calc="cdf at "+b+" − cdf at "+(a-1);expl="P("+a+" ≤ X ≤ "+b+") = P(X ≤ "+b+") − P(X ≤ "+(a-1)+") ≈ "+p4(cb)+" − "+p4(ca)+" = "+p4(val);}}
   chart(F,n,vals,on);
   F.text(330,16,"B("+n+", "+pstr(P100)+")","g-readA","end");
   var it=function(s){return s.replace(/\bX\b/g,"<i>X</i>");};
   var sure=(calc==="certain"||calc==="impossible");
   var html="“"+words+"” means <b>"+it(sym)+"</b>. "+(sure?"This is <b>"+calc+"</b>.<br>":"On the GDC: <b>"+calc+"</b>.<br>")+it(expl).replace(/≈ ([0-9.]+)$/,"≈ <b>$1</b>").replace(/= ([0-9.]+)$/,"= <b>$1</b>")+(sure?"":".");
   var res=(calc==="certain")?"1":(calc==="impossible"?"0":p4(val));
   return {box:(words.replace(" (both included)",""))+": "+sym+", P "+(calc==="certain"||calc==="impossible"?"= ":"≈ ")+res,html:html};}},

 /* ---------- Key idea 3: expected value, standard deviation, shape ---------- */
 binom_shape:{aria:"interactive bar chart of a binomial distribution B(n, p) with a dashed line at the expected value np",frame:{canvas:true,height:268},
  sliders:[{id:"n",min:1,max:30,step:1,value:12,dec:0},{id:"p",min:0,max:1,step:.05,value:.3,dec:2}],
  fix:function(P,set){set("n",Math.max(1,Math.min(30,Math.round(P.n))));set("p",Math.max(0,Math.min(100,Math.round(P.p*20)*5))/100);},
  tour:function(){return [{to:{n:12,p:.3}},{to:{p:.1}},{to:{p:.5},ms:1800},{to:{p:.9},ms:1800},{to:{n:30},ms:1600},{to:{n:12,p:.3},ms:1600}];},
  draw:function(F,P){var n=P.n,P100=Math.round(P.p*100),p=P100/100,ps=pstr(P100),qs=pstr(100-P100),vals=binVals(n,p);
   var g=chart(F,n,vals,function(){return true;});
   var E=dec(n*P100,2),V=n*P100*(100-P100),Vs=dec(V,4),sig=Math.sqrt(V)/100,sigR=Math.round(sig*100)/100,exactS=(Math.round(Math.sqrt(V))*Math.round(Math.sqrt(V))===V);
   var xl=g.sx(n*p);F.seg(xl,YT-6,xl,YB,"g-dash");F.text(Math.min(Math.max(xl,80),250),YT-10,"np = "+E,"g-readA","middle");
   F.text(330,16,"B("+n+", "+ps+")","g-readA","end");
   var html="<b>B("+n+", "+ps+")</b>: "+I("E")+"("+I("X")+") = "+I("np")+" = "+n+" × "+ps+" = <b>"+E+"</b>.<br>";
   var sigS=exactS?dec(Math.round(Math.sqrt(V)),2):String(sigR.toFixed(2));
   if(P100===0||P100===100){html+=I("σ")+"("+I("X")+") = 0: "+I("X")+" is always "+(P100===0?"0":n)+", so the graph is one bar.";}
   else{html+=I("σ")+"("+I("X")+") = √("+n+" × "+ps+" × "+qs+") = √"+Vs+(exactS?" = ":" ≈ ")+"<b>"+sigS+"</b>.<br>"+
    (P100===50?"<b>"+I("p")+" = 0.5: the graph is symmetric</b> about "+I("np")+" = "+E+".":I("p")+" ≠ 0.5, so the graph is not symmetric; the highest bars are near "+I("np")+" = "+E+".");}
   var sigBox=(P100===0||P100===100)?"0":sigS;
   return {box:"E(X) = "+E+", σ(X) "+((P100===0||P100===100||exactS)?"= ":"≈ ")+sigBox+(P100===50?", symmetric":""),html:html};}},

 /* ---------- Key idea 4: exact (without replacement) against binomial ---------- */
 sample_pop:{aria:"interactive bar chart comparing exact probabilities when sampling without replacement (bars) with the binomial probabilities (dots)",frame:{canvas:true,height:268},
  sliders:[{id:"i",label:"population",min:0,max:6,step:1,value:1,dec:0,fmt:function(v){return [10,20,50,100,200,500,"1"+TS+"000"][Math.max(0,Math.min(6,Math.round(v)))];}},
   {id:"n",label:"sample <i>n</i>",min:2,max:10,step:1,value:5,dec:0},{id:"p",min:.1,max:.9,step:.1,value:.4,dec:1}],
  fix:function(P,set){var i=Math.max(0,Math.min(6,Math.round(P.i)));set("i",i);var N=[10,20,50,100,200,500,1000][i];
   set("n",Math.max(2,Math.min(Math.min(10,N),Math.round(P.n))));set("p",Math.max(1,Math.min(9,Math.round(P.p*10)))/10);},
  tour:function(){return [{to:{i:1,n:5,p:.4}},{to:{i:0},ms:1000},{to:{i:3},ms:1800},{to:{i:6},ms:1800},{to:{n:10},ms:1400},{to:{i:1,n:5,p:.4},ms:1600}];},
  draw:function(F,P){var N=[10,20,50,100,200,500,1000][P.i],n=P.n,p10=Math.round(P.p*10),p=p10/10,K=N*p10/10,ex=[],bi=[],gap=0,gk=0;
   var tot=combF(N,n);
   for(var k=0;k<=n;k++){var e=combF(K,k)*combF(N-K,n-k)/tot;ex.push(e);bi.push(pmf(n,p,k));var d=Math.abs(e-bi[k]);if(d>gap){gap=d;gk=k;}}
   var ym=niceMax(Math.max(Math.max.apply(null,ex),Math.max.apply(null,bi)));
   var g=chart(F,n,ex,function(){return true;},ym);
   for(var k2=0;k2<=n;k2++)F.circ(g.sx(k2),g.sy(bi[k2]),3.4,"g-dot2");
   F.text(330,16,"bars: exact   dots: B("+n+", "+dec(p10,1)+")","g-lbl","end");
   var pct=100*n/N,pctS=(Math.round(pct*10)/10).toString().replace(/\.0$/,"");
   var Ns=grp(N),Ks=grp(K);
   var html="Population "+Ns+" with "+Ks+" success"+(K===1?"":"es")+" ("+I("p")+" = "+dec(p10,1)+"). Sample of "+n+" = "+pctS+"\u00A0% of the population.<br>";
   if(n===N)html+="The sample is the whole population, so "+I("X")+" is always "+K+". <b>Do not use the binomial.</b>";
   else{html+="Largest difference between a bar and its dot: <b>"+p4(q4(gap))+"</b> (at "+I("k")+" = "+gk+").<br>";
    html+=pct<=10?"<b>Small sample from a large population</b> (about 10\u00A0% or less): the binomial is a good model.":"<b>The sample is a large part of the population</b> (more than about 10\u00A0%): count with combinations, not the binomial.";}
   return {box:"sample "+n+" of "+Ns+" ("+pctS+"\u00A0%): "+(n===N?"the whole population":"largest difference "+p4(q4(gap))),html:html};}}
 };
})();

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_b1" */
  var mark='[data-s67="s6_m3_b1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
