/* s6_m3_c1: the graphs of S6_M3_C1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- counting helpers ---------- */
var NB=" ";
function fmt(v){var s=String(v);if(Math.abs(v)<10000)return s;return s.replace(/\B(?=(\d{3})+(?!\d))/g,NB);}
function fact(n){var r=1;for(var i=2;i<=n;i++)r*=i;return r;}
function perm(n,k){var r=1;for(var i=0;i<k;i++)r*=(n-i);return r;}
var SUPD="⁰¹²³⁴⁵⁶⁷⁸⁹",SUBD="₀₁₂₃₄₅₆₇₈₉";
function sup(v){return String(v).split("").map(function(c){return SUPD[+c];}).join("");}
function sub(v){return String(v).split("").map(function(c){return SUBD[+c];}).join("");}
function nPk(n,k){return "<sup>"+n+"</sup>P<sub>"+k+"</sub>";}
function nPkU(n,k){return sup(n)+"P"+sub(k);}
function pl(v,one,many){return v+" "+(v===1?one:many);}
function chain(arr,max){if(arr.length<=max)return arr.join(" × ");return arr.slice(0,2).join(" × ")+" × … × "+arr[arr.length-1];}
function down(n,k){var a=[];for(var i=0;i<k;i++)a.push(n-i);return a;}
function times(c){return c===1?"once":c===2?"twice":c===3?"three times":c===4?"four times":c+" times";}
function slots(F,vals,labels,y,cls){/* a row of boxes with a number in each, × between */
  var k=vals.length;if(!k)return;var gap=12,w=Math.min(46,(320-(k-1)*gap)/k),tot=k*w+(k-1)*gap,x0=170-tot/2;
  vals.forEach(function(v,i){var x=x0+i*(w+gap);F.rect(x,y,w,38,cls||"g-slot",4);FT(F,x+w/2,y+26,String(v),w>=30?"g-big":"g-read");
    if(labels)FT(F,x+w/2,y+52,labels[i],"g-lbl");if(i<k-1)FT(F,x+w+gap/2,y+24,"×","g-txt");});}
function FT(F,x,y,t,c,a){return F.text(x,y,String(t).replace(/\u202F/g,"\u00A0"),c,a);}
var ORD=["1st","2nd","3rd","4th","5th","6th","7th","8th","9th","10th"];

