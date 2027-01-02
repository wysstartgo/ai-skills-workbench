#!/usr/bin/env python3
"""Scan skills/ and dist/ to build workbench/data/registry.{json,js}, README.md, or serve locally."""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import re
import socketserver
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = REPO_ROOT / "skills"
DIST_DIR = REPO_ROOT / "dist"
DATA_DIR = REPO_ROOT / "workbench" / "data"
README_PATH = REPO_ROOT / "README.md"

CATEGORIES = [
    {
        "id": "video-cinema",
        "label": "AI 视频与短剧",
        "short": "视频制片",
        "accent": "#1d4ed8",
        "description": "漫剧工业化管线、Seedance 制片、卡点配乐、分镜脚本与数字人直播",
    },
    {
        "id": "visual-character",
        "label": "视觉风格与角色生成",
        "short": "视觉角色",
        "accent": "#0f766e",
        "description": "3D 角色卡、90 年代文艺胶片提示词、国风建筑、微信贴图与 NotebookLM 视觉引擎",
    },
    {
        "id": "writing-growth",
        "label": "爆款写作与内容增长",
        "short": "内容增长",
        "accent": "#b45309",
        "description": "公众号日更体系、X 长文爆款、创作者叙事框架、跨平台选题蒸馏与带货钩子",
    },
    {
        "id": "engineering-ui",
        "label": "工程效率与界面设计",
        "short": "工程与 UI",
        "accent": "#4338ca",
        "description": "Vibecode 重构审计、工程纪律套装、交互式课件、AI UI 审美与抖音兴趣卡开发",
    },
    {
        "id": "cognition-parenting",
        "label": "认知方法与家庭教育",
        "short": "认知与育儿",
        "accent": "#be123c",
        "description": "神经科学与自驱力育儿第一性原理、ABC 行为模型与顾问型沟通框架",
    },
]

SKILL_CATEGORY_MAP = {
    "ai-camera-movements-100": "video-cinema",
    "ai-cinema-directing-loop": "video-cinema",
    "ai-video-aesthetic-styles": "video-cinema",
    "ai-video-director-pipeline": "video-cinema",
    "antigravity-flow-poetry-video": "video-cinema",
    "astra-hyperframes-motion-studio": "video-cinema",
    "frame-accurate-poetry-video": "video-cinema",
    "low-cost-3d-cloud-render": "video-cinema",
    "muse-beat-cut-anthology": "video-cinema",
    "muse-video-replication-pipeline": "video-cinema",
    "paper-theatre": "video-cinema",
    "pixel-3d-explainer-workflow": "video-cinema",
    "reelcue": "video-cinema",
    "seedance-2-5-director": "video-cinema",
    "seedance-production-pack": "video-cinema",
    "sliced-digital-human-live": "video-cinema",
    "story-studio-video-commerce": "video-cinema",
    "zero-cost-google-digital-human": "video-cinema",
    "chinese-megastructure-atelier": "visual-character",
    "gemini-neon-first-draft": "visual-character",
    "gemini-notebook-visual-studio": "visual-character",
    "handraw-style-open-library": "visual-character",
    "taiwanese-youth-cinema-prompts": "visual-character",
    "urban-female-character-card": "visual-character",
    "wechat-sticker-autopilot": "visual-character",
    "creator-storytelling-suite": "writing-growth",
    "de-ai-writing-distribution": "writing-growth",
    "gpt-6-3-astra-playbook": "writing-growth",
    "gzh-daily-viral-system": "writing-growth",
    "idea-to-story-writers-room": "writing-growth",
    "viral-topic-distill": "writing-growth",
    "x-viral-longform": "writing-growth",
    "ai-ui-craft-workflow": "engineering-ui",
    "douyin-interest-card-dev": "engineering-ui",
    "gpt63-astra-community-builds": "engineering-ui",
    "openmaic-courseware": "engineering-ui",
    "pstack-craft-suite": "engineering-ui",
    "ui-layout-vocabulary-prompts": "engineering-ui",
    "vibecode-v2-master-audit": "engineering-ui",
    "parenting-first-principles": "cognition-parenting",
    "first-principles-problem-solving": "cognition-parenting",
    "muse-skills-atlas": "engineering-ui",
    "interdisciplinary-mental-models-50": "cognition-parenting",
    "douyin-ai-commerce-skill": "writing-growth",
    "executive-articulation-90s": "cognition-parenting",
    "flova-visual-music-signature": "video-cinema",
    "chinese-aesthetics-video-craft": "video-cinema",
    "muse-image-prompt-debugging": "visual-character",
    "painterly-3d-oneshot-animation": "video-cinema",
    "how-to-learn-anything-15": "cognition-parenting",
    "addictive-learning-neuro-architecture": "cognition-parenting",
    "tenx-domain-mastery-loop": "cognition-parenting",
    "socratic-ai-thinking": "cognition-parenting",
    "one-person-company-20-agents": "engineering-ui",
    "focus-science-8-rules": "cognition-parenting",
    "gpt-game-3d-studio": "engineering-ui",
    "ai-personal-editor-20-frameworks": "writing-growth",
    "poteto-56-agentic-engineering-atlas": "engineering-ui",
    "ghibli-3d-web-game-pipeline": "engineering-ui",
    "x-2026-top10-annual-essays": "cognition-parenting",
    "clear-expression-7day-sprint": "cognition-parenting",
    "ai-style-cloning-4layer": "writing-growth",
    "kling45-anime-director": "video-cinema",
    "addiction-uninstall-neuro-protocol": "cognition-parenting",
    "pocket-highway-3d-video": "video-cinema",
    "summer-healing-anime-aesthetics": "visual-character",
    "anti-webgame-art-styles-12": "visual-character",
    "douyin-viral-video-breakdown": "video-cinema",
}

