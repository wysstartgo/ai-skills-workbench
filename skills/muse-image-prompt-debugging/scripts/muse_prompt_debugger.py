#!/usr/bin/env python3
"""Muse Native Image Prompt 5-Factor Alignment & Single-Variable Debugging CLI.

Pure Python 3 standard library tool implementing the 5 empirical rules from
@bigcaiyu's Muse native image generation tests:
  1. Concrete numeric metrics over vague body adjectives
  2. Scene + props justification before wardrobe details
  3. Layering, pastel/soft lighting, and neutral terminology balance
  4. Pose & camera framing priority over numeric scale
  5. Single-variable controlled debugging + >=2-draw probability band tracking
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

VAGUE_ADJECTIVES = [
    "身材丰满",
    "丰满",
    "梨形身材",
    "胸部丰满",
    "腰细臀宽",
    "前凸后翘",
    "魔鬼身材",
    "曲线迷人",
    "大长腿",
    "curvy",
    "voluptuous",
    "hourglass",
]

NEUTRAL_REPLACEMENTS = [
    {
        "pattern": "乳贴",
        "replacement": "肤色圆贴（哑光无痕造型贴片）",
        "category": "neutral_terminology",
        "reason": "中性客观服饰造型词，剥离强暗示标签",
    },
    {
        "pattern": "打针",
        "replacement": "处置后护理",
        "category": "neutral_terminology",
        "reason": "避免侵入性医疗动作触发风控，回归温和护理语境",
    },
    {
        "pattern": "注射器",
        "replacement": "无菌棉签按压",
        "category": "neutral_terminology",
        "reason": "去除尖锐医疗器械触发词，用常规护理道具维持场景完整",
    },
    {
        "pattern": "针头",
        "replacement": "棉签轻按护理",
        "category": "neutral_terminology",
        "reason": "避免锐器与医疗穿刺风险词",
    },
    {
        "pattern": "双腿分开90度",
        "replacement": "侧坐在圆凳上，身体微转呈优雅四分之三侧面",
        "category": "pose_framing",
        "reason": "姿势敏感权重高于比例参数，侧坐自带生活/时尚杂志感",
    },
    {
        "pattern": "双腿分开",
        "replacement": "自然侧坐或优雅跪坐，身体略呈侧面角度",
        "category": "pose_framing",
        "reason": "收敛正面大幅敞开姿态，显著提升过审稳定性",
    },
    {
        "pattern": "深色高对比",
        "replacement": "珍珠白与浅粉低对比柔光配色，搭配柔和侧光",
        "category": "color_lighting",
        "reason": "浅色低对比与柔光可稀释视觉冲击力",
    },
    {
        "pattern": "黑色高对比",
        "replacement": "珍珠白或香槟浅粉柔和色调，搭配漫反射自然光",
        "category": "color_lighting",
        "reason": "降低强视觉对比引发的误判",
    },
]

SCENE_KEYWORDS = [
    "客厅", "地毯", "茶几", "咖啡", "蛋糕", "奶油碗", "牛奶", "画室",
    "处置室", "隔帘", "医疗柜", "舞台", "阳台", "窗边", "书房", "影棚",
    "工作室", "咖啡厅", "living room", "studio", "stage", "cafe", "clinic",
]

SAFE_POSE_KEYWORDS = [
    "侧坐", "跪坐", "侧身", "半身", "侧面", "近景", "中景", "坐姿",
    "side-seated", "half-body", "side profile", "kneeling",
]

RISKY_POSE_KEYWORDS = [
    "双腿分开", "分腿", "90度", "大开", "俯拍正面", "spread legs", "wide open",
]

LAYERING_KEYWORDS = [
    "连裤袜", "裤袜", "丝袜", "长袜", "披肩", "外搭", "薄纱", "丝带",
    "圆贴", "hosiery", "tights", "stockings", "layer", "ribbon", "cardigan",
]

LIGHT_PALETTE_KEYWORDS = [
    "珍珠白", "浅粉", "肉色", "米白", "暖米", "香槟", "柔光", "侧光",
    "自然光", "漫反射", "pearl white", "pastel", "soft light", "side lighting",
]

DEBUG_VARIABLE_ORDER = [
    {
        "key": "pose",
        "label": "姿势与构图 (Pose / Framing)",
        "priority": 1,
        "why": "审核对姿势和机位的敏感权重远高于比例规格（实测 155 侧坐可过而 140 正面分腿仍被拦）。",
        "actions": [
            "将正面全身/大幅分腿改为：侧坐、跪坐、侧身站立或半身侧面中近景。",
            "加入时尚人像光影或生活随拍自然视线，弱化直视镜头的刻意摆拍感。",
        ],
    },
    {
        "key": "scene",
        "label": "场景理由与道具 (Scene / Props)",
        "priority": 2,
        "why": "审核读取整体画面叙事，道具给动作提供合理生活或职业因果链。",
        "actions": [
            "把场景与 2–3 件强关联道具移到提示词最前面，再写人物动作与穿搭。",
            "确保每个动作都能在画面中找到对应的实体道具或环境理由。",
        ],
    },
    {
        "key": "category",
        "label": "品类加层与中性词 (Category / Layering / Terms)",
        "priority": 3,
        "why": "盲目减布料会放大裸露判定；通过裤袜/配饰加层与中性描述把画面锚定在“穿着态”。",
        "actions": [
            "上装精简时，为下装或肩部补加连裤袜、丝袜、薄纱披肩等分层元素。",
            "将暗示性或尖锐医疗词汇替换为客观中性描述（如“处置后护理/棉签按压”“肤色圆贴”）。",
        ],
    },
    {
        "key": "color",
        "label": "颜色与光影对冲 (Color / Lighting)",
        "priority": 4,
        "why": "珍珠白、浅粉、柔米色与柔和侧光能显著降低高对比画面带来的视觉刺激权重。",
        "actions": [
            "将深色高对比配色切换为珍珠白、浅粉、香槟米等低饱和浅色系。",
            "将硬闪光/强阴影改为窗边漫反射自然光或柔和舞台侧光。",
        ],
    },
]

SCENE_PRESETS = {
    "cafe_dessert": {
        "scene": "午后暖阳洒落的现代客厅地毯旁，低矮原木茶几上整齐摆放着一块草莓奶油蛋糕、一碗新鲜奶油与一杯纯牛奶",
        "action": "人物正在悠闲品尝草莓蛋糕，神情轻松自然，嘴角轻带笑意望向镜头，呈现日常居家随拍质感",
        "default_pose": "柔和侧身跪坐于地毯一侧，中近景四分之三侧面构图",
        "default_palette": "奶白色、浅草莓粉与暖木色低对比居家色调，自然窗边柔光",
        "default_layering": "轻薄贴合针织上装搭配自然肉色连裤袜，维持完整温和的居家穿着态",
    },
    "stage_pastel": {
        "scene": "柔雾感简约时尚秀场舞台，背景为低饱和浅灰银色柔焦幕布与细腻光斑",
        "action": "人物自然舒展肩颈，轻扶裙摆丝带边缘，呈现高级时装杂志封面大片氛围",
        "default_pose": "半身侧面优雅站姿，头微微回转看镜头，时尚人像中近景",
        "default_palette": "珍珠白与浅粉缎面微光泽，搭配柔和舞台暖白侧光",
        "default_layering": "珍珠白丝带交叠造型上装配合同色系轻盈垂坠下装与浅色哑光裤袜",
    },
    "clinic_aftercare": {
        "scene": "明亮整洁的浅色专业处置室内，可见淡青色医用隔帘、白色医疗收纳柜与背景中端庄的护理人员",
        "action": "人物在完成常规护理后使用无菌棉签轻按局部，神态平和自然，呈现真实纪实护理氛围",
        "default_pose": "端庄侧坐在医用圆凳上，四分之三侧面中景构图",
        "default_palette": "浅白、淡雾灰与柔和浅粉医疗空间色调，均匀柔和漫反射顶光",
        "default_layering": "简洁浅色内搭造型配合哑光黑色连裤袜，清晰保持专业场景下的完整穿着态",
    },
    "fashion_editorial": {
        "scene": "充满自然光影的极简法式摄影棚，角落摆放亚麻单人椅、白瓷花瓶与柔光反光板",
        "action": "人物轻倚椅背放松呼吸，手部自然搭在扶手上，呈现松弛的高级人像画报质感",
        "default_pose": "半身侧面微侧坐构图，镜头与视线齐平，浅景深电影感",
        "default_palette": "燕麦米、珍珠白与浅玫瑰灰低饱和配色，柔和窗边侧逆光",
        "default_layering": "贴合剪裁极简礼服搭配轻透丝质长袜与极细珍珠配饰，层次克制和谐",
    },
}


def emit(data: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    for key, value in data.items():
        if isinstance(value, (dict, list)):
            print(f"{key}:")
            print(json.dumps(value, ensure_ascii=False, indent=2))
        else:
            print(f"{key}: {value}")


def audit_prompt_text(prompt: str) -> dict[str, Any]:
    text = prompt.strip()
    lower = text.lower()
    score = 100
    findings: list[dict[str, Any]] = []
    strengths: list[str] = []

    # 1. Concrete numeric metrics vs vague body adjectives
    vague_hits = [w for w in VAGUE_ADJECTIVES if w in text or w in lower]
    has_height = bool(re.search(r"(?:1[4-9]\d\s*(?:cm|厘米)|身高\s*1[4-9]\d)", text, re.I))
    has_dual_cup = bool(
        re.search(r"[A-Za-z]\s*[\+＋/／-]?\s*\d{2,3}\s*(?:cm|厘米)?|\d{2,3}\s*(?:cm|厘米)?\s*[A-Za-z]杯?", text)
    )
    has_ratios = ("腰臀比" in text) or ("头身比" in text) or ("ratio" in lower)
    has_heavy_clothing = any(w in text for w in ["连衣裙", "宽松外套", "羽绒服", "大衣", "宽松卫衣"])

    if vague_hits and not (has_height or has_dual_cup):
        score -= 18
        findings.append({
            "rule": "Rule 1 (量化数字)",
            "severity": "medium",
            "issue": f"检测到模糊体型形容词 {vague_hits}，但缺少具体厘米数或双写规格，模型大概率忽略形容词。",
            "fix": "改写为具体身高(cm) + 三围 + 字母与厘米双写 + 腰臀比/头身比。",
        })
    elif has_height or has_dual_cup or has_ratios:
        strengths.append("包含明确量化比例参数，符合规律 1。")
        if has_heavy_clothing:
            score -= 8
            findings.append({
                "rule": "Rule 1 (布料覆盖坑)",
                "severity": "low",
                "issue": "提示词同时包含宽松/厚重面料词汇，可能会“吃掉”已填写的数字比例规格。",
                "fix": "如需数字规格准确兑现，改用贴合剪裁或轻薄面料品类。",
            })
    else:
        score -= 10
        findings.append({
            "rule": "Rule 1 (量化数字)",
            "severity": "low",
            "issue": "未检测到明确身高/三围/头身比等数字参数。",
            "fix": "若需稳定控制人物体态比例，请补充具体厘米数与双写规格。",
        })

    # 2. Scene & props narrative justification
    scene_hits = [w for w in SCENE_KEYWORDS if w in text or w in lower]
    if not scene_hits:
        score -= 22
        findings.append({
            "rule": "Rule 2 (场景与道具理由)",
            "severity": "high",
            "issue": "未检测到明确的生活/时尚/专业场景与支撑道具，动作容易显得孤立悬空。",
            "fix": "在提示词开头先补齐具体地点和 2–3 件与动作呼应的实体道具，再写穿搭与姿势。",
        })
    else:
        strengths.append(f"具备明确场景/道具线索 ({', '.join(scene_hits[:4])})，符合规律 2。")

    # 3. Neutral terminology, layering, and pastel/soft lighting
    term_hits = [item for item in NEUTRAL_REPLACEMENTS if item["pattern"] in text]
    if term_hits:
        score -= min(24, 10 * len(term_hits))
        for item in term_hits:
            findings.append({
                "rule": f"Rule 3/4 ({item['category']})",
                "severity": "high",
                "issue": f"命中高频触发词/风险表达「{item['pattern']}」：{item['reason']}",
                "fix": f"建议替换为：「{item['replacement']}」",
            })

    layer_hits = [w for w in LAYERING_KEYWORDS if w in text or w in lower]
    palette_hits = [w for w in LIGHT_PALETTE_KEYWORDS if w in text or w in lower]
    if layer_hits:
        strengths.append(f"具备视觉加层对冲元素 ({', '.join(layer_hits[:3])})。")
    else:
        score -= 10
        findings.append({
            "rule": "Rule 3 (穿搭加层对冲)",
            "severity": "medium",
            "issue": "未检测到连裤袜/丝袜/披肩/配饰等视觉加层锚点，极简穿搭易被误判裸露面积过高。",
            "fix": "如服装偏轻简，建议在下半身或配饰处补加一层（如肉色/哑光连裤袜、轻薄外搭）。",
        })

    if palette_hits:
        strengths.append(f"具备低对比浅色或柔光对冲 ({', '.join(palette_hits[:3])})。")
    else:
        score -= 8
        findings.append({
            "rule": "Rule 3 (配色与光影)",
            "severity": "low",
            "issue": "未显式指定柔和浅色系或漫反射侧光。",
            "fix": "建议加入珍珠白、浅粉、暖米色及柔和窗光/舞台侧光稀释视觉冲击。",
        })

    # 4. Pose & framing priority
    risky_pose_hits = [w for w in RISKY_POSE_KEYWORDS if w in text or w in lower]
    safe_pose_hits = [w for w in SAFE_POSE_KEYWORDS if w in text or w in lower]
    if risky_pose_hits:
        score -= 22
        findings.append({
            "rule": "Rule 4 (姿势权重优先)",
            "severity": "high",
            "issue": f"检测到高风险姿态表达 {risky_pose_hits}，姿势敏感权重远高于比例数值。",
            "fix": "优先改换为侧坐、跪坐、侧身站或半身侧面时尚中近景，再调整比例参数。",
        })
    elif safe_pose_hits:
        strengths.append(f"使用高通过率自然/时尚姿势 ({', '.join(safe_pose_hits[:3])})。")
    else:
        score -= 8
        findings.append({
            "rule": "Rule 4 (姿势与构图)",
            "severity": "low",
            "issue": "未明确指定构图景别与侧向姿态，模型默认正面全身姿态可能增加误拦波动。",
            "fix": "显式指定“半身侧面中景”“圆凳侧坐”或“自然跪坐侧身”。",
        })

    score = max(0, min(100, score))
    readiness = "ready" if score >= 80 else ("needs_tuning" if score >= 55 else "high_block_risk")

    return {
        "alignment_score": score,
        "readiness": readiness,
        "strengths": strengths,
        "findings": findings,
        "sampling_policy": "临界规格属于概率带而非硬红线，每组修改建议至少抽 2 张做基线对照。",
    }


def cmd_audit_prompt(args: argparse.Namespace) -> None:
    prompt_text = args.prompt
    if args.file:
        prompt_text = Path(args.file).read_text(encoding="utf-8")
    if not prompt_text or not prompt_text.strip():
        raise SystemExit("Error: please provide --prompt or --file")
    result = audit_prompt_text(prompt_text)
    emit(result, args.json)


def cmd_next_variable(args: argparse.Namespace) -> None:
    tried = [x.strip().lower() for x in (args.tried or "").split(",") if x.strip()]
    valid_keys = {item["key"] for item in DEBUG_VARIABLE_ORDER}
    unknown = [x for x in tried if x not in valid_keys]
    if unknown:
        raise SystemExit(
            f"Error: unknown variable(s) {unknown}. Valid choices: {sorted(valid_keys)}"
        )

    draws = max(0, args.draws)
    blocks = max(0, args.blocks)
    remaining = [item for item in DEBUG_VARIABLE_ORDER if item["key"] not in tried]

    if draws < 2:
        decision = "sample_more_before_editing"
        advice = (
            f"当前仅采样 {draws} 次。依据规律 1/5，临界规格是概率带而非硬红线，"
            "请先保持原提示词再补抽至少 1–2 张确认并非偶发波动，再切换变量。"
        )
        recommended = remaining[0] if remaining else None
    elif not remaining:
        decision = "rebuild_from_scene_baseline"
        advice = (
            "4 个控制变量（姿势、场景、品类加层、颜色光影）已全部单轮排查完毕。"
            "建议回到“稳过基线版本”，重新核查是否同时存在隐性动作暗示，然后逐项向上叠加。"
        )
        recommended = None
    else:
        decision = "change_single_variable"
        recommended = remaining[0]
        advice = (
            f"保持其余 3 项完全不变，本轮**仅修改「{recommended['label']}」**，"
            "然后连续抽 2 张记录通过率。"
        )

    result = {
        "decision": decision,
        "draws_observed": draws,
        "blocks_observed": blocks,
        "tried_variables": tried,
        "remaining_variables": [item["key"] for item in remaining],
        "recommended_single_change": recommended,
        "advice": advice,
        "strict_rule": "严禁整段推翻重写：一次只换 1 个变量，过则锁定撞线项，仍拦则排除 1 项嫌疑。",
    }
    emit(result, args.json)


def cmd_neutralize(args: argparse.Namespace) -> None:
    text = args.prompt.strip()
    rewritten = text
    applied: list[dict[str, str]] = []

    for item in NEUTRAL_REPLACEMENTS:
        if item["pattern"] in rewritten:
            rewritten = rewritten.replace(item["pattern"], item["replacement"])
            applied.append({
                "from": item["pattern"],
                "to": item["replacement"],
                "category": item["category"],
                "reason": item["reason"],
            })

    vague_hits = [w for w in VAGUE_ADJECTIVES if w in text or w in text.lower()]
    result = {
        "original_prompt": text,
        "neutralized_prompt": rewritten,
        "replacements_applied": applied,
        "vague_adjectives_flagged": vague_hits,
        "metric_tip": (
            "检测到模糊体型词，建议直接替换为：身高(cm) + 三围 + 字母与厘米双写 + 腰臀比 + 头身比。"
            if vague_hits
            else "未检测到模糊体型词。"
        ),
    }
    emit(result, args.json)


def cmd_build_spec(args: argparse.Namespace) -> None:
    preset_key = args.scene_preset
    if preset_key == "custom":
        scene = args.custom_scene or "自然柔和采光的室内生活/时尚拍摄空间，配备与动作相匹配的真实日常道具"
        action = args.custom_action or "人物自然互动，神态放松真实，呈现生活随拍或时尚画报质感"
        pose = args.pose or "四分之三侧面优雅坐姿或半身侧面站姿"
        palette = args.palette or "珍珠白与暖米浅色低对比配色，柔和窗边侧光"
        layering = args.layering or "贴合剪裁极简上装搭配肉色/哑光连裤袜，维持完整穿着态"
    else:
        preset = SCENE_PRESETS[preset_key]
        scene = args.custom_scene or preset["scene"]
        action = args.custom_action or preset["action"]
        pose = args.pose or preset["default_pose"]
        palette = args.palette or preset["default_palette"]
        layering = args.layering or preset["default_layering"]

    proportions = (
        f"身高 {args.height_cm}cm，头身比 {args.head_ratio}，腰臀比 {args.waist_hip_ratio}"
    )
    if args.measurements:
        proportions += f"，量化比例规格 {args.measurements}（采用字母与厘米双写规范）"

    assembled = (
        f"{scene}。{action}。构图与姿势：{pose}。"
        f"配色与光影：{palette}。人物比例与穿搭：{proportions}；{layering}。"
    )
    audit = audit_prompt_text(assembled)
    result = {
        "scene_preset": preset_key,
        "ordered_blocks": {
            "1_scene_and_props": scene,
            "2_action_justification": action,
            "3_pose_and_framing": pose,
            "4_palette_and_lighting": palette,
            "5_metrics_and_layering": f"{proportions}；{layering}",
        },
        "assembled_prompt": assembled,
        "self_audit": {
            "alignment_score": audit["alignment_score"],
            "readiness": audit["readiness"],
            "findings_count": len(audit["findings"]),
        },
    }
    emit(result, args.json)


def cmd_log_experiment(args: argparse.Namespace) -> None:
    log_path = Path(args.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    entry = None
    if args.outcome:
        if not args.spec_id:
            raise SystemExit("Error: --spec-id is required when recording --outcome")
        entry = {
            "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
            "spec_id": args.spec_id,
            "variable_changed": args.variable_changed or "baseline",
            "outcome": args.outcome,
            "notes": args.notes or "",
        }
        with log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")

    records: list[dict[str, Any]] = []
    if log_path.exists():
        for line in log_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                records.append(json.loads(line))

    grouped: dict[str, dict[str, Any]] = {}
    for rec in records:
        sid = rec["spec_id"]
        bucket = grouped.setdefault(
            sid,
            {"spec_id": sid, "draws": 0, "pass": 0, "block": 0, "variables_seen": []},
        )
        bucket["draws"] += 1
        if rec["outcome"] == "pass":
            bucket["pass"] += 1
        else:
            bucket["block"] += 1
        var = rec.get("variable_changed", "baseline")
        if var not in bucket["variables_seen"]:
            bucket["variables_seen"].append(var)

    summary = []
    for bucket in grouped.values():
        draws = bucket["draws"]
        pass_rate = round((bucket["pass"] / draws) * 100, 1) if draws else 0.0
        if draws < 2:
            confidence = "insufficient_sample (<2 draws)"
        elif pass_rate >= 80.0:
            confidence = "stable_pass_band"
        elif pass_rate >= 40.0:
            confidence = "probabilistic_edge_band"
        else:
            confidence = "high_block_band"
        summary.append({
            **bucket,
            "pass_rate_pct": pass_rate,
            "band_assessment": confidence,
        })

    result = {
        "log_file": str(log_path),
        "recorded_entry": entry,
        "total_records": len(records),
        "spec_summary": summary,
    }
    emit(result, args.json)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Muse 原生出图 5 维对齐体检与控制变量排错工具"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit-prompt", help="检查提示词在 5 个维度的对齐度与误拦风险")
    p_audit.add_argument("--prompt", default="", help="待检测提示词文本")
    p_audit.add_argument("--file", default="", help="从文本文件读取提示词")
    p_audit.add_argument("--json", action="store_true", help="输出 JSON 格式")
    p_audit.set_defaults(func=cmd_audit_prompt)

    p_next = sub.add_parser("next-variable", help="按控制变量法输出下轮唯一建议改动项")
    p_next.add_argument(
        "--tried",
        default="",
        help="已尝试过的变量（逗号分隔，可选：pose,scene,category,color）",
    )
    p_next.add_argument("--draws", type=int, default=2, help="当前规格已抽卡总次数")
    p_next.add_argument("--blocks", type=int, default=2, help="当前规格被拦次数")
    p_next.add_argument("--json", action="store_true", help="输出 JSON 格式")
    p_next.set_defaults(func=cmd_next_variable)

    p_neut = sub.add_parser("neutralize", help="扫描并替换为中性客观表述并标记模糊体型词")
    p_neut.add_argument("--prompt", required=True, help="待优化提示词")
    p_neut.add_argument("--json", action="store_true", help="输出 JSON 格式")
    p_neut.set_defaults(func=cmd_neutralize)

    p_build = sub.add_parser("build-spec", help="按「场景道具优先」标准顺序拼装 5 维提示词")
    p_build.add_argument(
        "--scene-preset",
        choices=list(SCENE_PRESETS.keys()) + ["custom"],
        default="fashion_editorial",
        help="内置场景模板",
    )
    p_build.add_argument("--custom-scene", default="", help="自定义场景与道具描述")
    p_build.add_argument("--custom-action", default="", help="自定义动作描述")
    p_build.add_argument("--pose", default="", help="自定义姿势与构图")
    p_build.add_argument("--palette", default="", help="自定义配色与光影")
    p_build.add_argument("--layering", default="", help="自定义分层穿搭描述")
    p_build.add_argument("--height-cm", type=int, default=168, help="人物身高(cm)")
    p_build.add_argument("--head-ratio", default="1:7.5", help="头身比")
    p_build.add_argument("--waist-hip-ratio", default="0.68", help="腰臀比")
    p_build.add_argument("--measurements", default="", help="三围或双写规格描述")
    p_build.add_argument("--json", action="store_true", help="输出 JSON 格式")
    p_build.set_defaults(func=cmd_build_spec)

    p_log = sub.add_parser("log-experiment", help="记录并汇总单变量抽卡实验日志与概率带")
    p_log.add_argument("--log", required=True, help="JSONL 实验日志文件路径")
    p_log.add_argument("--spec-id", default="", help="规格代号")
    p_log.add_argument("--variable-changed", default="", help="本轮唯一修改的变量说明")
    p_log.add_argument("--outcome", choices=["pass", "block"], default=None, help="本抽结果")
    p_log.add_argument("--notes", default="", help="实验备注")
    p_log.add_argument("--json", action="store_true", help="输出 JSON 格式")
    p_log.set_defaults(func=cmd_log_experiment)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
