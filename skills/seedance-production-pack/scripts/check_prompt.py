# -*- coding: utf-8 -*-
"""Seedance 2.5 提示词自动检查

用法：
    python check_prompt.py <提示词.txt 或 投产包目录> [--suku <素材库目录>]

对目录会递归找所有 提示词.txt。每个文件给出【不通过】和【提醒】，
最后一行是总结：全部没有不通过项时打印“通过”。
"""
import re
import sys
from pathlib import Path

# 出现就不通过：写了反而会出，或会被审核拦
FAIL_WORDS = {
    "发光": "写了反而会发光", "光芒": "写了反而会发光", "亮起": "写了反而会发光",
    "照在": "光效词，换成光源位置", "映出": "光效词", "笑意": "写了反而会笑",
    "空镜": "写了反而出空镜", "同框": "不写同框，写清谁在画面哪边",
    "定格": "末镜会几乎不动，改写正在进行的动作",
    "衣服不照图": "会被读成没穿衣服", "不穿": "否定词会反着来，改传换装图",
    "没穿": "否定词会反着来", "上吊": "红线词（注意子串）",
    "浴室": "审核红线", "浴缸": "审核红线", "泡澡": "审核红线",
    "洗澡": "审核红线", "淋浴": "审核红线",
    "稳定近景": "会拍死", "停稳": "会拍死", "固定镜头": "会拍死",
    "电影感": "模糊词，模型会乱甩", "史诗感": "模糊词", "震撼": "模糊词",
    "戏剧性": "模糊词", "8K": "禁用词", "杰作": "禁用词", "超写实": "会出塑料脸",
}
# 出现要人工看一眼
WARN_WORDS = {
    "慢慢": "拖慢词，只留给那一处慢", "缓缓": "拖慢词", "静静": "拖慢词",
    "极慢": "拖慢词", "缓慢": "拖慢词", "慢动作": "确认只有1–2处且前面有高速段",
    "氛围感": "模糊词", "高级感": "模糊词", "暖色调": "光线写成光源＋色温",
    "冷色调": "光线写成光源＋色温", "叠化": "Seedance 不写叠化",
    "闪白": "仿真人剧闪白放后期", "砸": "东西不要砸向人（审核）",
    "礼拜": "可能被秒拒", "躲到哪": "威胁台词会被拒",
}
RATIO = re.compile(r"(9\s*[:：]\s*16|16\s*[:：]\s*9|竖屏|横屏|1\s*[:：]\s*1|4\s*[:：]\s*3)")
SHOT = re.compile(r"镜头\s*(\d+)\s*[（(]\s*(\d+)\s*[-–—~到至]\s*(\d+)\s*秒\s*[)）]")
LINE_DIALOG = re.compile(r"\{([^{}]*)\}")
CJK = re.compile(r"[一-鿿A-Za-z0-9]")
IMG = re.compile(r"图\s*(\d{1,2})")


def read_text(p: Path) -> str:
    for enc in ("utf-8-sig", "utf-8", "gbk"):
        try:
            return p.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return p.read_text(encoding="utf-8", errors="ignore")


def count_chars(s: str) -> int:
    return len(CJK.findall(s))


