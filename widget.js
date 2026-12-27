(function(){
var BASE=(document.currentScript&&document.currentScript.src||'').replace(/widget\.js.*$/,'');
var css=`
#fp{direction:rtl;font-family:'Segoe UI',Tahoma,'Noto Sans Arabic',Arial,sans-serif;max-width:860px;margin:0 auto;color:#16202a}
#fp *{box-sizing:border-box}
#fp h2{font-size:1.25rem;margin:22px 0 10px;padding-right:10px;border-right:4px solid #0b8f5a}
#fp .lg{font-size:.78rem;color:#5b6b7a;margin-bottom:6px;text-align:center}
#fp .card{background:#fff;border:1px solid #e3e8ee;border-radius:14px;padding:12px 10px 10px;margin:10px 0;box-shadow:0 1px 4px rgba(20,40,60,.06)}
#fp .row{display:grid;grid-template-columns:1fr 112px 1fr;gap:6px;align-items:start}
#fp .tm{text-align:center;min-width:0}
#fp .tm img{width:44px;height:44px;object-fit:contain}
#fp .tn{font-weight:700;font-size:.95rem;margin:4px 0 8px;overflow-wrap:anywhere}
#fp .pb{border-radius:10px;padding:6px 0;font-weight:800;font-size:1.05rem;background:#eef3f7;color:#34495e}
#fp .pb.top{background:#0b8f5a;color:#fff}
#fp .pb small{display:block;font-weight:500;font-size:.64rem;opacity:.85}
#fp .mid{text-align:center;padding-top:6px}
#fp .tm2{font-size:1.15rem;font-weight:800}
#fp .dt{font-size:.7rem;color:#6b7b8a;margin-bottom:6px}
#fp .btn{display:inline-block;white-space:nowrap;background:#0b8f5a;color:#fff!important;text-decoration:none;border-radius:20px;padding:6px 14px;font-weight:700;font-size:.85rem}
#fp .btn.off{background:#b9c4cd;pointer-events:none}
#fp .dr{margin-top:8px;font-size:.78rem;color:#34495e}
#fp .live{background:#e8f6ef;color:#0b8f5a;border-radius:8px;padding:2px 8px;font-size:.72rem;font-weight:700}
#fp .sc{font-size:1.5rem;font-weight:900}
#fp .res{margin-top:8px;text-align:center;font-weight:700;font-size:.85rem}
#fp .ok{color:#0b8f5a}#fp .no{color:#c0392b}
#fp .foot{font-size:.72rem;color:#6b7b8a;text-align:center;margin:18px 0 6px;line-height:1.7}
#fp .empty{text-align:center;color:#6b7b8a;padding:24px}
@media(max-width:480px){#fp .btn{padding:6px 10px;font-size:.78rem}#fp .row{grid-template-columns:1fr 92px 1fr}#fp .tm img{width:36px;height:36px}#fp .tn{font-size:.85rem}}
`;
var st=document.createElement('style');st.textContent=css;document.head.appendChild(st);
var root=document.getElementById('fp');if(!root)return;
function isFin(m){return m.status==='FT'||m.status==='AET'||m.status==='PEN';}
function T(ts){return new Date(ts*1000).toLocaleTimeString('ar-MA-u-nu-latn',{hour:'2-digit',minute:'2-digit',hour12:false});}
function pb(v,top){return '<div class="pb'+(top?' top':'')+'">'+v+'%<small>فوز</small></div>';}
function card(m){
 var hasP=!!(m.p&&m.p.length===3);
 var mx=hasP?Math.max.apply(null,m.p):0,fin=isFin(m),now=Date.now()/1000,live=!fin&&now>=m.ts;
 var topIdx=hasP?m.p.indexOf(mx):-1,mid;
 if(fin){mid='<div class="sc">'+m.score[0]+' - '+m.score[1]+'</div><div class="dt">انتهت</div>';}
 else{mid='<div class="tm2">'+T(m.ts)+'</div><div class="dt">'+(live?'<span class="live">بدأت المباراة</span>':'بتوقيت جهازك')+'</div>';}
 var btn=m.article?'<a class="btn" href="'+m.article+'">'+(hasP?'التوقع':'التفاصيل')+'</a>':'<span class="btn off">'+(hasP?'التوقع قريباً':'التفاصيل قريباً')+'</span>';
 var h='<div class="card"><div class="lg">'+m.league+'</div><div class="row">'+
  '<div class="tm"><img loading="lazy" src="'+m.home.l+'" alt=""><div class="tn">'+m.home.n+'</div>'+(hasP?pb(m.p[0],topIdx===0):'')+'</div>'+
  '<div class="mid">'+mid+btn+(hasP?'<div class="dr">تعادل '+m.p[1]+'%</div>':'<div class="dr">الأرقام غير متاحة بعد</div>')+'</div>'+
  '<div class="tm"><img loading="lazy" src="'+m.away.l+'" alt=""><div class="tn">'+m.away.n+'</div>'+(hasP?pb(m.p[2],topIdx===2):'')+'</div></div>';
 if(fin&&m.correct!==null&&m.correct!==undefined){h+='<div class="res '+(m.correct?'ok':'no')+'">'+(m.correct?'\u2714 توقعنا كان صحيحاً':'\u2718 توقعنا لم يصب هذه المرة')+'</div>';}
 return h+'</div>';
}
fetch(BASE+'data.json?v='+Math.floor(Date.now()/60000)).then(function(r){return r.json();}).then(function(d){
 var up=d.matches.filter(function(m){return !isFin(m);}),fin=d.matches.filter(isFin);
 var h='<h2>مباريات اليوم</h2>'+(up.length?up.map(card).join(''):'<div class="empty">لا توجد مباريات قادمة الآن</div>');
 if(fin.length)h+='<h2>المباريات المنتهية</h2>'+fin.map(card).join('');
 h+='<div class="foot">النسب المعروضة تقديرات إحصائية مبنية على نتائج الفرق هذا الموسم وآخر مبارياتها وغيابات اللاعبين المؤكدة، وليست مضمونة. المحتوى للمعلومة والتحليل فقط.</div>';
 root.innerHTML=h;
}).catch(function(){root.innerHTML='<div class="empty">تعذر تحميل المباريات الآن، حاول لاحقاً</div>';});
})();
