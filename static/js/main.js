/* 玄帷 · 交互脚本 */
(function(){
  // 导航滚动淡出
  var last=0, bar=document.querySelector('.topbar');
  window.addEventListener('scroll',function(){
    var y=window.scrollY;
    if(y>last && y>120){bar.style.transform='translateY(-100%)';}
    else{bar.style.transform='translateY(0)';}
    last=y;
  });

  // 元素进入视口淡入
  var io=new IntersectionObserver(function(entries){
    entries.forEach(function(e){
      if(e.isIntersecting){e.target.classList.add('in-view');io.unobserve(e.target);}
    });
  },{threshold:.12});
  document.querySelectorAll('.reveal').forEach(function(el){io.observe(el);});

  // 故障文字随机抖动
  document.querySelectorAll('.glitch').forEach(function(el){
    setInterval(function(){
      if(Math.random()>0.86){el.style.transform='translate('+((Math.random()*4)-2)+'px,'+((Math.random()*3)-1)+'px)';setTimeout(function(){el.style.transform='';},90);}
    },260);
  });

  // 复制 API Key 按钮
  document.querySelectorAll('[data-copy]').forEach(function(btn){
    btn.addEventListener('click',function(){
      var txt=btn.getAttribute('data-copy');
      if(navigator.clipboard){navigator.clipboard.writeText(txt).then(function(){flash(btn);});}
      else{
        var ta=document.createElement('textarea');ta.value=txt;document.body.appendChild(ta);ta.select();
        try{document.execCommand('copy');flash(btn);}catch(e){}document.body.removeChild(ta);
      }
    });
  });
  function flash(btn){var o=btn.textContent;btn.textContent='已复制 ✓';setTimeout(function(){btn.textContent=o;},1400);}
})();

/* 玄帷 · SSE 流式读取助手：AI 直连优先（线上静态站可用），失败回退后端 */
window.XVStream = async function (url, payload, onEvent) {
  // 浏览器直连智谱：线上/本地统一，支持自选模型+思考模式（失败时回退后端）
  if (window.XVAI && url.indexOf('/api/ai/') === 0) {
    try { return await window.XVAI.stream(url, payload, onEvent); }
    catch (e) { /* 直连异常，继续走后端兜底 */ }
  }
  var res = await fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
  if (!res.ok) {
    var msg = 'HTTP ' + res.status;
    try { var j = await res.json(); msg = j.error || msg; } catch (e) {}
    throw new Error(msg);
  }
  if (!res.body) throw new Error('浏览器不支持流式响应');
  var reader = res.body.getReader(), dec = new TextDecoder('utf-8'), buf = '';
  while (true) {
    var r = await reader.read();
    if (r.done) break;
    buf += dec.decode(r.value, { stream: true });
    var idx;
    while ((idx = buf.indexOf('\n\n')) >= 0) {
      var chunk = buf.slice(0, idx); buf = buf.slice(idx + 2);
      chunk.split('\n').forEach(function (line) {
        if (line.indexOf('data:') === 0) {
          try { onEvent(JSON.parse(line.slice(5).trim())); } catch (e) {}
        }
      });
    }
  }
};
window.XVEscape = function (s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
    return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
  });
};
// 安全链接：仅允许 http/https/mailto/tel 与站内相对路径，杜绝 javascript:/data: 注入
window.XVSafeHref = function (s) {
  var v = String(s == null ? '' : s).trim();
  if (!v) return '#';
  if (/^(https?:\/\/|mailto:|tel:|\/|#)/i.test(v)) return v;
  return '#';
};
// 安全颜色：仅允许 #RGB / #RRGGBB / #RRGGBBAA
window.XVSafeColor = function (s, def) {
  var v = String(s == null ? '' : s);
  return /^#[0-9a-fA-F]{3}([0-9a-fA-F]{3})?([0-9a-fA-F]{2})?$/.test(v) ? v : (def || '#b8272d');
};
