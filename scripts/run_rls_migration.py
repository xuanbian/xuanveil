# -*- coding: utf-8 -*-
"""
玄帷 · 一键执行 RLS 迁移并验证（署名：玄编）
支持两种凭据，二选一：
  1) Supabase Personal Access Token（sbp_ 开头）
     python3.11 scripts/run_rls_migration.py --pat 'sbp_xxxx'
  2) Postgres 数据库连接串（含密码）
     python3.11 scripts/run_rls_migration.py --dsn 'postgresql://postgres:PASSWORD@db.<ref>.supabase.co:5432/postgres'

流程：读取 docs/10-安全加固-RLS迁移.sql → 在远端执行 → 调用 docs/14 验证脚本确认加固生效。
凭据仅内存使用，不写入任何文件。
"""
import argparse, json, os, re, sys, urllib.request, urllib.error

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQL_FILE = os.path.join(BASE, "docs", "10-安全加固-RLS迁移.sql")
CFG = os.path.join(BASE, "data", "integrations.json")
REF = "mnyqrkvwrehdwstqvhvu"


def load_sql():
    return open(SQL_FILE, encoding="utf-8").read()


def run_via_pat(pat, sql):
    """Supabase Management API: 在远端项目执行任意 SQL。"""
    url = f"https://api.supabase.com/v1/projects/{REF}/database/query"
    body = json.dumps({"query": sql}).encode()
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Authorization": "Bearer " + pat,
        "Content-Type": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return True, r.read().decode(errors="ignore")[:1000]
    except urllib.error.HTTPError as e:
        return False, f"HTTP {e.code}: {e.read().decode(errors='ignore')[:500]}"
    except Exception as e:
        return False, str(e)


def run_via_dsn(dsn, sql):
    """psycopg2 直连 Postgres 执行迁移。迁移含 DO 块/事务，整段一次执行。"""
    try:
        import psycopg2
    except ImportError:
        return False, "缺少 psycopg2：请先 pip3 install psycopg2-binary"
    try:
        conn = psycopg2.connect(dsn, connect_timeout=20)
        conn.autocommit = True
        cur = conn.cursor()
        cur.execute(sql)
        cur.close()
        conn.close()
        return True, "DDL 执行完成（psycopg2）"
    except Exception as e:
        return False, str(e)[:800]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pat", help="Supabase Personal Access Token (sbp_...)")
    ap.add_argument("--dsn", help="Postgres 连接串 postgresql://...")
    ap.add_argument("--sql", help="要执行的迁移 SQL 文件（相对 BASE 路径或绝对路径）。默认 docs/10-安全加固-RLS迁移.sql")
    ap.add_argument("--no-verify", action="store_true", help="跳过默认 RLS 验证脚本（执行非 RLS 迁移时用）")
    args = ap.parse_args()
    if not args.pat and not args.dsn:
        print("错误：必须提供 --pat 或 --dsn 之一"); sys.exit(2)

    # 选择 SQL 文件
    if args.sql:
        sql_path = args.sql if os.path.isabs(args.sql) else os.path.join(BASE, args.sql)
    else:
        sql_path = SQL_FILE
    with open(sql_path, encoding="utf-8") as f:
        sql = f.read()
    print(f"读取迁移 SQL：{sql_path}（{len(sql)} 字节）")
    if args.pat:
        print("执行方式：Supabase Management API (PAT)")
        ok, msg = run_via_pat(args.pat, sql)
    else:
        print("执行方式：psycopg2 直连 (DSN)")
        ok, msg = run_via_dsn(args.dsn, sql)
    print("执行结果：", "成功" if ok else "失败")
    print("  " + msg)
    if not ok:
        sys.exit(1)

    if args.no_verify:
        print("\n（已按 --no-verify 跳过验证脚本）")
        sys.exit(0)

    print("\n=== 自动验证 ===")
    import subprocess
    rc = subprocess.call([sys.executable, os.path.join(BASE, "docs", "14-RLS迁移验证脚本.py")])
    sys.exit(rc)


if __name__ == "__main__":
    main()
