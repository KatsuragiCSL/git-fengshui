"""Tests for git-fengshui (English & Chinese locales + real SHA-1 lucky hash mining)."""

from __future__ import annotations

import io
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import date
from pathlib import Path

from git_fengshui.almanac import read_almanac
from git_fengshui.cli import main as cli_main
from git_fengshui.elements import Element, analyze_elements
from git_fengshui.git_ops import get_head_hash
from git_fengshui.hash_oracle import FortuneLevel, read_hash


class GitFengShuiTests(unittest.TestCase):
    def test_elements_detects_fire_excess_en_and_zh(self) -> None:
        files = [f"src/app_{i}.ts" for i in range(8)] + ["README.md"]
        report_en = analyze_elements(files, lang="en")
        report_zh = analyze_elements(files, lang="zh")

        self.assertEqual(report_en.dominant, Element.FIRE)
        self.assertIn(Element.WATER, report_en.missing)
        self.assertTrue(any("Excess Fire Qi" in a and "water_ward.py" in a for a in report_en.advice))
        self.assertTrue(any("火氣過盛" in a and "water_ward.py" in a for a in report_zh.advice))

    def test_elements_balanced_gets_perfect_score(self) -> None:
        files = ["main.rs", "style.css", "script.py", "app.ts", "schema.sql"]
        report = analyze_elements(files, lang="en")
        self.assertEqual(report.missing, ())
        self.assertEqual(report.score, 100)

    def test_hash_oracle_cursed_vs_blessed(self) -> None:
        cursed = read_hash("444dead0123456789abcdef0123456789abcdef0", lang="en")
        self.assertEqual(cursed.fortune, FortuneLevel.CURSED)
        self.assertIn("Cursed", cursed.fortune.label("en"))
        self.assertIn("大凶", cursed.fortune.label("zh"))

        blessed = read_hash("88881689abcdef0123456789abcdef0123456789", lang="en")
        self.assertEqual(blessed.fortune, FortuneLevel.GREAT_FORTUNE)

    def test_almanac_friday_warning_both_locales(self) -> None:
        # 2026-12-04 is a Friday
        en = read_almanac(date(2026, 12, 4), lang="en")
        zh = read_almanac(date(2026, 12, 4), lang="zh")
        self.assertIn("Friday", en.friday_warning or "")
        self.assertIn("星期五", zh.friday_warning or "")

    def test_cli_lang_flag_before_or_after_subcommand(self) -> None:
        buf1 = io.StringIO()
        with redirect_stdout(buf1):
            rc1 = cli_main(["--lang", "zh", "almanac", "--date", "2026-12-04", "--no-color"])
        self.assertEqual(rc1, 0)
        self.assertIn("壬子日", buf1.getvalue())
        self.assertNotIn("\033[", buf1.getvalue())

        buf2 = io.StringIO()
        with redirect_stdout(buf2):
            rc2 = cli_main(["almanac", "--date", "2026-12-04", "--lang", "en", "--color"])
        self.assertEqual(rc2, 0)
        self.assertIn("Ren (Yang Water)", buf2.getvalue())
        self.assertIn("\033[", buf2.getvalue())

    def test_markdown_never_emits_ansi_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", str(repo)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "a@b.dev"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "A"], check=True)
            (repo / "app.ts").write_text("export const x = 1;\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-m", "init"], check=True, capture_output=True)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli_main(["audit", "--repo", str(repo), "--markdown", "--color"])
            self.assertEqual(rc, 0)
            self.assertNotIn("\033[", buf.getvalue())
            self.assertIn("## git-fengshui PR Auspiciousness Report", buf.getvalue())

    def test_real_git_repo_bless_mines_888_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", str(repo)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "master@fengshui.dev"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Master"], check=True)
            (repo / "index.ts").write_text("console.log('hi');\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-m", "Initial commit"], check=True, capture_output=True)

            rc = cli_main(["bless", "--repo", str(repo), "--prefix", "888", "--lang", "en"])
            self.assertEqual(rc, 0)

            new_head = get_head_hash(repo)
            self.assertTrue(new_head.startswith("888"), f"Expected 888 prefix, got {new_head}")
            self.assertNotIn("4", new_head[:8])

            fsck = subprocess.run(
                ["git", "-C", str(repo), "fsck", "--full"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(fsck.returncode, 0, fsck.stderr)


if __name__ == "__main__":
    unittest.main()
