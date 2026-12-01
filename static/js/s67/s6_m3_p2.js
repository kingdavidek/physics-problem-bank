/* s6_m3_p2: the graphs of S6_M3_P2, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- probability helpers (P2) ---------- */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=a%b;a=b;b=t;}return a||1;}
/* exact decimal of k/n if it has at most 4 decimal places, else null */
function exactDec(k,n){for(var d=0;d<=4;d++){var m=Math.pow(10,d),v=k*m/n;if(Math.abs(v-Math.round(v))<1e-9)return num(Math.round(v)/m,d);}return null;}
/* "= 0.225" or "≈ 0.162" (3 significant figures) */
function decOf(k,n){var e=exactDec(k,n);if(e!==null)return "= "+e;return "≈ "+(k/n).toPrecision(3);}
/* "18/80 = 9/40 = 0.225"; 0 and 1 written as numbers */
function frac(k,n){if(k===0)return "0/"+n+" = 0";if(k===n)return n+"/"+n+" = 1";var g=gcd(k,n),s=k+"/"+n;if(g>1)s+=" = "+(k/g)+"/"+(n/g);return s+" "+decOf(k,n);}
/* short form for the box: "18/80 = 0.225" */
function fracS(k,n){if(k===0)return "0";if(k===n)return "1";return k+"/"+n+" "+decOf(k,n);}
/* exact value with at most 4 decimal places, from an integer numerator over a power of 10 */
function p4(v){return num(Math.round(v*10000)/10000,4);}
var NB=" ";

