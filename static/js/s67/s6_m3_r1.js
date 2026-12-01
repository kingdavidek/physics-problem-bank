/* s6_m3_r1: the graphs of S6_M3_R1, as the sheet drew them (engine, EXPLORERS and FIGS unchanged). Written by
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
/* ---------- helpers for the random-variable explorers ---------- */
function gcd(a,b){a=Math.abs(a);b=Math.abs(b);while(b){var t=b;b=a%b;a=t;}return a;}
function frac(m,n){if(m===0)return "0";if(m===n)return "1";var g=gcd(m,n);return (m/g)+"/"+(n/g);}
function euro(v){if(Math.abs(v)<0.005)v=0;return (v<0?MINUS:"")+Math.abs(v).toFixed(2)+" €";}
function bar(F,x,p,w,cls){if(p<=1e-9)return null;var x0=F.sx(x-w/2),x1=F.sx(x+w/2),y0=F.sy(0),y1=F.sy(p);return el("rect",{"class":cls,x:x0,y:y1,width:x1-x0,height:y0-y1},F.dyn);}
var RV={
 "heads in 2 coins":{x:[0,1,2],n:[1,2,1],N:4,desc:I("X")+" = number of heads when 2 coins are tossed. There are 4 equally likely outcomes: TT; HT, TH; HH."},
 "sixes in 2 dice":{x:[0,1,2],n:[25,10,1],N:36,desc:I("X")+" = number of sixes when 2 dice are thrown. There are 36 equally likely outcomes (a 6 × 6 grid)."},
 "larger score of 2 dice":{x:[1,2,3,4,5,6],n:[1,3,5,7,9,11],N:36,desc:I("X")+" = the larger of the two scores when 2 dice are thrown (for a double, that score). There are 36 equally likely outcomes."}
};
var GAMES={
 "wheel":{x:[0,2,10],p:[0.5,0.3,0.2],ps:["0.5","0.3","0.2"],E:2.6,Es:"2.6",Es0:"2.6",Eb:"2.6",exact:true},
 "lottery ticket":{x:[0,10],p:[0.9,0.1],ps:["0.9","0.1"],E:1,Es:"1",Es0:"1",Eb:"1",exact:true},
 "die game":{x:[0,2,6],p:[3/6,2/6,1/6],ps:["3/6","2/6","1/6"],E:5/3,Es:"5/3 ≈ 1.67",Es0:"5/3",Eb:"about 1.67",exact:false}
};
var EXPLORERS={
 rv_table:{aria:"bar chart of a probability distribution, with the bars from a upwards shaded",
  frame:{xmin:-0.0001,xmax:7.8,ymin:0,ymax:0.8,xstep:100,xlab:100,ystep:0.1,ylab:0.2,xname:"x",yname:"P(X = x)"},
  sliders:[{id:"a",label:I("a"),min:0,max:6,step:1,value:1,dec:0}],
  choice:{id:"exp",label:"experiment",options:["heads in 2 coins","sixes in 2 dice","larger score of 2 dice"],value:"heads in 2 coins"},
  fix:function(P,set){var E=RV[P.exp],a=Math.round(P.a);a=Math.max(E.x[0],Math.min(E.x[E.x.length-1],a));set("a",a);},
  tour:function(P){return [{to:{a:0},ms:600},{to:{a:6},ms:3000}];},
  draw:function(F,P){var E=RV[P.exp],a=P.a,N=E.N,terms=[],m=0,row1="",row2="";
   E.x.forEach(function(x,i){var p=E.n[i]/N,on=x>=a;
     bar(F,x+1,p,0.56,on?"g-shadeB":"g-shadeA");
     el("text",{"class":"g-lbl g-halo",x:F.sx(x+1),y:F.sy(p)-4,"text-anchor":"middle"},F.top,E.n[i]+"/"+N);
     el("text",{"class":"g-lbl",x:F.sx(x+1),y:F.B+12,"text-anchor":"middle"},F.top,String(x));
     row1+="<td>"+x+"</td>";row2+="<td>"+E.n[i]+"/"+N+"</td>";
     if(on){terms.push(E.n[i]+"/"+N);m+=E.n[i];}});
   var tot=E.n.reduce(function(s,v){return s+v;},0);
   var res=terms.join(" + ");if(terms.length>1)res+=" = "+m+"/"+N;var sm=frac(m,N);if(sm!==m+"/"+N)res+=" = "+sm;
   var note=a===E.x[0]?" Every value is allowed, so the answer is 1.":(terms.length===1?" Only one value is allowed.":"");
   return {box:"P(X ≥ "+a+") = "+sm+": add the shaded bars",
    html:E.desc+"<table class=\"mini\"><tr><th>"+I("x")+"</th>"+row1+"</tr><tr><th>"+I("P")+"("+I("X")+" = "+I("x")+")</th>"+row2+"</tr></table>"+
     "All the probabilities add up to "+tot+"/"+N+" = 1.<br>"+I("a")+" = "+a+": <b>"+I("P")+"("+I("X")+" ≥ "+a+") = "+res+"</b>."+note};}},
 expected_gain:{aria:"bar chart of the prize in a game, with the expected value and the stake marked",
  frame:{xmin:-0.0001,xmax:13.5,ymin:0,ymax:1,xstep:100,xlab:100,ystep:0.1,ylab:0.2,xname:"prize (€)",yname:"probability"},
  sliders:[{id:"s",label:"stake (€)",min:0,max:5,step:0.1,value:2,dec:1}],
  choice:{id:"g",label:"game",options:["wheel","lottery ticket","die game"],value:"wheel"},
  fix:function(P,set){set("s",Math.round(P.s*10)/10);},
  tour:function(P){return [{to:{s:0},ms:900},{to:{s:5},ms:3200}];},
  draw:function(F,P){var G=GAMES[P.g],s=P.s,E=G.E;
   for(var v=0;v<=10;v++)el("text",{"class":"g-lbl",x:F.sx(v+1),y:F.B+12,"text-anchor":"middle"},F.top,String(v));
   var parts=[];G.x.forEach(function(x,i){bar(F,x+1,G.p[i],0.6,"g-shadeA");
     el("text",{"class":"g-lbl g-halo",x:F.sx(x+1),y:F.sy(G.p[i])-4,"text-anchor":"middle"},F.top,G.ps[i]);parts.push(x+" × "+G.ps[i]);});
   F.line(E+1,0,E+1,1,"g-sec");F.line(s+1,0,s+1,0.86,"g-cursor");
   var right=E+1<8;
   el("text",{"class":"g-readB g-halo",x:F.sx(E+1)+(right?4:-4),y:F.T+10,"text-anchor":right?"start":"end"},F.top,"E(X) "+(G.exact?"= ":"≈ ")+euro(E));
   el("text",{"class":"g-read g-halo",x:F.sx(s+1)+(s+1<8?4:-4),y:F.sy(0.86)+10,"text-anchor":s+1<8?"start":"end"},F.top,"stake "+euro(s));
   var g=E-s,fair=G.exact&&Math.abs(g)<1e-9;if(G.exact)g=Math.round(g*100)/100;
   var line1="<b>"+I("E")+"("+I("X")+") = "+parts.join(" + ")+" = "+G.Es+" €</b>: the bars balance at "+G.Eb+".";
   var eq=G.exact?" = ":" ≈ ";
   var line2="Stake "+euro(s)+": expected gain = "+G.Es0+" "+MINUS+" "+num(s,1)+eq+"<b>"+euro(g)+"</b> per game. ";
   if(fair)line2+="The game is <b>fair</b>.";
   else if(g>0)line2+="Not fair: on average the player wins "+(G.exact?"":"about ")+euro(g)+" per game.";
   else line2+="Not fair: on average the player loses "+(G.exact?"":"about ")+euro(-g)+" per game.";
   var tot=100*g,line3=fair?"Over 100 games the total gain is about 0 €.":"Over 100 games the total gain is about 100 × "+(g<0?"("+euro(g).replace(" €","")+")":euro(g).replace(" €",""))+(G.exact?" = ":" ≈ ")+euro(G.exact?tot:Math.round(tot)).replace(".00 €"," €")+".";
   if(!G.exact)line3+=" The fair stake is "+G.Es+" €, which is between two steps of the slider.";
   return {box:"E(X) "+(G.exact?"= ":"≈ ")+euro(E)+", stake "+euro(s)+": expected gain "+(G.exact?"":"≈ ")+euro(g),
    html:line1+"<br>"+line2+"<br>"+line3};}},
 spread:{aria:"bar chart of three values 5 - d, 5 and 5 + d, with the band from E(X) - sigma to E(X) + sigma shaded",
  frame:{xmin:0,xmax:10,ymin:0,ymax:1,xstep:1,xlab:1,ystep:0.1,ylab:0.2,xname:"x",yname:"P(X = x)"},
  sliders:[{id:"d",label:I("d"),min:1,max:4,step:1,value:2,dec:0},{id:"q",label:I("q"),min:0,max:0.5,step:0.05,value:0.25,dec:2}],
  fix:function(P,set){set("d",Math.max(1,Math.min(4,Math.round(P.d))));set("q",Math.max(0,Math.min(0.5,Math.round(P.q*20)/20)));},
  tour:function(P){return [{to:{d:1,q:0.1},ms:900},{to:{q:0.5},ms:2200},{to:{d:4},ms:2200},{to:{q:0},ms:2200}];},
  draw:function(F,P){var d=P.d,q=P.q,mid=Math.round((1-2*q)*100)/100,xs=[5-d,5,5+d],ps=[q,mid,q];
   var V=Math.round(2*q*d*d*10000)/10000,sg=Math.sqrt(V),sr=Math.round(sg*100)/100,exact=Math.abs(sg-sr)<1e-9;
   if(sg>0)el("rect",{"class":"g-shadeAlt",x:F.sx(5-sg),y:F.T,width:F.sx(5+sg)-F.sx(5-sg),height:F.B-F.T},F.dyn);
   F.line(5,0,5,1,"g-sec");
   var qs=num(q,2),ms=num(mid,2);
   xs.forEach(function(x,i){if(ps[i]>1e-9){bar(F,x,ps[i],0.5,"g-shadeA");el("text",{"class":"g-lbl g-halo",x:F.sx(x),y:F.sy(ps[i])-4,"text-anchor":"middle"},F.top,num(ps[i],2));}});
   el("text",{"class":"g-readB g-halo",x:F.sx(5)+4,y:F.T+10},F.top,"E(X) = 5");
   var Vt=qs+" × ("+xs[0]+" "+MINUS+" 5)² + "+ms+" × (5 "+MINUS+" 5)² + "+qs+" × ("+xs[2]+" "+MINUS+" 5)²";
   var sigma=V===0?"σ = 0":"σ = √"+num(V,4)+(exact?" = ":" ≈ ")+num(sr,2);
   var html="Values "+xs.join(", ")+" with probabilities "+qs+", "+ms+", "+qs+".<br>"+I("E")+"("+I("X")+") = "+xs[0]+" × "+qs+" + 5 × "+ms+" + "+xs[2]+" × "+qs+" = 5.<br>"+
     I("V")+"("+I("X")+") = "+Vt+" = "+num(V,4)+".<br><b>"+sigma+"</b>. ";
   if(q===0)html+="All the probability is on 5: "+I("X")+" is always 5, so there is no spread.";
   else{html+="The shaded band runs from "+num(5-sg,2)+" to "+num(5+sg,2)+" ("+I("E")+"("+I("X")+") "+MINUS+" σ to "+I("E")+"("+I("X")+") + σ).";
     if(mid===0)html+=" The middle value has probability 0: "+I("X")+" is always "+d+" away from 5, so σ = "+d+".";}
   return {box:"E(X) = 5,  "+sigma+(V===0?": no spread":""),html:html};}},
 two_games:{aria:"bar charts of the prizes of game A and game B, with their expected values marked",
  frame:{xmin:-0.0001,xmax:25.5,ymin:0,ymax:1,xstep:100,xlab:100,ystep:0.1,ylab:0.2,xname:"prize (€)",yname:"probability"},
  sliders:[{id:"w",label:"B's prize (€)",min:1,max:20,step:1,value:10,dec:0},{id:"q",label:"its probability",min:0.05,max:0.5,step:0.05,value:0.3,dec:2}],
  fix:function(P,set){set("w",Math.max(1,Math.min(20,Math.round(P.w))));set("q",Math.max(0.05,Math.min(0.5,Math.round(P.q*20)/20)));},
  tour:function(P){return [{to:{w:15,q:0.2},ms:1500},{to:{w:20,q:0.5},ms:2200},{to:{w:4,q:0.5},ms:2200}];},
  draw:function(F,P){var w=P.w,q=P.q,r=Math.round((1-q)*100)/100,EA=3,EB=Math.round(w*q*100)/100;
   for(var v=0;v<=20;v+=2)el("text",{"class":"g-lbl",x:F.sx(v+1),y:F.B+12,"text-anchor":"middle"},F.top,String(v));
   bar(F,2+1-0.28,0.5,0.45,"g-shadeA");bar(F,4+1-0.28,0.5,0.45,"g-shadeA");
   bar(F,0+1+0.28,r,0.45,"g-shadeAlt");bar(F,w+1+0.28,q,0.45,"g-shadeAlt");
   F.line(EA+1,0,EA+1,1,"g-brA");F.line(EB+1,0,EB+1,1,"g-run");
   var same=Math.abs(EB-EA)<1e-9;
   if(same)el("text",{"class":"g-read g-halo",x:F.sx(EA+1)+4,y:F.T+10},F.top,"E(A) = E(B) = 3 €");
   else{var bl=EB<EA;el("text",{"class":"g-readA g-halo",x:F.sx(EA+1)+(bl?4:-4),y:F.T+10,"text-anchor":bl?"start":"end"},F.top,"E(A)");
     el("text",{"class":"g-readB g-halo",x:F.sx(EB+1)+(bl?-4:4),y:F.T+10,"text-anchor":bl?"end":"start"},F.top,"E(B)");}
   el("text",{"class":"g-readA g-halo",x:F.R-4,y:F.T+26,"text-anchor":"end"},F.top,"A: 2 € or 4 €");
   el("text",{"class":"g-readB g-halo",x:F.R-4,y:F.T+40,"text-anchor":"end"},F.top,"B: 0 € or "+w+" €");
   var VB=Math.round(q*(1-q)*w*w*10000)/10000,sB=Math.sqrt(VB),sBr=Math.round(sB*100)/100,ex=Math.abs(sB-sBr)<1e-9;
   var gB=Math.round((EB-3)*100)/100;
   var h1="Both games cost 3 €.<br><b>A</b>: 2 € or 4 €, probability 0.5 each. "+I("E")+" = 2 × 0.5 + 4 × 0.5 = 3 €, σ = 1 €.<br>"+
     "<b>B</b>: "+w+" € with probability "+num(q,2)+", otherwise 0 €. "+I("E")+" = "+w+" × "+num(q,2)+" = "+num(EB,2)+" €.<br>"+
     I("V")+" = "+num(r,2)+" × (0 "+MINUS+" "+num(EB,2)+")² + "+num(q,2)+" × ("+w+" "+MINUS+" "+num(EB,2)+")² = "+num(VB,4)+", so σ = √"+num(VB,4)+(ex?" = "+num(sBr,2):" ≈ "+sBr.toFixed(2))+" €.<br>";
   var safer=sB<1-1e-9?"B":(sB>1+1e-9?"A":"neither");
   var h2;
   if(same)h2="<b>Same expected value</b> (expected gain 0 € for both): compare σ. "+(safer==="A"?"A is safer; B is riskier.":safer==="B"?"B is safer; A is riskier.":"They are equally risky.");
   else if(EB>EA)h2="<b>B has the higher expected value</b>, so B is better in the long run: expected gain "+num(gB,2)+" € per game for B, 0 € for A. But B is riskier (larger σ).";
   else h2="<b>A has the higher expected value</b>, so A is better in the long run: expected gain 0 € per game for A, "+num(gB,2)+" € for B."+(safer==="B"?" B is less risky (smaller σ), but worse on average.":safer==="A"?" A is also safer (smaller σ).":"");
   return {box:"A: E = 3 €, σ = 1 €  ·  B: E = "+num(EB,2)+" €, σ "+(ex?"= "+num(sBr,2):"≈ "+sBr.toFixed(2))+" €",html:h1+h2};}}
};

/* ---------- static figures for problems and solutions ---------- */
function mini(svg,f,name,o){var F=new Frame(svg,Object.assign({xmin:-4,xmax:4,ymin:-5,ymax:5,xlab:2,ylab:2,box:false},o||{}));F.path(f,"g-curve");el("text",{"class":"g-t3",x:40,y:60,fill:"currentColor"},svg,name);return F;}
var FIGS={};
function init(){
  /* the site's lesson page (scripts/s67_import/graphs.py): only this sheet's graphs, marked data-s67="s6_m3_r1" */
  var mark='[data-s67="s6_m3_r1"]';
  Array.prototype.forEach.call(document.querySelectorAll(".explorer[data-x]"+mark),function(d){var def=EXPLORERS[d.getAttribute("data-x")];if(def)Explorer(d,def);});
  Array.prototype.forEach.call(document.querySelectorAll("[data-fig]"+mark),function(d){var f=FIGS[d.getAttribute("data-fig")];if(f)f(d);});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
})();
