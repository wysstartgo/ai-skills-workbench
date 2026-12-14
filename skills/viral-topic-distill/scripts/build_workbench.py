#!/usr/bin/env python3
"""把 <工作目录>/data/ 里 Monid 拉回来的 JSON 汇总成离线交互式工作台。

用法：
    python3 scripts/build_workbench.py <工作目录>

会把 workbench/index.html 复制到 <工作目录>/workbench/，并生成同目录下的 data.js。

data/ 里的文件名约定（缺哪个就跳过哪个模块）：
  yt-search-*.json      YouTube 搜索结果
  tt-search-*.json      TikTok 搜索结果
  tt-tr-<视频id>.json   TikTok 字幕
  ch-videos-*.json      对标频道的视频列表（可以多个，按 id 去重）
  ch-tr-<视频id>.json   对标频道的字幕
  cmt-<视频id>.json     YouTube 评论
  rd-*.json             Reddit 帖子
  x-<用户名>.json       X 推文（按次付费）
  xhs-search-*.json     小红书笔记搜索（按次付费，兼容 AnyAPI / EveryInfra）
  dy-search-*.json      抖音视频搜索（按次付费，兼容 TikHub business_data 与扁平列表）
  runs.json             monid runs list -l 100 -j 或 monid_runner.py collect 的账单输出
  insights.json         Agent 写的结论与选题（格式见 SKILL.md）
"""
import argparse
import datetime
import glob
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def rows(obj):
    """在返回结果里找第一个「字典列表」，兼容不同接口的外层包装。"""
    if isinstance(obj, list) and obj and isinstance(obj[0], dict):
        return obj
    if isinstance(obj, dict):
        for v in obj.values():
            r = rows(v)
            if r:
                return r
    return []


def find_key(obj, key):
    """递归查找指定键对应的列表（用于解析抖音 TikHub business_data 等深层包装）。"""
    if not isinstance(obj, dict):
        return None
    if isinstance(obj.get(key), list):
        return obj[key]
    for v in obj.values():
        r = find_key(v, key)
        if r is not None:
            return r
    return None


def text_of(path):
    d = load(path)
    if not isinstance(d, dict):
        return ""
    o = d.get("output", d)
    o = o.get("data", o) if isinstance(o, dict) else o
    if isinstance(o, str):
        return o
    return (o.get("text") or o.get("transcript") or "") if isinstance(o, dict) else ""


def name_of(v):
    a = v.get("author")
    if isinstance(a, dict):
        return a.get("handle") or a.get("displayName") or a.get("nickname") or ""
    c = v.get("channel")
    return (c.get("name") if isinstance(c, dict) else c) or a or ""


def tail(path, prefix):
    return os.path.basename(path)[len(prefix):-5]


def query_of(path, prefix):
    d = load(path)
    return (d.get("query") if isinstance(d, dict) else None) or tail(path, prefix)


def parse_douyin(data_dir, files_fn):
    """解析抖音搜索结果，兼容 TikHub business_data 结构与扁平列表。"""
    dy = {}
    for p in files_fn("dy-search-*.json"):
        q = query_of(p, "dy-search-")
        raw = load(p)
        if not raw:
            continue
        bdata = find_key(raw, "business_data")
        if bdata:
            for b in bdata:
                if not isinstance(b, dict):
                    continue
                v = (b.get("data") or {}).get("aweme_info") or b.get("aweme_info")
                if not isinstance(v, dict) or not v.get("aweme_id"):
                    continue
                aid = str(v["aweme_id"])
                s = v.get("statistics") or {}
                first_line = str(v.get("desc") or "").split("\n")[0].strip()
                clean_title = re.sub(r"#\S+", "", first_line).strip() or first_line
                ct = v.get("create_time")
                dur_ms = v.get("duration")
                dy[aid] = {
                    "title": clean_title[:80],
                    "author": (v.get("author") or {}).get("nickname") or "",
                    "likes": s.get("digg_count") or 0,
                    "collects": s.get("collect_count") or 0,
                    "comments": s.get("comment_count") or 0,
                    "shares": s.get("share_count") or 0,
                    "dur": round(dur_ms / 1000) if isinstance(dur_ms, (int, float)) and dur_ms else None,
                    "date": datetime.date.fromtimestamp(ct).isoformat() if isinstance(ct, (int, float)) and ct else "",
                    "url": f"https://www.douyin.com/video/{aid}",
                    "q": q,
                }
            continue
        # 兜底兼容已扁平化的列表结构
        for n in rows(raw):
            aid = str(n.get("aweme_id") or n.get("id") or n.get("url") or "")
            if not aid:
                continue
            ts = n.get("create_time") or n.get("date")
            dy[aid] = {
                "title": str(n.get("title") or n.get("desc") or "")[:80],
                "author": n.get("author") if isinstance(n.get("author"), str) else name_of(n),
                "likes": n.get("likes") or n.get("digg_count") or 0,
                "collects": n.get("collects") or n.get("collect_count") or 0,
                "comments": n.get("comments") or n.get("comment_count") or 0,
                "shares": n.get("shares") or n.get("share_count") or 0,
                "dur": n.get("dur") or n.get("durationSeconds"),
                "date": datetime.date.fromtimestamp(ts).isoformat() if isinstance(ts, (int, float)) else str(ts or "")[:10],
                "url": n.get("url") or f"https://www.douyin.com/video/{aid}",
                "q": q,
            }
    return list(dy.values())