var EXPLORERS={
 /* Key idea 1: a two-way table of 200 students, bus/walk and late/on time */
 twoway:{aria:"interactive two-way table of students: bus or walk, late or on time",frame:{canvas:true,height:268},
  sliders:[{id:"a",label:"bus, late",min:0,max:120,step:1,value:18,dec:0},{id:"b",label:"bus, on time",min:0,max:120,step:1,value:62,dec:0},
           {id:"c",label:"walk, late",min:0,max:120,step:1,value:12,dec:0},{id:"d",label:"walk, on time",min:0,max:120,step:1,value:108,dec:0}],
  choice:{id:"q",label:"probability",options:["P(late | bus)","P(bus | late)","P(late)","P(bus and late)"],value:"P(late | bus)"},
  fix:function(P,set){["a","b","c","d"].forEach(function(k){set(k,Math.max(0,Math.min(120,Math.round(P[k]))));});},
  tour:function(){return [{to:{a:18,b:62,c:12,d:108},ms:500},{to:{a:40},ms:1600},{to:{a:40},ms:800},{to:{c:60},ms:1600},{to:{a:18,b:62,c:12,d:108},ms:1500}];},
  draw:function(F,P){var a=P.a,b=P.b,c=P.c,d=P.d,bus=a+b,walk=c+d,late=a+c,ont=b+d,N=bus+walk,q=P.q;
   var X=[14,104,176,248,326],Y=[14,40,72,104,136];
   /* condition: row 1 (bus), column 1 (late), or the whole table */
   var condRow=q==="P(late | bus)",condCol=q==="P(bus | late)",whole=!condRow&&!condCol;
   if(condRow)F.rect(X[1],Y[1],X[4]-X[1],Y[2]-Y[1],"g-shadeA",0);
   if(condCol)F.rect(X[1],Y[1],X[2]-X[1],Y[4]-Y[1],"g-shadeA",0);
   if(whole)F.rect(X[3],Y[3],X[4]-X[3],Y[4]-Y[3],"g-shadeA",0);
   /* numerator cell */
   var nr=q==="P(late)"?3:1,nc=1;F.rect(X[nc]+3,Y[nr]+3,X[nc+1]-X[nc]-6,Y[nr+1]-Y[nr]-6,"g-fillB",3);
   for(var i=0;i<5;i++){F.seg(X[0],Y[i],X[4],Y[i],i===0||i===4?"g-frame":"g-frame");F.seg(X[i],Y[0],X[i],Y[4],"g-frame");}
   F.text((X[1]+X[2])/2,Y[0]+17,"late","g-txt");F.text((X[2]+X[3])/2,Y[0]+17,"on time","g-txt");F.text((X[3]+X[4])/2,Y[0]+17,"total","g-txt");
   F.text(X[0]+8,Y[1]+21,"bus","g-txt","start");F.text(X[0]+8,Y[2]+21,"walk","g-txt","start");F.text(X[0]+8,Y[3]+21,"total","g-txt","start");
   var cells=[[a,b,bus],[c,d,walk],[late,ont,N]];
   cells.forEach(function(r,ri){r.forEach(function(v,ci){F.text((X[ci+1]+X[ci+2])/2,Y[ri+1]+21,String(v),"g-read");});});
   /* the condition's group as a bar */
   var n,k,lab,top;
   if(q==="P(late | bus)"){n=bus;k=a;top="given bus: only the "+n+" bus students count";lab=k+(k===1?" of them is late":" of them are late");}
   else if(q==="P(bus | late)"){n=late;k=a;top="given late: only the "+n+" late students count";lab=k+" of them came by bus";}
   else if(q==="P(late)"){n=N;k=late;top="all "+N+" students count";lab=k+(k===1?" of them is late":" of them are late");}
   else{n=N;k=a;top="all "+N+" students count";lab=k+" of them came by bus and are late";}
   var BX=20,BW=300,BY=170;F.text(BX,BY-6,top,"g-lbl","start");
   if(n===0){F.rect(BX,BY,BW,22,"g-frame",3);F.text(170,BY+15,"nobody in this group","g-lbl");}
   else{var w=BW*k/n;F.rect(BX,BY,BW,22,"g-rule",3);if(k>0)F.rect(BX,BY,w,22,"g-fillB",3);
     if(k>0&&w>18)F.text(BX+w/2,BY+15,String(k),"g-read");if(n-k>0&&BW-w>18)F.text(BX+w+(BW-w)/2,BY+15,String(n-k),"g-read");
     F.text(170,BY+38,lab+": "+k+" out of "+n,"g-txt");}
   var box,html;
   if(N===0){box="no students in the table";html="There are no students in the table. Move a slider.";return {box:box,html:html};}
   if(q==="P(late | bus)"||q==="P(bus | late)"){
     var gB=q==="P(late | bus)",cn=gB?"bus":"late",on=gB?"late":"bus",grp=gB?"bus students":"late students",oth=gB?late:bus;
     if(n===0){box=q+" cannot be found";
       html=(gB?"No students come by bus":"No students are late")+", so <b>"+q+" cannot be found</b>: you cannot divide by 0.";}
     else{box=q+" = "+fracS(k,n);
       html="Given "+cn+": only the "+n+" "+grp+" count. "+k+" of them "+(gB?(k===1?"is late":"are late"):"came by bus")+", so <b>"+q+" = "+frac(k,n)+"</b>.<br>";
       var all=gB?late:bus;
       html+="Compare with all "+N+" students: P("+on+") = "+frac(all,N)+".";
       if(k*N===all*n)html+=" <b class='okc'>The same</b>: here “late” and “bus” are independent (Key idea 2).";
       html+="<br>"+(oth===0?"The other way round, P("+cn+" | "+on+") cannot be found: nobody "+(gB?"is late":"comes by bus")+".":
         "The other way round, P("+cn+" | "+on+") = "+frac(a,oth)+"."+(a>0&&oth!==n?" P(late | bus) and P(bus | late) are different.":""));}}
   else if(q==="P(late)"){box="P(late) = "+fracS(late,N);
     html="All "+N+" students count. "+late+" of them are late (the total of the late column), so <b>P(late) = "+frac(late,N)+"</b>.";}
   else{box="P(bus and late) = "+fracS(a,N);
     html="All "+N+" students count. "+a+" of them came by bus and are late, so <b>P(bus and late) = "+frac(a,N)+"</b>.<br>";
     html+=bus===0?"Nobody comes by bus, so P(bus) = 0 and P(bus and late) = 0.":
       "Multiplication rule: P(bus) × P(late | bus) = "+bus+"/"+N+" × "+a+"/"+bus+" = "+a+"/"+N+", the same answer.";}
   return {box:box,html:html};}},

 /* Key idea 2: independence in a unit square */
 indep:{aria:"interactive unit square showing whether A and B are independent",frame:{canvas:true,height:268},
  sliders:[{id:"a",label:"P(<i>A</i>)",min:.1,max:.9,step:.1,value:.4,dec:1},{id:"p",label:"P(<i>B</i> | <i>A</i>)",min:0,max:1,step:.05,value:.25,dec:2},{id:"q",label:"P(<i>B</i> | not <i>A</i>)",min:0,max:1,step:.05,value:.25,dec:2}],
  fix:function(P,set){set("a",Math.max(.1,Math.min(.9,Math.round(P.a*10)/10)));set("p",Math.round(P.p*20)/20);set("q",Math.round(P.q*20)/20);},
  tour:function(){return [{to:{a:.4,p:.25,q:.25},ms:500},{to:{a:.7},ms:1500},{to:{a:.4},ms:1200},{to:{p:.6,q:.15},ms:2000},{to:{p:.6,q:.15},ms:900},{to:{p:0,q:.4},ms:1800},{to:{p:0,q:.4},ms:900},{to:{a:.4,p:.25,q:.25},ms:1400}];},
  draw:function(F,P){var A10=Math.round(P.a*10),P20=Math.round(P.p*20),Q20=Math.round(P.q*20);
   var a=A10/10,p=P20/20,q=Q20/20,X=50,Y=30,W=240,H=170,wa=W*a;
   /* B: one colour, at height P(B | A) inside A and P(B | not A) outside A */
   if(P20>0)F.rect(X,Y+H*(1-p),wa,H*p,"g-fillB",0);if(Q20>0)F.rect(X+wa,Y+H*(1-q),W-wa,H*q,"g-fillB",0);
   F.rect(X,Y,W,H,"g-frame",0);F.el("line",{"class":"g-line",x1:X+wa,y1:Y,x2:X+wa,y2:Y+H},F.dyn);
   var PBn=A10*P20+(10-A10)*Q20;/* P(B) = PBn/200 */
   var yb=Y+H*(1-PBn/200);F.seg(X,yb,X+W,yb,"g-dash");F.text(X+W-4,PBn>180?yb+12:yb-4,"P(B) = "+p4(PBn/200),"g-lbl g-halo","end");
   F.text(X+wa/2,Y-8,"A: "+num(a,1),"g-readA");F.text(X+wa+(W-wa)/2,Y-8,"not A: "+num(1-a,1),"g-lbl");
   F.text(X-4,Y+H*(1-p)+(p>.9?12:4),num(p,2),"g-readB","end");F.text(X+W+3,Y+H*(1-q)+(q>.9?12:-3),num(q,2),"g-readB","start");
   if(p>=0.1)F.text(X+wa/2,Y+H-6,"A and B","g-txt");
   F.text(170,Y+H+18,"blue part: B (its height in each column)","g-lbl");
   /* exact values from the displayed numbers */
   var PB=PBn/200,PAB=A10*P20/200,prod=A10*PBn/2000,eq=A10*P20*10===A10*PBn;
   var sPB="P(B) = "+num(a,1)+" × "+num(p,2)+" + "+num(1-a,1)+" × "+num(q,2)+" = "+p4(PB);
   var box=eq?"P(A ∩ B) = P(A) × P(B): independent":"P(A ∩ B) ≠ P(A) × P(B): not independent";
   var html=sPB+".<br>Both: P(A ∩ B) = "+num(a,1)+" × "+num(p,2)+" = <b>"+p4(PAB)+"</b>, and P(A) × P(B) = "+num(a,1)+" × "+p4(PB)+" = <b>"+p4(prod)+"</b>.<br>";
   if(P20===0&&Q20===0)html+="<b class='okc'>They are equal (both 0), so A and B are independent.</b> B never happens.";
   else if(P20===20&&Q20===20)html+="<b class='okc'>They are equal, so A and B are independent.</b> B always happens.";
   else if(eq)html+="<b class='okc'>They are equal, so A and B are independent.</b> B covers the same share inside A as outside A: P(B | A) = P(B) = "+p4(PB)+".";
   else if(P20===0)html+="<b class='noc'>They are not equal, so A and B are not independent.</b> Here A and B cannot both happen (mutually exclusive): knowing that A happened tells you that B did not.";
   else html+="<b class='noc'>They are not equal, so A and B are not independent.</b> P(B | A) = "+num(p,2)+" but P(B) = "+p4(PB)+".";
   return {box:box,html:html};}},

 /* Key idea 3: a two-stage tree, machine then faulty or good */
 tree:{aria:"interactive tree diagram: machine 1 or machine 2, then faulty or good",frame:{canvas:true,height:268},
  sliders:[{id:"r",label:"P(machine 1)",min:0,max:1,step:.05,value:.6,dec:2},{id:"p",label:"P(faulty | machine 1)",min:0,max:.2,step:.01,value:.03,dec:2},{id:"q",label:"P(faulty | machine 2)",min:0,max:.2,step:.01,value:.05,dec:2}],
  choice:{id:"ev",label:"result",options:["faulty","good"],value:"faulty"},
  fix:function(P,set){set("r",Math.round(P.r*20)/20);set("p",Math.round(P.p*100)/100);set("q",Math.round(P.q*100)/100);},
  tour:function(){return [{to:{r:.6,p:.03,q:.05},ms:500},{to:{r:.2},ms:1600},{to:{r:.2},ms:800},{to:{q:.15},ms:1500},{to:{q:.15},ms:800},{to:{r:1},ms:1500},{to:{r:.6,p:.03,q:.05},ms:1500}];},
  draw:function(F,P){var R=Math.round(P.r*20),Pp=Math.round(P.p*100),Q=Math.round(P.q*100),fa=P.ev==="faulty";
   var r=R/20,nr=(20-R)/20,p=Pp/100,q=Q/100,np=(100-Pp)/100,nq=(100-Q)/100;
   var x0=12,y0=112,x1=96,x2=172,y1=56,y2=168;
   /* leaves: [y of parent, y of leaf, name, first-stage prob, second-stage prob, path numerator over 2000] */
   var leaf=[[y1,26,"faulty",r,p,R*Pp],[y1,86,"good",r,np,R*(100-Pp)],[y2,138,"faulty",nr,q,(20-R)*Q],[y2,198,"good",nr,nq,(20-R)*(100-Q)]];
   var want=function(L){return (L[2]==="faulty")===fa;};
   leaf.forEach(function(L){F.seg(x1,L[0],x2,L[1],want(L)?"g-sec":"g-line");});
   F.seg(x0,y0,x1,y1,"g-line");F.seg(x0,y0,x1,y2,"g-line");
   F.text((x0+x1)/2-4,(y0+y1)/2-6,num(r,2),"g-readA g-halo","end");F.text((x0+x1)/2-4,(y0+y2)/2+14,num(nr,2),"g-readA g-halo","end");
   F.circ(x0,y0,3.5,"g-dot");F.circ(x1,y1,3,"g-dot");F.circ(x1,y2,3,"g-dot");
   F.text(x1-8,y1-8,"machine 1","g-txt g-halo","end");F.text(x1-8,y2+16,"machine 2","g-txt g-halo","end");
   leaf.forEach(function(L){var up=L[1]<L[0];F.text((x1+x2)/2+(up?-6:-6),(L[0]+L[1])/2+(up?-6:13),num(L[4],2),"g-readB g-halo","middle");
     F.circ(x2,L[1],3,want(L)?"g-dot2":"g-dot");
     F.text(x2+6,L[1]+4,L[2]+": "+num(L[3],2)+" × "+num(L[4],2)+" = "+p4(L[5]/2000),want(L)?"g-leafB":"g-lbl","start");});
   F.text(330,224,"blue: the paths that end in “"+P.ev+"”","g-lbl","end");
   var ev=P.ev,t1=fa?R*Pp:R*(100-Pp),t2=fa?(20-R)*Q:(20-R)*(100-Q),T=(t1+t2)/2000;
   var c1=num(r,2)+" × "+num(fa?p:np,2),c2=num(nr,2)+" × "+num(fa?q:nq,2);
   var box="P("+ev+") = "+c1+" + "+c2+" = "+p4(T);
   var html="Multiply along each path. Machine 1 and "+ev+": "+c1+" = "+p4(t1/2000)+". Machine 2 and "+ev+": "+c2+" = "+p4(t2/2000)+".<br>"+
     "Add the paths that end in “"+ev+"”: <b>P("+ev+") = "+p4(t1/2000)+" + "+p4(t2/2000)+" = "+p4(T)+"</b>, that is "+num(T*100,2)+NB+"% of the items.";
   if(R===20)html+="<br>Every item comes from machine 1, so P("+ev+") is just P("+ev+" | machine 1).";
   else if(R===0)html+="<br>Every item comes from machine 2, so P("+ev+") is just P("+ev+" | machine 2).";
   else html+="<br>The branches leaving each point add up to 1: "+num(r,2)+" + "+num(nr,2)+" = 1.";
   html+=" P("+(fa?"good":"faulty")+") = 1 − "+p4(T)+" = "+p4(1-T)+".";
   return {box:box,html:html};}},

 /* Key idea 4: a test on 1000 people */
 bayes:{aria:"interactive grid of 1000 people: ill or healthy, positive or negative test",frame:{canvas:true,height:268},
  sliders:[{id:"x",label:"P(ill)",min:.02,max:.2,step:.02,value:.02,dec:2},{id:"s",label:"P(+ | ill)",min:.6,max:1,step:.05,value:.95,dec:2},{id:"h",label:"P(+ | healthy)",min:0,max:.2,step:.05,value:.1,dec:2}],
  fix:function(P,set){set("x",Math.max(.02,Math.min(.2,Math.round(P.x*50)/50)));set("s",Math.max(.6,Math.round(P.s*20)/20));set("h",Math.round(P.h*20)/20);},
  tour:function(){return [{to:{x:.02,s:.95,h:.1},ms:500},{to:{x:.1},ms:2000},{to:{x:.1},ms:800},{to:{x:.2},ms:1600},{to:{x:.2},ms:800},{to:{h:0},ms:1500},{to:{h:0},ms:800},{to:{x:.02,s:.95,h:.1},ms:1600}];},
  draw:function(F,P){var X=Math.round(P.x*100),S=Math.round(P.s*100),H=Math.round(P.h*100);
   /* whole numbers of people: X is even and S, H are multiples of 5 */
   var ill=10*X,healthy=1000-ill,tp=X*S/10,fn=ill-tp,fp=(100-X)*H/10,pos=tp+fp;
   F.rect(10,6,7,7,"g-ill",1);F.text(20,13,"ill, +","g-lbl","start");
   F.rect(62,6,7,7,"g-illneg",1);F.text(72,13,"ill, −","g-lbl","start");
   F.rect(112,6,7,7,"g-dot2",1);F.text(122,13,"healthy, +","g-lbl","start");
   F.rect(182,6,7,7,"g-cell",1);F.text(192,13,"healthy, −","g-lbl","start");
   F.text(330,13,"1000 people","g-lbl","end");
   for(var i=0;i<1000;i++){var col=Math.floor(i/25),row=i%25,cx=10+col*8,cy=20+row*8,c;
     if(i<tp)c="g-ill";else if(i<ill)c="g-illneg";else if(i<ill+fp)c="g-dot2";else c="g-cell";
     F.el("rect",{"class":c,x:cx,y:cy,width:6.4,height:6.4,rx:1},F.dyn);}
   var g=gcd(tp,pos),fr=tp+"/"+pos+(g>1&&tp!==pos?" = "+(tp/g)+"/"+(pos/g):"");
   var box,html="Out of 1000 people: <b>"+ill+"</b> are ill, and <b>"+tp+"</b> of them test positive"+(fn?" ("+fn+" test negative)":"")+". <b>"+healthy+"</b> are healthy, and "+
     (fp===0?"<b>none</b> of them test positive.":"<b>"+fp+"</b> of them test positive (false positives).")+"<br>";
   if(fp===0){box="P(ill | +) = 1: no false positives";
     html+="No healthy person tests positive, so every positive test belongs to an ill person: <b>P(ill | +) = "+tp+"/"+tp+" = 1</b>.";}
   else{box="P(ill | +) = "+tp+"/"+pos+" "+decOf(tp,pos);
     html+="All positives: "+tp+" + "+fp+" = "+pos+". <b>P(ill | +) = "+tp+" ÷ "+pos+" = "+fr+" "+decOf(tp,pos)+"</b>."+
       (2*tp<pos?" Most positive tests come from healthy people.":2*tp===pos?" Half of the positive tests come from healthy people.":" Most positive tests come from ill people.");}
   return {box:box,html:html};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_p2" */
  var mark='[data-s67="s6_m3_p2"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
