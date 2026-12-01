/* s6_m5_q1: the graphs of S6_M5_Q1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
 /* Key idea 1: explicit formula versus recursive rule */
 seqdef:{aria:"terms of an explicit and of a recursive sequence",
  frame:{xmin:-0.5,xmax:8.5,ymin:-6,ymax:37,xstep:1,xlab:1,ystep:4,ylab:8,xname:"n",yname:"term"},
  sliders:[{id:"n",min:0,max:8,step:1,value:4,dec:0}],
  choice:{id:"m",label:"definition",options:["explicit uₙ = n² − 4n","recursive v₀ = 3, vₙ₊₁ = vₙ + 4"],value:"explicit uₙ = n² − 4n"},
  fix:function(P,set){set("n",Math.max(0,Math.min(8,Math.round(P.n))));},
  tour:function(){return [{to:{n:0},ms:700},{to:{n:8},ms:4200},{to:{n:4},ms:1600}];},
  draw:function(F,P){var n=P.n,k;
   if(P.m.charAt(0)==="e"){var u=function(j){return j*j-4*j;};
     for(k=0;k<=8;k++)F.dot(k,u(k),"g-open",3);
     F.dot(n,u(n),"g-dot2",5);F.label(n,u(n),U("u",n).replace(/<\/?i>/g,"")+" = "+M(u(n)),"g-readB",n>5?-8:8,-6,n>5?"end":"start");
     return {box:"explicit: uₙ = n² − 4n",html:"<b>"+U("u",n)+"</b> = "+n+"² "+MINUS+" 4 × "+n+" = "+(n*n)+" "+MINUS+" "+(4*n)+" = <b>"+M(u(n))+"</b>. Put "+I("n")+" = "+n+" straight into the formula: no other term is needed."};}
   var v=[3];for(k=1;k<=8;k++)v.push(v[k-1]+4);
   for(k=0;k<n;k++){F.line(k,v[k],k+1,v[k+1],"g-sec");F.label(k+0.5,(v[k]+v[k+1])/2,"+4","g-lbl",-4,-5,"end");}
   for(k=0;k<=n;k++)F.dot(k,v[k],k===n?"g-dot2":"g-dot",k===n?5:3.6);
   F.label(n,v[n],"v"+sb(n)+" = "+v[n],"g-readB",n>5?-8:8,n>5?-6:4,n>5?"end":"start");
   var html;
   if(n===0)html="<b>"+U("v",0)+"</b> = 3 is given: it is the first term.";
   else{var list=[];for(k=0;k<n;k++)list.push(U("v",k)+" = "+v[k]);
     html="<b>"+U("v",n)+"</b> = "+U("v",n-1)+" + 4 = "+v[n-1]+" + 4 = <b>"+v[n]+"</b>. You need "+U("v",n-1)+" first, so you work out every term before it: "+list.join(", ")+".";}
   return {box:"recursive: v₀ = 3, vₙ₊₁ = vₙ + 4",html:html};}
 },
 /* Key idea 2: the sign of u(n+1) − u(n) for u(n) = (an + b)/(n + 1) */
 mono:{aria:"terms of the sequence (an + b)/(n + 1) and the step from one term to the next",
  frame:{xmin:-0.5,xmax:12.5,ymin:-4,ymax:5,xstep:1,xlab:2,ystep:1,ylab:1,xname:"n",yname:"uₙ"},
  sliders:[{id:"a",min:-3,max:4,step:1,value:3,dec:0},{id:"b",min:-3,max:4,step:1,value:1,dec:0},{id:"k",label:"step <i>k</i>",min:0,max:11,step:1,value:2,dec:0}],
  fix:function(P,set){set("a",Math.round(P.a));set("b",Math.round(P.b));set("k",Math.max(0,Math.min(11,Math.round(P.k))));},
  tour:function(){return [{to:{k:0},ms:600},{to:{k:11},ms:3600},{to:{b:4},ms:1500},{to:{k:2},ms:1800},{to:{a:3,b:1},ms:1500}];},
  draw:function(F,P){var a=P.a,b=P.b,k=P.k,u=function(j){return (a*j+b)/(j+1);},D=a-b,j;
   for(j=0;j<=12;j++)F.dot(j,u(j),"g-dot",3.2);
   F.line(k,u(k),k+1,u(k),"g-dash");F.line(k+1,u(k),k+1,u(k+1),D>0?"g-up":D<0?"g-down":"g-flat");
   F.dot(k,u(k),"g-dot2",4.6);F.dot(k+1,u(k+1),"g-dot2",4.6);
   var form=(a!==0&&b!==0?"("+lin(a,b,"n")+")":lin(a,b,"n"))+"/("+I("n")+" + 1)";
   var A=fracTxt(a*k+b,k+1),B=fracTxt(a*(k+1)+b,k+2),dq=(k+1)*(k+2),Dd=fracTxt(D,dq);
   var h="<b>"+I("u")+"ₙ = "+form+"</b><br>"+U("u",k)+" = "+A.t+" and "+U("u",k+1)+" = "+B.t+".<br>";
   h+="For every "+I("n")+": "+I("u")+"ₙ₊₁ "+MINUS+" "+I("u")+"ₙ = ("+I("a")+" "+MINUS+" "+I("b")+")/(("+I("n")+" + 1)("+I("n")+" + 2)) = "+M(D)+"/(("+I("n")+" + 1)("+I("n")+" + 2))";
   var verdict;
   if(D>0){h+=" &gt; 0. <span class=\"okc\">The sequence is increasing.</span>";verdict="increasing";}
   else if(D<0){h+=" &lt; 0. <span class=\"noc\">The sequence is decreasing.</span>";verdict="decreasing";}
   else{h+=" = 0. Every term equals "+M(a)+": the sequence is constant.";verdict="constant";}
   h+="<br>Step from "+U("u",k)+" to "+U("u",k+1)+": "+(D>0?"up by ":D<0?"down by ":"")+(D===0?"no change":fracTxt(Math.abs(D),dq).t)+".";
   var bx="uₙ = "+form.replace(/<\/?i>/g,"")+": "+verdict;
   return {box:bx,html:h};}
 },
 /* Key idea 3: limits of (an + b)/(cn + d) and of q^n */
 lim:{aria:"terms of a sequence and its limit",
  frame:{xmin:-1,xmax:31,ymin:-5,ymax:5,xstep:5,xlab:5,ystep:1,ylab:1,xname:"n",yname:"uₙ"},
  sliders:[{id:"a",min:-4,max:4,step:1,value:2,dec:0},{id:"b",min:-5,max:5,step:1,value:-4,dec:0},{id:"c",min:1,max:4,step:1,value:1,dec:0},{id:"d",min:1,max:5,step:1,value:1,dec:0},
           {id:"q",min:-0.9,max:1.5,step:0.1,value:0.5,dec:1},{id:"N",label:"last <i>n</i>",min:1,max:30,step:1,value:30,dec:0}],
  choice:{id:"t",label:"type of sequence",options:["fraction (an + b)/(cn + d)","power qⁿ"],value:"fraction (an + b)/(cn + d)"},
  fix:function(P,set){["a","b","c","d","N"].forEach(function(id){set(id,Math.round(P[id]));});set("q",Math.round(P.q*10)/10);if(P.c<1)set("c",1);if(P.d<1)set("d",1);if(P.N<1)set("N",1);},
  tour:function(P){return P.t.charAt(0)==="f"?[{to:{N:1},ms:600},{to:{N:30},ms:3600},{to:{a:0},ms:1200},{to:{a:2},ms:1200}]:[{to:{N:1},ms:600},{to:{N:30},ms:3000},{to:{q:-0.7},ms:1600},{to:{q:1.2},ms:2000},{to:{q:0.5},ms:1400}];},
  draw:function(F,P){var frac=P.t.charAt(0)==="f",N=P.N,n,h,bx;
   /* show only the sliders that this type uses */
   var ctr=F.svg.parentNode&&F.svg.parentNode.querySelector(".ctrls");
   if(ctr){var use=frac?[1,1,1,1,0,1]:[0,0,0,0,1,1];for(var i=0;i<6;i++)for(var j=0;j<3;j++){var e=ctr.children[3*i+j];if(e)e.style.display=use[i]?"":"none";}}
   if(frac){var a=P.a,b=P.b,c=P.c,d=P.d,u=function(m){return (a*m+b)/(c*m+d);};
     var L=a/c,Lt=fracTxt(a,c),uN=fracTxt(a*N+b,c*N+d);
     F.line(0,L,31,L,"g-dash");for(n=1;n<=N;n++)F.dot(n,u(n),"g-dot",2.8);F.dot(N,u(N),"g-dot2",4.4);
     var form=(a!==0&&b!==0?"("+lin(a,b,"n")+")":lin(a,b,"n"))+"/("+lin(c,d,"n")+")";
     h="<b>"+I("u")+"ₙ = "+form+"</b><br>"+U("u",N)+" = "+uN.t+".<br>";
     if(a===0&&b===0){h+="Every term is 0, so the limit is <b>0</b>.";}
     else if(a===0){h+="Only a number on top: the bottom grows without bound, so the terms tend to 0. The limit is <b>0</b>.";}
     else if(a*d===b*c){h+="The top is "+Lt.t.split(" ")[0]+" times the bottom, so every term is "+Lt.t+". The limit is <b>"+Lt.t+"</b>.";}
     else{var top=M(a)+(b?(b<0?" "+MINUS+" ":" + ")+Math.abs(b)+"/"+I("n"):""),bot=M(c)+" + "+d+"/"+I("n");
       h+="Divide the top and the bottom by "+I("n")+": "+(b?"("+top+")":top)+"/("+bot+"). As "+I("n")+" grows, the parts divided by "+I("n")+" tend to 0, so the limit is <b>"+Lt.t+"</b>.";}
     var gap=Math.abs(b*c-a*d),gq=c*(c*N+d);
     if(gap!==0)h+="<br>"+U("u",N)+" is "+fracTxt(gap,gq).t+" away from the limit.";
     bx="uₙ = "+form.replace(/<\/?i>/g,"")+":  limit "+Lt.t.replace(/<\/?i>/g,"");
     return {box:bx,html:h};}
   var q=P.q,Q=Math.round(q*10),qs=Q<0?"("+M(q)+")":M(q),pw=function(m){return Math.pow(q,m);};
   var off=0;for(n=1;n<=N;n++){var y=pw(n);if(y>5||y<-5){off++;continue;}F.dot(n,y,"g-dot",2.8);}
   var lim=(Q>-10&&Q<10)?0:(Q===10?1:null);if(lim!==null)F.line(0,lim,31,lim,"g-dash");
   var yN=pw(N);if(yN<=5&&yN>=-5)F.dot(N,yN,"g-dot2",4.4);
   /* exact value of q^N: Q^N / 10^N */
   var X=BigInt(Q)**BigInt(N),vN=bigDec(X,N),vtxt;
   if(Q!==0&&Math.abs(yN)<0.0001)vtxt="is very close to 0 (its size is less than 0.0001)";else vtxt=(vN.exact?"= ":"")+vN.t;
   h="<b>"+I("u")+"ₙ = "+qs+"ⁿ</b><br>"+U("u",N)+" = "+qs+sp(N)+" "+vtxt+".<br>";
   if(Q===0){h+="Every term is 0 ("+I("n")+" starts at 1). The limit is <b>0</b>.";bx="uₙ = 0ⁿ: every term is 0, limit 0";}
   else if(Q===10){h+="Every term is 1ⁿ = 1. The limit is <b>1</b>.";bx="uₙ = 1ⁿ = 1: limit 1";}
   else if(Q>10){h+=I("q")+" = "+qs+" is greater than 1, so the terms grow without bound: "+I("q")+"ⁿ tends to +∞. <span class=\"noc\">No limit.</span>";bx="uₙ = "+qs+"ⁿ: q > 1, the terms grow without bound";}
   else if(Q<0){h+=M(-1)+" &lt; "+I("q")+" &lt; 1: the sign changes at each step, but the size of the terms shrinks, so "+I("q")+"ⁿ tends to 0. The limit is <b>0</b>.";bx="uₙ = "+qs+"ⁿ: −1 < q < 1, limit 0";}
   else{h+=M(-1)+" &lt; "+I("q")+" &lt; 1, so "+I("q")+"ⁿ tends to 0. The limit is <b>0</b>.";bx="uₙ = "+qs+"ⁿ: −1 < q < 1, limit 0";}
   if(off){var first=0;for(n=1;n<=N;n++){if(Math.abs(pw(n))>5){first=n;break;}}h+="<br>From "+U("u",first)+" on, the terms are above the window.";}
   return {box:bx,html:h};}
 },
 /* Key idea 4: u(n+1) = r u(n) + d explored like a GDC table */
 recur:{aria:"terms of a recursive sequence and the number L with f(L) = L",
  frame:{xmin:-0.5,xmax:12.5,ymin:-4,ymax:16,xstep:1,xlab:2,ystep:2,ylab:2,xname:"n",yname:"uₙ"},
  sliders:[{id:"r",min:-0.8,max:1.2,step:0.1,value:0.5,dec:1},{id:"d",min:-2,max:6,step:1,value:3,dec:0},{id:"u0",label:"<i>u</i>₀",min:0,max:12,step:1,value:0,dec:0},{id:"N",label:"last <i>n</i>",min:0,max:12,step:1,value:12,dec:0}],
  fix:function(P,set){set("r",Math.round(P.r*10)/10);set("d",Math.round(P.d));set("u0",Math.round(P.u0));set("N",Math.max(0,Math.min(12,Math.round(P.N))));},
  tour:function(){return [{to:{N:0},ms:600},{to:{N:12},ms:4000},{to:{u0:12},ms:1800},{to:{r:-0.5},ms:1800},{to:{r:0.5,u0:0},ms:1600}];},
  draw:function(F,P){var R=Math.round(P.r*10),d=P.d,u0=P.u0,N=P.N,k;
   var X=[BigInt(u0)];for(k=1;k<=12;k++)X.push(BigInt(R)*X[k-1]+BigInt(d)*(10n**BigInt(k)));
   var val=function(k){return Number(X[k])/Math.pow(10,k);},txt=function(k){return bigDec(X[k],k);};
   var rs=M(P.r);
   var rule=I("u")+"ₙ₊₁ = "+(R===0?"":(R===10?"":rs)+I("u")+"ₙ")+(d===0?(R===0?"0":""):(R===0?M(d):(d<0?" "+MINUS+" ":" + ")+Math.abs(d)));
   var Lnum=null,Lden=null,Lt=null;
   if(R!==10){Lnum=10*d;Lden=10-R;Lt=fracTxt(Lnum,Lden);F.line(0,Lnum/Lden,12.5,Lnum/Lden,"g-dash");}
   var off=null;for(k=0;k<=N;k++){var y=val(k);if(y>16||y<-4){if(off===null)off=k;continue;}F.dot(k,y,k===N?"g-dot2":"g-dot",k===N?4.4:3.2);}
   /* behaviour of the terms shown, from exact comparisons */
   var up=0,down=0;for(k=1;k<=N;k++){var c=X[k]-X[k-1]*10n;if(c>0n)up++;else if(c<0n)down++;}
   var beh=N===0?"":(up&&down?"The terms shown go up and down: neither increasing nor decreasing.":up?"The terms shown increase.":down?"The terms shown decrease.":"The terms shown are all equal: the sequence is constant.");
   var list=[];for(k=0;k<=Math.min(N,5);k++)list.push(txt(k).t.replace("≈ ","≈ "));
   var h="<b>"+rule+"</b>, "+U("u",0)+" = "+u0+"<br>"+(N===0?"Only "+U("u",0)+" is shown: ":N<=5?"Terms "+U("u",0)+" to "+U("u",N)+": ":"Terms "+U("u",0)+" to "+U("u",5)+": ")+list.join(", ")+(N>5?"; "+U("u",N)+" "+(txt(N).exact?"= ":"")+txt(N).t:"")+".";
   if(beh)h+="<br>"+beh;
   var Lexact=Lt&&Lt.exact,isL=(Lnum!==null&&(u0*Lden===Lnum));
   if(R===10){h+="<br>"+(d===0?"The rule keeps every term equal to "+I("u")+"₀.":"Each term is "+Math.abs(d)+(d>0?" more":" less")+" than the one before, so the terms "+(d>0?"grow":"fall")+" without bound: no limit. No number "+I("L")+" gives "+I("L")+(d<0?" "+MINUS+" ":" + ")+Math.abs(d)+" = "+I("L")+".");}
   else if(isL){h+="<br>"+U("u",0)+" = "+Lt.t+", and the rule leaves "+Lt.t+" unchanged, so every term is "+Lt.t+".";}
   else if(Math.abs(R)<10){
     var Lv=Lexact?(Lt.dec||Lt.t):Lt.t.split(" ")[0],Lp=(Lnum*Lden<0)?"("+Lv+")":Lv;
     h+="<br>The terms seem to approach "+I("L")+" = "+Lt.t+". Check: "+rs+" × "+Lp+(d===0?"":(d<0?" "+MINUS+" ":" + ")+Math.abs(d))+" = "+Lv+", so <span style=\"white-space:nowrap\">"+I("f")+"("+I("L")+") = "+I("L")+".</span>";
     if(R===0)h+=" (From "+U("u",1)+" on, every term is "+M(d)+".)";
     if(R<0)h+=" The terms jump above and below "+I("L")+" while they close in on it.";}
   else{h+="<br>The rule leaves "+I("L")+" = "+Lt.t+" unchanged, but the terms move away from it: <span class=\"noc\">they do not approach "+I("L")+"</span>. The check "+I("f")+"("+I("L")+") = "+I("L")+" only tests a number the terms really approach.";}
   if(off!==null)h+="<br>From "+U("u",off)+" on, the terms are outside the window.";
   var bx=(rule.replace(/<\/?i>/g,"")+",  u₀ = "+u0);
   return {box:bx,html:h};}
 }
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_q1" */
  var mark='[data-s67="s6_m5_q1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
