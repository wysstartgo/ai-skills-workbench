#!/usr/bin/env python3
"""零依赖 Monid REST API 客户端与多平台爆款采集脚本（Python 3 标准库）。

当本机未安装 Node/@monid-ai/cli 或希望用脚本一键按 data/ 命名规范落盘时使用。
凭证一律从环境变量 MONID_API_KEY 读取，绝不写入日志或输出 JSON。

子命令：
  balance         查询 Monid 钱包余额
  run             调用任意一个 Monid 接口并打印或保存结果
  collect         按 viral-topic-distill 规范批量采集多平台数据并生成 data/runs.json
  distill-prompt  根据已落盘的 data/ 汇总生成可直接喂给 LLM 的 10 选题提示词
"""
import argparse
import datetime
import glob
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://api.monid.ai"
OVERFLOW_KEYS = {"download_link", "content_type", "link_expires_at", "file_expires_at"}


def get_key():
    key = (os.environ.get("MONID_API_KEY") or "").strip()
    if not key:
        sys.exit("错误：未检测到环境变量 MONID_API_KEY。请先执行 export MONID_API_KEY='你的Key'。")
    return key


def http_json(method, url, key=None, body=None, timeout=150):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"User-Agent": "viral-topic-distill/1.0"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            parsed = json.loads(raw)
        except Exception:
            parsed = {"raw": raw}
        return e.code, parsed


def is_safe_sfs_url(url):
    pu = urllib.parse.urlparse(url)
    host = pu.hostname or ""
    return pu.scheme == "https" and (
        host == "sfs.monid.ai" or (host.startswith("sfs.") and host.endswith(".monid.ai"))
    )


