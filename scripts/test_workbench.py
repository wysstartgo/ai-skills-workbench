"""运行：python3 -m unittest discover -s scripts -p 'test_*.py'。比图测试需要 Pillow。"""

import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import build_registry as registry


class WorkspaceTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.skill = self.root / "skills/one"
        self.skill.mkdir(parents=True)
        (self.skill / "SKILL.md").write_text("# 测试", encoding="utf-8")
        self.archive = self.root / "dist/one.zip"
        replacements = patch.multiple(
            registry, SKILLS_DIR=self.skill.parent, DIST_DIR=self.archive.parent,
            DATA_DIR=self.root / "data", README_PATH=self.root / "README.md",
        )
        replacements.start()
        self.addCleanup(replacements.stop)


class RegistryTest(WorkspaceTest):
    def test_missing_zip_count(self):
        second = self.skill.parent / "two"
        second.mkdir()
        (second / "SKILL.md").write_text("# 第二个", encoding="utf-8")
        registry.pack_skill(self.skill)
        data = registry.build_all()
        self.assertEqual(data["summary"]["total_skills"], 2)
        self.assertEqual(data["summary"]["total_zips"], 1)
        self.assertIsNone(data["skills"][1]["paths"]["zip"])
        readme = registry.README_PATH.read_text(encoding="utf-8")
        for text in ("2 个核心 Skill", "1 份可一键下载", "2 个 Skill 最新", "1 个开箱", "寻址目录（2 个）"):
            self.assertIn(text, readme)
        self.assertNotIn("dist/two.zip", readme)

    def test_pack_filters_nested_cache(self):
        for name in ("a/.DS_Store", "b/.pytest_cache/data", "b/__pycache__/c.pyc", "old.pyo", "._img"):
            path = self.skill / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"cache")
        registry.pack_skill(self.skill)
        with zipfile.ZipFile(self.archive) as archive:
            self.assertEqual(archive.namelist(), ["one/SKILL.md"])
        self.assertEqual(registry.build_all()["skills"][0]["stats"]["total_files"], 1)

    def test_rejects_dirty_package_before_indexing(self):
        registry.pack_skill(self.skill)
        with zipfile.ZipFile(self.archive, "a") as archive:
            archive.writestr("one/scripts/__pycache__/x.pyc", b"x")
        with self.assertRaisesRegex(ValueError, "--pack one"):
            registry.build_all()
        self.assertFalse(registry.README_PATH.exists())

    def test_rejects_stale_content(self):
        registry.pack_skill(self.skill)
        (self.skill / "SKILL.md").write_bytes(b"new")
        with self.assertRaisesRegex(ValueError, "与源码不一致"):
            registry.build_all()

    def test_failed_verification_keeps_old_zip(self):
        registry.pack_skill(self.skill)
        before = self.archive.read_bytes()
        (self.skill / "SKILL.md").write_bytes(b"new")
        with patch.object(registry, "verify_zip", side_effect=ValueError):
            with self.assertRaises(ValueError):
                registry.pack_skill(self.skill)
        self.assertEqual(before, self.archive.read_bytes())


class ImageTest(WorkspaceTest):
    def setUp(self):
        super().setUp()
        try:
            from PIL import Image
        except ModuleNotFoundError:
            self.skipTest("需要 Pillow")
        import compare_images
        self.compare = compare_images
        self.sample = Image.new("RGBA", (96, 96), "red")
        self.existing = self.fixture("base.png")

    def fixture(self, name, **options):
        path = self.root / name
        self.sample.save(path, **options)
        return self.compare.inspect_image(path)

    def test_distinguishes_identical_bytes_and_reencoding(self):
        self.assertEqual(self.compare.classify(self.fixture("copy.png"), [self.existing])[0], "文件相同")
        result = self.compare.classify(self.fixture("raw.png", compress_level=0), [self.existing])
        self.assertEqual(result[0], "解码像素相同")

    def test_single_pixel_or_alpha_change_never_exact(self):
        for color in ((254, 0, 0, 255), (255, 0, 0, 0)):
            self.sample.putpixel((0, 0), color)
            result = self.compare.classify(self.fixture("near.png"), [self.existing])
            self.assertEqual(result[0], "近似待复核")

    def test_different_image_and_bad_input(self):
        self.sample.paste("blue", (0, 0, 96, 96))
        other = self.fixture("blue.png")
        self.assertEqual(self.compare.classify(other, [self.existing])[0], "未命中")
        bad = self.root / "broken.jpg"
        bad.write_bytes(b"broken")
        invalid = self.compare.inspect_image(bad)
        self.assertEqual(self.compare.classify(other, [invalid])[0], "无法判定")
        self.assertEqual(self.compare.classify(invalid, [self.existing])[0], "无法判定")
