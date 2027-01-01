"""Exercise the hierarchy of acts, timed events and performance paragraphs."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
try:
    from story_events import parse_events
finally:
    sys.path.pop(0)


class StoryEvents(unittest.TestCase):
    def parse(self, text):
        errors = []
        parsed = parse_events(text, errors)
        self.assertEqual(errors, [])
        return parsed

    def test_nested_events_keep_all_performance_paragraphs(self):
        story = """第一段｜00:00—00:06

门外有人

00:00—00:03.5｜敲门

门外响了两声。

镜头从钟摆移到那只手。

00:03.5—00:06｜迟疑
他收回手。

第二段｜00:06—00:10｜第二次
6–10s｜回应
手停在半空。
门从里面开了。"""
        acts, events, spans = self.parse(story)
        self.assertEqual(acts, [(0, 6), (6, 10)])
        self.assertEqual(events, ["门外响了两声。\n\n镜头从钟摆移到那只手。", "他收回手。", "手停在半空。\n门从里面开了。"])
        self.assertEqual(spans, [(0, 3.5), (3.5, 6), (6, 10)])

    def test_multiple_paragraphs_one_event_without_act(self):
        self.assertEqual(self.parse("0–3.5s｜来客\n推门。\n\n12mm 广角。\n\n后退。"),
                         ([], ["推门。\n\n12mm 广角。\n\n后退。"], [(0, 3.5)]))

    def test_untimed_and_coarse_variants(self):
        self.assertEqual(self.parse("人来。\n\n人走。"), ([], ["人来。", "人走。"], []))
        self.assertEqual(self.parse("第一幕｜来\n人来。\n第二幕｜去\n人走。"),
                         ([None, None], ["人来。", "人走。"], []))
        self.assertEqual(self.parse("第一幕｜0-3s｜来\n人来。\n第二幕｜3–5s｜去\n人走。"),
                         ([(0, 3), (3, 5)], ["人来。", "人走。"], []))
        self.assertEqual(self.parse("第二段｜00:15—00:30\n00:15—00:30｜夜\n点灯。"),
                         ([(15, 30)], ["点灯。"], [(15, 30)]))

    def test_boundaries_and_missing_evidence(self):
        for story in (
            "CUT 01｜00–03s\n推门。", "镜头01：抬手。", "0–6秒 切近景\n抬手。",
            "0–3s｜\n无标题。", "00:00—00:04｜有标题无内容", "0–1s｜空\n1–3s｜开门\n推开。",
            "第一段｜00:00—00:05\n只有主题", "00:00—00:60｜越界\n推门。", "3–2s｜逆行\n推门。",
            "第一幕｜3–5s｜迟\n回头。\n第二幕｜0–3s｜早\n张望。",
            "第一幕｜0–3s｜进\n0–4s｜开门\n推开。", "0-3s｜来\n进。\n2-4s｜走\n出。",
            "第一幕｜0–2s｜来\n进。\n第二幕｜去\n出。",
            "第一幕｜来\n0-2s｜进\n进。\n第二幕｜去\n出。",
        ):
            with self.subTest(story=story):
                errors = []
                parse_events(story, errors)
                self.assertTrue(errors)
