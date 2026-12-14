#!/usr/bin/env python3
"""中式美学巨物与 30 秒天宫奇观生产包脚手架、校验与提示词审计工具（Python 3 标准库）。

子命令：
  init          初始化标准 6 镜头天宫奇观生产包目录（拒绝覆盖已有非空项目）
  validate      确定性校验生产包目录的完整性、尺度红线、纯度闸门与诚实状态机
  audit-prompt  单条静态或图生视频提示词快速体检（中式纯度 / 尺度锚点 / 光学焦段冲突 / 视频单段节拍）
"""
import argparse
import datetime
import json
import pathlib
import re
import sys

VALID_STAGES = {
    "briefed",
    "storyboard_ready",
    "image_prompts_ready",
    "images_ready",
    "video_prompts_ready",
    "clips_ready",
    "ready_for_edit",
    "complete",
    "blocked",
}

DEFAULT_SHOT_ARCS = [
    ("01", "召唤", "建立超常规入口，通过前景遮挡揭示不可能关系"),
    ("02", "仰望", "低机位仰视或上摇，展示违背常规重力/体量的巨型承载结构"),
    ("03", "进入", "步入天庭地貌腹地，利用镜面或廊道提前预示下一重世界"),
    ("04", "穿越", "沿连续无遮挡路径穿行于巨构或天体内部"),
    ("05", "反转", "【强制认知反转】推翻前 4 镜的尺度判断，揭示先前巨物只是更庞大结构的一枚局部"),
    ("06", "抵达", "抵达终极天阙后再次打开更辽阔天地，保留继续前行的空间与方向"),
]

# 中式纯度黑名单（禁止混入西式/日式/霓虹赛博污染）
CONTAMINATION_RULES = [
    (r"\bwabi[\s-]?sabi\b|侘寂", "触发日式侘寂污染（应使用中式宏伟礼制与金碧/青绿/玉白语汇）"),
    (r"\bzen\s+garden\b|枯山水", "触发日式枯山水污染"),
    (r"\btorii\b|鸟居", "触发日式鸟居污染（请转译为牌坊 paifang 或棂星门 lingxing gate）"),
    (r"\bkarahafu\b|唐破风|千鸟破风", "触发日式破风屋顶污染（请使用中式庑殿/歇山/攒尖顶）"),
    (r"\bryokan\b|和服|kimono", "触发日式场景/服饰污染"),
    (r"\bgothic\s+spire\b|哥特尖塔|西式尖塔|尖顶教堂", "触发西式哥特尖塔污染（请转译为密檐塔/阙楼/重檐楼阁）"),
    (r"\bglass\s+curtain\s+wall\b|玻璃幕墙", "触发玻璃幕墙污染（请转译为逐层收分重檐楼身+隔扇窗）"),
    (r"\bneon\s+billboard\b|霓虹灯牌|满屏广告牌|广告峡谷", "触发霓虹赛博灯牌污染（冷光只描结构线框，禁用商业灯牌）"),
    (r"(?<!ming-style\s)(?<!chinese\s)(?<!dense-eave\s)\bpagoda\b", "检测到裸用 pagoda（易漂移日式五重塔，建议改写为 Ming-style pagoda 或 dense-eave tower）"),
]

# 正面古建形制词库（至少命中 2 项以确认已锁死中式形制）
CHINESE_ARCH_TERMS = [
    "庑殿", "歇山", "攒尖", "斗栱", "斗拱", "铺作", "须弥座", "汉白玉", "鸱吻", "脊兽",
    "琉璃瓦", "瓦当", "滴水", "铜铎", "藻井", "隔扇", "棂花", "和玺", "旋子", "飞檐",
    "重檐", "密檐", "阙楼", "牌坊", "平坐", "天门", "天阙", "神廊", "门钉",
    "wudian", "xieshan", "cuanjian", "dougong", "puzuo", "xumizuo", "chiwen",
    "zaojing", "geshan", "hexi", "xuanzi", "paifang", "chongyan", "pingzuo",
]

