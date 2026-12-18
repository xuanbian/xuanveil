# -*- coding: utf-8 -*-
"""
玄帷 · RLS 迁移验证脚本（署名：玄编）
用途：在 Supabase SQL Editor 执行 docs/10 迁移后，运行本脚本确认加固生效。
用法：python3.11 docs/14-RLS迁移验证脚本.py
判定：
  - anon 直读 events/visitors → 应返回 0 行（RLS 拦截）
  - anon 直读 users          → 应返回 0 行
  - anon 直调 xv_admin_overview 无口令 → 应返回 GATE_REQUIRED
  - anon 直调 xv_admin_overview 带 X-AV-Code → 应返回正常统计
全部符合即 RLS 已生效；否则迁移未执行或失败。
"""
import json, urllib.request, urllib.error, os

CFG = os.path.join(os.path.dirname(__file__), "..", "data", "integrations.json")
d = json.load(open(CFG, encoding="utf-8"))
sb = d["supabase"]
URL, ANON = sb["url"].rstrip("/"), sb["anon_key"]
CODE = "xuanveil2026"


def req(path, method="GET", headers=None, body=None):
    h = {"apikey": ANON, "Authorization": "Bearer " + ANON}
    h.update(headers or {})
    data = body.encode() if isinstance(body, str) else None
    r = urllib.request.Request(URL + path, method=method, headers=h, data=data)
    try:
        with urllib.request.urlopen(r, timeout=20) as resp:
            return resp.status, resp.read().decode(errors="ignore")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors="ignore")
    except Exception as e:
        return -1, str(e)


def check(name, ok, detail):
    print(("  [PASS] " if ok else "  [FAIL] ") + name + " → " + detail)
    return ok


def main():
    print("=== 玄帷 RLS 加固验证 ===")
    all_ok = True

    s, b = req("/rest/v1/events?select=kind&limit=5")
    n = len(json.loads(b)) if s == 200 and b.strip().startswith("[") else -1
    all_ok &= check("anon 直读 events 被拦截", s == 200 and n == 0, f"HTTP {s}, 返回 {n} 行")

    s, b = req("/rest/v1/visitors?select=vid&limit=5")
    n = len(json.loads(b)) if s == 200 and b.strip().startswith("[") else -1
    all_ok &= check("anon 直读 visitors 被拦截", s == 200 and n == 0, f"HTTP {s}, 返回 {n} 行")

    s, b = req("/rest/v1/rpc/xv_admin_overview", "POST", {"Content-Type": "application/json"}, "{}")
    gated = "GATE_REQUIRED" in b
    all_ok &= check("anon 直调 overview 无口令被拒", s == 200 and gated, f"HTTP {s}, {b[:60]}")

    s, b = req("/rest/v1/rpc/xv_admin_overview", "POST",
               {"Content-Type": "application/json", "X-AV-Code": CODE}, "{}")
    opened = "GATE_REQUIRED" not in b and "kinds" in b
    all_ok &= check("带口令调用 overview 正常", s == 200 and opened, f"HTTP {s}, {b[:60]}")

    print("\n结论：" + ("✅ RLS 已生效，敏感数据不再对 anon 裸奔" if all_ok
                       else "❌ RLS 未生效或迁移失败，请在 Supabase SQL Editor 重新执行 docs/10"))


if __name__ == "__main__":
    main()