def check_file(p: Path, suku: Path | None):
    text = read_text(p)
    fails, warns = [], []
    stripped = text.strip()

    # 画幅：开头和结尾都写
    if not RATIO.search(stripped[:80]):
        fails.append("开头没写画幅（如“竖屏9:16”）")
    if not RATIO.search(stripped[-80:]):
        fails.append("结尾没写画幅")

    # 禁字幕写两遍
    if len(re.findall(r"(无字幕|不出现字幕|没有字幕)", text)) < 2:
        fails.append("“无字幕”要写两遍（开头一次、结尾一次）")

    # 正常速度句
    if "正常速度" not in text and "实时动作" not in text:
        warns.append("没写“全片正常速度、实时动作”全局句")

    for w, why in FAIL_WORDS.items():
        n = text.count(w)
        if n:
            fails.append(f"出现“{w}”×{n}：{why}")
    plain = text.replace("不要任何慢动作", "")
    for w, why in WARN_WORDS.items():
        n = plain.count(w)
        if n:
            warns.append(f"出现“{w}”×{n}：{why}")

    # 分镜：时间码连续、每镜台词时长、一镜一人说话
    shots = list(SHOT.finditer(text))
    total_chars, opens = 0, 0
    if shots:
        prev_end = 0
        for i, m in enumerate(shots):
            no, a, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
            if a != prev_end:
                warns.append(f"镜头{no} 时间码从{a}秒开始，上一镜到{prev_end}秒（要首尾相接）")
            if b <= a:
                fails.append(f"镜头{no} 时间码不对：{a}–{b}秒")
            prev_end = b
            body_end = shots[i + 1].start() if i + 1 < len(shots) else len(text)
            body = text[m.end():body_end]
            lines = LINE_DIALOG.findall(body)
            speakers = len(re.findall(r"台词[:：]", body))
            if speakers > 1 or len(lines) > 1:
                fails.append(f"镜头{no} 有{max(speakers, len(lines))}句台词：一个镜头只让一个人说话")
            c = sum(count_chars(x) for x in lines)
            total_chars += c
            opens += len(lines)
            for x in lines:
                if count_chars(x) > 18:
                    warns.append(f"镜头{no} 单句{count_chars(x)}字，超过18字，拆成两次开口")
            need = c / 4.5 + 0.4 if c else 0
            if c and (b - a) < need:
                warns.append(f"镜头{no} {c}字台词需要约{need:.1f}秒，只给了{b - a}秒")
            if not c and (b - a) > 3 and "安静" not in text[:600]:
                warns.append(f"镜头{no} 没台词却有{b - a}秒，确认里面有事")
        if prev_end not in (15, 30) and prev_end:
            warns.append(f"时间码到{prev_end}秒结束（一条通常做满30秒）")
        if total_chars and not (70 <= total_chars <= 90) and "安静" not in text[:600]:
            warns.append(f"台词合计{total_chars}字（对话戏建议70–90字，最多约90）")
        if total_chars > 95:
            fails.append(f"台词合计{total_chars}字，超过30秒能念完的上限（约90字）")
    else:
        warns.append("没找到“镜头N（a–b秒）”格式的时间码，跳过台词和时长检查")

    # 参考图
    nums = sorted({int(x) for x in IMG.findall(text)})
    if nums and max(nums) > 10:
        fails.append(f"引用了图{max(nums)}：参考图最多10张")
    lst = p.parent / "上传图清单.txt"
    if nums and lst.exists():
        listed = {}
        for ln in read_text(lst).splitlines():
            m = re.match(r"\s*图\s*(\d+)\s*[|｜]\s*(.+?)\s*$", ln)
            if m:
                listed[int(m.group(1))] = m.group(2)
        missing = [n for n in nums if n not in listed]
        if missing:
            fails.append("上传图清单里缺：" + "、".join(f"图{n}" for n in missing))
        if suku:
            for n, rel in listed.items():
                if not (suku / rel.replace("\\", "/")).exists():
                    warns.append(f"图{n} 在素材库里找不到：{rel}")
    elif nums:
        warns.append("同目录没有 上传图清单.txt")

    return fails, warns, total_chars, opens


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(1)
    suku = None
    if "--suku" in args:
        i = args.index("--suku")
        suku = Path(args[i + 1])
        args = args[:i] + args[i + 2:]
    target = Path(args[0])
    files = [target] if target.is_file() else sorted(target.rglob("提示词.txt"))
    if not files:
        print("没找到 提示词.txt")
        sys.exit(1)
    bad = 0
    for f in files:
        fails, warns, chars, opens = check_file(f, suku)
        name = f.parent.name if f.name == "提示词.txt" else f.name
        head = "不通过" if fails else "通过"
        print(f"\n== {name}｜{head}｜台词{chars}字、开口{opens}次")
        for x in fails:
            print("  [不通过] " + x)
        for x in warns:
            print("  [提醒]   " + x)
        bad += bool(fails)
    print("\n" + ("通过" if bad == 0 else f"不通过 {bad} 条（共 {len(files)} 条）"))
    sys.exit(0 if bad == 0 else 2)


if __name__ == "__main__":
    main()