def run_monid_once(key, provider, endpoint, payload_input=None, max_wait=240):
    body = {"provider": provider, "endpoint": endpoint}
    if payload_input is not None:
        body["input"] = payload_input

    status, resp = http_json("POST", f"{API_BASE}/v1/run", key=key, body=body)
    run_id = resp.get("runId") if isinstance(resp, dict) else None
    if not run_id:
        err = (
            (resp.get("error") or {}).get("message")
            if isinstance(resp, dict) and isinstance(resp.get("error"), dict)
            else resp.get("message") or resp.get("error") or f"HTTP {status}"
        )
        return {
            "ok": False,
            "httpStatus": status,
            "cost": 0.0,
            "output": None,
            "error": str(err),
            "createdAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }

    t0 = time.time()
    while resp.get("status") not in ("COMPLETED", "FAILED") and time.time() - t0 < max_wait:
        time.sleep(1.5)
        _, polled = http_json("GET", f"{API_BASE}/v1/runs/{urllib.parse.quote(run_id)}", key=key)
        if isinstance(polled, dict) and polled.get("runId"):
            resp = polled

    pr = resp.get("providerResponse") or {}
    hs = pr.get("httpStatus") or 0
    out = pr.get("data") if pr.get("data") is not None else (pr.get("error") if pr.get("error") is not None else resp.get("output"))

    # 大结果溢出下载（仅允许 sfs.monid.ai）
    if isinstance(out, dict) and len(out) == 1:
        only_val = next(iter(out.values()))
        if (
            isinstance(only_val, dict)
            and set(only_val.keys()).issubset(OVERFLOW_KEYS)
            and only_val.get("download_link")
        ):
            dl = only_val["download_link"]
            if not is_safe_sfs_url(dl):
                return {
                    "ok": False,
                    "httpStatus": 403,
                    "cost": (resp.get("cost") or {}).get("value", 0.0) or 0.0,
                    "output": None,
                    "error": "拒绝非 sfs.monid.ai 溢出下载链接",
                    "createdAt": resp.get("createdAt") or datetime.datetime.now(datetime.timezone.utc).isoformat(),
                }
            _, out = http_json("GET", dl, key=None)

    ok = resp.get("status") == "COMPLETED" and hs < 400
    cost_val = (resp.get("cost") or {}).get("value", 0.0) or 0.0
    err_msg = None
    if not ok:
        if isinstance(out, dict):
            err_msg = out.get("message") or (out.get("error", {}).get("message") if isinstance(out.get("error"), dict) else out.get("error"))
        err_msg = str(err_msg or resp.get("status") or "FAILED")

    return {
        "ok": ok,
        "httpStatus": hs,
        "cost": float(cost_val),
        "output": out if ok else None,
        "error": err_msg,
        "createdAt": resp.get("createdAt") or datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }


def run_monid_with_retry(key, provider, endpoint, payload_input=None):
    res = run_monid_once(key, provider, endpoint, payload_input)
    if not res["ok"] and re.search(r"temporarily unavailable|timed out|502|503|504", str(res["error"]), re.I):
        time.sleep(3)
        res = run_monid_once(key, provider, endpoint, payload_input)
    return res


def slugify(text):
    s = re.sub(r"[^\w\u4e00-\u9fff-]+", "_", text.strip())
    return s.strip("_")[:48] or "item"


def split_csv(val):
    if not val:
        return []
    return [x.strip() for x in re.split(r"[,，、\n]", val) if x.strip()]


def rows_of(obj):
    if isinstance(obj, list) and obj and isinstance(obj[0], dict):
        return obj
    if isinstance(obj, dict):
        for v in obj.values():
            r = rows_of(v)
            if r:
                return r
    return []


def cmd_balance(_args):
    key = get_key()
    status, data = http_json("GET", f"{API_BASE}/v1/wallet/balance", key=key)
    if status >= 400:
        sys.exit(f"查询失败（HTTP {status}）：{data}")
    val = (data.get("balance") or {}).get("value") if isinstance(data.get("balance"), dict) else data.get("value")
    print(f"Monid 余额: ${float(val):.4f}" if val is not None else json.dumps(data, ensure_ascii=False))


def cmd_run(args):
    key = get_key()
    payload = json.loads(args.input_json) if args.input_json else None
    res = run_monid_with_retry(key, args.provider, args.endpoint, payload)
    print(
        f"[{'OK' if res['ok'] else 'ERR'}] {args.provider} {args.endpoint} "
        f"HTTP={res['httpStatus']} cost=${res['cost']:.5f}",
        file=sys.stderr,
    )
    if not res["ok"]:
        sys.exit(f"调用失败：{res['error']}")
    if args.out:
        out_path = pathlib.Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(res["output"], ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"已保存：{out_path}", file=sys.stderr)
    else:
        print(json.dumps(res["output"], ensure_ascii=False, indent=2))


def cmd_collect(args):
    keywords = split_csv(args.keywords)
    subreddits = [s.lstrip("r/").strip() for s in split_csv(args.subreddits)]
    x_users = [u.lstrip("@").strip() for u in split_csv(args.x_users)]
    xhs_kws = split_csv(args.xhs_keywords)
    dy_kws = split_csv(args.dy_keywords)

    paid_count = len(x_users) + len(xhs_kws) + len(dy_kws)
    est_cost = len(x_users) * 0.00025 + len(xhs_kws) * 0.012 + len(dy_kws) * 0.01
    if paid_count > 0 and not args.confirm_paid:
        sys.exit(
            f"检测到 {paid_count} 次付费调用（预计上限 ${est_cost:.4f}：X {len(x_users)} / 小红书 {len(xhs_kws)} / 抖音 {len(dy_kws)}）。\n"
            f"请先向用户确认费用后，追加 --confirm-paid 参数再执行。"
        )

    key = get_key()
    data_dir = pathlib.Path(args.work_dir).resolve() / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    runs_log = []

    def invoke(label, provider, endpoint, payload, save_name=None, wrap_query=None):
        res = run_monid_with_retry(key, provider, endpoint, payload)
        runs_log.append(
            {
                "providerName": provider,
                "endpoint": endpoint,
                "providerResponse": {"httpStatus": res["httpStatus"]},
                "cost": {"value": res["cost"]},
                "createdAt": res["createdAt"],
            }
        )
        mark = "✓" if res["ok"] else "✗"
        detail = f"${res['cost']:.5f}" if res["ok"] else str(res["error"])[:80]
        print(f"  [{mark}] {label} -> {detail}")
        if res["ok"] and save_name:
            obj = res["output"]
            if wrap_query is not None and isinstance(obj, dict) and "query" not in obj:
                obj = {"query": wrap_query, "data": obj}
            elif wrap_query is not None and isinstance(obj, list):
                obj = {"query": wrap_query, "data": obj}
            (data_dir / save_name).write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
        return res["output"] if res["ok"] else None

    tt_videos = []
    yt_videos = []
    ch_videos = []

    print("=== Step 1: 免费平台采集（YouTube / TikTok / Reddit）===")
    for q in keywords:
        yt_out = invoke(
            f"YouTube 搜索「{q}」",
            "sft",
            "/free/youtube/search",
            {"body": {"query": q, "limit": 10}},
            save_name=f"yt-search-{slugify(q)}.json",
            wrap_query=q,
        )
        yt_videos.extend(rows_of(yt_out))

        tt_body = {"query": q, "limit": 20, "sortBy": "most-liked"}
        if args.tiktok_range:
            tt_body["postedWithin"] = args.tiktok_range
        tt_out = invoke(
            f"TikTok 搜索「{q}」",
            "sft",
            "/free/tiktok/search",
            {"body": tt_body},
            save_name=f"tt-search-{slugify(q)}.json",
            wrap_query=q,
        )
        tt_videos.extend(rows_of(tt_out))

    if args.channel:
        ch_handle = args.channel.strip()
        ch_out = invoke(
            f"YouTube 频道 {ch_handle} 最近视频",
            "sft",
            "/free/youtube/channel-videos",
            {"body": {"channel": ch_handle, "limit": 10}},
            save_name="ch-videos-recent.json",
        )
        if ch_out:
            ch_videos.extend(rows_of(ch_out))
        else:
            bare = ch_handle.lstrip("@")
            fb = invoke(
                f"频道 {bare} 降级搜索",
                "sft",
                "/free/youtube/search",
                {"body": {"query": bare, "limit": 10}},
                save_name="ch-videos-fallback.json",
            )
            ch_videos.extend(rows_of(fb))

    for sub in subreddits:
        invoke(
            f"Reddit r/{sub}",
            "sft",
            "/free/reddit/subreddit-posts",
            {"body": {"subreddit": sub, "sort": "top", "postedWithin": "this-month", "limit": 15}},
            save_name=f"rd-{slugify(sub)}.json",
        )

    if args.deep:
        print("=== Step 2: 深入读取 TikTok 开头字幕与 YouTube 热评（免费）===")
        tt_top = sorted(
            [v for v in tt_videos if v.get("url") and v.get("id")],
            key=lambda x: -(x.get("views") or 0),
        )
        seen_tt = set()
        for v in tt_top:
            vid = str(v["id"])
            if vid in seen_tt:
                continue
            seen_tt.add(vid)
            invoke(
                f"TikTok 字幕 {vid}",
                "sft",
                "/free/tiktok/transcript",
                {"body": {"video": v["url"]}},
                save_name=f"tt-tr-{vid}.json",
            )
            if len(seen_tt) >= args.top_transcripts:
                break

        yt_pool = ch_videos if ch_videos else yt_videos
        yt_top = sorted(
            [v for v in yt_pool if v.get("url") and v.get("id")],
            key=lambda x: -(x.get("views") or 0),
        )
        seen_yt = set()
        for v in yt_top:
            vid = str(v["id"])
            if vid in seen_yt:
                continue
            seen_yt.add(vid)
            invoke(
                f"YouTube 热评 {vid}",
                "sft",
                "/free/youtube/comments",
                {"body": {"video": v["url"], "limit": 20}},
                save_name=f"cmt-{vid}.json",
            )
            if len(seen_yt) >= args.top_comments:
                break

    if paid_count > 0:
        print("=== Step 3: 付费平台采集（已获 --confirm-paid 确认）===")
        for u in x_users:
            invoke(
                f"X @{u}",
                "twitterdata.io",
                "/users/tweets",
                {"queryParams": {"username": u, "filter": "original", "limit": 50}},
                save_name=f"x-{slugify(u)}.json",
            )
        for q in xhs_kws:
            invoke(
                f"小红书搜索「{q}」",
                "anyapi",
                "/rednote.search",
                {"body": {"query": q, "sort": "general", "max_cost_usd": 0.012}},
                save_name=f"xhs-search-{slugify(q)}.json",
                wrap_query=q,
            )
        for q in dy_kws:
            invoke(
                f"抖音搜索「{q}」",
                "tikhub",
                "/api/v1/douyin/search/fetch_general_search_v2",
                {
                    "body": {
                        "keyword": q,
                        "sort_type": "1",
                        "content_type": "1",
                        "publish_time": "0",
                        "filter_duration": "0",
                        "cursor": 0,
                        "search_id": "",
                        "backtrace": "",
                    }
                },
                save_name=f"dy-search-{slugify(q)}.json",
                wrap_query=q,
            )

    (data_dir / "runs.json").write_text(
        json.dumps(runs_log, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    total_cost = sum(r["cost"]["value"] for r in runs_log)
    print(f"\n采集完成：{len(runs_log)} 次调用，实花 ${total_cost:.5f}，账单已写入 {data_dir / 'runs.json'}")


def cmd_distill_prompt(args):
    data_dir = pathlib.Path(args.work_dir).resolve() / "data"
    if not data_dir.exists():
        sys.exit(f"未找到数据目录：{data_dir}")

    lines = []

    def add_section(title, items, fmt_fn, limit=8):
        if items:
            lines.append(f"【{title}】")
            for item in items[:limit]:
                lines.append("- " + fmt_fn(item))

    def load_pat(pat):
        out = []
        for p in sorted(glob.glob(str(data_dir / pat))):
            try:
                out.extend(rows_of(json.loads(pathlib.Path(p).read_text(encoding="utf-8"))))
            except Exception:
                pass
        return out

    yt = sorted(load_pat("yt-search-*.json"), key=lambda x: -(x.get("views") or 0))
    tt = sorted(load_pat("tt-search-*.json"), key=lambda x: -(x.get("views") or 0))
    rd = sorted(load_pat("rd-*.json"), key=lambda x: -(x.get("likes") or 0))
    add_section("YouTube 搜索 播放最高", yt, lambda x: f"{str(x.get('title',''))[:70]}｜{x.get('views',0)}播放")
    add_section("TikTok 搜索 播放最高", tt, lambda x: f"{str(x.get('text',''))[:60]}｜{x.get('views',0)}播放")
    add_section("Reddit 热帖", rd, lambda x: f"r/{x.get('subreddit','')}：{str(x.get('title',''))[:70]}｜{x.get('likes',0)}赞", 6)

    digest = "\n".join(lines)[:6000]
    persona = args.persona or "一个做垂直赛道内容的自媒体创作者"
    prompt = (
        f"你是自媒体选题策划。我是：{persona}。\n"
        "下面是刚从各平台抓到的真实数据。请给我 10 个能直接做的选题。\n"
        "要求：每个选题都要能在数据里找到依据，依据写出平台和具体数字，不许编数据；"
        "标题用中文，具体、口语化；形式从「短视频 / 图文 / 长文 / 串帖」里选。\n"
        '只输出 JSON 数组，不要其他文字：[{"t":"选题标题","why":"依据，30字以内","fmt":"形式"}]\n\n'
        f"{digest}"
    )
    print(prompt)


def main():
    parser = argparse.ArgumentParser(
        description="零依赖 Monid REST API 客户端与爆款选题蒸馏采集脚本。"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("balance", help="查询当前 MONID_API_KEY 对应钱包余额")

    p_run = sub.add_parser("run", help="调用单个 Monid 接口")
    p_run.add_argument("--provider", required=True, help="服务商标识，如 sft / twitterdata.io / anyapi / tikhub")
    p_run.add_argument("--endpoint", required=True, help="接口路径，如 /free/youtube/search")
    p_run.add_argument("--input-json", default="", help="JSON 字符串形式的 input 字段")
    p_run.add_argument("--out", default="", help="可选：保存响应 JSON 的文件路径")

    p_col = sub.add_parser("collect", help="批量采集多平台数据并按规范写入 <work_dir>/data/")
    p_col.add_argument("--work-dir", default=".", help="工作目录（默认当前目录）")
    p_col.add_argument("--keywords", default="", help="赛道关键词，逗号分隔（英文平台请用英文词）")
    p_col.add_argument("--channel", default="", help="YouTube 对标频道 @handle")
    p_col.add_argument("--subreddits", default="", help="Reddit 社区名，逗号分隔（如 aivideo）")
    p_col.add_argument("--tiktok-range", default="this-month", choices=["this-week", "this-month", ""], help="TikTok 时间范围")
    p_col.add_argument("--deep", action="store_true", help="同时抓取播放最高条目的 TikTok 字幕与 YouTube 热评")
    p_col.add_argument("--top-transcripts", type=int, default=3, help="读取 TikTok 开头字幕条数（默认 3）")
    p_col.add_argument("--top-comments", type=int, default=3, help="读取 YouTube 热评视频数（默认 3）")
    p_col.add_argument("--x-users", default="", help="付费：X 账号列表，逗号分隔（$0.00025/个）")
    p_col.add_argument("--xhs-keywords", default="", help="付费：小红书关键词，逗号分隔（约 $0.01/个）")
    p_col.add_argument("--dy-keywords", default="", help="付费：抖音关键词，逗号分隔（$0.01/个）")
    p_col.add_argument("--confirm-paid", action="store_true", help="显式确认执行付费接口调用")

    p_pr = sub.add_parser("distill-prompt", help="基于 <work_dir>/data/ 生成标准 10 选题提示词")
    p_pr.add_argument("--work-dir", default=".", help="包含 data/ 的工作目录")
    p_pr.add_argument("--persona", default="", help="创作者定位描述")

    args = parser.parse_args()
    dispatch = {
        "balance": cmd_balance,
        "run": cmd_run,
        "collect": cmd_collect,
        "distill-prompt": cmd_distill_prompt,
    }
    dispatch[args.cmd](args)


if __name__ == "__main__":
    main()