var EXPLORERS={
 tree:{aria:"interactive tree diagram: multiply the number of choices at each stage",frame:{canvas:true,height:268},
  sliders:[{id:"s",label:"stages",min:1,max:4,step:1,value:3,dec:0},{id:"n1",label:"choices at stage 1",min:1,max:4,step:1,value:3,dec:0},
   {id:"n2",label:"choices at stage 2",min:1,max:4,step:1,value:2,dec:0},{id:"n3",label:"choices at stage 3",min:1,max:4,step:1,value:2,dec:0},
   {id:"n4",label:"choices at stage 4",min:1,max:4,step:1,value:2,dec:0}],
  fix:function(P,set){["s","n1","n2","n3","n4"].forEach(function(k){set(k,Math.round(P[k]));});},
  tour:function(){return [{to:{s:1,n1:3},ms:900},{to:{s:2,n2:2},ms:900},{to:{s:3,n3:2},ms:900},{to:{n3:1},ms:900},{to:{s:4,n3:2,n4:2},ms:900},{to:{n4:4},ms:900},{to:{s:3,n1:3,n2:2,n3:2,n4:2},ms:1200}];},
  draw:function(F,P){var s=P.s,ns=[P.n1,P.n2,P.n3,P.n4].slice(0,s),N=ns.reduce(function(a,b){return a*b;},1);
   var SYM=["ABCD","1234","abcd","wxyz"];
   if(N<=16){
     var top=34,bot=226,x0=16,cw=(286-x0)/s;
     var leafY=function(i){return N===1?130:top+i*(bot-top)/(N-1);};
     var cum=[1];for(var L=1;L<=s;L++)cum.push(cum[L-1]*ns[L-1]);
     var pos=function(L,j){var span=N/cum[L];return {x:x0+L*cw,y:(leafY(j*span)+leafY((j+1)*span-1))/2};};
     for(L=1;L<=s;L++){FT(F,x0+L*cw,16,pl(ns[L-1],"choice","choices"),"g-lbl");
       for(var j=0;j<cum[L];j++){var p=pos(L,j),q=pos(L-1,Math.floor(j/ns[L-1]));F.seg(q.x,q.y,p.x,p.y,"g-road");}}
     F.circ(x0,130,4,"g-dot2");
     for(L=1;L<=s;L++)for(j=0;j<cum[L];j++){p=pos(L,j);F.circ(p.x,p.y,L===s?3:2.6,"g-dot");
       if(L<s)FT(F,p.x,p.y-5,SYM[L-1][j%ns[L-1]],"g-readB");}
     for(j=0;j<N;j++){var lab="",r=j;for(L=s;L>=1;L--){lab=SYM[L-1][r%ns[L-1]]+lab;r=Math.floor(r/ns[L-1]);}FT(F,x0+s*cw+7,leafY(j)+4,lab,"g-txt","start");}
   } else {
     FT(F,170,44,"Too many paths to draw ("+N+"): one box per stage.","g-lbl");
     slots(F,ns,ns.map(function(_,i){return "stage "+(i+1);}),86);
     FT(F,170,190,"= "+N+" outcomes","g-readA");
   }
   var parts=[pl(ns[0],"choice","choices")];for(var i=1;i<s;i++)parts.push("then "+ns[i]+" for each");
   var res=pl(N,"outcome","outcomes");
   var html=parts.join(", ")+": "+(s>1?ns.join(" × ")+" = ":"")+"<b>"+res+"</b> ("+(N===1?"one path":"one for each path")+").";
   if(s>1&&ns.indexOf(1)>=0)html+="<br>A stage with 1 choice does not change the count.";
   if(N>16)html+="<br>The tree would have "+N+" paths, so the graph shows one box per stage.";
   return {box:(s>1?ns.join(" × ")+" = ":"")+res,html:html};}},

 routes:{aria:"interactive road map: routes from A to C through B or direct",frame:{canvas:true,height:268},
  sliders:[{id:"a",label:"roads A to B",min:0,max:4,step:1,value:3,dec:0},{id:"b",label:"roads B to C",min:0,max:4,step:1,value:2,dec:0},{id:"d",label:"direct roads A to C",min:0,max:5,step:1,value:4,dec:0}],
  fix:function(P,set){["a","b","d"].forEach(function(k){set(k,Math.round(P[k]));});},
  tour:function(){return [{to:{a:3,b:2,d:4},ms:600},{to:{a:1},ms:900},{to:{a:4},ms:900},{to:{b:0},ms:900},{to:{b:2},ms:900},{to:{d:0},ms:900},{to:{a:3,b:2,d:4},ms:1200}];},
  draw:function(F,P){var a=P.a,b=P.b,d=P.d,A={x:34,y:170},B={x:170,y:62},C={x:306,y:170};
   function roads(p,q,k,cls,spread){var mx=(p.x+q.x)/2,my=(p.y+q.y)/2,dx=q.x-p.x,dy=q.y-p.y,L=Math.sqrt(dx*dx+dy*dy),nx=-dy/L,ny=dx/L;
     for(var i=0;i<k;i++){var o=2*spread*(i-(k-1)/2);F.el("path",{"class":cls,d:"M"+p.x+","+p.y+" Q"+(mx+nx*o).toFixed(1)+","+(my+ny*o).toFixed(1)+" "+q.x+","+q.y},F.dyn);}}
   var via=a*b,T=via+d;
   roads(A,B,a,via?"g-sec":"g-ghost",14);roads(B,C,b,via?"g-sec":"g-ghost",14);
   for(var i=0;i<d;i++){var o=2*(i===0&&d===1?0:8+i*13);F.el("path",{"class":"g-curve",d:"M"+A.x+","+A.y+" Q170,"+(A.y+o)+" "+C.x+","+C.y},F.dyn);}
   FT(F,78,100,pl(a,"road","roads"),"g-readB","end");FT(F,262,100,pl(b,"road","roads"),"g-readB","start");
   FT(F,170,158,pl(d,"direct road","direct roads"),"g-readA");
   [[A,"A"],[B,"B"],[C,"C"]].forEach(function(t){F.circ(t[0].x,t[0].y,11,"g-tokenA");FT(F,t[0].x,t[0].y+4,t[1],"g-tokentxt");});
   var l1=via?"Through B: a road to B <b>and then</b> a road to C, so multiply: "+a+" × "+b+" = <b>"+via+"</b>.":"Through B: "+a+" × "+b+" = 0, so there is <b>no way through B</b>.";
   var l2="Direct: <b>"+d+"</b>.";
   var l3=T?"Through B <b>or</b> direct: separate cases, so add: "+via+" + "+d+" = <b>"+pl(T,"route","routes")+"</b>.":"Separate cases, so add: 0 + 0 = 0. There is <b>no route</b> from A to C.";
   return {box:"via B "+a+" × "+b+" = "+via+", direct "+d+": "+via+" + "+d+" = "+pl(T,"route","routes"),html:l1+"<br>"+l2+"<br>"+l3};}},

 lock:{aria:"interactive picture: codes with k places and n choices for each place",frame:{canvas:true,height:268},
  sliders:[{id:"n",label:"choices <i>n</i>",min:2,max:10,step:1,value:10,dec:0},{id:"k",label:"places <i>k</i>",min:1,max:6,step:1,value:3,dec:0}],
  choice:{id:"r",label:"rule",options:["every place free","first place: one choice fewer"],value:"every place free"},
  fix:function(P,set){set("n",Math.round(P.n));set("k",Math.round(P.k));},
  tour:function(){return [{to:{n:10,k:1},ms:600},{to:{k:3},ms:1400},{to:{k:6},ms:1400},{to:{n:2},ms:1600},{to:{n:10,k:3},ms:1400}];},
  draw:function(F,P){var n=P.n,k=P.k,res=P.r!=="every place free",vals=Array(k).fill(n);if(res)vals[0]=n-1;
   var val=vals.reduce(function(a,b){return a*b;},1),all=Math.pow(n,k);
   FT(F,170,20,"each place: any of the "+n+" choices"+(res?", except the first":""),"g-lbl");
   slots(F,vals,ORD.slice(0,k).map(function(t){return t+" place";}).map(function(t,i){return k>4?ORD[i]:t;}),60);
   if(k>1)FT(F,170,160,chain(vals,7)+" = "+fmt(val),"g-read");
   var form=res?(n-1)+(k>1?" × "+n+(k>2?sup(k-1):""):"")+" = "+fmt(val):n+sup(k)+" = "+fmt(val);
   FT(F,170,192,res&&k===1?"one place: "+pl(val,"choice","choices"):form,"g-readA");
   var codes=val===1?"1 code":fmt(val)+" codes",html;
   if(!res)html="<b>"+pl(k,"place","places")+"</b>, "+n+" choices for each, repeats allowed: "+(k>1?vals.join(" × ")+" = ":"")+n+"<sup>"+k+"</sup> = <b>"+codes+"</b>."+(n===2?"<br>With 2 choices (heads or tails) this is 2<sup>"+k+"</sup>: the results of "+pl(k,"coin toss","coin tosses")+".":"");
   else if(k===1)html="Only one place, with one choice fewer: <b>"+codes+"</b>."+(n-1===1?"<br>Only 1 choice is left for the first place.":"");
   else html="The first place has one choice fewer ("+(n-1)+"); the other "+pl(k-1,"place has","places have")+" "+n+" choices each: "+vals.join(" × ")+" = "+(k>2?form.replace(/ = .*$/,"")+" = ":"")+"<b>"+codes+"</b>."+(n-1===1?"<br>Only 1 choice is left for the first place.":"")+"<br>Without the rule there would be "+n+"<sup>"+k+"</sup> = "+fmt(all)+".";
   return {box:(res&&k===1?"one place, one choice fewer: "+codes:(res?"first place "+(n-1)+", others "+n+": ":pl(k,"place","places")+", "+n+" choices each: ")+form.replace(/ = .*$/,"")+" = "+codes),html:html};}},

 seats:{aria:"interactive picture: orders of n people in a row, with two people together or apart",frame:{canvas:true,height:268},
  sliders:[{id:"n",label:"people <i>n</i>",min:1,max:8,step:1,value:5,dec:0}],
  choice:{id:"m",label:"condition",options:["any order","A and B together","A and B not together"],value:"any order"},
  fix:function(P,set){var n=Math.round(P.n);if(P.m!=="any order"&&n<2)n=2;set("n",n);},
  tour:function(){return [{to:{n:1},ms:600},{to:{n:5},ms:1600},{to:{n:8},ms:1400},{to:{n:5},ms:1200}];},
  draw:function(F,P){var n=P.n,m=P.m,NAMES="ABCDEFGH",all=fact(n),tog=n>=2?2*fact(n-1):0;
   var tw=Math.min(32,(320-(n-1)*6)/n),x0=170-(n*tw+(n-1)*6)/2;
   for(var i=0;i<n;i++){var x=x0+i*(tw+6),ab=i<2&&m!=="any order";F.rect(x,14,tw,30,ab?"g-tokenA":"g-token",4);FT(F,x+tw/2,34,NAMES[i],"g-tokentxt");}
   if(m==="A and B together")F.rect(x0-3,11,2*tw+12,36,"g-sec",6);
   var vals,labs,html,box,val;
   if(m==="any order"){vals=down(n,n);labs=null;val=all;
     FT(F,170,70,"choices for each place, left to right","g-lbl");slots(F,vals,null,80);
     FT(F,170,160,(n>1?chain(vals,8)+" = ":"")+n+"! = "+fmt(val),"g-read");
     html="<b>"+pl(n,"person","people")+"</b> in a row: "+(n>1?vals.join(" × ")+" = ":"")+n+"! = <b>"+pl(val,"order","orders").replace(String(val),fmt(val))+"</b>."+(n===1?"<br>One person can stand in only one way: 1! = 1.":"");
     box=n+"! = "+pl(val,"order","orders").replace(String(val),fmt(val));}
   else{vals=down(n-1,n-1);
     FT(F,170,70,"glue A and B into one block: "+pl(n-1,"object","objects"),"g-lbl");slots(F,vals.concat([2]),vals.map(function(){return "";}).concat(["inside"]),80);
     FT(F,170,160,"together: "+(n-1)+"! × 2 = "+fmt(fact(n-1))+" × 2 = "+fmt(tog),"g-read");
     if(m==="A and B together"){val=tog;
       html="Glue A and B into one block: "+pl(n-1,"object","objects")+", "+(n-1)+"! = "+pl(fact(n-1),"order","orders").replace(String(fact(n-1)),fmt(fact(n-1)))+". The block can be AB or BA: × 2. Together: "+fmt(fact(n-1))+" × 2 = <b>"+pl(val,"order","orders").replace(String(val),fmt(val))+"</b>."+(n===2?"<br>With only 2 people, A and B are always together.":"");
       box="together: "+(n-1)+"! × 2 = "+fmt(val);}
     else{val=all-tog;FT(F,170,192,"not together: "+fmt(all)+" − "+fmt(tog)+" = "+fmt(val),"g-readA");
       html="All orders minus the orders with A and B together: "+n+"! − "+(n-1)+"! × 2 = "+fmt(all)+" − "+fmt(tog)+" = <b>"+pl(val,"order","orders").replace(String(val),fmt(val))+"</b>."+(n===2?"<br>With only 2 people, A and B are always together, so there are 0 orders.":"");
       box="not together: "+fmt(all)+" − "+fmt(tog)+" = "+fmt(val);}}
   return {box:box,html:html};}},

 podium:{aria:"interactive picture: filling k places in order from n different objects, no repeats",frame:{canvas:true,height:268},
  sliders:[{id:"n",label:"runners <i>n</i>",min:1,max:10,step:1,value:8,dec:0},{id:"k",label:"places <i>k</i>",min:0,max:10,step:1,value:3,dec:0}],
  fix:function(P,set){set("n",Math.round(P.n));var k=Math.round(P.k);if(k>P.n)k=P.n;if(k<0)k=0;set("k",k);},
  tour:function(){return [{to:{n:8,k:0},ms:600},{to:{k:3},ms:1500},{to:{k:8},ms:1800},{to:{n:5,k:5},ms:1400},{to:{n:8,k:3},ms:1400}];},
  draw:function(F,P){var n=P.n,k=P.k,sp=Math.min(30,320/n),t0=170-sp*(n-1)/2;
   FT(F,170,14,pl(n,"runner","runners"),"g-lbl");
   for(var i=0;i<n;i++){F.circ(t0+i*sp,34,Math.min(11,sp/2-1),"g-token");FT(F,t0+i*sp,38,String(i+1),"g-tokentxt");}
   var vals=down(n,k),val=perm(n,k);
   if(k){slots(F,vals,ORD.slice(0,k),76);}else FT(F,170,100,"no places to fill","g-lbl");
   FT(F,170,172,k?chain(vals,7)+" = "+fmt(val):"1 way (choose nothing)","g-read");
   FT(F,170,204,n+"!/"+(n-k)+"! = "+fmt(val),"g-readA");
   var ways=val===1?"1 way":fmt(val)+" ways",html;
   if(k===0)html="<b>0 places from "+n+"</b>: there is 1 way (choose nothing). "+n+"!/"+n+"! = <b>1</b>.";
   else html="<b>"+pl(k,"place","places")+" from "+n+"</b>, order matters, no repeats: "+(k>1?vals.join(" × ")+" = ":"")+n+"!/"+(n-k)+"! = <b>"+ways+"</b>."+(k===n?"<br>All "+n+" in order: "+n+"!/0! = "+n+"! = "+fmt(val)+".":(n-k===1?"<br>The other runner is not placed.":"<br>The other "+(n-k)+" runners are not placed."))+"<br>GDC: "+n+" nPr "+k+" = "+fmt(val)+".";
   return {box:pl(k,"place","places")+" from "+n+": "+n+"!/"+(n-k)+"! = "+ways,html:html};}},

 repeats:{aria:"interactive picture: arrangements of a word with repeated letters",frame:{canvas:true,height:268},
  sliders:[{id:"c",label:"copies shown",min:1,max:12,step:1,value:12,dec:0}],
  choice:{id:"w",label:"word",options:["BALL","LETTER","BANANA","CAT","AAAA"],value:"BANANA"},
  fix:function(P,set){var g=EXPLORERS.repeats.info(P.w),c=Math.round(P.c),mx=Math.min(12,g.T);if(c>mx)c=mx;if(c<1)c=1;set("c",c);},
  info:function(w){var L=w.split(""),order=[],cnt={};L.forEach(function(ch){if(!cnt[ch]){cnt[ch]=0;order.push(ch);}cnt[ch]++;});
    var groups=order.filter(function(ch){return cnt[ch]>1;}),T=1;groups.forEach(function(ch){T*=fact(cnt[ch]);});
    return {L:L,cnt:cnt,groups:groups,T:T,n:L.length};},
  tour:function(){return [{to:{c:1},ms:400},{to:{c:12},ms:3200}];},
  draw:function(F,P){var w=P.w,g=EXPLORERS.repeats.info(w),n=g.n,cls=["g-readA","g-readB"],tcls=["g-tokenA","g-token"];
   var pos={};g.groups.forEach(function(ch){pos[ch]=[];g.L.forEach(function(c,i){if(c===ch)pos[ch].push(i);});});
   function perms(a){if(a.length<=1)return [a.slice()];var out=[];a.forEach(function(x,i){var rest=a.slice(0,i).concat(a.slice(i+1));perms(rest).forEach(function(p){out.push([x].concat(p));});});return out;}
   var copies=[{}];g.groups.forEach(function(ch){var ps=perms(pos[ch].map(function(_,i){return i+1;})),nx=[];copies.forEach(function(c){ps.forEach(function(p){var d=Object.assign({},c);d[ch]=p;nx.push(d);});});copies=nx;});
   function labels(c){var seen={};return g.L.map(function(ch){if(g.groups.indexOf(ch)<0)return [ch,-1];seen[ch]=(seen[ch]||0);var lab=c[ch][seen[ch]++];return [ch+sub(lab),g.groups.indexOf(ch)];});}
   var tw=36,gap=6,x0=170-(n*tw+(n-1)*gap)/2,first=labels(copies[0]);
   first.forEach(function(t,i){var x=x0+i*(tw+gap);if(t[1]<0){F.rect(x,14,tw,34,"g-rule",4);FT(F,x+tw/2,37,t[0],"g-read");}else{F.rect(x,14,tw,34,tcls[t[1]],4);FT(F,x+tw/2,37,t[0],"g-tokentxt");}});
   FT(F,170,70,"If all "+n+" letters were different: "+n+"! = "+fmt(fact(n))+" orders.","g-txt");
   FT(F,170,88,g.groups.length?"Each word is counted "+g.groups.map(function(ch){return g.cnt[ch]+"!";}).join(" × ")+" = "+g.T+" times:":"No letter repeats: each word is counted once.","g-txt");
   var show=Math.min(P.c,copies.length,12);
   for(var i=0;i<show;i++){var col=i%3,row=Math.floor(i/3),t=FT(F,60+col*110,112+row*28,"","g-read");
     labels(copies[i]).forEach(function(lb){F.el("tspan",lb[1]<0?{}:{"class":cls[lb[1]]},t,lb[0]);});}
   if(g.T>12)FT(F,170,228,"… "+g.T+" labelled copies in all","g-lbl");
   var den=g.groups.map(function(ch){return g.cnt[ch]+"!";}),val=fact(n)/g.T,word=pl(val,"word","words");
   var frac=g.groups.length===0?n+"!":n+"!/"+(den.length>1?"("+den.join(" × ")+")":den[0])+" = "+fact(n)+"/"+g.T;
   var desc=g.groups.length?g.groups.map(function(ch){return ch+" "+times(g.cnt[ch]);}).join(", "):"no letter repeated";
   var html="<b>"+w+"</b>: "+n+" letters, "+desc+": "+frac+" = <b>"+word+"</b>."+(val===1?" All the letters are the same, so there is only one word.":"")+"<br>"+(g.groups.length?"Shown: "+show+" of the "+g.T+" labelled copies that spell "+w+".":w+" has no repeated letter, so each word appears only once.");
   return {box:w+": "+(g.groups.length?frac:n+"!")+" = "+word,html:html};}},

 chooser:{aria:"interactive chooser: which count to use",frame:{canvas:true,height:268},
  sliders:[{id:"n",label:"<i>n</i>",min:1,max:10,step:1,value:5,dec:0},{id:"k",label:"<i>k</i>",min:0,max:6,step:1,value:3,dec:0}],
  choice:{id:"sit",label:"situation",options:["repeats allowed","k of n, no repeats","all n in a row"],value:"k of n, no repeats"},
  fix:function(P,set){set("n",Math.round(P.n));var k=Math.round(P.k);if(P.sit!=="repeats allowed"&&k>P.n)k=P.n;if(k<0)k=0;set("k",k);},
  tour:function(){return [{to:{n:5,k:3},ms:500},{to:{k:6},ms:1500},{to:{n:3},ms:1500},{to:{n:5,k:3},ms:1500}];},
  draw:function(F,P){var n=P.n,k=P.k,s=P.sit,ki,name,ex,vals=null,labs=null,val,calc,boxc,html;
   if(s==="k of n, no repeats"){ki=5;name="Order matters, no repeats";ex="Choose "+k+" of "+n+" different objects in order.";vals=down(n,k);labs=ORD.slice(0,k);val=perm(n,k);
     calc=k?vals.join(" × ")+" = "+fmt(val):"1 way (choose nothing)";boxc=n+"!/"+(n-k)+"! = "+fmt(val);
     html="Order matters, no repeats → <b>Key idea 5</b>: "+n+"!/"+(n-k)+"! = "+(k>1?vals.join(" × ")+" = ":"")+"<b>"+fmt(val)+"</b>"+(k?"":" (choose nothing)")+"."+(k===n&&n>1?"<br>All "+n+" are used, so this is also "+n+"! (Key idea 4).":"");}
   else if(s==="repeats allowed"){ki=3;name="Repeats allowed";ex="A code of "+pl(k,"place","places")+", each any of "+n+".";vals=Array(k).fill(n);labs=ORD.slice(0,k);val=Math.pow(n,k);
     calc=k?vals.join(" × ")+" = "+fmt(val):n+"⁰ = 1";boxc=n+sup(k)+" = "+fmt(val);
     html="Repeats allowed → <b>Key idea 3</b>: "+n+"<sup>"+k+"</sup> = "+(k>1?vals.join(" × ")+" = ":"")+"<b>"+fmt(val)+"</b>"+(k?"":" (no places: 1 way)")+".";}
   else{var kk=0;ki=4;val=fact(n)/fact(kk);name=kk?"All in a row, some identical":"All in a row, all different";
     ex=kk?"A row of "+n+" objects, "+k+" of them identical, the rest different.":"A row of "+n+" different objects.";
     calc=kk?n+"!/"+k+"! = "+fmt(fact(n))+"/"+fact(k)+" = "+fmt(val):n+"! = "+fmt(val);boxc=kk?n+"!/"+k+"! = "+fmt(val):n+"! = "+fmt(val);
     html=(kk?"Some objects identical → <b>Key idea 6</b>: "+n+"!/"+k+"! = "+fmt(fact(n))+"/"+fact(k)+" = <b>"+fmt(val)+"</b>.":"All "+n+" different objects in a row → <b>Key idea 4</b>: the count is "+n+"! = <b>"+fmt(val)+"</b>.")+"<br>Each object is used exactly once: this is not “repeats allowed”.";}
   FT(F,170,20,name+" → Key idea "+ki,"g-readA");
   FT(F,170,40,ex,"g-txt");
   if(s==="all n in a row"){var tw=Math.min(28,(320-(n-1)*4)/n),x0=170-(n*tw+(n-1)*4)/2,other="BCDEFGHIJK",o=0;
     for(var i=0;i<n;i++){var x=x0+i*(tw+4),same=kk&&i<k;F.rect(x,74,tw,32,same?"g-tokenA":"g-rule",4);FT(F,x+tw/2,95,same?"A":other[o++],same?"g-tokentxt":"g-read");}
     if(kk)FT(F,170,128,"the "+k+" A’s have only one order: divide by "+k+"!","g-lbl");}
   else if(vals.length)slots(F,vals,labs,66);
   else FT(F,170,92,"no places to fill","g-lbl");
   FT(F,170,170,calc,"g-read");
   return {box:name+": "+boxc,html:html};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_c1" */
  var mark='[data-s67="s6_m3_c1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
