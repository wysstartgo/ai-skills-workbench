#!/usr/bin/env python3
"""
Chinese Aesthetics AI Video Craft CLI (pure Python stdlib).

Subcommands:
- styles: List the 2 verified Chinese aesthetics systems (jiangnan_ink & song_poetry) and all 12 shots
- compose: Output complete combined Image + Video prompts for any built-in shot or custom scene
- dual-edit: Build the Dual-Image Style Transfer prompt (preserve layout from img1, borrow haze/brushwork from img2)
- timeline: Calculate exact 24fps edit timeline, dissolve overlap loss, and 5-step CapCut/Jianying checklist
- poetry-layout: Output vertical right-to-left calligraphy typography and negative-space placement guide
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

STYLES = {
    "jiangnan_ink": {
        "name": "中式水墨淡彩动画（《江南四时》）",
        "shot_duration_sec": 6,
        "master_image_prompt": (
            "中式水墨淡彩动画美学，传统中国画与现代东方手绘动画融合，16:9 横版，单幅独立画面。"
            "江南水乡，平视横向大远景，长卷式构图。前景以自然伸展的花枝或树木框景，中景为错落有致的粉墙黛瓦、马头墙、木格窗、街巷与生活器物，"
            "远景层叠屋脊、树冠和村落逐渐隐入烟青色薄雾。传统界画般细腻准确的建筑结构，水墨淡彩薄染，没骨花木，柔和手绘笔触，自然的旧墙肌理，"
            "细腻的空气透视和漫射光，树影斑驳，保留自然留白与丰富的生活细节。"
            "色彩清润通透，灰白、黛青、淡赭为基础色，保留季节性的局部鲜艳色彩，冷暖协调，近处有实色，远处有雾感，避免整体发灰发白。"
            "人物作为环境中的小点景，仅占画面高度约 3%–6%，以简练的衣色、发髻和姿态表现动作，不刻画五官。"
            "避免写实摄影、塑料感 3D、硬描边、过度锐化、强烈规则的阴影、厚重纸纹、过度饱和、人物特写和现代建筑。无文字、题款、印章、水印、边框或拼图。"
        ),
        "master_video_prompt": (
            "以所附图片作为首帧和唯一场景参考，生成约 6 秒、16:9 横版的连续镜头。全程锁定全景机位，不推拉、不摇移、不切镜。"
            "保留原图的手绘淡彩、雾光、构图和比例。人物始终是远处的小点景，不放大、不补五官。动作幅度小，先后错开，符合风向和重力。"
            "建筑、岸线和固定器物保持稳定，保留原有角色与物件，不增加路人，不让人物滑步、肢体变形、树干扭动或水面闪烁。"
            "不要在镜头内换季、换画风或自行转场。最后半秒让主要动作放缓，保留环境微动。无字幕、水印、旁白或配乐。"
        ),
        "shots": [
            {"no": 1, "title": "临水赠果", "img": "正对初夏的河岸。下缘只留一窄带青瓷色水面。左侧木窗垂着竹帘，枇杷树伸出檐角，深浅玉绿叶间藏着蜜黄色果子。石阶上一位青衣女子俯身，把一颗枇杷递给穿朱红短衣的小童。台阶旁系着带竹篮的小木舟。月洞门右侧是一整段粉白墙，落着一抹浅淡树影。右端两层木楼，窗边竹匾。墙后露出粉花树和几层瓦顶，左上角只有一小枝粉花，空中有燕子。", "vid": "开头约 1 秒，枇杷叶轻颤，墙上树影缓缓移动。第 1–4 秒，青衣女子把果子向前递一点，小童抬手接住，女子松手，果子只交接一次。最后两秒，木舟受水波轻托，在系绳范围内轻轻起伏，竹篮不滑动。燕子掠过，几片花瓣落水，散开一圈细纹。", "tip": "若果子复制或手指变形，停在快接到的位置，只留递果与抬手。"},
            {"no": 2, "title": "春雨石桥", "img": "春雨初落，左上角虬枝上簇簇胭脂粉桃花。左侧一座浅灰色单拱石桥，桥上蓝衫人撑一柄橙红色油纸伞，桥洞下蓑衣船夫与小篷船。右边一树嫩黄新柳拂过长白墙，尽头一间茶铺，檐下老人坐着。墙后是细竹、茶楼、层层山墙和远处雾中小塔。水面占底部约五分之一，细雨和水纹只用极淡的笔触，桃花、新柳和小伞是色彩重点。", "vid": "细雨在水面落出大小不一的涟漪。撑伞人从桥上向右缓步走两小步，伞柄跟手，伞面只轻轻起伏。船夫缓缓收一次篙，船沿原船头方向滑行不到四分之一船长，始终在桥洞下，船尾留细纹。右边柳梢轻摆，雨势在最后一秒略缓，天光微亮。", "tip": "若桥栏随人物变形，先减小人物移动幅度。"},
            {"no": 3, "title": "紫藤花市", "img": "暮春，青石横街从画面底部经过。上方古藤横斜，浅紫、青紫的花串和嫩叶自然垂落。左侧二层竹编铺，半卷竹帘，檐下老匠人坐着编竹器。偏左一条窄巷通向远山与淡青村舍。右侧大片素墙前放两筐浓粉芍药，藕褐衣卖花婆婆与鹅黄裙姑娘相对挑花，脚边卧一只橘猫。暖赭布帘与紫藤冷暖相衬。画面不出现河、船、桥。", "vid": "先让上方藤花从左向右轻摆，各串稍微错开。卖花婆婆指向一束粉芍药，姑娘微微俯身，靠近花篮看一眼。竹匠手腕小幅动一下，猫仍卧着，只动一下尾尖。最后一秒，花影在墙上缓慢滑过，几片小花瓣飘向画面下方。", "tip": "街上三人只留一个主动作，避免画面杂乱。"},
            {"no": 4, "title": "荷塘采莲", "img": "盛夏，一池青碧水占画面约三分之一。左岸白墙长廊、两扇六角漏窗与木水榭，合欢树一层轻粉。右岸柳树、石埠和临水人家。远处粉墙散落在水汽里。画面偏右一叶细舟，船头浅赭衣女子俯身采莲，船尾青衣女子戴笠撑篙。前方两侧是没骨石绿荷叶和零星胭脂粉荷，湖心空出一条水路。两只白鹭飞过。", "vid": "船尾女子轻撑一次长篙，木舟在 6 秒里向左移约三分之一船长，身体随船平稳移动。船头女子俯身探向靠船的莲叶。船头轻轻拨开水面，身后出现浅浅的尾纹。荷叶有先后地起伏，廊柱倒影微微散开，白鹭轻振翅膀。最后水波慢慢平下来。", "tip": "用明确物理参照物（6秒移1/3船长）锁死船速。"},
            {"no": 5, "title": "银杏晒场", "img": "秋日傍晚，横向石板晒场，左侧高大的金黄银杏如一团金色云烟。两架竹竿搭着靛青和月白染布，蓝头巾染工正在理布。中间长长的白墙只留一片软树影，墙前两个穿土黄、朱红衣的孩子追着一个小铁环。右边木染坊门前有陶缸、竹篓与挑担人。墙后橙红乌桕、深绿树冠、层叠屋脊与炊烟，远山雾蓝，天边一点淡杏色夕照。", "vid": "微风从左向右吹，染布上缘固定在竹竿，布角轻轻鼓起再落下，染工抬手抚平布边。两个小孩朝右追着同一个铁环跑两三步，铁环贴地向右滚动，保持圆形。挑担人只走一小步。末尾少量金叶打着转落到石板上，墙影轻移。", "tip": "孩子穿白墙节奏可稍快，银杏与染布保持克制微动。"},
            {"no": 6, "title": "雪巷鱼灯", "img": "雪落江南，冬日蓝灰暮色。左上枯枝覆雪，枝头几枚小红柿。下方是横向雪巷，左端热汤铺木窗透出杏黄灯火和一缕蒸汽，门口老人提灯等候。中间积雪粉墙上一道淡树影，墙后是层层覆雪屋脊，右侧石阶小巷通向远楼。三个小孩拎鱼灯、兔灯缓步回家。银蓝雪地中只有几团朱橙暖光，远村沉入雾里。", "vid": "细雪缓缓斜落，远处雪点更小更慢。三个孩子向左边的老人走两三步，鱼灯和兔灯随手臂轻摆，灯形保持不变，雪地上有微弱暖光。老人稍稍欠身，汤铺白气从锅边袅袅上升。最后约 1 秒人慢下来，灯还轻晃，雪继续落，画面保持明亮，不自动淡黑。", "tip": "末尾保持暖灯亮度，禁止自动淡黑，检查鱼灯勿被截断在半空。"},
        ],
    },
    "song_poetry": {
        "name": "宋画工笔矿物青绿（《诗词里的人间》）",
        "shot_duration_sec": 8,
        "master_image_prompt": (
            "16:9 横版，单幅画面。宋画工笔与东方诗意手绘动画融合，细线勾勒屋檐、枝叶和衣褶，透明水彩薄染天光与水，矿物青绿打底，"
            "亮部透出绢本底色，局部融入古典油画的明暗层次和细腻光影。横卷式大远景，讲究虚实关系与空间留白，远山一层比一层轻，"
            "近处保留清润的实色，边缘柔和，空气中有自然的水汽和薄雾，色彩丰富但克制。人物只作小点景，不刻画五官。"
            "避免写实摄影、塑料感、过度锐化、现代物件。无文字、印章、水印，不拼图。"
        ),
        "master_video_prompt": (
            "用所附原图作首帧，16:9 横版，8 秒，24 fps。保留原图的绘画笔触、光色、构图和人物比例。"
            "固定远景，不推近、不切镜，不新增人物或物件。环境和人物具有自然微动态，动作舒缓，符合真实物理规律。"
            "建筑与山体保持稳定，保留画面的诗意和宁静感。无字幕、水印、旁白和配乐。"
        ),
        "shots": [
            {"no": 1, "title": "三峡清晨", "poem": "朝辞白帝彩云间，千里江陵一日还。", "safe_zone": "中间偏右的亮雾里，避开山脊", "img": "从高崖俯瞰，左上角苍松掩着古城和瞭望楼。粉紫色云海漫过山腰，长江接住朝阳，像一条细金带绕过几重峡谷。江中一叶小舟，白衣诗人和船夫小如墨点。", "vid": "开头薄云从半山慢慢散开，船顺着金色水道走过一个小弯，尾波细得几乎看不见。末尾留一点水光，山体和城楼纹丝不动。"},
            {"no": 2, "title": "桑阴学种瓜", "poem": "童孙未解供耕织，也傍桑阴学种瓜。", "safe_zone": "左上方树荫下，给右侧孩子留位", "img": "初夏江南，隔着竹篱平看小院。右上方桑树伸过半幅，碎光落在一畦湿土上。近处几朵黄瓜花，树下两个孩子，一个拿小锄，一个捧水瓢，屋后是淡青田野。", "vid": "树梢动了几下，地上的光斑跟着挪动。一个孩子轻轻刨一下土，另一个随后把瓢里的水倒进坑里，动作错开，水只落在脚边。"},
            {"no": 3, "title": "溪头剥莲蓬", "poem": "最喜小儿亡赖，溪头卧剥莲蓬。", "safe_zone": "左下方的静水，别盖住岸边的人", "img": "平视对岸，青瓷色溪水占下半幅。右岸茅屋旁两位老人闲聊，少年低头编竹笼，最小的孩子趴在草坡上剥莲蓬。左上三只白鹭飞过远山，左下留一大片静水，乳白天光下远山淡去。", "vid": "孩子低头掰开莲蓬，少年手里的竹篾轻弯。稍后三只白鹭从山前飞过，水面漾起细纹。老人只微微侧头，远山保持静止。"},
            {"no": 4, "title": "秋收闲饮", "poem": "开轩面场圃，把酒话桑麻。", "safe_zone": "右上方天空，跟左侧茅屋错开", "img": "左侧茅檐下两位文人相对而坐，桌上小酒壶。院中两只大圆竹匾晒谷，鸡鹅散在旁边。右边铺开一整片金稻，淡蓝灰的山压低。草木加少量印象派油画的哑光碎笔，阳光偏杏金。", "vid": "一人缓缓斟酒，另一人抬手指向田野。风从右向左带过一小片稻浪，鸡低头啄两下谷子，酒桌和器皿位置固定。"},
            {"no": 5, "title": "松间明月", "poem": "明月松间照，清泉石上流。", "safe_zone": "右上方暗竹林，用浅色字", "img": "左上古松枝间露出一轮明月。银白月光沿青石小瀑落到溪中，白衣诗人停在石上。右边竹林深处有两位结伴归来的女子，深松绿里只点一点赭红。", "vid": "溪水顺石阶落下，碎月光随水向下游移动。竹叶轻晃，两位女子一前一后沿小路走两步。诗人留在原地，月亮不移动。"},
            {"no": 6, "title": "篱下寻蟋蟀", "poem": "知有儿童挑促织，夜深篱落一灯明。", "safe_zone": "画面中部偏上，别压住右下角纸灯", "img": "秋夜，竹篱斜穿画面。左上几片金黄梧桐叶，远处是烟紫和靛蓝的屋瓦。右下两个孩子蹲在草里，竹骨小纸灯是唯一暖光，只照亮手边几根草和半截衣袖。", "vid": "一个孩子轻拨草叶，另一个提灯往前探一点，琥珀色光斑跟着落到草根。两人停下来听，最后一秒只剩草尖在动，不出现发光虫群。"},
        ],
    },
}


def cmd_styles(_: argparse.Namespace) -> dict[str, Any]:
    summary = {}
    for k, v in STYLES.items():
        summary[k] = {
            "name": v["name"],
            "shot_duration_sec": v["shot_duration_sec"],
            "shots": [{"no": s["no"], "title": s["title"], "poem": s.get("poem", "")} for s in v["shots"]],
        }
    return {"styles": summary}


def cmd_compose(args: argparse.Namespace) -> dict[str, Any]:
    st = STYLES[args.style]
    if args.custom_scene:
        img_prompt = f"{st['master_image_prompt']}\n\n【分镜画面】{args.custom_scene}"
        vid_prompt = f"{st['master_video_prompt']}\n\n【分镜动态】{args.custom_motion or '画面主体只保留 1 个克制主动作，风向与水波符合自然重力，最后 0.5 秒放缓。'}"
        return {"style": st["name"], "mode": "custom", "image_prompt": img_prompt, "video_prompt": vid_prompt}
    shot_no = args.shot or 1
    matches = [s for s in st["shots"] if s["no"] == shot_no]
    if not matches:
        raise ValueError(f"Shot {shot_no} not found (choose 1..6)")
    s = matches[0]
    return {
        "style": st["name"],
        "shot": s["no"],
        "title": s["title"],
        "poem": s.get("poem", ""),
        "safe_zone": s.get("safe_zone", ""),
        "tip": s.get("tip", ""),
        "image_prompt": f"{st['master_image_prompt']}\n\n{s['img']}",
        "video_prompt": f"{st['master_video_prompt']}\n\n{s['vid']}",
    }


def cmd_dual_edit(args: argparse.Namespace) -> dict[str, Any]:
    prompt = (
        f"第一张是要修改的画面，保留它的{args.keep}。"
        f"第二张只参考{args.borrow}。请把第一张重绘成第二张的画风。"
        "简化近处瓦片与水面反光，白墙留空，树冠用松软色块点染，远屋淡进雾里。保留第一张原有的局部亮色。"
        f"不要把第二张的{args.forbid}画进来。只输出一张独立 16:9 横图，无文字水印。"
    )
    return {"mode": "dual-image-style-transfer", "prompt": prompt}


def cmd_timeline(args: argparse.Namespace) -> dict[str, Any]:
    raw_total = args.shots * args.shot_sec
    seams = max(0, args.shots - 1)
    dissolve_sec = round(args.dissolve_frames / args.fps, 3)
    dissolve_seams = args.dissolve_seams if args.dissolve_seams is not None else seams
    lost_sec = round(dissolve_seams * dissolve_sec, 2)
    final_sec = round(raw_total - lost_sec, 2)
    marks = [round(i * args.shot_sec, 2) for i in range(args.shots)]
    return {
        "fps": args.fps,
        "shots": args.shots,
        "shot_sec": args.shot_sec,
        "raw_total_sec": raw_total,
        "dissolve_frames": args.dissolve_frames,
        "dissolve_sec_per_seam": dissolve_sec,
        "dissolve_seams": dissolve_seams,
        "duration_lost_to_overlaps_sec": lost_sec,
        "final_export_sec": final_sec,
        "hard_cut_timestamps_sec": marks,
        "editing_checklist": [
            "1. 先按原始时长顺序排主轨，不套转场",
            "2. 静音看一遍，核对前后镜头视觉落点（如粉芍药->粉荷花）",
            "3. 秋冬交界叠放 50% 透明度对齐墙脚/树干，24fps 建议 8 帧短叠化",
            "4. 环境音先于画面半拍进（雨声/水声/布料声），雪夜收轻",
            "5. 导出前查三处：第一帧无字、接缝不闪、尾帧鱼灯不被截在半空",
        ],
    }


def cmd_poetry_layout(args: argparse.Namespace) -> dict[str, Any]:
    clauses = [c.strip() for c in args.poem.replace("。", "，").split("，") if c.strip()]
    return {
        "poem": args.poem,
        "reading_order": "两列竖排，从右往左读（先出干净无字成片，剪辑后期叠字）",
        "columns_right_to_left": clauses,
        "recommended_safe_zone": args.safe_zone,
        "rules": [
            "字跟着每镜的留白位置走，绝不每镜钉死在同一个坐标",
            "亮雾/浅水面区用墨青深色字；暗竹林/深暮色区用浅米白字",
            "绝不压住山脊线、人物主动作或暖色纸灯焦点",
        ],
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Chinese Aesthetics AI Video Craft CLI")
    sub = p.add_subparsers(dest="command", required=True)

    s_st = sub.add_parser("styles", help="List available Chinese aesthetics styles and shots")
    s_st.add_argument("--json", action="store_true")

    s_cp = sub.add_parser("compose", help="Assemble full Image + Video prompts")
    s_cp.add_argument("--style", choices=list(STYLES.keys()), required=True)
    s_cp.add_argument("--shot", type=int)
    s_cp.add_argument("--custom-scene", default="")
    s_cp.add_argument("--custom-motion", default="")
    s_cp.add_argument("--json", action="store_true")

    s_de = sub.add_parser("dual-edit", help="Generate Dual-Image style transfer prompt")
    s_de.add_argument("--keep", default="视距、构图、人物位置和生活动作")
    s_de.add_argument("--borrow", default="雾光、手绘笔触、人物大小和色彩层次")
    s_de.add_argument("--forbid", default="建筑、道具和人物")
    s_de.add_argument("--json", action="store_true")

    s_tl = sub.add_parser("timeline", help="Calculate 24fps edit timeline & dissolve overlap")
    s_tl.add_argument("--shots", type=int, default=6)
    s_tl.add_argument("--shot-sec", type=float, default=6.0)
    s_tl.add_argument("--dissolve-frames", type=int, default=8)
    s_tl.add_argument("--dissolve-seams", type=int)
    s_tl.add_argument("--fps", type=int, default=24)
    s_tl.add_argument("--json", action="store_true")

    s_pl = sub.add_parser("poetry-layout", help="Generate vertical calligraphy overlay guide")
    s_pl.add_argument("--poem", required=True)
    s_pl.add_argument("--safe-zone", default="画面留白处（避开山脊与主体）")
    s_pl.add_argument("--json", action="store_true")
    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    res = {
        "styles": cmd_styles,
        "compose": cmd_compose,
        "dual-edit": cmd_dual_edit,
        "timeline": cmd_timeline,
        "poetry-layout": cmd_poetry_layout,
    }[args.command](args)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
