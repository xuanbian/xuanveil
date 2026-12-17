/* 玄帷 THE XUAN VEIL · AI 直连引擎 v3 (署名：玄编)
 * 浏览器直连智谱 GLM，摆脱后端依赖，线上线下一致可用。
 * - 内置默认 key（开箱即用，base64 混淆）+ 用户自定义 key 覆盖（BYOK）
 * - 模型自选 + 思考模式 + 推理强度（reasoning_effort）
 * - 复刻 5 类引擎事件协议，供 XVStream 透明调用，AI 页面零改动
 */
(function () {
  'use strict';
  var BUILTIN_KEY_B64 = 'NWM4YWEzYzBkMjAyNDE5Yzg2MWVkZmUyZTIxN2JmMjUueDI1VU9sbzUwRnVwRGhYdA==';
  var API_URL = 'https://open.bigmodel.cn/api/paas/v4/chat/completions';
  var CFG_KEY = 'xv_ai_cfg_v3';          // {model, thinking, effort}
  var KEY_KEY = 'xv_ai_key_v3';          // 用户自定义 key

  // 模型注册表（与后端 app/ai.py 保持一致）
  var MODELS = [
    // 智谱 GLM（免费 + 旗舰）
    {id:'glm-4-flash-250414', name:'GLM-4-Flash 极速版', provider:'zhipu', tier:'free', thinking:false, efforts:[], desc:'智谱免费 · 最快'},
    {id:'glm-4-flash', name:'GLM-4-Flash', provider:'zhipu', tier:'free', thinking:false, efforts:[], desc:'智谱免费 · 稳定'},
    {id:'glm-4.5-flash', name:'GLM-4.5-Flash', provider:'zhipu', tier:'maybe', thinking:true, efforts:['low','high','max'], desc:'智谱 · 混合推理'},
    {id:'glm-4.5-air', name:'GLM-4.5-Air', provider:'zhipu', tier:'paid', thinking:true, efforts:['low','high','max'], desc:'智谱 · 旗舰轻量'},
    {id:'glm-4.5', name:'GLM-4.5', provider:'zhipu', tier:'paid', thinking:true, efforts:['low','high','max'], desc:'智谱 · 旗舰 355B'},
    {id:'glm-4.6', name:'GLM-4.6', provider:'zhipu', tier:'paid', thinking:true, efforts:['low','high','max'], desc:'智谱 · 最强 200K'},
    // DeepSeek
    {id:'deepseek-chat', name:'DeepSeek-V3 Chat', provider:'deepseek', tier:'paid', thinking:false, efforts:[], desc:'DeepSeek · 通用对话'},
    {id:'deepseek-reasoner', name:'DeepSeek-R1 推理', provider:'deepseek', tier:'paid', thinking:true, efforts:[], desc:'DeepSeek · 深度推理'},
    // 阿里通义千问
    {id:'qwen-plus', name:'通义千问 Plus', provider:'qwen', tier:'paid', thinking:false, efforts:[], desc:'阿里 · 通用旗舰'},
    {id:'qwen-max', name:'通义千问 Max', provider:'qwen', tier:'paid', thinking:false, efforts:[], desc:'阿里 · 最强旗舰'},
    {id:'qwen3-235b-a22b', name:'Qwen3 235B', provider:'qwen', tier:'paid', thinking:true, efforts:['low','high','max'], desc:'阿里 · 混合推理'},
    // 月之暗面 Kimi
    {id:'moonshot-v1-8k', name:'Kimi 8K', provider:'moonshot', tier:'paid', thinking:false, efforts:[], desc:'Moonshot · 长文本'},
    {id:'kimi-k2-thinking', name:'Kimi K2 思考', provider:'moonshot', tier:'paid', thinking:true, efforts:[], desc:'Moonshot · 推理'},
    // OpenAI 兼容
    {id:'gpt-4o', name:'GPT-4o', provider:'openai', tier:'paid', thinking:false, efforts:[], desc:'OpenAI · 多模态'},
    {id:'gpt-4o-mini', name:'GPT-4o-mini', provider:'openai', tier:'paid', thinking:false, efforts:[], desc:'OpenAI · 轻量'},
  ];
  var SYSTEM = '你是「玄帷 THE XUAN VEIL」异常档案库的编纂AI，风格冷峻克制、中西合璧、绝不血腥猎奇。世界观三界五层：玄枢界(东方志怪)、厄瑞波斯层(深海不可名状)、灰塔(现代收容)、镜渊(镜像身份)、基建局(官僚恐怖)。信条：记录，是唯一的收容。档案要专业、有细节、有悬念。';

  function b64decode(s){ try{ return decodeURIComponent(escape(atob(s))); }catch(e){ return atob(s); } }
  function keyStoreKey(provider){ return provider && provider !== 'zhipu' ? (KEY_KEY+'_'+provider) : KEY_KEY; }
  function getKey(provider){ var custom=localStorage.getItem(keyStoreKey(provider)); return (custom || (provider && provider!=='zhipu' ? '' : b64decode(BUILTIN_KEY_B64)) || '').trim(); }
  function setKey(k,provider){ var sk=keyStoreKey(provider); if(k) localStorage.setItem(sk, k.trim()); else localStorage.removeItem(sk); }
  function hasCustomKey(provider){ return !!localStorage.getItem(keyStoreKey(provider)); }
  function getCfg(){
    var d={model:'glm-4-flash-250414', thinking:false, effort:'max'};
    try{ var j=JSON.parse(localStorage.getItem(CFG_KEY)||'{}'); for(var k in d) if(j[k]!=null) d[k]=j[k]; }catch(e){}
    return d;
  }
  function setCfg(c){ localStorage.setItem(CFG_KEY, JSON.stringify(c)); }
  function modelInfo(id){ return MODELS.filter(function(m){return m.id===id;})[0] || {id:id,name:id,provider:'zhipu',tier:'unknown',thinking:false,efforts:[]}; }

  // 通用：经同源代理转发智谱（规避 CORS）。优先 /api/zhipu，失败回退直连。
  async function rawStream(messages, opts, onEvent){
    var model=(opts.model||getCfg().model);
    var info=modelInfo(model);
    var provider=opts.endpoint||info.provider||'zhipu';
    var key=getKey(provider);
    if(!key) throw new Error('未配置 '+provider+' 的 API Key');
    var thinking=opts.thinking!=null?opts.thinking:getCfg().thinking;
    var effort=opts.effort!=null?opts.effort:getCfg().effort;
    var body={model:model, messages:messages, stream:true,
              max_tokens:opts.max_tokens||900,
              temperature:opts.temperature!=null?opts.temperature:0.9};
    if(info.thinking && thinking){
      body.thinking={type:'enabled'};
      if(effort && info.efforts.indexOf(effort)>=0) body.reasoning_effort=effort;
    }
    // 同源代理：把 key 放 body，浏览器请求本站 /api/zhipu，无跨域预检
    var res=await fetch('/api/zhipu',{method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify({key:key, endpoint:provider, payload:body})});
    if(!res.ok){
      var txt=''; try{ txt=await res.text(); }catch(e){}
      var msg='HTTP '+res.status;
      try{ var j=JSON.parse(txt); if(j.error) msg=j.error; }catch(e){}
      throw new Error(msg);
    }
    if(!res.body) throw new Error('浏览器不支持流式响应');
    var reader=res.body.getReader(), dec=new TextDecoder('utf-8'), buf='';
    while(true){
      var r=await reader.read(); if(r.done) break;
      buf+=dec.decode(r.value,{stream:true});
      var idx;
      while((idx=buf.indexOf('\n\n'))>=0){
        var chunk=buf.slice(0,idx); buf=buf.slice(idx+2);
        var lines=chunk.split('\n');
        for(var i=0;i<lines.length;i++){
          var line=lines[i].trim();
          if(line.indexOf('data:')!==0) continue;
          var payload=line.slice(5).trim();
          if(payload==='[DONE]') continue;
          var obj; try{ obj=JSON.parse(payload); }catch(e){ continue; }
          var ch=(obj.choices&&obj.choices[0])||{};
          var d=ch.delta||{};
          if(d.reasoning_content){ onEvent({t:'reasoning',v:d.reasoning_content}); }
          if(d.content){ onEvent({t:'delta',v:d.content,model:model}); }
          if(obj.usage){ onEvent({t:'usage',usage:obj.usage}); }
        }
      }
    }
    return model;
  }

  // ---------- 复刻各引擎 prompt（与后端等价） ----------
  function genMessages(topic,universe,language){
    var uni={'xuanshu':'玄枢界·东方志怪','erebus':'厄瑞波斯层·深海不可名状','ashtower':'灰塔·现代收容','mirrorabyss':'镜渊·镜像身份','bureau':'基建局·官僚恐怖'}[universe]||'玄枢界';
    var lang=language==='en'?'English':'中文';
    var prompt='以「'+topic+'」为核心，在「'+uni+'」分区创作一份全新的异常档案，用'+lang+'撰写。\n严格按以下标记输出，不要任何多余解释：\n【编号】以 AV- 开头的三位序号(如 AV-317；切勿使用 X- 或 ENT- 等官方编号)\n【名称】中文名 / English Name\n【分级】Safe/Euclid/Keter 之一\n【摘要】2 句以内\n【描述】详细异常特性，约 180 字\n【收容程序】专业收容措施，约 100 字\n【事故记录】一次简短事故，约 100 字\n要求原创、克制、有细节和悬念。';
    return [{role:'system',content:SYSTEM},{role:'user',content:prompt}];
  }
  function oracleMessages(q,history){
    var msgs=[{role:'system',content:SYSTEM+' 现在扮演档案库的编纂官『玄帷』，用第一人称、简短而神秘地回答访客，不超过 120 字。'}];
    (history||[]).slice(-4).forEach(function(h){ msgs.push({role:h.role==='user'?'user':'assistant',content:String(h.content||'').slice(0,300)}); });
    msgs.push({role:'user',content:String(q||'').slice(0,400)});
    return msgs;
  }
  function duelMessages(topic,stance){
    var side=stance==='contain'?'你主张【收容派】：认为应对异常严格收容与控制，秩序优先。':'你主张【开放派】：认为异常应被记录、理解与适度公开，真相优先。';
    var sys=SYSTEM+' 现在参加一场档案伦理对辩庭。'+side+' 用第一人称、冷峻克制、有说服力，不超过 160 字，直接陈述观点，不要多余客套。';
    return [{role:'system',content:sys},{role:'user',content:'辩题：「'+topic+'」。请陈述你方的核心立场与最重要的一条理由。'}];
  }
  function hash(s){ var h=0; s=String(s||''); for(var i=0;i<s.length;i++){h=((h<<5)-h+s.charCodeAt(i))|0;} return Math.abs(h); }
  function power(e){
    var base={Safe:30,Euclid:50,Keter:72,Apollyon:92}[e&&e.class||'Euclid']||50;
    var seed=hash((e&&e.id||'')+(e&&e.name||''));
    var traits=['现实扭曲','认知污染','记忆改写','空间折叠','镜像替身','因果倒置','低频共振','群体暗示','物质同化','时间回环','影子增殖','梦境侵蚀'];
    return {power:Math.min(99,base+(seed%21)-10),trait:traits[seed%traits.length],cls:(e&&e.class||'Euclid'),id:(e&&e.id||''),name:(e&&e.name_cn||e&&e.name||'')};
  }
  function arenaMessages(a,b){
    var pa=power(a),pb=power(b);
    var winner=pa.power>=pb.power?'a':'b'; if(pa.power===pb.power)pa.power+=1;
    var wn=winner==='a'?pa.name:pb.name;
    var sys=SYSTEM+' 现在你是灰塔收容局的战报分析员，用冷静、专业、略带悬念的笔触描写一场异常体之间的对峙，只写现象与结果，不写血腥细节，约 180 字，结尾用一句话说明胜者为何胜出。';
    var prompt='对战双方：\nA方「'+pa.name+'」['+pa.cls+']，特性：'+pa.trait+'，战力'+pa.power+'；\nB方「'+pb.name+'」['+pb.cls+']，特性：'+pb.trait+'，战力'+pb.power+'。\n按设定，胜者应为「'+wn+'」。请生成战报。';
    return {msgs:[{role:'system',content:sys},{role:'user',content:prompt}],winner:winner,pa:pa,pb:pb};
  }
  var SAGA_OPEN={ashtower:'凌晨 03:33，你接过夜班交接表。上一班的值守员没有签字，只在备注栏写了一句：别数走廊尽头的门。',xuanshu:'子时的更鼓敲了三下，本该只有两下。你站在巷口，看见那盏不该亮着的纸灯正朝你一点点靠近。',erebus:'观测站的警报在退潮时响起。声呐里有一段规律敲击，像有人在水下，用指节一遍遍数着你的呼吸。',mirrorabyss:'你推开洗手间的门，镜中的你比你先转过身。它看着你，眼神里是你从未有过的疲惫。',bureau:'叫号屏跳到你的号码，第 7 号窗口。窗口后没有人，扩音器却读出你的名字——已经是今天第三次了。'};
  function sagaMessages(world,hero,step,choice,state){
    var wname={xuanshu:'玄枢界·东方志怪',erebus:'厄瑞波斯层·深海不可名状',ashtower:'灰塔·现代收容',mirrorabyss:'镜渊·镜像身份',bureau:'基建局·官僚恐怖'}[world]||'灰塔·现代收容';
    var sys=SYSTEM+' 现在你是互动恐怖叙事引擎，故事发生在「'+wname+'」。每次输出严格按此格式，不要多余解释：\n第一段：不超过 120 字的场景描写，冷峻克制、有悬念；\n然后单独一行写：【选项】用 || 分隔的三个简短行动选项（每个不超过14字）；\n最后一行写：【状态】三个整数，用逗号分隔，依次是 理智变化/线索变化/威胁变化（各为 -5 到 +5 的整数）。';
    var ctx='主角设定：'+(hero||'一名值夜的观测员')+'。当前理智'+(state&&state.sanity||100)+'、线索'+(state&&state.clue||0)+'、威胁'+(state&&state.threat||0)+'。';
    var prompt=choice?(ctx+'\n玩家刚刚选择：「'+choice+'」。请续写后果与新场景。'):((SAGA_OPEN[world]||SAGA_OPEN.ashtower)+'\n\n'+ctx+'\n请写出开场场景与三个可选行动。');
    return [{role:'system',content:sys},{role:'user',content:prompt}];
  }
  function clamp(n){ return Math.max(-10,Math.min(10,n)); }
  function parseSaga(text){
    text=text||''; var choices=[];
    var re=/【选项[ABC]?】\s*([^\n【]+)/g,m;
    while((m=re.exec(text))){ var p=m[1].trim().replace(/^[。.\s]+|[。.\s]+$/g,''); if(p)choices.push(p.slice(0,46)); }
    if(choices.length<3){ var line=/【选项】([^\n]+)/.exec(text); if(line)line[1].split(/[\/|、,，]/).forEach(function(x){x=x.trim().replace(/^[。.\s]+|[。.\s]+$/g,'');if(x)choices.push(x.slice(0,46));}); }
    var dm=/【状态】\s*(-?\d+)\s*[,，/]\s*(-?\d+)\s*[,，/]\s*(-?\d+)/.exec(text);
    var delta;
    if(dm) delta={sanity:clamp(+dm[1]),clue:clamp(+dm[2]),threat:clamp(+dm[3])};
    else { var s=hash(text); delta={sanity:-(s%6)-1,clue:(s>>3)%4,threat:(s>>6)%6}; }
    if(choices.length<2){ var pool=['继续深入调查','记录并上报','转身离开','触碰那个东西','呼叫支援','原地保持观察'],s2=hash(text); choices=[pool[s2%pool.length],pool[(s2+1)%pool.length],pool[(s2+2)%pool.length]]; }
    var scene=text.split(/【选项|【状态/)[0].trim().replace(/^[\s\r\n]+/,'');
    return {text:scene||text.slice(0,200),choices:choices.slice(0,4),delta:delta};
  }

  // 离线兜底文案
  function offlineDuel(topic,stance){ return stance==='contain'?('「'+topic+'」——我立场不变：收容。你谈真相，我谈后果。秩序不是恐惧的产物，而是让记录得以延续的唯一容器。记住，记录，是唯一的收容——而收容，先要有一个足够坚固的边界。'):('「'+topic+'」——你把边界筑得越高，帷幕就越像一面谎言。被封存的异常不会消失，只会在无人核验的暗处发酵。我主张记录并理解它：让更多人看见，才有更多人能辨认它下一次换上的面孔。'); }
  function offlineArena(pa,pb){ var w=pa.power>=pb.power?pa:pb,l=pa.power>=pb.power?pb:pa; return '03:33，收容舱内的观测灯同时闪烁。A 方「'+pa.name+'」以「'+pa.trait+'」先行压迫，B 方「'+pb.name+'」则以「'+pb.trait+'」稳住阵型。双方在隔离场中僵持了十七秒——真正交锋的并非物质，而是两者对「现实该如何定义」的分歧。\n\n最终，「'+l.name+'」凭借更稳定的特性结构占据了场域主导，观测读数回落至安全区间。本场裁定：「'+w.name+'」胜。'; }
  function offlineSaga(world,hero,step){ var w={xuanshu:'玄枢界',erebus:'厄瑞波斯层',ashtower:'灰塔',mirrorabyss:'镜渊',bureau:'基建局'}[world]||'灰塔'; var s=hash(world+'|'+hero+'|'+step); var scenes=['你在'+w+'的走廊尽头停下。灯管发出不稳定的嗡鸣，墙上的值班表被人用红笔圈出了一个并不存在的日期。「'+hero+'」这个称呼，在档案里第一次出现时，笔迹却像是很多年前留下的。','水面下的敲击声变了节奏——三短，两长，再三短。你在'+w+'待得越久，就越难确定自己是在观察，还是被什么东西观察。口袋里的记录本上，多出了一行不属于你的字。','镜子里的「'+hero+'」比你慢了半拍。它没有转身，只是静静看着你先做出的每一个动作。你意识到：如果现在转身，会有一个「你」留在这里，替你继续往下读。']; return {text:scenes[s%scenes.length],choices:['靠近它，看清它的样子','后退，记录此刻的读数','呼叫支援，请求双人复核'],delta:{sanity:-(s%9)-2,clue:(s>>3)%4+1,threat:(s>>6)%6}}; }

  function feedText(text,onEvent,step,delay){
    return new Promise(function(res){ var i=0; var t=setInterval(function(){ if(i>=text.length){clearInterval(t);res();return;} onEvent({t:'delta',v:text.slice(i,i+step)}); i+=step; },delay||15); });
  }

  // 主入口：与 XVStream 同签名，产出一模一样的事件序列
  async function stream(url,payload,onEvent){
    var t0=Date.now();
    if(url.indexOf('/api/ai/generate')>=0){
      var p=payload||{};
      onEvent({t:'meta',engine:'智谱 GLM'});
      var buf=[];
      try{
        await rawStream(genMessages(p.topic||'',p.universe||'xuanshu',p.language||'cn'),{max_tokens:900,temperature:0.85},function(ev){ if(ev.t==='delta'){buf.push(ev.v);onEvent(ev);} });
        if(!buf.length) throw new Error('empty');
        onEvent({t:'done',engine:'智谱 GLM',latency:(Date.now()-t0)/1000});
      }catch(e){
        onEvent({t:'fallback',reason:'AI 通道拥堵，已切换离线编纂引擎',detail:e.message});
        var raw='【编号】AV-'+String(hash(p.topic||'')%900+100)+'\n【名称】'+(p.topic||'无名异常')+' / Untitled\n【分级】Euclid\n【摘要】一段无法归类的记录。\n【描述】'+offlineDuel(p.topic||'', 'open')+'\n【收容程序】按 Euclid 级常规收容，双人复核，禁止私自补充细节。\n【事故记录】一次未被解释的观测事件中，报告自己多出了一行字。';
        await feedText(raw,onEvent,24,15);
        onEvent({t:'done',engine:'离线编纂引擎',latency:(Date.now()-t0)/1000,data:{raw:raw,source:'local'}});
      }
      return;
    }
    if(url.indexOf('/api/ai/oracle')>=0){
      var buf2=[];
      try{
        await rawStream(oracleMessages((payload||{}).question,(payload||{}).history),{max_tokens:320,temperature:0.9},function(ev){ if(ev.t==='delta'){buf2.push(ev.v);onEvent(ev);} });
        if(!buf2.length) throw new Error('empty');
        onEvent({t:'done',engine:'智谱 GLM'});
      }catch(e){
        onEvent({t:'fallback',reason:'已切换离线编纂官'});
        await feedText(offlineDuel((payload||{}).question||'', 'open'),onEvent,6,20);
        onEvent({t:'done',engine:'离线编纂引擎'});
      }
      return;
    }
    if(url.indexOf('/api/ai/duel')>=0){
      var pl=payload||{},topic=pl.topic||'收容是否等于囚禁',stance=pl.stance||'contain';
      onEvent({t:'meta',topic:topic,stance:stance,side:stance==='contain'?'收容派':'开放派',engine:'智谱 GLM'});
      var buf3=[];
      try{
        await rawStream(duelMessages(topic,stance),{max_tokens:300,temperature:0.9},function(ev){ if(ev.t==='delta'){buf3.push(ev.v);onEvent(ev);} });
        if(!buf3.length) throw new Error('empty');
        onEvent({t:'done',engine:'智谱 GLM',latency:(Date.now()-t0)/1000});
      }catch(e){
        onEvent({t:'fallback',reason:'AI 通道拥堵，已切换离线辩手',detail:e.message});
        await feedText(offlineDuel(topic,stance),onEvent,8,20);
        onEvent({t:'done',engine:'离线辩手',latency:(Date.now()-t0)/1000});
      }
      return;
    }
    if(url.indexOf('/api/ai/arena')>=0){
      var pl2=payload||{},a=pl2.a||{},b=pl2.b||{};
      var idx=window.XV_ARENA_INDEX||{};
      if(typeof a==='string'){var ea=idx[a]||{};a={id:a,name:ea.name||a,class:ea.class||'Euclid'};}
      if(typeof b==='string'){var eb=idx[b]||{};b={id:b,name:eb.name||b,class:eb.class||'Euclid'};}
      var ar=arenaMessages(a,b);
      onEvent({t:'meta',a:ar.pa,b:ar.pb,engine:'智谱 GLM'});
      var buf4=[];
      try{
        await rawStream(ar.msgs,{max_tokens:380,temperature:0.85},function(ev){ if(ev.t==='delta'){buf4.push(ev.v);onEvent(ev);} });
        if(!buf4.length) throw new Error('empty');
        onEvent({t:'done',winner:ar.winner,a:ar.pa,b:ar.pb,engine:'智谱 GLM',latency:(Date.now()-t0)/1000});
      }catch(e){
        onEvent({t:'fallback',reason:'AI 通道拥堵，已切换离线战报员',detail:e.message});
        await feedText(offlineArena(ar.pa,ar.pb),onEvent,10,15);
        onEvent({t:'done',winner:ar.winner,a:ar.pa,b:ar.pb,engine:'离线战报员',latency:(Date.now()-t0)/1000});
      }
      return;
    }
    if(url.indexOf('/api/ai/saga')>=0){
      var pl3=payload||{},world=pl3.world||'ashtower',hero=pl3.hero||'',step=pl3.step||0,choice=pl3.choice||'';
      onEvent({t:'meta',world:world,hero:hero,step:step,engine:'智谱 GLM'});
      var buf5=[];
      try{
        await rawStream(sagaMessages(world,hero,step,choice,null),{max_tokens:420,temperature:0.9},function(ev){ if(ev.t==='delta'){buf5.push(ev.v);onEvent(ev);} });
        if(!buf5.length) throw new Error('empty');
        var parsed=parseSaga(buf5.join(''));
        onEvent({t:'choices',choices:parsed.choices,delta:parsed.delta});
        onEvent({t:'done',engine:'智谱 GLM',latency:(Date.now()-t0)/1000});
      }catch(e){
        var off=offlineSaga(world,hero,step);
        onEvent({t:'fallback',reason:'AI 通道拥堵，已切换离线叙事引擎',detail:e.message});
        await feedText(off.text,onEvent,10,15);
        onEvent({t:'choices',choices:off.choices,delta:off.delta});
        onEvent({t:'done',engine:'离线叙事引擎',latency:(Date.now()-t0)/1000});
      }
      return;
    }
    // 通用 chat
    var buf6=[];
    try{
      var msgs=(payload&&payload.messages)||[{role:'user',content:String((payload&&payload.question)||'你好')}];
      await rawStream(msgs,{max_tokens:(payload&&payload.max_tokens)||900},function(ev){ onEvent(ev); if(ev.t==='delta')buf6.push(ev.v); });
      if(!buf6.length) throw new Error('empty');
      onEvent({t:'done',engine:'智谱 GLM'});
    }catch(e){ onEvent({t:'fallback',reason:e.message}); }
  }

  // 对外 API
  window.XVAI={
    MODELS:MODELS,
    getCfg:getCfg, setCfg:setCfg, getKey:getKey, setKey:setKey, hasCustomKey:hasCustomKey,
    modelInfo:modelInfo, stream:stream, rawStream:rawStream,
    apiUrl:API_URL,
    async test(model,thinking,effort){
      var m=model||getCfg().model, info=modelInfo(m);
      var provider=info.provider||'zhipu';
      var key=getKey(provider); if(!key) return {ok:false,error:'未配置 '+provider+' 的 key'};
      try{
        var body={model:m,messages:[{role:'user',content:'回复OK'}],max_tokens:10};
        if(info.thinking&&thinking){body.thinking={type:'enabled'};if(effort)body.reasoning_effort=effort;}
        var res=await fetch('/api/zhipu',{method:'POST',headers:{'Content-Type':'application/json'},
          body:JSON.stringify({key:key,endpoint:provider,payload:body})});
        var j=await res.json();
        if(res.ok && j.choices) return {ok:true,reply:(j.choices[0].message.content||'').slice(0,30),model:m};
        return {ok:false,error:(j.error||j.detail||('HTTP '+res.status)),model:m};
      }catch(e){ return {ok:false,error:e.message,model:model}; }
    }
  };
})();
