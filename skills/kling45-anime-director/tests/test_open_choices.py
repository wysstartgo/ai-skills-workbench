"""Open-ended creative choices; exact inputs and evidence still matter."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import test_direction as directed
import test_first_draft as draft
import test_object_review as objects
from test_shot_trace import ROOT, check

MJ = ROOT / "scripts/check_mj_first_frame.py"
FRAME = "蜡染拓印，赭石与群青叠染，晨曦从瓦缝漏下，在赭衣描金匠的骨簪上切出一道亮弧 --ar 16:9 --raw --v 9"


class OpenChoices(unittest.TestCase):
    def video(self, text, *args, mode="bomb", ok=True):
        p = check(text, mode, *args, duration=3)
        self.assertEqual(p.returncode, 0 if ok else 1, p.stdout + p.stderr)
        return json.loads(p.stdout)

    def mj(self, text, *args, ok=True):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "first.txt"
            path.write_text(text, encoding="utf-8")
            p = subprocess.run([sys.executable, "-I", "-B", str(MJ), str(path), "--mj-style", "custom", *args],
                               text=True, capture_output=True)
        self.assertEqual(p.returncode, 0 if ok else 1, p.stdout + p.stderr)
        return p

    def test_style_table_removed_from_the_reading_path(self):
        text = (ROOT / "references/anime-style-fusion-matrix.md").read_text(encoding="utf-8")
        self.assertNotIn("可选的专业表达", text)
        self.assertNotIn("按输入选择其一", text)
        self.assertNotIn("|---", text.replace(" ", ""))
        self.assertIn("style-examples.md", text)

    def test_unlisted_medium_and_factual_constraint(self):
        self.mj(FRAME, "--trait", "骨簪")
        self.mj("美柔汀，旧船停在一片绒黑里，甲板泛着银灰。 --v 9")
        self.mj("剪影里负责递灯的门童，只有门缝漏出的一点赭色。 --v 9")
        self.mj(FRAME, "--trait", "玉簪", ok=False)
        self.mj(FRAME.replace("--v 9", "--v 7"), ok=False)
        self.mj(FRAME + " --cref ref", ok=False)

    def test_hybrid_work_does_not_imply_photorealism(self):
        self.mj("C4D 纸景三渲二，只有面具上有铅笔斜排线。 --v 9")
        self.video("C4D 纸景逐层收拢，墨点留在纸角。无配乐。")
        self.mj("全片改用3D写实材质。 --v 9", ok=False)
        self.video("整幅改为3D写实材质。无配乐。", ok=False)

    def pair(self, frame, text, *args, ok=True):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "first.txt"
            path.write_text(frame, encoding="utf-8")
            return self.video(text, "--first-frame", "--mj-prompt", str(path), "--mj-style", "custom", "--strict", *args, ok=ok)

    def test_strict_joint_review_discovers_a_new_term(self):
        result = self.pair(FRAME, "赭衣描金匠抬头。无配乐。")
        self.assertIn("赭衣描金匠", result["stats"]["cross_draft_shared_anchors"])
        self.assertTrue(result["stats"]["cross_draft_requires_manual_review"])
        self.pair(FRAME, "金盏被人摘走。无配乐。", ok=False)
        self.pair(FRAME, "赭衣描金匠抬头。无配乐。", "--aspect", "9:16", ok=False)

    def test_two_languages_can_use_different_words(self):
        frame = "Mezzotint, a brass clasp on the sleeve. --ar 16:9 --v 9"
        text = "黄铜搭扣从袖子上滑脱。无配乐。"
        self.pair(frame, text, "--shared-pair", "brass clasp", "黄铜搭扣")
        self.pair(frame, text, "--shared-pair", "silver clasp", "黄铜搭扣", ok=False)
        self.pair(frame, text, "--shared-pair", "brass clasp", "银扣", ok=False)
        self.pair(frame, text, "--shared-pair", "16:9", "黄铜搭扣", ok=False)
        self.video(text, "--shared-pair", "brass", "黄铜", ok=False)

    def test_new_art_terms_in_their_own_section(self):
        for term in ["蓝晒印相", "木口木刻", "珐琅釉色", "针幕动画"]:
            art = directed.BODY.replace("手绘战斗，硬影。", term + "。")
            draft.FirstDraft().probe({"画风": [term]}, art, None, flags=("--directed",))
            draft.FirstDraft().probe({"画风": [term]}, directed.BODY, None, flags=("--directed",), expect="画风")

    def test_exposure_vocabulary_is_open(self):
        for art in ("出拳每张原画曝光两格，接触瞬间改为每格换画，拳距先疏后密。",
                    "箭离弦前定住半拍，离弦后每张都比上一张多跨半个身位。"):
            directed.Direction().probe(directed.BODY.replace(directed.ART, art), "--combat")
        directed.Direction().probe(directed.BODY.replace(directed.ART, "原画节奏，时间间距。"), "--combat", fail=True)

    def test_material_can_be_a_unit_of_comparison(self):
        plan = copy.deepcopy(objects.PLAN)
        spec = plan["新登场"]["钩刀"]
        body = objects.BODY.replace(spec["比例"], "只有一片油纸那么薄")
        spec["比例"] = "只有一片油纸那么薄"
        objects.ObjectReview().probe(body, plan)

    def test_pattern_and_real_attack_are_different(self):
        decorated = objects.BODY.replace("守桥人后脚蹬阶", "衣摆绣有火焰纹样，眉心一道闪电形的旧疤。守桥人后脚蹬阶")
        objects.ObjectReview().probe(decorated)
        new_attack = decorated.replace("刀背弹起", "刀背弹起，火焰扑向桥面")
        objects.ObjectReview().probe(new_attack, expect="特效「火焰」没有独立引文")

    def test_an_evolving_effect_can_change_its_name(self):
        plan = copy.deepcopy(objects.PLAN)
        line = "沿裂缝分成两叉"
        change = "火焰沿裂缝分成两叉"
        plan["分镜"]["0-3s"]["特效/火舌"][-1] = change
        objects.ObjectReview().probe(objects.BODY.replace(line, change), plan)

    def test_sound_cue_cannot_hide_a_different_first_strike(self):
        brief = {"首拍": ["守桥人", "蹬阶"]}
        for lead in ("叮！", "咣当！", "拟声「咔哩嗡——」！"):
            draft.FirstDraft().probe(brief, objects.BODY.replace("CUT 01｜00–03s\n", "CUT 01｜00–03s\n" + lead))
        draft.FirstDraft().probe(brief, objects.BODY.replace("CUT 01｜00–03s\n", "CUT 01｜00–03s\n挥刀！"), expect="首拍")

    def test_cinematic_continuity_not_a_stock_phrase(self):
        self.video("单镜连续跟拍全程，摄影机从未中断，不剪接。无配乐。", mode="one-take")
        self.video("一路跟着人走，镜头自始至终没有离开这条街。全程无声。", mode="one-take")
        self.video("单镜连续跟拍全程。硬切至门口。无配乐。", mode="one-take", ok=False)

    def test_geography_and_heartbeat_are_not_staging_or_music(self):
        self.video("背景题签写着北方小镇。心跳 90 BPM，只有敲桌声，无配乐。")
        self.video("心跳 90 BPM，随后加入交响乐。", ok=False)
        self.video("向北跑。", ok=False)

    def test_requested_ending_is_local(self):
        self.video("两人开场宿命对峙。转身飞奔。无配乐。", "--no-ending-standoff")
        self.video("不做宿命对峙。无配乐。", "--no-ending-standoff")
        self.video("先交手。硝烟散尽两人对峙。无配乐。", "--no-ending-standoff", ok=False)
