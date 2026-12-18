-- ============================================================
-- 玄帷 THE XUAN VEIL — 广告位扩展 + 推广素材（署名：玄编）
-- 运行方式：Supabase SQL Editor → 新建查询 → 粘贴 → Run（幂等，可重复执行）
-- 作用：建立 ads 表（若不存在）并补充 12 条站内推广位。
-- 安全性：href 仅站内相对路径；前端 xv_ads.js 另有 XVSafeHref 二次白名单。
-- ============================================================

CREATE TABLE IF NOT EXISTS public.ads (
  id BIGSERIAL PRIMARY KEY,
  slot TEXT NOT NULL DEFAULT 'banner',
  title TEXT NOT NULL,
  subtitle TEXT DEFAULT '',
  cta TEXT DEFAULT '了解更多',
  href TEXT DEFAULT '',
  accent TEXT DEFAULT '#b8272d',
  active BOOLEAN NOT NULL DEFAULT TRUE,
  weight INTEGER NOT NULL DEFAULT 0,
  tag TEXT DEFAULT '推广',
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- RLS：公开可读 active 位（前端展示），仅 service_role 可写
ALTER TABLE public.ads ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS xv_ads_read ON public.ads;
CREATE POLICY xv_ads_read ON public.ads FOR SELECT TO anon, authenticated USING (active = TRUE);

-- 清除旧种子（仅 id<=100 的内置位，避免覆盖用户自建）
DELETE FROM public.ads WHERE id <= 100;

INSERT INTO public.ads (id, slot, title, subtitle, cta, href, accent, active, weight, tag) VALUES
 (1,'banner','加入玄帷编纂部','你的档案，值得被全世界看见 · 免费注册','立即加入','/register','#b8272d',TRUE,10,'推广'),
 (2,'banner','开放广场已上线','像社交网络一样发帖、点赞、评论、关注','进入广场','/square','#8b5cf6',TRUE,9,'推广'),
 (3,'banner','十八款原创小游戏','成绩跨设备同步排行榜，即刻开玩','去游戏厅','/arcade','#d4a017',TRUE,8,'新上架'),
 (4,'banner','AI 档案锻造台','输入主题，让编纂官为你生成异常档案','开始锻造','/forge','#2e8b7a',TRUE,7,'AI'),
 (5,'banner','夜班宇宙 · 十二段互动叙事','灯塔、急诊、停尸房……你敢值第几个夜班？','进入夜班','/nights','#5b8db8',TRUE,6,'推荐'),
 (6,'banner','影像长廊','来自「另一侧」的真实影像记录','观看影像','/gallery','#c2185b',TRUE,5,'影像'),
 (7,'banner','安装玄帷 APP','像原生应用一样全屏离线使用','立即安装','/install','#b8272d',TRUE,4,'APP'),
 (8,'banner','对辩庭','让编纂官与你自己，就一个命题展开辩论','进入对辩庭','/duel','#8b5cf6',TRUE,3,'互动'),
 (9,'sidebar','收容考试','10 道题测测你的收容知识','去挑战','/arcade','#d4a017',TRUE,2,'测验'),
 (10,'sidebar','AI 鉴定台','自定义等级，让 AI 为档案评级','去鉴定','/identify','#2e8b7a',TRUE,2,'AI'),
 (11,'sidebar','推广玄帷','复制文案，帮我们把帷幕推向更多人','推广工具包','/promote','#b8272d',TRUE,1,'站长'),
 (12,'banner','观测台','实时查看全站访客与编纂者行为（需口令）','进入观测台','/control','#5b8db8',TRUE,1,'内部')
ON CONFLICT (id) DO UPDATE SET
  slot=EXCLUDED.slot, title=EXCLUDED.title, subtitle=EXCLUDED.subtitle, cta=EXCLUDED.cta,
  href=EXCLUDED.href, accent=EXCLUDED.accent, active=EXCLUDED.active, weight=EXCLUDED.weight, tag=EXCLUDED.tag;

-- 完成。署名：玄编
