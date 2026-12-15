/* ── 운영 정의서: 부서 네 곳의 지금 → 출시 후, 마지막에 바뀐 네 곳 ── */
(function(){
var R=document.querySelector("#ops .o-dv"), K=0, T=[], ship=5000;
function $(s,e){ return (e||R).querySelector(s); }
function all(s,f,e){ [].forEach.call((e||R).querySelectorAll(s),f); }
function later(f,t){ T.push(setTimeout(f,t)); }
function clr(){ T.forEach(clearTimeout); T=[]; }
function view(i){ return $('.o-vw[data-i="'+i+'"]'); }
function won(n){ return n.toLocaleString("ko-KR"); }
/* 배송비 값 하나로 화면의 배송비와 총액이 함께 바뀐다 (상품가와 수수료 268,500원) */
var OUT={ sh:function(v){ return won(v)+"원"; }, tt:function(v){ return won(268500+v)+"원"; } };
function paint(v){ all("[data-o]",function(e){ var h=OUT[e.dataset.o](v); if(e.tagName==="B") e.innerHTML=h; else e.innerHTML="<b>"+h+"</b>"; }); }
function setShip(to,ms){ var from=ship, w=view(2), t0=0; ship=to; w.classList.remove("o-chg");
  if(to!==5000){ void w.offsetWidth; w.classList.add("o-chg"); }
  if(!ms) return paint(to);
  requestAnimationFrame(function f(t){ t0=t0||t; if(ship!==to) return; var q=Math.min(1,(t-t0)/ms); paint(q===1?to:Math.round((from+(to-from)*q)/100)*100); if(q<1) requestAnimationFrame(f); }); }
/* 검수 기록: 적는 대로 상품 카드에 보인다 */
var REC=[["스크래치","뒤꿈치","1cm 미만","3장"],["박스 손상","뚜껑 눌림","3cm 미만","3장"]];
function recClear(){ var w=view(1); w.classList.remove("o-alt"); all(".o-cvr",function(c){ c.classList.remove("o-hid"); },w); $(".o-gw",w).classList.remove("o-on");
  all(".o-fm b",function(b){ b.textContent=""; b.classList.remove("o-ty"); }); all(".o-sw button",function(b){ b.classList.toggle("o-on",b.dataset.v==="0"); }); }
function rec(v){ clr(); recClear(); var w=view(1); w.classList.toggle("o-alt",v===1); all(".o-sw button",function(b){ b.classList.toggle("o-on",+b.dataset.v===v); });
  [].forEach.call(R.querySelectorAll(".o-fm b"),function(b,i){ var s=REC[v][i], t=i*130+80;
    later(function(){ b.classList.add("o-ty"); },t);
    for(var k=1;k<=s.length;k++) (function(k){ later(function(){ b.textContent=s.slice(0,k); },t+k*24); })(k);
    later(function(){ b.classList.remove("o-ty"); if(i>0) $(".o-cvr.o-p"+i,w).classList.add("o-hid"); if(i===3) $(".o-gw",w).classList.add("o-on"); },t+s.length*24+40); }); }
function crit(c,on){ var l=$('.o-cr li[data-c="'+c+'"]'), g=$(".o-gw.o-"+c,view(0)); if(on===undefined) on=!l.classList.contains("o-on"); l.classList.toggle("o-on",on); g.classList.toggle("o-on",on); }
function blank(d){ 
  if(d===0) ["a","b","c"].forEach(function(c){ crit(c,false); });
  if(d===1) recClear();
  if(d===2) setShip(5000);
  if(d===3){ all(".o-qa .o-on",function(x){ x.classList.remove("o-on"); }); $(".o-gw",view(3)).classList.remove("o-on"); } }
function run(d){
  if(d===0) ["c","b","a"].forEach(function(c,i){ later(function(){ crit(c,true); },260+i*130); });
  if(d===1) rec(0);
  if(d===2) later(function(){ var b=$('.o-st button[data-d="-500"]'); b.classList.add("o-hit"); later(function(){ b.classList.remove("o-hit"); },260); setShip(4000,380); },300);
  if(d===3){ later(function(){ $(".o-gw",view(3)).classList.add("o-on"); $(".o-qq").classList.add("o-on"); },260); later(function(){ $(".o-an").classList.add("o-on"); },480); } }
hooks.ops=function(k){ clr(); K=k; R.dataset.step=k; var en=$(".o-en"); en.classList.remove("o-dn");
  all(".o-ti",function(t){ t.dataset.m=0; });
  if(k===8){ all(".o-ti",function(t,i){ later(function(){ t.dataset.m=1; },350+i*130); }); later(function(){ en.classList.add("o-dn"); },900); return; }
  var d=k>>1, after=k%2;
  all(".o-tb span,.o-pn .o-bx,.o-vw",function(x){ x.classList.toggle("o-on",+x.dataset.i===d); });
  blank(d); $('.o-bx[data-i="'+d+'"]').dataset.p=after?2:0; view(d).dataset.m=after;
  if(after) run(d); };
/* 눌러 보기 */
function at(k,f){ if(K!==k) stepTo("ops",k); clr(); f(); }
all(".o-tb span",function(e){ e.onclick=function(){ stepTo("ops",e.dataset.i*2); }; });
all(".o-bx",function(b,i){ $(".o-nw",b).onclick=function(){ stepTo("ops",i*2); }; $(".o-af",b).onclick=function(){ stepTo("ops",i*2+1); }; });
all(".o-cr li",function(l){ l.onclick=function(){ at(1,function(){ ["a","b","c"].forEach(function(c){ if(c===l.dataset.c) crit(c); }); }); }; });
all(".o-sw button",function(b){ b.onclick=function(){ b.blur(); at(3,function(){ rec(+b.dataset.v); }); }; });
all(".o-st button",function(b){ b.onclick=function(){ b.blur(); at(5,function(){ setShip(Math.max(0,Math.min(9000,ship+ +b.dataset.d)),350); }); }; });
all(".o-ti",function(t){ t.onpointermove=function(){ if($(".o-en").classList.contains("o-dn")) t.dataset.m=0; }; t.onpointerleave=function(){ if($(".o-en").classList.contains("o-dn")) t.dataset.m=1; }; });
paint(5000);
})();