SKILL_TAGS_MAP = {
    "ai-camera-movements-100": ["运镜100招", "5条避坑红线", "H3实测", "可复制Prompt"],
    "ai-cinema-directing-loop": ["漫剧工业化", "分镜导演", "情绪弧线", "多角色"],
    "ai-video-aesthetic-styles": ["42种画风", "国漫十景", "156组提示词", "Frame Atlas"],
    "ai-video-director-pipeline": ["AI短剧", "提示词链", "一致性"],
    "antigravity-flow-poetry-video": ["诗词视频", "Flow自动化", "韵律剪辑"],
    "astra-hyperframes-motion-studio": ["GPT-6.3 Astra", "HyperFrames", "HTML转MP4", "动效工坊"],
    "frame-accurate-poetry-video": ["帧级卡点", "FFmpeg", "诗意视频"],
    "low-cost-3d-cloud-render": ["3D云渲染", "成本优化", "Blender"],
    "muse-beat-cut-anthology": ["百集合集", "音乐卡点", "FFmpeg", "Muse"],
    "muse-video-replication-pipeline": ["1:1复刻", "Muse", "四张定妆照", "动作迁移"],
    "paper-theatre": ["纸偶剧场", "IP复用", "儿童绘本动画"],
    "pixel-3d-explainer-workflow": ["3D像素动画", "Three.js", "Antigravity", "科普短视频"],
    "reelcue": ["影视配乐", "六大作曲家", "帧级音效"],
    "seedance-2-5-director": ["Seedance 2.5", "省积分工作流", "Higgsfield"],
    "seedance-production-pack": ["投产包", "拆片脚本", "提示词校验"],
    "sliced-digital-human-live": ["数字人直播", "切片循环", "LiveStudio"],
    "story-studio-video-commerce": ["视频号带货", "Story Studio", "口播钩子"],
    "zero-cost-google-digital-human": ["零成本数字人", "Google Flow", "IndexTTS", "LatentSync"],
    "chinese-megastructure-atelier": ["国风巨构", "空间建筑", "视觉美学"],
    "gemini-neon-first-draft": ["霓虹首稿", "快速出图", "Gemini"],
    "gemini-notebook-visual-studio": ["NotebookLM", "信息图", "视觉工坊"],
    "handraw-style-open-library": ["手绘风382", "9款新画风", "排版图型", "双语Prompt"],
    "taiwanese-youth-cinema-prompts": ["90年代台湾", "胶片人像", "20套场景"],
    "urban-female-character-card": ["3D漫剧", "女性角色卡", "48预设"],
    "wechat-sticker-autopilot": ["微信贴图号", "自动运营", "草稿接口"],
    "creator-storytelling-suite": ["叙事套装", "爆款标题"],
    "de-ai-writing-distribution": ["去AI味", "VOICE.md", "一鱼六吃", "毒舌主编"],
    "gpt-6-3-astra-playbook": ["长文策略", "结构推演", "Astra"],
    "gzh-daily-viral-system": ["公众号日更", "矩阵运营"],
    "idea-to-story-writers-room": ["编剧室", "多Agent碰撞", "故事孵化"],
    "viral-topic-distill": ["选题蒸馏", "Monid接口", "6大平台"],
    "x-viral-longform": ["X长文", "简中爆款", "防幻觉"],
    "ai-ui-craft-workflow": ["UI美学", "反模板", "视觉审查"],
    "douyin-interest-card-dev": ["抖音兴趣卡", "Schema", "端到端验证"],
    "gpt63-astra-community-builds": ["GPT-6.3 Astra", "21个社区案例", "3D/CAD/PCB", "具身与科研"],
    "openmaic-courseware": ["OpenMAIC", "互动课件", "2K录制"],
    "pstack-craft-suite": ["工程纪律", "架构与UI"],
    "ui-layout-vocabulary-prompts": ["UI布局词库", "网页设计", "前端提示词", "线框图谱"],
    "vibecode-v2-master-audit": ["Vibecode审计", "10倍简化", "防烂尾"],
    "parenting-first-principles": ["育儿第一性", "自驱力", "ABC矫正"],
    "first-principles-problem-solving": ["第一性原理", "破除假设", "问题拆解", "从零重建"],
    "muse-skills-atlas": ["Muse大全", "155项工具", "192G短剧", "自动分发"],
    "interdisciplinary-mental-models-50": ["思维模型50", "跨学科", "反脆弱", "贝叶斯"],
    "douyin-ai-commerce-skill": ["抖音带货", "AI短视频", "ROI测算", "8套爆量模板"],
    "executive-articulation-90s": ["90秒表达", "去黑话", "金字塔原理", "刻意沉默"],
    "flova-visual-music-signature": ["视觉音乐号", "Flova Koda", "动态签名", "闲鱼接单"],
    "chinese-aesthetics-video-craft": ["中式美学", "水墨淡彩", "宋画青绿", "无痕转场"],
    "muse-image-prompt-debugging": ["Muse生图", "过审规律", "控制变量", "提示词调试"],
    "painterly-3d-oneshot-animation": ["三渲二厚涂", "Kling 4.5", "九宫格分镜板", "一镜到底"],
    "how-to-learn-anything-15": ["学习科学15条", "主动回忆", "间隔重复", "交叉练习"],
    "addictive-learning-neuro-architecture": ["上瘾式学习", "多巴胺飞轮", "70/30心流", "外置大脑"],
    "tenx-domain-mastery-loop": ["10倍速学习", "语义树三要素", "AI递归费曼", "原子概念库"],
    "socratic-ai-thinking": ["苏格拉底提问", "反AI谄媚", "六类追问", "每日思考仪式"],
    "one-person-company-20-agents": ["一人公司", "20个AI员工", "Agent提示词库", "流程自动化"],
    "focus-science-8-rules": ["专注力科学", "注意力残留", "如果那么计划", "睡眠债"],
    "gpt-game-3d-studio": ["3D网页游戏", "GPT-6.3", "Tripo MCP", "9.5双评审"],
    "ai-personal-editor-20-frameworks": ["私人编辑", "20大写作框架", "改写前后对比", "商业写作"],
    "poteto-56-agentic-engineering-atlas": ["土豆姐56篇", "Agent工程", "确定性护栏", "原版提示词"],
    "ghibli-3d-web-game-pipeline": ["宫崎骏3D游戏", "Three.js", "15骨骼IK", "5段提示词"],
    "x-2026-top10-annual-essays": ["2026年度长文", "深度加工10篇", "AI宏微观", "个人重启"],
    "clear-expression-7day-sprint": ["清晰表达7天", "语音日记", "AI表达教练", "NBER实证"],
    "ai-style-cloning-4layer": ["四层文风基因", "法医拆解", "11类AI味", "十分制打分"],
    "kling45-anime-director": ["可灵4.5导演", "44份参考", "7种写法", "12支脚本"],
    "addiction-uninstall-neuro-protocol": ["戒瘾式卸载", "多巴胺基线", "20秒摩擦墙", "30天重启"],
    "pocket-highway-3d-video": ["口袋公路", "Three.js出片", "Playwright逐帧", "治愈起号"],
    "summer-healing-anime-aesthetics": ["夏日治愈二次元", "色彩光影镜头", "11模块积木词", "子丹美学方法论"],
    "anti-webgame-art-styles-12": ["去页游味", "12种游戏画风", "88色卡双语词", "GOTY实机对标"],
    "douyin-viral-video-breakdown": ["抖音爆款拆解", "4步串行门禁", "AI视频复刻", "5大案例库"],
}