def build(work_dir):
    work = os.path.abspath(work_dir)
    data_dir = os.path.join(work, "data")
    out_dir = os.path.join(work, "workbench")

    def files(pat):
        return sorted(glob.glob(os.path.join(data_dir, pat)))

    # 赛道：YouTube + TikTok
    yt = {}
    for p in files("yt-search-*.json"):
        q = query_of(p, "yt-search-")
        for v in rows(load(p)):
            if not v.get("url"):
                continue
            yt[v["url"]] = {
                "title": v.get("title"),
                "ch": name_of(v),
                "views": v.get("views") or 0,
                "dur": v.get("durationSeconds"),
                "date": (v.get("postedAt") or "")[:10],
                "url": v.get("url"),
                "q": q,
            }

    tt_open = {tail(p, "tt-tr-"): text_of(p)[:300] for p in files("tt-tr-*.json")}
    tt = {}
    for p in files("tt-search-*.json"):
        q = query_of(p, "tt-search-")
        for v in rows(load(p)):
            if not v.get("url"):
                continue
            tt[v["url"]] = {
                "text": (v.get("text") or "")[:160],
                "author": name_of(v),
                "views": v.get("views") or 0,
                "likes": v.get("likes"),
                "dur": v.get("durationSeconds"),
                "url": v.get("url"),
                "open": tt_open.get(str(v.get("id")), ""),
                "q": q,
            }

    # 对标频道
    ch_open = {tail(p, "ch-tr-"): text_of(p)[:420] for p in files("ch-tr-*.json")}
    vids = {}
    for p in files("ch-videos-*.json"):
        for v in rows(load(p)):
            if v.get("id") and v.get("views") is not None and v.get("durationSeconds"):
                vids[v["id"]] = {
                    "id": v["id"],
                    "title": v.get("title") or "",
                    "views": v["views"],
                    "likes": v.get("likes"),
                    "comments": v.get("comments"),
                    "dur": v["durationSeconds"],
                    "date": (v.get("postedAt") or "")[:10],
                    "url": v.get("url"),
                    "open": ch_open.get(v["id"], ""),
                }

    ins = load(os.path.join(data_dir, "insights.json")) or {}
    chi = ins.get("channel") or {}
    handle = (chi.get("handle") or "").lstrip("@").lower()
    videos = sorted(vids.values(), key=lambda v: -v["views"])
    if handle:
        own = []
        for p in files("ch-videos-*.json"):
            own += [
                v.get("id")
                for v in rows(load(p))
                if handle in name_of(v).lower().replace(" ", "")
            ]
        if own:
            own_set = set(own)
            videos = [v for v in videos if v["id"] in own_set]

    # 评论
    comments = {}
    for p in files("cmt-*.json"):
        cs = sorted(rows(load(p)), key=lambda c: -(c.get("likes") or 0))[:8]
        comments[tail(p, "cmt-")] = [
            {"t": (c.get("text") or "")[:300], "l": c.get("likes") or 0} for c in cs
        ]

    # Reddit
    rd = []
    for p in files("rd-*.json"):
        for x in rows(load(p)):
            if x.get("title"):
                rd.append(
                    {
                        "sub": x.get("subreddit"),
                        "title": x.get("title"),
                        "likes": x.get("likes") or 0,
                        "comments": x.get("comments"),
                        "url": x.get("url"),
                    }
                )

    # X（按次付费）
    xs = []
    for p in files("x-*.json"):
        u = tail(p, "x-")
        d = load(p) or {}
        o = d.get("output", d) if isinstance(d, dict) else d
        for t in rows(o):
            s = t.get("stats") or {}
            ts = t.get("created_at")
            xs.append(
                {
                    "u": u,
                    "text": (t.get("text") or "")[:280],
                    "views": s.get("views") or 0,
                    "likes": s.get("likes") or 0,
                    "reposts": s.get("reposts") or 0,
                    "date": datetime.date.fromtimestamp(ts).isoformat()
                    if isinstance(ts, (int, float))
                    else str(ts or "")[:10],
                    "url": t.get("url"),
                }
            )

    # 小红书（按次付费，兼容 AnyAPI / EveryInfra）
    xhs = {}
    for p in files("xhs-search-*.json"):
        q = query_of(p, "xhs-search-")
        for n in rows(load(p)):
            nid = n.get("noteId") or n.get("id")
            if not nid:
                continue
            ts = n.get("createdUtc") or n.get("posted_at")
            xhs[nid] = {
                "title": (n.get("title") or n.get("description") or n.get("text") or "")[:80],
                "author": n.get("authorNickname") or n.get("author_name") or "",
                "likes": n.get("likeCount", n.get("like_count")) or 0,
                "collects": n.get("collectCount", n.get("collect_count")) or 0,
                "comments": n.get("commentCount", n.get("comment_count")) or 0,
                "video": n.get("type") == "video" or bool(n.get("is_video")),
                "date": datetime.date.fromtimestamp(ts).isoformat()
                if isinstance(ts, (int, float))
                else str(ts or "")[:10],
                "url": n.get("url") or f"https://www.xiaohongshu.com/explore/{nid}",
                "q": q,
            }

    # 抖音（按次付费）
    dy = parse_douyin(data_dir, files)

    # 调用账单
    runs = []
    for r in rows(load(os.path.join(data_dir, "runs.json"))):
        runs.append(
            {
                "p": r.get("providerName") or r.get("provider"),
                "e": r.get("endpoint"),
                "s": (r.get("providerResponse") or {}).get("httpStatus") or r.get("httpStatus"),
                "c": (r.get("cost") or {}).get("value", 0)
                if isinstance(r.get("cost"), dict)
                else (r.get("cost") or 0),
                "t": (r.get("createdAt") or "")[:19].replace("T", " "),
            }
        )

    data = {
        "generated": datetime.date.today().isoformat(),
        "insights": ins,
        "channel": {
            "name": chi.get("name"),
            "handle": chi.get("handle"),
            "subs": chi.get("subs"),
            "videos": videos,
        },
        "comments": comments,
        "yt": list(yt.values()),
        "tt": list(tt.values()),
        "rd": rd,
        "x": xs,
        "xhs": list(xhs.values()),
        "dy": dy,
        "runs": runs,
    }

    serialized = json.dumps(data, ensure_ascii=False)
    for bad in ("API_KEY", "apiKey", "callerId", "ownerId"):
        assert bad not in serialized, f"输出里出现了敏感字段 {bad}，请检查 data/ 里的文件"

    os.makedirs(out_dir, exist_ok=True)
    shutil.copy(
        os.path.join(ROOT, "workbench", "index.html"),
        os.path.join(out_dir, "index.html"),
    )
    with open(os.path.join(out_dir, "data.js"), "w", encoding="utf-8") as f:
        f.write("window.DATA=" + serialized + ";")

    print(f"工作台已生成：{out_dir}/index.html")
    print(
        f"频道视频 {len(videos)}｜评论 {len(comments)} 组｜YouTube {len(yt)}｜TikTok {len(tt)}｜"
        f"Reddit {len(rd)}｜X {len(xs)}｜小红书 {len(xhs)}｜抖音 {len(dy)}｜"
        f"调用 {len(runs)} 次，花费 ${sum(r['c'] for r in runs):.4f}"
    )


def main():
    parser = argparse.ArgumentParser(
        description="把 <工作目录>/data/ 下的 Monid JSON 数据汇总生成离线爆款选题蒸馏工作台。"
    )
    parser.add_argument(
        "work_dir",
        nargs="?",
        default=".",
        help="包含 data/ 子目录的工作目录（默认当前目录）",
    )
    args = parser.parse_args()
    build(args.work_dir)


if __name__ == "__main__":
    main()
