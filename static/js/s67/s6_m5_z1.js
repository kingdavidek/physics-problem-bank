/* s6_m5_z1: the graphs of S6_M5_Z1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- complex-number helpers (Z1) ---------- */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a||1;}
function ns(v){return String(v).replace("-",MINUS);}            /* integer with a true minus sign */
function sup(n){var d="⁰¹²³⁴⁵⁶⁷⁸⁹";return String(n).split("").map(function(c){return d[+c];}).join("");}
function fr(n,d){if(d<0){n=-n;d=-d;}var g=gcd(n,d);n/=g;d/=g;return {n:n,d:d};}
function frs(f){return f.d===1?ns(f.n):ns(f.n)+"/"+f.d;}          /* "−7/10" */
function exact(f){var d=f.d;while(d%2===0)d/=2;while(d%5===0)d/=5;return d===1;}
function dec(f){var v=f.n/f.d;var s=String(Math.round(v*1e6)/1e6);return s.replace("-",MINUS);}
/* integer complex number a + bi as text: 3 − i, −7i, 4, 0 */
function cz(a,b){if(b===0)return ns(a);var bs=(Math.abs(b)===1?"":Math.abs(b))+"i";if(a===0)return (b<0?MINUS:"")+bs;return ns(a)+(b<0?" "+MINUS+" ":" + ")+bs;}
/* fraction complex number: 1/10 + (17/10)i */
function czf(re,im,useDec){var rs=useDec?dec(re):frs(re);if(im.n===0)return rs;var m=fr(Math.abs(im.n),im.d),ims;
  if(useDec)ims=dec(m)==="1"?"i":dec(m)+"i";else ims=(m.d===1?(m.n===1?"":m.n):"("+frs(m)+")")+"i";
  if(re.n===0)return (im.n<0?MINUS:"")+ims;return rs+(im.n<0?" "+MINUS+" ":" + ")+ims;}
function par(v){return v<0?"("+ns(v)+")":ns(v);}
function pm(v){return (v<0?" "+MINUS+" ":" + ")+Math.abs(v);}    /* " + 3" or " − 3" */
/* a term k·t with sign, for a sum written out: first term without "+" */
function terms(list){var out="";list.forEach(function(t){if(t[0]===0)return;var m=Math.abs(t[0]),c=(m===1&&t[1])?"":String(m);
  if(out==="")out=(t[0]<0?MINUS:"")+c+t[1];else out+=(t[0]<0?" "+MINUS+" ":" + ")+c+t[1];});return out||"0";}
function zlin(p,q){return terms([[p,"z"],[q,"z̄"]]);}
/* italic letters x, y, z, i (and z̄) in plain maths text; words are left alone */
function mi(s){return s.replace(/[A-Za-z\u0304]+/g,function(w){return /^[xyzi\u0304]{1,3}$/.test(w)?w.replace(/([xyzi])(\u0304?)/g,"<i>$1$2</i>"):w;});}
function imp(f){var m=fr(Math.abs(f.n),f.d);return (m.d===1?(m.n===1?"":String(m.n)):"("+frs(m)+")")+"i";}