IGNORED_NAMES = {".DS_Store", "__pycache__", ".git", ".pytest_cache", ".mypy_cache", ".ruff_cache", "__MACOSX"}
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg"}
TEXT_EXTS = {
    ".md", ".txt", ".py", ".js", ".mjs", ".ts", ".json", ".yaml", ".yml", ".sh", ".css", ".html"
}


def parse_frontmatter(markdown_text: str) -> tuple[dict[str, str], str]:
    """Extract simple key: value pairs from YAML frontmatter without PyYAML."""
    if not markdown_text.startswith("---"):
        return {}, markdown_text
    parts = markdown_text.split("\n---", 1)
    if len(parts) != 2:
        return {}, markdown_text
    raw_meta = parts[0].lstrip("-").strip()
    body = parts[1].lstrip("\r\n")
    meta: dict[str, str] = {}
    current_key: str | None = None
    buf: list[str] = []
    for line in raw_meta.splitlines():
        match = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if match and not line.startswith((" ", "\t")):
            if current_key is not None:
                meta[current_key] = " ".join(buf).strip().strip('"').strip("'")
            current_key = match.group(1)
            val = match.group(2).strip()
            buf = [] if val in ("|", ">", "|-", ">-") else [val]
        elif current_key is not None:
            buf.append(line.strip())
    if current_key is not None:
        meta[current_key] = " ".join(buf).strip().strip('"').strip("'")
    return meta, body


