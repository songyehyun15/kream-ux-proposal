(function(){
var world=document.getElementById("world"), hud=document.getElementById("hud");
var secs=[].slice.call(document.querySelectorAll(".sec"));
var tgt=null, S=1, ox=0, oy=0, v=0, maxV=0, stops=[], anim=0, hooks={}, last={};
var fmt=function(n){return Math.round(n).toLocaleString("ko-KR")};
function clamp(x,a,b){return Math.max(a,Math.min(b,x))}
function within(el,anc){ var y=0; while(el&&el!==anc){ y+=el.offsetTop; el=el.offsetParent; } return y; }
function countUp(el){
  var to=parseFloat(el.dataset.count), dec=+(el.dataset.dec||0), t0=null, dur=1100;
  function f(t){ if(!t0)t0=t; var p=Math.min(1,(t-t0)/dur), e=1-Math.pow(1-p,3), x=to*e;
    el.textContent = dec? x.toFixed(dec) : fmt(x); if(p<1) requestAnimationFrame(f); }
  requestAnimationFrame(f);
}
function animNum(el,from,to,dur){ var t0=null; dur=dur||700;
  function f(t){ if(!t0)t0=t; var p=Math.min(1,(t-t0)/dur), e=1-Math.pow(1-p,3); el.textContent=fmt(from+(to-from)*e); if(p<1) requestAnimationFrame(f); }
  requestAnimationFrame(f); }

/* ── 배치 ── */
function layout(){
  secs.forEach(function(sec){ if(sec.dataset.steps!==undefined) sec.style.height=(1080+(+sec.dataset.steps)*(+sec.dataset.beat))+"px"; });
  stops=[];
  secs.forEach(function(sec){
    sec._top=within(sec,world); sec._h=sec.offsetHeight;
    sec._pin=sec.querySelector(":scope > .pin-in");
    if(sec.dataset.steps!==undefined){ for(var k=0;k<=+sec.dataset.steps;k++) stops.push(sec._top+k*(+sec.dataset.beat)); }
    else sec.querySelectorAll("[data-stop]").forEach(function(el){
      var c = el.dataset.c!==undefined ? +el.dataset.c : within(el,sec)+el.offsetHeight/2; stops.push(sec._top+c-540); });
    sec._rv=[].slice.call(sec.querySelectorAll(".rv")).map(function(el){ return [el, sec._top+within(el,sec)]; });
    // 한 STOP 안의 두 번째 정지점: 이 지점에 오면 그 줄에 j2를 붙여 다음 화면으로 넘긴다
    sec._at=[].slice.call(sec.querySelectorAll(".jat")).map(function(el){ return [el.parentNode, sec._top+within(el,sec)-540]; });
    var jl=sec.querySelector(".jline"); if(jl){ sec._jl=[sec._top+within(jl,sec), jl.offsetHeight]; }
    sec._cards=[].slice.call(sec.querySelectorAll(".card"));
  });
  stops=stops.map(function(x){return Math.max(0,Math.round(x))}).sort(function(a,b){return a-b}).filter(function(x,i,a){return i===0||x-a[i-1]>4});
  maxV=Math.max(0,world.offsetHeight-1080); v=clamp(v,0,maxV); render();
}
function fit(){
  var stage=fitStage(); S=stage.scale; ox=stage.x; oy=stage.y;
  hud.style.transform="translate("+ox+"px,"+oy+"px) scale("+S+")"; layout();
}

/* ── 그리기 ── */
var CH={research:1,journey:1,scope:2,turn:3,split:4,seller:4,result:4,pf:4,honest:5,learn:6};
var chap=document.getElementById("chap"), spineI=document.getElementById("spineI"), num=document.getElementById("num");
function applyStep(sec,el,k,p){
  el.querySelectorAll("[data-s]").forEach(function(e){ var on=k>=+e.dataset.s, was=e.classList.contains("in"); e.classList.toggle("in",on); if(on&&!was) e.querySelectorAll("[data-count]").forEach(countUp); });
  for(var i=1;i<=12;i++) el.classList.toggle("st"+i,k>=i);
  if(hooks[sec.id]) hooks[sec.id](k,p===undefined?-1:p);
}
// 표지가 한 장으로 줄어도 팀에서 공유하는 본문 쪽 번호와 #링크는 9쪽부터 그대로 둔다.
// 이전 8쪽 주소는 본문 첫 장에 연결하며, 발표 중에는 별도 정지점이 없다.
function pageNumber(index){ return index<7 ? index+1 : index+2; }
function render(){
  world.style.transform="translate("+ox+"px,"+(oy-v*S)+"px) scale("+S+")";
  var mid=v+540, cur=null;
  secs.forEach(function(sec,si){
    var local=v-sec._top;
    if(mid>=sec._top && mid<sec._top+sec._h) cur=sec;
    if(local<-1400 || local>sec._h+300) return;
    if(sec._pin) sec._pin.style.transform="translateY("+clamp(local,0,sec._h-1080)+"px)";
    if(sec.dataset.steps!==undefined){
      var b=+sec.dataset.beat, n=+sec.dataset.steps, k=clamp(Math.floor((local+b*0.5)/b),0,n);
      if(last[sec.id]!==k){ var p=last[sec.id]; last[sec.id]=k; applyStep(sec,sec._pin,k,p); }
    }
    sec._rv.forEach(function(r){ r[0].classList.toggle("in", r[1]+140 < v+1080*0.86); });
    sec._at.forEach(function(r){ r[0].classList.toggle("j2", v>=r[1]-3); });
    if(sec._jl) sec.style.setProperty("--jp", clamp((mid-sec._jl[0])/sec._jl[1],0,1));
    if(sec._cards.length) splitUpd(sec,local);
  });
  // 표지에서 출발할 때 오프닝의 첫 카메라 이동을 시작한다.
  var pastCover=v>0;
  if(coldOn!==pastCover){ coldOn=pastCover; sendCold(); }
  var c=cur?CH[cur.id]||0:0;
  chap.classList.toggle("off",!c);
  chap.querySelectorAll("li").forEach(function(li,k){ li.classList.toggle("cur",k+1===c); li.classList.toggle("past",k+1<c); });
  spineI.style.height=(maxV? v/maxV*100:0)+"%";
  var si=0; for(var i=0;i<stops.length;i++) if(stops[i]<=v+3) si=i;
  num.textContent=pageNumber(si)+" / "+pageNumber(stops.length-1);
}
function splitUpd(sec,local){
  var c=local+540, best=sec._cards[0], bd=1e9;
  sec._cards.forEach(function(cd){ var d=Math.abs(+cd.dataset.c-c); if(d<bd){bd=d;best=cd;} });
  sec._cards.forEach(function(cd){ cd.classList.toggle("act",cd===best); });
  var it=best.dataset.item;
  if(sec.dataset.item!==it){ sec.dataset.item=it;
    sec.querySelectorAll(".scr").forEach(function(x){ x.style.transform="translateY(-"+(it*100)+"%)"; }); }
  sec.dataset.stage=best.dataset.stage;
  sec.querySelectorAll(".itabs span").forEach(function(t){ var i=+t.dataset.i; t.classList.toggle("on",i==best.dataset.tab && best.dataset.stage!=="0"); t.classList.toggle("past",i<best.dataset.tab); });
}

/* ── 장면 훅 ── */
var coldK=0,coldOn=false,coldFrame=document.getElementById("coldF");
function sendCold(){
  if(coldFrame.contentWindow) coldFrame.contentWindow.postMessage({cold:coldK,active:coldOn},"*");
}
hooks.cold=function(s){ coldK=s; sendCold(); };
coldFrame.addEventListener("load",sendCold);
hooks.result=function(s){ var el=document.getElementById("bigN"); var want=s>=1?37:13; var have=+el.textContent.replace(/,/g,""); if(have!==want) animNum(el,have,want,s>=1?1200:400); };
var pfSec=document.getElementById("pf");
var sellK=0;hooks.seller=function(k){ sellK=k; var f=document.getElementById("sellerF"); if(f&&f.contentWindow) f.contentWindow.postMessage({seller:k},"*"); };
(function(){ var f=document.getElementById("sellerF"); if(f) f.addEventListener("load",function(){ f.contentWindow.postMessage({seller:sellK},"*"); }); })();
hooks.pf=function(k){
  var fr=pfSec.querySelectorAll(".fr");
  fr.forEach(function(f,i){ f.classList.toggle("cur",i===k); f.classList.toggle("done",i<k); });
  pfSec.querySelector(".track2").style.transform="translateX("+(pfSec.querySelector(".film").clientWidth/2-132-k*304)+"px)";
  document.getElementById("pfN").textContent=(k+1<10?"0":"")+(k+1);
  document.getElementById("pfT").textContent=fr[k].dataset.t; document.getElementById("pfE").textContent=fr[k].dataset.e;
};

/* ── 이동 ── */
function go(t,instant){
  cancelAnimationFrame(anim); t=clamp(t,0,maxV);
  if(instant){ tgt=null; v=t; render(); save(); return; }
  tgt=t;
  var from=v, d=t-from, dur=clamp(320+Math.abs(d)*0.42,420,1150), t0=null;
  function f(ts){ if(!t0)t0=ts; var p=Math.min(1,(ts-t0)/dur), e=p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
    v=from+d*e; render(); if(p<1) anim=requestAnimationFrame(f); else { tgt=null; save(); } }
  anim=requestAnimationFrame(f);
}
function base(){ return tgt!==null? tgt : v; }
function next(){ var b=base(); for(var i=0;i<stops.length;i++) if(stops[i]>b+3) return go(stops[i]); }
function prev(){ var b=base(); for(var i=stops.length-1;i>=0;i--) if(stops[i]<b-3) return go(stops[i]); }
function save(){ var si=0; for(var i=0;i<stops.length;i++) if(stops[i]<=v+3) si=i; try{ history.replaceState(null,"","#"+pageNumber(si)); }catch(e){} }
window.deck={next:next,prev:prev,go:go,stops:function(){return stops},v:function(){return v}};

/* 휠: 한 번 굴리면 한 단계만 — 관성 스크롤이 멈출 때까지 잠금 */
var wAcc=0, wLock=false, wT=null;
addEventListener("wheel",function(e){ e.preventDefault();
  clearTimeout(wT); wT=setTimeout(function(){ wLock=false; wAcc=0; },220);
  if(wLock) return;
  wAcc+=e.deltaY;
  if(Math.abs(wAcc)>=40){ wLock=true; if(wAcc>0) next(); else prev(); wAcc=0; }
},{passive:false});
addEventListener("keydown",function(e){
  if(e.metaKey||e.ctrlKey||e.altKey) return; var k=e.key;
  if(k==="ArrowRight"||k==="ArrowDown"||k==="PageDown"||k===" "||k==="Enter"){ e.preventDefault(); next(); }
  else if(k==="ArrowLeft"||k==="ArrowUp"||k==="PageUp"){ e.preventDefault(); prev(); }
  else if(k==="Home") go(0); else if(k==="End") go(maxV);
  else if(k==="f"||k==="F"){ if(!document.fullscreenElement) document.documentElement.requestFullscreen(); else document.exitFullscreen(); }
  else if(k==="g"||k==="G") toggleOv(); else if(k==="Escape") toggleOv(false);
});
var ov=document.getElementById("ov");
function toggleOv(o){ var open=o===undefined?!ov.classList.contains("open"):o; ov.classList.toggle("open",open);
  if(open){ ov.innerHTML=""; secs.forEach(function(s,i){ var b=document.createElement("button"); b.innerHTML="<span>"+(i+1)+"</span>"+s.dataset.title;
    b.onclick=function(){ toggleOv(false); var t=s._top; for(var j=0;j<stops.length;j++) if(stops[j]>=s._top-2){ t=stops[j]; break; } go(t); }; ov.appendChild(b); }); } }

addEventListener("resize",fit);
fit();
var h=parseInt(location.hash.slice(1),10); if(h>=9) h--;
if(!isNaN(h)&&stops[h-1]!==undefined) go(stops[h-1],true);
document.documentElement.classList.remove("starting");
if(document.fonts&&document.fonts.ready) document.fonts.ready.then(function(){ var si=0; for(var i=0;i<stops.length;i++) if(stops[i]<=v+3) si=i; layout(); v=stops[si]||0; render(); });
})();