var EXPLORERS={
 ipow:{aria:"interactive picture of the powers of i going round the cycle i, -1, -i, 1",frame:{canvas:true,height:262},
  sliders:[{id:"n",label:"power <i>n</i>",min:0,max:60,step:1,value:7,dec:0}],
  choice:{id:"m",label:"power",options:["power n","power n + 2000"],value:"power n"},
  fix:function(P,set){set("n",Math.round(P.n));},
  tour:function(){return [{to:{n:0},ms:300},{to:{n:12},ms:6000},{to:{n:27},ms:2600},{to:{n:7},ms:1600}];},
  draw:function(F,P){var n=P.n,N=P.m==="power n"?n:n+2000,q=Math.floor(N/4),r=N%4;
   var vals=["1","i",MINUS+"1",MINUS+"i"],cx=170,cy=98,R=62;
   var ang=[0,-90,180,90];  /* r = 0: right (1), 1: top (i), 2: left (−1), 3: bottom (−i) */
   function pt(a,rr){var t=a*Math.PI/180;return [cx+rr*Math.cos(t),cy+rr*Math.sin(t)];}
   for(var k=0;k<4;k++){ /* arrow from remainder k to k+1: multiply by i */
     var a0=ang[k]-22,a1=ang[k]-68,d="";for(var j=0;j<=12;j++){var p=pt(a0+(a1-a0)*j/12,R);d+=(j?" L":"M")+p[0].toFixed(1)+","+p[1].toFixed(1);}
     F.el("path",{"class":"g-line",d:d},F.dyn);
     var e=pt(a1,R),b=pt(a1+9,R-5),c=pt(a1+9,R+5);
     F.el("path",{"class":"g-arrow",d:"M"+e[0].toFixed(1)+","+e[1].toFixed(1)+" L"+b[0].toFixed(1)+","+b[1].toFixed(1)+" L"+c[0].toFixed(1)+","+c[1].toFixed(1)+" Z"},F.dyn);
     var l=pt(ang[k]-45,R+17);F.text(l[0],l[1]+4,"× i","g-lbl");}
   for(k=0;k<4;k++){var p=pt(ang[k],R),on=k===r;
     F.circ(p[0],p[1],17,on?"g-token":"g-rule");F.text(p[0],p[1]+4.5,vals[k],on?"g-tokentxt":"g-txt");
     var lab=[[p[0]+22,p[1]+4,"start"],[p[0],p[1]-23,"middle"],[p[0]-22,p[1]+4,"end"],[p[0],p[1]+31,"middle"]][k];
     F.text(lab[0],lab[1],"remainder "+k,on?"g-readA":"g-lbl",lab[2]);}
   F.text(170,210,ns(N)+" = 4 × "+q+" + "+r,"g-read");
   var res=vals[r],lhs="i"+sup(N),mid=(N===r)?"":" = i"+sup(r);
   F.text(170,229,lhs+mid+" = "+res,"g-readA");
   var html="<b>"+N+" = 4 × "+q+" + "+r+"</b>. The remainder is "+r+", so <b>"+I("i")+"<sup>"+N+"</sup>"+(N===r?"":" = "+I("i")+"<sup>"+r+"</sup>")+" = "+res.replace("i",I("i"))+"</b>.";
   if(r===0)html+="<br>A remainder of 0 always gives 1, because "+I("i")+"<sup>4</sup> = 1.";
   if(P.m!=="power n")html+="<br>Here the power is "+I("n")+" + 2000 = "+N+". Only the remainder matters.";
   return {box:"Divide "+N+" by 4: remainder "+r+", so i"+sup(N)+" = "+res,html:html};}},

 zops:{aria:"interactive calculation of the sum, difference or product of z = a + bi and w = c + di",frame:{canvas:true,height:236},
  sliders:[{id:"a",label:"<i>a</i>",min:-6,max:6,step:1,value:3,dec:0},{id:"b",label:"<i>b</i>",min:-6,max:6,step:1,value:2,dec:0},
           {id:"c",label:"<i>c</i>",min:-6,max:6,step:1,value:1,dec:0},{id:"d",label:"<i>d</i>",min:-6,max:6,step:1,value:-3,dec:0}],
  choice:{id:"op",label:"operation",options:["z + w","z − w","z × w"],value:"z × w"},
  fix:function(P,set){["a","b","c","d"].forEach(function(k){set(k,Math.round(P[k]));});},
  tour:function(){return [{to:{a:3,b:2,c:1,d:-3}},{to:{b:0},ms:1400},{to:{b:-4,d:2},ms:1800},{to:{a:3,b:2,c:1,d:-3},ms:1600}];},
  draw:function(F,P){var a=P.a,b=P.b,c=P.c,d=P.d,op=P.op,Z=cz(a,b),W=cz(c,d),html,box;
   F.text(100,22,"z = "+Z,"g-read");F.text(240,22,"w = "+W,"g-read");
   if(op!=="z × w"){var s=op==="z + w"?1:-1,re=a+s*c,im=b+s*d,sg=s>0?" + ":" "+MINUS+" ",oc=function(u,v){return s>0?ns(u)+pm(v):ns(u)+" "+MINUS+" "+par(v);};
     var x0=23,cw=[78,108,108];F.rect(x0,38,cw[0]+cw[1]+cw[2],116,"g-rule");
     F.text(x0+cw[0]+cw[1]/2,56,"real part","g-lbl");F.text(x0+cw[0]+cw[1]+cw[2]/2,56,"imaginary part","g-lbl");
     var rows=[["z",ns(a),ns(b)],["w",ns(c),ns(d)],[op,oc(a,c)+" = "+ns(re),oc(b,d)+" = "+ns(im)]];
     rows.forEach(function(rw,i){var y=82+i*28;if(i===2)F.seg(x0+6,y-17,x0+cw[0]+cw[1]+cw[2]-6,y-17,"g-line");
       F.text(x0+cw[0]/2,y,rw[0],i===2?"g-readA":"g-txt");F.text(x0+cw[0]+cw[1]/2,y,rw[1],i===2?"g-readA":"g-txt");F.text(x0+cw[0]+cw[1]+cw[2]/2,y,rw[2],i===2?"g-readA":"g-txt");});
     var R=cz(re,im);F.text(170,184,op+" = "+R,"g-readA");
     html="<b>"+op.replace(/z/,I("z")).replace(/w/,I("w"))+" = ("+oc(a,c)+") + ("+oc(b,d)+")"+I("i")+" = "+mi(R)+"</b>"+
       "<br>"+(s>0?"Add":"Subtract")+" the real parts, then the imaginary parts.";
     if(re===0&&im===0)html+="<br>The answer is 0"+(s<0?": "+I("z")+" and "+I("w")+" are equal.":".");
     box=op+" = "+R;
   }else{
     var ac=a*c,ad=a*d,bc=b*c,bd=b*d,re2=ac-bd,im2=ad+bc;
     var x1=96,y1=46,w1=110,h1=34;
     F.text(x1+w1/2,y1-4+12,ns(c),"g-readB");F.text(x1+w1*1.5,y1-4+12,cz(0,d),"g-readB");
     F.text(x1-28,y1+16+h1/2+4,ns(a),"g-readB");F.text(x1-28,y1+16+h1*1.5+4,cz(0,b),"g-readB");
     var cells=[[ac,""],[ad,"i"],[bc,"i"],[bd,"i²"]];
     for(var k=0;k<4;k++){var cxk=x1+(k%2)*w1,cyk=y1+16+Math.floor(k/2)*h1;F.rect(cxk,cyk,w1,h1,k===3&&bd!==0?"g-shadeA":"g-rule",0);
       var t=cells[k][0]===0?"0":terms([cells[k]]);if(k===3&&bd!==0)t+=" = "+ns(-bd);F.text(cxk+w1/2,cyk+h1/2+4,t,"g-txt");}
     var ex=terms([[ac,""],[ad,"i"],[bc,"i"],[bd,"i²"]]);
     F.text(170,148,"("+Z+")("+W+") = "+ex,"g-txt");
     var R2=cz(re2,im2);F.text(170,174,"z × w = "+R2,"g-readA");
     var step2=terms([[ac,""],[ad+bc,"i"],[-bd,""]]);
     html="<b>("+mi(Z)+")("+mi(W)+")</b> = "+mi(ex);
     if(bd!==0)html+="<br>Replace "+I("i")+"² by "+MINUS+"1 ("+mi(terms([[bd,"i²"]]))+" = "+ns(-bd)+"): "+mi(step2)+" = <b>"+mi(R2)+"</b>";
     else if(ex!==R2)html+="<br>Collect the parts: <b>"+mi(R2)+"</b>";
     if(b===0&&d===0)html+="<br>Both numbers are real, so the product is real.";
     else if(bd===0)html+="<br>There is no "+I("i")+"² term here.";
     box="z × w = "+R2;
   }
   return {box:box,html:html};}},

 zdiv:{aria:"interactive division of a complex number by c + di using the conjugate of the bottom",frame:{canvas:true,height:236},
  sliders:[{id:"a",label:"<i>a</i>",min:-6,max:6,step:1,value:2,dec:0},{id:"b",label:"<i>b</i>",min:-6,max:6,step:1,value:5,dec:0},
           {id:"c",label:"<i>c</i>",min:-6,max:6,step:1,value:3,dec:0},{id:"d",label:"<i>d</i>",min:-6,max:6,step:1,value:-1,dec:0}],
  choice:{id:"m",label:"what to find",options:["z ÷ w","inverse 1/w"],value:"z ÷ w"},
  fix:function(P,set){["a","b","c","d"].forEach(function(k){set(k,Math.round(P[k]));});},
  tour:function(){return [{to:{a:2,b:5,c:3,d:-1}},{to:{d:0},ms:1400},{to:{c:1,d:2},ms:1600},{to:{a:2,b:5,c:3,d:-1},ms:1600}];},
  draw:function(F,P){var inv=P.m!=="z ÷ w",a=inv?1:P.a,b=inv?0:P.b,c=P.c,d=P.d,top=cz(a,b),bot=cz(c,d),html,box;
   F.text(100,22,inv?"top: 1":"z = "+top,"g-read");F.text(240,22,"w = "+bot,"g-read");
   if(c===0&&d===0){F.text(170,90,"w = 0: you cannot divide by 0.","g-readW");
     return {box:"w = 0: you cannot divide by 0",html:"<b class='noc'>"+I("w")+" = 0: you cannot divide by 0.</b> Move "+I("c")+" or "+I("d")+"."};}
   var D=c*c+d*d,tre=a*c+b*d,tim=b*c-a*d,re=fr(tre,D),im=fr(tim,D),conj=cz(c,-d);
   var res=czf(re,im,false),useDec=exact(re)&&exact(im),resD=czf(re,im,true),final=res+(useDec&&resD!==res?" = "+resD:"");
   var lines;
   if(d===0){lines=["The bottom "+ns(c)+" is already real.","Divide each part of the top by "+ns(c)+":","("+top+") ÷ "+par(c)];}
   else{lines=["Multiply top and bottom by "+conj+",","the conjugate of the bottom.","Bottom: ("+bot+")("+conj+") = "+Math.abs(c)+"² + "+Math.abs(d)+"² = "+D,"Top: ("+top+")("+conj+") = "+cz(tre,tim)];}
   lines.forEach(function(t,i){F.text(170,52+i*24,t,i<2&&d!==0?"g-readB":"g-txt");});
   F.text(170,52+lines.length*24+12,(inv?"1/w":"z ÷ w")+" = "+final,"g-readA");
   var it=mi;
   if(d===0)html="The bottom is already real: divide each part of the top by "+ns(c)+".<br>";
   else html="Multiply the top and the bottom by <b>"+it(conj)+"</b>, the conjugate of the bottom.<br>Bottom: "+Math.abs(c)+"² + "+Math.abs(d)+"² = <b>"+D+"</b>, a real number. Top: <b>"+it(cz(tre,tim))+"</b>.<br>";
   html+="So "+(inv?"the inverse 1/"+I("w"):I("z")+" ÷ "+I("w"))+" = <b>"+it(final)+"</b>.";
   if(!inv&&a===0&&b===0)html+="<br>The top is 0, so the answer is 0.";
   if(inv)html+="<br>The inverse uses 1 on the top, so only "+I("c")+" and "+I("d")+" are used.";
   box=(inv?"1/w":"z ÷ w")+" = "+final;if(box.length>55)box=(inv?"1/w":"z ÷ w")+" = "+res;
   return {box:box,html:html};}},

 cquad:{aria:"interactive graph of y = ax^2 + bx + c with the roots of az^2 + bz + c = 0",frame:{xmin:-8,xmax:8,ymin:-6,ymax:16,xstep:1,ystep:2,xlab:2,ylab:4},
  sliders:[{id:"a",label:"<i>a</i>",min:1,max:3,step:1,value:1,dec:0},{id:"b",label:"<i>b</i>",min:-8,max:8,step:1,value:-6,dec:0},{id:"c",label:"<i>c</i>",min:-5,max:15,step:1,value:10,dec:0}],
  fix:function(P,set){set("a",Math.max(1,Math.round(P.a)));set("b",Math.round(P.b));set("c",Math.round(P.c));},
  tour:function(){return [{to:{a:1,b:-6,c:5}},{to:{c:9},ms:2000},{to:{c:9},ms:900},{to:{c:13},ms:1600},{to:{b:0},ms:1800},{to:{a:1,b:-6,c:10},ms:1600}];},
  draw:function(F,P){var a=P.a,b=P.b,c=P.c,f=function(x){return a*x*x+b*x+c;},D=b*b-4*a*c,eq=quad(a,b,c,"z"),gr=quad(a,b,c,"x");
   F.path(f,"g-curve");
   var html="<b>"+eq+" = 0</b><br>Δ = "+par(b)+"² "+MINUS+" 4·"+a+"·"+par(c)+" = <b>"+ns(D)+"</b>",box,st;
   var sq=function(m){var s=Math.round(Math.sqrt(m));return s*s===m?s:null;};
   var it=mi;
   if(D>0){var s=sq(D),x1,x2,txt;
     if(s!==null){var r1=fr(-b-s,2*a),r2=fr(-b+s,2*a);x1=r1.n/r1.d;x2=r2.n/r2.d;txt="√"+D+" = "+s+", so "+I("z")+" = ("+(b===0?"":ns(-b)+" ")+"± "+s+")/"+(2*a)+": <b>"+I("z")+" = "+frs(r1)+"</b> or <b>"+I("z")+" = "+frs(r2)+"</b>.";
       box="Δ = "+ns(D)+" > 0: two real roots, "+frs(r1)+" and "+frs(r2);}
     else{x1=(-b-Math.sqrt(D))/(2*a);x2=(-b+Math.sqrt(D))/(2*a);txt="√"+D+" ≈ "+num(Math.sqrt(D))+", so <b>"+I("z")+" ≈ "+num(x1)+"</b> or <b>"+I("z")+" ≈ "+num(x2)+"</b>.";
       box="Δ = "+ns(D)+" > 0: two real roots, ≈ "+num(x1)+" and "+num(x2);}
     F.dot(x1,0,"g-dot2",4.2);F.dot(x2,0,"g-dot2",4.2);
     st="<br><b class='okc'>Δ &gt; 0: two real roots.</b> "+txt+"<br>The graph of "+I("y")+" = "+gr+" crosses the "+I("x")+"-axis twice"+((x1<-8||x2>8)?" (one crossing is outside the window)":"")+".";}
   else if(D===0){var r=fr(-b,2*a);F.dot(r.n/r.d,0,"g-dot2",4.2);
     st="<br><b class='okc'>Δ = 0: one real root</b> (a double root): <b>"+I("z")+" = "+frs(r)+"</b>.<br>The graph of "+I("y")+" = "+gr+" touches the "+I("x")+"-axis.";
     box="Δ = 0: one real root, "+frs(r);}
   else{var m=-D,s2=sq(m),re=fr(-b,2*a),zs,imtxt,head="√"+m+(s2!==null?" = "+s2:" ≈ "+num(Math.sqrt(m)));
     if(s2!==null){var im=fr(s2,2*a);var iT=(im.n===1&&im.d===1)?"i":(im.d===1?im.n+"i":"("+frs(im)+")i");
       zs=(re.n===0?"±":frs(re)+" ± ")+iT;imtxt=I("z")+" = ("+(b===0?"":ns(-b)+" ")+"± "+s2+I("i")+")/"+(2*a)+" = <b>"+it(zs)+"</b>";}
     else{var iv=num(Math.sqrt(m)/(2*a));zs=(re.n===0?"±":num(re.n/re.d)+" ± ")+iv+"i";
       imtxt=I("z")+" = ("+(b===0?"":ns(-b)+" ")+"± "+I("i")+"√"+m+")/"+(2*a)+" ≈ <b>"+it(zs)+"</b>";}
     st="<br><b class='noc'>Δ &lt; 0: no real roots.</b> The graph of "+I("y")+" = "+gr+" does not meet the "+I("x")+"-axis.<br>"+
        head+", so "+imtxt+": two non-real roots, conjugates of each other.";
     box="Δ = "+ns(D)+" < 0: no x-intercepts; z "+(s2!==null?"= ":"≈ ")+zs;}
   return {box:box,html:html+st};}},

 zbar:{aria:"interactive solution of p z + q z-bar = r + s i by putting z = x + yi",frame:{canvas:true,height:236},
  sliders:[{id:"p",label:"<i>p</i>",min:-4,max:4,step:1,value:3,dec:0},{id:"q",label:"<i>q</i>",min:-4,max:4,step:1,value:-1,dec:0},
           {id:"r",label:"<i>r</i>",min:-9,max:9,step:1,value:4,dec:0},{id:"s",label:"<i>s</i>",min:-9,max:9,step:1,value:8,dec:0}],
  fix:function(P,set){["p","q","r","s"].forEach(function(k){set(k,Math.round(P[k]));});},
  tour:function(){return [{to:{p:3,q:-1,r:4,s:8}},{to:{q:1},ms:1500},{to:{q:3},ms:1500},{to:{r:0},ms:1400},{to:{p:3,q:-1,r:4,s:8},ms:1600}];},
  draw:function(F,P){var p=P.p,q=P.q,r=P.r,s=P.s,A=p+q,B=p-q,rhs=cz(r,s),it=mi;
   var eq=zlin(p,q)+" = "+rhs;
   F.text(170,24,"Equation: p z + q z̄ = r + si","g-lbl");F.text(170,46,eq,"g-read");
   if(p===0&&q===0){F.text(170,90,"There is no z in this equation.","g-readW");
     return {box:"p = q = 0: there is no z in the equation",html:"<b class='noc'>"+I("p")+" = "+I("q")+" = 0:</b> the equation has no "+I("z")+" in it. Move "+I("p")+" or "+I("q")+"."};}
   var lhs=terms([[A,"x"],[B,"yi"]]);
   var put="Put z = x + yi:  "+lhs+" = "+rhs;
   function solve1(k,v,name,part){ /* k·name = v */
     if(k!==0){var f=fr(v,k);return {t:part+": "+terms([[k,name]])+" = "+ns(v)+(k===1?"":", so "+name+" = "+frs(f)),f:f,ok:true};}
     if(v!==0)return {t:part+": 0 = "+ns(v)+": impossible",ok:false,none:true};
     return {t:part+": 0 = 0: every "+name+" works",ok:false,any:true};}
   var X=solve1(A,r,"x","Real parts"),Y=solve1(B,s,"y","Imaginary parts");
   F.text(170,74,put,"g-txt");F.text(170,102,X.t,X.none?"g-readW":"g-txt");F.text(170,126,Y.t,Y.none?"g-readW":"g-txt");
   var res,cls="g-readA",html;
   if(X.none||Y.none){res="No solution: the two equations cannot both be true.";cls="g-readW";}
   else if(X.ok&&Y.ok){res="z = "+czf(X.f,Y.f,false);}
   else if(X.ok){res="z = "+(X.f.n===0?"yi":frs(X.f)+" + yi")+", for every real y";}
   else if(Y.ok){res="z = x"+(Y.f.n===0?"":(Y.f.n<0?" "+MINUS+" ":" + ")+imp(Y.f))+", for every real x";}
   else res="Every complex number z is a solution.";
   F.text(170,158,res,cls);
   html="Put "+mi("z = x + yi")+" and "+mi("z̄ = x "+MINUS+" yi")+":<br><b>"+mi(lhs)+" = "+mi(rhs)+"</b><br>"+
     mi(X.t)+".<br>"+mi(Y.t)+".<br><b"+(cls==="g-readW"?" class='noc'":"")+">"+mi(res)+"</b>";
   if(q===0)html+="<br>There is no "+I("z̄")+" here"+(p===1?": the equation already gives "+I("z")+".":": you can also just divide by "+ns(p)+".");
   return {box:res.length>55?"No solution":res,html:html};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m5_z1" */
  var mark='[data-s67="s6_m5_z1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