def extract_title(body: str, fallback_id: str) -> str:
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("# "):
            return stripped[2:].strip()
    return fallback_id


def extract_headings(body: str) -> list[dict[str, Any]]:
    headings: list[dict[str, Any]] = []
    for line in body.splitlines():
        match = re.match(r"^(#{2,3})\s+(.+)$", line.strip())
        if match:
            headings.append({"level": len(match.group(1)), "text": match.group(2).strip()})
    return headings[:24]


def format_bytes(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / (1024 * 1024):.2f} MB"


def skill_files(skill_dir: Path) -> list[Path]:
    """注册表和压缩包使用同一份文件清单。"""
    result = []
    for root, dirs, files in os.walk(skill_dir):
        dirs[:] = sorted(d for d in dirs if d not in IGNORED_NAMES)
        for name in sorted(files):
            if name in IGNORED_NAMES or name.startswith("._") or name.endswith((".pyc", ".pyo")):
                continue
            path = Path(root) / name
            if path.is_symlink():
                raise ValueError(f"不能打包符号链接：{path}")
            result.append(path)
    return result


def verify_zip(path: Path, skill_dir: Path, files: list[Path]) -> None:
    expected = {p.relative_to(skill_dir.parent).as_posix(): p for p in files}
    with zipfile.ZipFile(path) as archive:
        names = [entry.filename for entry in archive.infolist() if not entry.is_dir()]
        missing = expected.keys() - set(names)
        extra = set(names) - expected.keys()
        if missing or extra or len(names) != len(set(names)):
            raise ValueError(
                f"{skill_dir.name} 包内清单不符：缺失 {sorted(missing)}，多余 {sorted(extra)}，"
                f"重复 {len(names) - len(set(names))} 项。请用 --pack {skill_dir.name} 重打包"
            )
        for name, source in expected.items():
            if archive.read(name) != source.read_bytes():
                raise ValueError(f"{name} 与源码不一致，请用 --pack {skill_dir.name} 重打包")