# 尺度参照锚点关键词
SCALE_ANCHOR_TERMS = [
    "0.25%", "0.3%", "0.5%", "0.6%", "0.8%", "小于门钉", "柱身铆钉", "古装背影",
    "同行者", "飞鸟", "白鸟", "孤舟", "货轮", "比例尺", "尺度链", "极小", "芝麻",
    "chess-piece", "tiny figure", "tiny silhouette", "tiny ship", "birds", "scale reference",
    "below 1%", "smaller than",
]

# 烟霞/留白/出框机制词
SPACE_MECHANISM_TERMS = [
    "出框", "切出画框", "烟霞锁腰", "截断", "留白", "空气层次", "四层空间", "无遮挡",
    "crop", "extend beyond", "negative space", "mist", "cloud layer", "atmospheric",
]


def non_ws_len(text):
    return len(re.sub(r"\s+", "", text))


def cmd_init(args):
    out_root = pathlib.Path(args.output).resolve()
    slug = re.sub(r"[^A-Za-z0-9_-]+", "-", args.slug.strip()).strip("-")
    if not slug:
        sys.exit("错误：--slug 不能为空或全为特殊字符。")
    proj = out_root / slug
    if proj.exists() and any(proj.iterdir()):
        sys.exit(f"拒绝覆盖已有非空目录：{proj}")

    for sub in ["prompts/image", "prompts/video", "images", "clips"]:
        (proj / sub).mkdir(parents=True, exist_ok=True)

    shots = max(4, min(8, args.shots))
    arcs = DEFAULT_SHOT_ARCS[:shots]
    if shots > len(DEFAULT_SHOT_ARCS):
        for i in range(len(DEFAULT_SHOT_ARCS) + 1, shots + 1):
            arcs.append((f"{i:02d}", f"延展{i}", "进一步扩展空间纵深或尺度对比"))

    brief = {
        "slug": slug,
        "idea": args.prompt,
        "duration_seconds": args.duration,
        "shot_count": shots,
        "aspect_ratio": args.aspect_ratio,
        "style": "电影级超写实东方神话史诗（中式古建形制正名锁死）",
        "characters": {
            "mode": args.characters,
            "height_ratio_target": "0.25%-0.8% (key shots 0.3%-0.6%, >1% fail)",
            "scale_comparison": "人物小于门钉或柱身铆钉，背向镜头仅留色块与行走轮廓",
        },
        "composition_targets": {
            "megastructure_coverage": "45%-65% 且至少一处出框延伸",
            "effective_negative_space": "28%-42% 有空气层次的天空/云海/镜面/远山",
            "action_zone": "画面下方 22%-32%",
            "unobstructed_path_width": ">=30% 画面宽度连续可通行路径",
        },
        "paid_generation_confirmed": False,
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    (proj / "brief.json").write_text(json.dumps(brief, ensure_ascii=False, indent=2), encoding="utf-8")

    world_bible = (
        f"# 世界观与视觉圣经：{slug}\n\n"
        f"- **原始创意**：{args.prompt}\n"
        f"- **建筑形制家族（锁定正名）**：待填（例：重檐庑殿顶、八铺作斗栱、三层汉白玉须弥座、青金琉璃瓦、檐沟三件套）\n"
        f"- **核心材质与色盘**：待填（限色统调，无霓虹灯牌）\n"
        f"- **主光方向与空气层次**：待填（全片光向、云流与水流方向一致）\n"
        f"- **人物连续性锁定**：{args.characters}（高度 0.25%–0.8%，服饰配色与左右站位跨镜锁定）\n"
        f"- **尺度链基准**：生命级（同行者/白鸟）→ 人造级（门钉/栏杆/窗格）→ 地貌级（门柱/天河/山峰）→ 天体级（巨月/星海/天宫）\n"
    )
    (proj / "world-bible.md").write_text(world_bible, encoding="utf-8")

    sb_lines = [
        f"# 奇观递进分镜表（{shots} 镜 · {args.duration} 秒 · {args.aspect_ratio}）\n",
        "| 镜号 | 阶段 | 主奇观（一秒可读不可能关系） | 四级尺度链 | 认知跃迁与转场锚点 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for code, stage, note in arcs:
        sb_lines.append(f"| {code} | {stage} | 待填（必须为主谓句） | 生命→人造→地貌→天体 | {note} |")
    (proj / "storyboard.md").write_text("\n".join(sb_lines) + "\n", encoding="utf-8")

    for code, stage, note in arcs:
        (proj / "prompts/image" / f"{code}.txt").write_text(
            f"[待填写 Shot {code} · {stage} 图片提示词：单段 >=350 非空白字，覆盖输出约束/核心不可能关系/四层空间/古建正名/0.25%-0.8%极小人物与小于门钉/45%-65%主巨构出框/28%-42%留白/下方22%-32%行动区与>=30%无遮挡路径/光色材质/失败规避]\n",
            encoding="utf-8",
        )
        (proj / "prompts/video" / f"{code}.txt").write_text(
            f"[待填写 Shot {code} · {stage} 图生视频提示词：无空行单段 >=260 非空白字，覆盖首帧锁定/单一主运镜/人物主动作/分层环境运动/视差/0%-25%、25%-60%、60%-85%、85%-100%四节拍延迟揭示/结束状态/段尾刚性防漂移]\n",
            encoding="utf-8",
        )

    qa_report = {
        "pass_threshold": 85,
        "shots": [
            {"shot": code, "stage": stage, "score": None, "blockers": ["尚为初始化占位模板"], "revisions": 0}
            for code, stage, _ in arcs
        ],
    }
    (proj / "qa-report.json").write_text(json.dumps(qa_report, ensure_ascii=False, indent=2), encoding="utf-8")

    status = {
        "stage": "briefed",
        "paid_generation_confirmed": False,
        "images_generated": 0,
        "clips_generated": 0,
        "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "notes": "初始化完成，尚未写入正式分镜与逐镜提示词。",
    }
    (proj / "status.json").write_text(json.dumps(status, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"生产包初始化完成：{proj}")
    print(f"包含 {shots} 镜目录模板，初始状态 stage=briefed。")


def audit_single_prompt(text, mode="static", require_chinese=True):
    issues = []
    warnings = []
    passed = []

    raw = text.strip()
    nlen = non_ws_len(raw)

    # 1. 中式纯度黑名单检查
    for pat, msg in CONTAMINATION_RULES:
        if re.search(pat, raw, re.I):
            issues.append(f"[中式纯度阻塞] {msg}")

    # 2. 光学焦段冲突检查
    has_ortho = bool(re.search(r"\borthographic\b|\bisometric\b|正交视角|等轴测", raw, re.I))
    has_wide_distort = bool(re.search(r"fisheye|extreme\s+wide|ultra[\s-]?wide|10\s*[-–~]\s*24\s*mm|超广角|鱼眼|广角畸变", raw, re.I))
    has_tele = bool(re.search(r"super[\s-]?telephoto|telephoto\s+compression|[3-8]00\s*mm|超长焦|长焦压缩", raw, re.I))
    has_shallow_dof = bool(re.search(r"shallow\s+depth\s+of\s+field|bokeh|浅景深|背景虚化", raw, re.I))
    has_deep_dof = bool(re.search(r"infinite\s+depth\s+of\s+field|deep\s+focus|全景深|无限景深", raw, re.I))

    if has_ortho and has_wide_distort:
        issues.append("[光学冲突] 同时出现正交/等轴测视角与超广角/鱼眼透视畸变")
    if has_tele and has_wide_distort:
        issues.append("[光学冲突] 同时出现超长焦压缩（300–800mm）与超广角（10–24mm）")
    if has_shallow_dof and has_deep_dof:
        issues.append("[光学冲突] 同时出现浅景深虚化与无限全景深")

    # 3. 泛称警示与古建正名检测
    arch_hits = [t for t in CHINESE_ARCH_TERMS if re.search(re.escape(t), raw, re.I)]
    if require_chinese:
        if len(arch_hits) >= 2:
            passed.append(f"中式古建正名命中 {len(arch_hits)} 项（{', '.join(arch_hits[:6])}）")
        else:
            warnings.append(f"[形制颗粒度不足] 仅命中 {len(arch_hits)} 个中式古建正名，建议补充屋顶/斗栱/台基/檐沟具体形制词")

    # 4. 静态 vs 视频专属检查
    if mode == "static":
        scale_hits = [t for t in SCALE_ANCHOR_TERMS if re.search(re.escape(t), raw, re.I)]
        space_hits = [t for t in SPACE_MECHANISM_TERMS if re.search(re.escape(t), raw, re.I)]
        if scale_hits:
            passed.append(f"尺度锚点命中（{', '.join(scale_hits[:4])}）")
        else:
            warnings.append("[尺度证据不足] 未检测到极小人物/飞鸟/舟楫/货轮等具体尺度参照锚点")
        if space_hits:
            passed.append(f"空间纵深机制命中（{', '.join(space_hits[:4])}）")
        else:
            warnings.append("[纵深与留白提示] 建议显式写入烟霞锁腰、主巨构出框或空气留白比例")
        if re.search(r"--ar\s+\d+:\d+|\b8K\b|\bmasterpiece\b", raw, re.I):
            warnings.append("[参数外置提醒] 正文中混入了 --ar / 8K / masterpiece 等参数标签，建议剥离到主提示词之外")
        if "——" in raw or "—" in raw:
            warnings.append("[标点提示] 检测到破折号，建议改用逗号或冒号衔接以提升跨平台解析稳定性")
    else:
        # video mode
        if "\n\n" in raw or "\r\n\r\n" in raw:
            issues.append("[视频单段阻塞] 图生视频提示词包含空行分段，必须合并为一个无空行单段")
        if nlen < 260:
            issues.append(f"[视频长度阻塞] 非空白字符数仅 {nlen}（建议 >=260）")
        beats_found = [b for b in ("0%", "25%", "60%", "85%", "100%") if b in raw]
        if len(beats_found) >= 4:
            passed.append(f"延迟揭示四节拍时间轴齐全（{', '.join(beats_found)}）")
        else:
            warnings.append("[揭示节拍提示] 建议明确写入 0%–25% / 25%–60% / 60%–85% / 85%–100% 四段揭示节奏")
        if re.search(r"负向提示词|negative\s*prompt|不要出现：", raw, re.I):
            warnings.append("[视频结构提示] 图生视频提示词建议在段尾自然写入防漂移约束，避免另拆独立否定词区块")
        if re.search(r"保持稳定|刚性|不弯曲|不融化|不漂移|rigid|stable", raw, re.I):
            passed.append("已包含巨构刚性防漂移锁定")
        else:
            warnings.append("[防漂移提示] 建议在段尾显式锁定巨构轮廓刚性稳定、人物不滑行不复制")

    return {
        "mode": mode,
        "non_whitespace_chars": nlen,
        "ok": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "passed": passed,
    }


def cmd_audit_prompt(args):
    if args.file:
        text = pathlib.Path(args.file).read_text(encoding="utf-8")
    elif args.text:
        text = args.text
    else:
        text = sys.stdin.read()

    result = audit_single_prompt(text, mode=args.mode, require_chinese=not args.generic_scale)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"=== 提示词审计结果（mode={result['mode']}，有效字符 {result['non_whitespace_chars']}）===")
        for p in result["passed"]:
            print(f"  [PASS] {p}")
        for w in result["warnings"]:
            print(f"  [WARN] {w}")
        for err in result["issues"]:
            print(f"  [FAIL] {err}")
        print(f"结论：{'通过' if result['ok'] else '存在阻塞项，请修正后重试'}")
    sys.exit(0 if result["ok"] else 1)


def cmd_validate(args):
    proj = pathlib.Path(args.project_dir).resolve()
    blockers = []
    warnings = []

    if not proj.is_dir():
        blockers.append(f"项目目录不存在：{proj}")
        _emit_validate(blockers, warnings, args.json)
        sys.exit(1)

    for req_file in ["brief.json", "world-bible.md", "storyboard.md", "qa-report.json", "status.json"]:
        if not (proj / req_file).is_file():
            blockers.append(f"缺少必需文件：{req_file}")

    if blockers:
        _emit_validate(blockers, warnings, args.json)
        sys.exit(1)

    try:
        brief = json.loads((proj / "brief.json").read_text(encoding="utf-8"))
        status = json.loads((proj / "status.json").read_text(encoding="utf-8"))
        qa = json.loads((proj / "qa-report.json").read_text(encoding="utf-8"))
    except Exception as e:
        blockers.append(f"JSON 解析失败：{e}")
        _emit_validate(blockers, warnings, args.json)
        sys.exit(1)

    shot_count = int(brief.get("shot_count") or 6)
    stage = status.get("stage")
    if stage not in VALID_STAGES:
        blockers.append(f"status.json stage 非法：{stage}（允许值：{sorted(VALID_STAGES)}）")

    # 检查占位符未填写
    wb_text = (proj / "world-bible.md").read_text(encoding="utf-8")
    sb_text = (proj / "storyboard.md").read_text(encoding="utf-8")
    if "待填" in wb_text or non_ws_len(wb_text) < 120:
        blockers.append("world-bible.md 尚未完成（包含占位符或有效内容不足 120 字）")
    if "待填" in sb_text or non_ws_len(sb_text) < 150:
        blockers.append("storyboard.md 尚未完成（包含占位符或有效内容不足 150 字）")
    if shot_count >= 5 and not re.search(r"反转|推翻|其实是|原来|inside|door\s+nail|门钉", sb_text, re.I):
        warnings.append("storyboard.md 中未明显检出第 5 镜「认知反转」描述，请复核是否完成尺度认知反转")

    # 校验逐镜图片与视频提示词
    for i in range(1, shot_count + 1):
        code = f"{i:02d}"
        img_p = proj / "prompts/image" / f"{code}.txt"
        vid_p = proj / "prompts/video" / f"{code}.txt"

        if not img_p.is_file():
            blockers.append(f"缺少图片提示词：prompts/image/{code}.txt")
        else:
            itxt = img_p.read_text(encoding="utf-8")
            if "[待填写" in itxt:
                blockers.append(f"prompts/image/{code}.txt 仍为初始化占位模板")
            else:
                if non_ws_len(itxt) < 350:
                    blockers.append(f"prompts/image/{code}.txt 有效字符仅 {non_ws_len(itxt)}（要求 >=350）")
                if not re.search(r"0\.[2-8]%|小于门钉|铆钉|无人物", itxt):
                    warnings.append(f"prompts/image/{code}.txt 建议明确写出 0.25%–0.8% 人物高度或小于门钉（无人镜注明无人物）")
                if not re.search(r"出框|切出", itxt):
                    warnings.append(f"prompts/image/{code}.txt 建议明确巨构主动出框方式")
                aud = audit_single_prompt(itxt, mode="static", require_chinese=True)
                for err in aud["issues"]:
                    blockers.append(f"prompts/image/{code}.txt {err}")

        if not vid_p.is_file():
            blockers.append(f"缺少视频提示词：prompts/video/{code}.txt")
        else:
            vtxt = vid_p.read_text(encoding="utf-8")
            if "[待填写" in vtxt:
                blockers.append(f"prompts/video/{code}.txt 仍为初始化占位模板")
            else:
                aud_v = audit_single_prompt(vtxt, mode="video", require_chinese=False)
                for err in aud_v["issues"]:
                    blockers.append(f"prompts/video/{code}.txt {err}")
                for w in aud_v["warnings"]:
                    warnings.append(f"prompts/video/{code}.txt {w}")

    # 诚实媒体状态检查（防伪造已完成）
    img_files = [p for p in (proj / "images").glob("*") if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}] if (proj / "images").exists() else []
    clip_files = [p for p in (proj / "clips").glob("*") if p.is_file() and p.suffix.lower() in {".mp4", ".mov", ".webm"}] if (proj / "clips").exists() else []

    if stage in {"images_ready", "clips_ready", "ready_for_edit", "complete"} and len(img_files) < shot_count:
        blockers.append(f"状态声称为 {stage}，但 images/ 实际仅找到 {len(img_files)}/{shot_count} 张关键帧文件（禁止伪造完成状态）")
    if stage in {"clips_ready", "ready_for_edit", "complete"} and len(clip_files) < shot_count:
        blockers.append(f"状态声称为 {stage}，但 clips/ 实际仅找到 {len(clip_files)}/{shot_count} 段视频文件（禁止伪造完成状态）")

    # QA 分数检查
    for s in qa.get("shots") or []:
        sc = s.get("score")
        if sc is not None and sc < 85:
            blockers.append(f"Shot {s.get('shot')} 质检分数 {sc} 低于 85 分门槛")

    _emit_validate(blockers, warnings, args.json, summary={
        "project": str(proj),
        "stage": stage,
        "shot_count": shot_count,
        "images_found": len(img_files),
        "clips_found": len(clip_files),
    })
    sys.exit(0 if not blockers else 1)


def _emit_validate(blockers, warnings, as_json, summary=None):
    payload = {
        "ok": len(blockers) == 0,
        "summary": summary or {},
        "blockers": blockers,
        "warnings": warnings,
    }
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return
    print("=== 生产包质量门禁校验结果 ===")
    if summary:
        print(
            f"项目：{summary['project']} | 阶段：{summary['stage']} | "
            f"镜数：{summary['shot_count']} | 关键帧：{summary['images_found']} | 视频片段：{summary['clips_found']}"
        )
    for w in warnings:
        print(f"  [WARN] {w}")
    for b in blockers:
        print(f"  [BLOCK] {b}")
    print(f"结论：{'通过（0 阻塞项）' if not blockers else f'未通过（{len(blockers)} 项阻塞）'}")


def main():
    parser = argparse.ArgumentParser(
        description="中式美学巨物与 30 秒天宫奇观生产包脚手架、质检校验与提示词审计 CLI。"
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="初始化标准 30 秒天宫奇观生产包目录")
    p_init.add_argument("--output", default="./output", help="输出父目录（默认 ./output）")
    p_init.add_argument("--slug", required=True, help="项目英文标识（如 moon-gate）")
    p_init.add_argument("--prompt", required=True, help="一句话天宫奇观创意")
    p_init.add_argument("--duration", type=int, default=30, help="总时长秒数（默认 30）")
    p_init.add_argument("--shots", type=int, default=6, help="镜头数量 4–8（默认 6）")
    p_init.add_argument("--aspect-ratio", default="16:9", help="画幅比例（默认 16:9）")
    p_init.add_argument("--characters", default="两位背向镜头的极小古装同行者", help="人物设置描述")

    p_val = sub.add_parser("validate", help="校验生产包目录完整性、尺度红线与诚实状态机")
    p_val.add_argument("project_dir", help="生产包目录路径")
    p_val.add_argument("--json", action="store_true", help="以 JSON 格式输出校验报告")

    p_aud = sub.add_parser("audit-prompt", help="单条静态或图生视频提示词快速体检")
    p_aud.add_argument("--mode", choices=["static", "video"], default="static", help="审计模式：static 或 video")
    p_aud.add_argument("--file", default="", help="提示词文本文件路径（不传则读 --text 或 stdin）")
    p_aud.add_argument("--text", default="", help="直接传入提示词文本")
    p_aud.add_argument("--generic-scale", action="store_true", help="跨题材通用巨物模式（放宽中式古建正名计数检查）")
    p_aud.add_argument("--json", action="store_true", help="以 JSON 格式输出审计结果")

    args = parser.parse_args()
    {"init": cmd_init, "validate": cmd_validate, "audit-prompt": cmd_audit_prompt}[args.cmd](args)


if __name__ == "__main__":
    main()