def pack_skill(skill_dir: Path) -> None:
    files = skill_files(skill_dir)
    DIST_DIR.mkdir(exist_ok=True)
    target = DIST_DIR / f"{skill_dir.name}.zip"
    # 验收通过再原子替换，打包中断时保留既有下载。
    with tempfile.TemporaryDirectory(dir=DIST_DIR) as tmp:
        staged = Path(tmp) / target.name
        with zipfile.ZipFile(staged, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in files:
                archive.write(path, path.relative_to(skill_dir.parent).as_posix())
        verify_zip(staged, skill_dir, files)
        staged.replace(target)


def collect_skill_record(idx: int, skill_dir: Path) -> dict[str, Any]:
    skill_id = skill_dir.name
    root_md_path = skill_dir / "SKILL.md"
    raw_md = root_md_path.read_text(encoding="utf-8", errors="replace")
    meta, body = parse_frontmatter(raw_md)
    title = extract_title(body, skill_id)
    description = meta.get("description", "").strip()
    if not description:
        # Fallback: first non-empty paragraph
        for para in body.split("\n\n"):
            p = para.strip()
            if p and not p.startswith("#"):
                description = re.sub(r"\s+", " ", p)[:260]
                break

    all_files = skill_files(skill_dir)

    rel_files = [p.relative_to(skill_dir).as_posix() for p in all_files]
    images = [f for f in rel_files if Path(f).suffix.lower() in IMAGE_EXTS]
    scripts = [
        f
        for f in rel_files
        if f.startswith("scripts/") or Path(f).suffix.lower() in {".py", ".mjs", ".sh"}
    ]
    refs = [
        f
        for f in rel_files
        if (f.startswith("references/") or f.endswith("/SKILL.md") or "references/" in f)
        and f != "SKILL.md"
    ]

    # Collect nested sub-skills if present
    sub_skills: list[dict[str, Any]] = []
    for f in rel_files:
        if f != "SKILL.md" and f.endswith("/SKILL.md"):
            sub_path = skill_dir / f
            sub_raw = sub_path.read_text(encoding="utf-8", errors="replace")
            sub_meta, sub_body = parse_frontmatter(sub_raw)
            sub_slug = Path(f).parent.name
            sub_skills.append(
                {
                    "id": sub_slug,
                    "path": f"skills/{skill_id}/{f}",
                    "rel_path": f,
                    "title": extract_title(sub_body, sub_slug),
                    "description": sub_meta.get("description", ""),
                    "markdown": sub_body,
                }
            )

    cover_image = None
    if images:
        preferred = [
            img
            for img in images
            if any(k in img.lower() for k in ("00", "01", "cover", "hero", "overview"))
        ]
        cover_image = preferred[0] if preferred else images[0]

    zip_path = DIST_DIR / f"{skill_id}.zip"
    if zip_path.is_file():
        verify_zip(zip_path, skill_dir, all_files)
    zip_bytes = zip_path.stat().st_size if zip_path.is_file() else 0

    category_id = SKILL_CATEGORY_MAP.get(skill_id, "engineering-ui")
    tags = list(SKILL_TAGS_MAP.get(skill_id, []))
    if sub_skills and f"{len(sub_skills)} 子技能" not in tags:
        tags.insert(0, f"{len(sub_skills)} 子技能")

    searchable = " ".join(
        [
            skill_id,
            title,
            description,
            " ".join(tags),
            " ".join(s["id"] + " " + s["title"] for s in sub_skills),
            " ".join(refs[:20]),
            " ".join(scripts[:20]),
        ]
    ).lower()

    file_entries = []
    for p, rel in zip(all_files, rel_files):
        ext = p.suffix.lower()
        kind = "image" if ext in IMAGE_EXTS else ("script" if rel in scripts else "doc")
        file_entries.append(
            {
                "rel_path": rel,
                "repo_path": f"skills/{skill_id}/{rel}",
                "kind": kind,
                "size": p.stat().st_size,
                "previewable": ext in TEXT_EXTS or ext in IMAGE_EXTS,
            }
        )

    return {
        "index": idx,
        "code": f"SK-{idx:02d}",
        "id": skill_id,
        "name": meta.get("name", skill_id),
        "title": title,
        "description": description,
        "category": category_id,
        "tags": tags,
        "is_suite": len(sub_skills) > 0,
        "sub_skill_count": len(sub_skills),
        "sub_skills": sub_skills,
        "paths": {
            "dir": f"skills/{skill_id}",
            "skill_md": f"skills/{skill_id}/SKILL.md",
            "zip": f"dist/{skill_id}.zip" if zip_bytes else None,
        },
        "stats": {
            "total_files": len(all_files),
            "refs": len(refs),
            "scripts": len(scripts),
            "images": len(images),
            "zip_bytes": zip_bytes,
            "zip_human": format_bytes(zip_bytes) if zip_bytes else "—",
        },
        "cover_image": cover_image,
        "images": images,
        "refs": refs,
        "scripts": scripts,
        "files": file_entries,
        "headings": extract_headings(body),
        "markdown": body,
        "frontmatter": meta,
        "searchable": searchable,
    }


def build_readme(payload: dict[str, Any]) -> str:
    skills = payload["skills"]
    total_zips = payload["summary"]["total_zips"]
    cat_map = {c["id"]: c for c in payload["categories"]}
    total_sub = sum(s["sub_skill_count"] for s in skills)
    total_imgs = sum(s["stats"]["images"] for s in skills)
    total_refs = sum(s["stats"]["refs"] for s in skills)
    total_scripts = sum(s["stats"]["scripts"] for s in skills)

    lines = [
        "# AI Skills Workbench · 统一技能仓库与可视化寻址工作台",
        "",
        f"集中收录并统一编目本系列沉淀的 **{len(skills)} 个核心 Skill**（含 **{total_sub} 个套件内嵌子技能**、**{total_refs} 份参考文档**、**{total_scripts} 个可执行脚本**、**{total_imgs} 张参考视觉样本** 及 **{total_zips} 份可一键下载的 `.zip` 安装包**）。",
        "",
        "## 一键启动可视化工作台",
        "",
        "```bash",
        "git clone https://github.com/wysstartgo/ai-skills-workbench.git",
        "cd ai-skills-workbench",
        "python3 scripts/build_registry.py --serve --port 4173",
        "# 浏览器打开 http://127.0.0.1:4173/workbench/",
        "```",
        "",
        "> 离线直开：也可直接在浏览器打开 `workbench/index.html`（内置 `workbench/data/registry.js` 离线注册表；通过 `--serve` 或 GitHub Pages 访问时额外支持点击任意 `references/` 与 `scripts/` 文件在线查看源码）。",
        "",
        "## 仓库结构",
        "",
        "```text",
        "ai-skills-workbench/",
        "├── index.html                  # 根入口（自动跳转工作台）",
        "├── workbench/                  # 零依赖三栏可视化寻址与详情管理工作台",
        "│   ├── index.html",
        "│   ├── styles.css",
        "│   ├── app.js",
        "│   └── data/registry.{json,js}",
        f"├── skills/<skill-id>/          # {len(skills)} 个 Skill 最新完整源码与图文资产",
        f"├── dist/<skill-id>.zip         # {total_zips} 个开箱即用独立压缩包",
        "├── scripts/compare_images.py   # 收录前只读比图（需要 Pillow 9.1+）",
        "└── scripts/build_registry.py   # 打包、校验、注册表和 README 同步、本地预览",
        "```",
        "",
        "## 收录与更新",
        "",
        "1. 图文收录前运行 `python3 scripts/compare_images.py 待收录目录 skills/<skill-id>/assets/images`。可用单张图片代替目录。仅比图需要 Pillow，构建与浏览工作台不依赖它。",
        "2. 先比文件 SHA-256，再按 EXIF 方向校正后的尺寸和完整 RGBA 像素摘要区分相同与近似。缩略图差异只筛选复核候选，不能当成像素一致。逐张核对文字、来源和新增内容；多帧或解码失败须手工核对，工具不自动合并或删图。",
        "3. 确认源码后运行 `python3 scripts/build_registry.py --pack <skill-id>`。只重打指定包，排除缓存，核对包内路径和文件内容后替换。普通构建也校验已有 ZIP；没有包的 Skill 保留在目录中，不计入下载数。",
        "",
        "## 分类总览",
        "",
    ]

    for cat in payload["categories"]:
        count = sum(1 for s in skills if s["category"] == cat["id"])
        lines.append(f"- **{cat['label']}**（`{count}` 个）：{cat['description']}")

    lines.extend(
        [
            "",
            f"## 全量 Skill 快速寻址目录（{len(skills)} 个）",
            "",
            "| 编号 | Skill ID & 路径 | 分类 | 标题与核心定位 | 资产 (Ref/Script/Img) | Zip 包 |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )

    for s in skills:
        cat_label = cat_map.get(s["category"], {}).get("short", s["category"])
        st = s["stats"]
        suite_note = f"（含 {s['sub_skill_count']} 子技能）" if s["is_suite"] else ""
        title_clean = s["title"].replace("|", "\\|")
        zip_cell = (
            f"[`{s['id']}.zip` ({st['zip_human']})](dist/{s['id']}.zip)"
            if s["paths"]["zip"]
            else "—"
        )
        lines.append(
            f"| `{s['code']}` | [`skills/{s['id']}/SKILL.md`](skills/{s['id']}/SKILL.md) | {cat_label} | {title_clean}{suite_note} | {st['refs']} / {st['scripts']} / {st['images']} | {zip_cell} |"
        )

    lines.extend(
        [
            "",
            "## 安装单个 Skill 到本地 Agent",
            "",
            "以 Codex / Antigravity / Claude Code 为例，可将任意目录软链或解压到全局 `~/.agents/skills/` 或项目 `.agents/skills/`：",
            "",
            "```bash",
            "# 方式 1：从仓库复制单个 Skill 目录",
            "cp -r skills/seedance-2-5-director ~/.agents/skills/",
            "",
            "# 方式 2：直接解压 dist 下的 zip 包",
            "unzip dist/seedance-2-5-director.zip -d ~/.agents/skills/",
            "```",
            "",
        ]
    )
    return "\n".join(lines)


def build_all() -> dict[str, Any]:
    if not SKILLS_DIR.exists():
        raise FileNotFoundError(f"Missing skills directory: {SKILLS_DIR}")

    skill_dirs = sorted(
        [d for d in SKILLS_DIR.iterdir() if not d.is_symlink() and (d / "SKILL.md").is_file()],
        key=lambda p: p.name,
    )
    skills = [collect_skill_record(idx, d) for idx, d in enumerate(skill_dirs, start=1)]

    payload = {
        "schema_version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "repository": "wysstartgo/ai-skills-workbench",
        "summary": {
            "total_skills": len(skills),
            "total_zips": sum(bool(s["paths"]["zip"]) for s in skills),
            "total_suites": sum(1 for s in skills if s["is_suite"]),
            "total_sub_skills": sum(s["sub_skill_count"] for s in skills),
            "total_refs": sum(s["stats"]["refs"] for s in skills),
            "total_scripts": sum(s["stats"]["scripts"] for s in skills),
            "total_images": sum(s["stats"]["images"] for s in skills),
            "total_zip_bytes": sum(s["stats"]["zip_bytes"] for s in skills),
            "total_zip_human": format_bytes(sum(s["stats"]["zip_bytes"] for s in skills)),
        },
        "categories": CATEGORIES,
        "skills": skills,
    }

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    json_path = DATA_DIR / "registry.json"
    js_path = DATA_DIR / "registry.js"

    json_text = json.dumps(payload, ensure_ascii=False, indent=2)
    json_path.write_text(json_text, encoding="utf-8")
    js_path.write_text(f"window.SKILLS_REGISTRY = {json_text};\n", encoding="utf-8")
    README_PATH.write_text(build_readme(payload), encoding="utf-8")
    return payload


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:  # noqa: A003
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Skills Workbench registry & README.")
    parser.add_argument("--pack", metavar="SKILL_ID", help="用源码重新打包指定 Skill，再构建注册表")
    parser.add_argument("--serve", action="store_true", help="Serve repository over HTTP")
    parser.add_argument("--port", type=int, default=4173, help="HTTP port (default: 4173)")
    args = parser.parse_args()

    if args.pack is not None:
        source = SKILLS_DIR / args.pack
        if (not args.pack or args.pack in {".", ".."} or source.name != args.pack
                or source.is_symlink() or not (source / "SKILL.md").is_file()):
            parser.error("请填写 skills/ 下的有效 Skill 目录名")
        pack_skill(source)
    payload = build_all()
    s = payload["summary"]
    print(
        f"Built registry: {s['total_skills']} skills ({s['total_suites']} suites / {s['total_sub_skills']} sub-skills), "
        f"{s['total_refs']} refs, {s['total_scripts']} scripts, {s['total_images']} images, zips {s['total_zip_human']}."
    )

    if args.serve:
        handler = functools.partial(QuietHandler, directory=str(REPO_ROOT))
        socketserver.TCPServer.allow_reuse_address = True
        with socketserver.TCPServer(("127.0.0.1", args.port), handler) as httpd:
            print(f"Serving workbench at http://127.0.0.1:{args.port}/workbench/")
            httpd.serve_forever()


if __name__ == "__main__":
    main()
