from __future__ import annotations

import contextlib
import io
import json
import re
import tempfile
import unittest
from pathlib import Path

from scripts import check_figure_manifest, check_style, check_terms
from scripts._textutil import extract_result_numbers, mask_for_scan


ROOT = Path(__file__).resolve().parents[1]


LEDGER = """concept_id,en_term,zh_term,abbr,avoid_en,avoid_zh,scope
backbone,backbone,主干网络,,,骨干网络,feature extractor
feature_pyramid_network,feature pyramid network,特征金字塔网络,FPN,,,multi-scale features
mean_iou,mean intersection over union,平均交并比,mIoU,,,segmentation metric
"""


class TempDirCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def write(self, name, content):
        path = self.tmp / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path


class TextUtilTests(unittest.TestCase):
    def test_mask_keeps_lines_and_hides_code_urls_tex_commands(self):
        text = (
            "before\n"
            "```\nnovel significantly\n```\n"
            "\\cite{novel} and https://example.com/novel now\n"
        )
        masked = mask_for_scan(text, ".tex")
        self.assertEqual(masked.count("\n"), text.count("\n"))
        self.assertNotIn("novel", masked)
        self.assertIn("now", masked)

    def test_extract_result_numbers(self):
        counts = extract_result_numbers(
            "Accuracy is 62.13% vs 62.1%, noise 12.5 dB, 63％ on the second set, 3 seeds, Table 2."
        )
        self.assertEqual(counts["62.13%"], 1)
        self.assertEqual(counts["62.1%"], 1)
        self.assertEqual(counts["12.5db"], 1)
        self.assertEqual(counts["63%"], 1)
        self.assertNotIn("2", counts)

    def test_extract_result_numbers_preserves_sign(self):
        counts = extract_result_numbers("delta is +2.1% in one run and -2.1% in another.")
        self.assertEqual(counts["+2.1%"], 1)
        self.assertEqual(counts["-2.1%"], 1)
        self.assertNotIn("2.1%", counts)


class StyleTests(TempDirCase):
    def test_detects_hype_and_allows_tested_significance(self):
        text = (
            "Our method significantly improves accuracy.\n"
            "The improvement is statistically significant (paired t-test, p = 0.02).\n"
            "我们显著提升了精度。\n"
            "该差异具有统计显著性（p = 0.02）。\n"
        )
        findings = check_style.scan_text(text, ".md")
        matched = [item["matched"] for item in findings]
        self.assertIn("significantly", matched)
        self.assertIn("显著提升", matched)
        self.assertEqual(matched.count("significantly"), 1)

    def test_novel_view_synthesis_is_not_hype(self):
        clean = "We evaluate novel view synthesis on held-out scenes."
        self.assertEqual(check_style.scan_text(clean, ".md"), [])
        hype = "We propose a novel framework for the task."
        self.assertTrue(
            any(
                "novel framework" in item["matched"].lower()
                for item in check_style.scan_text(hype, ".md")
            )
        )

    def test_p_value_does_not_excuse_a_distant_second_claim(self):
        text = (
            "Our method significantly improves A under a long benchmark with many controlled settings. "
            + ("Context sentence. " * 20)
            + "Our method significantly improves B (p = 0.02)."
        )
        findings = check_style.scan_text(text, ".md")
        self.assertEqual(sum(1 for item in findings if item["matched"] == "significantly"), 1)

    def test_p_value_does_not_excuse_adjacent_sentence(self):
        text = "We significantly improve A. We also significantly improve B (p = 0.02)."
        findings = check_style.scan_text(text, ".md")
        self.assertEqual(sum(1 for item in findings if item["matched"] == "significantly"), 1)
        # The Chinese period and semicolon are boundaries too.
        zh = "我们显著提升了 A。我们还显著提升了 B（p = 0.02）。"
        zh_findings = check_style.scan_text(zh, ".md")
        self.assertEqual(sum(1 for item in zh_findings if "显著提升" in item["matched"]), 1)

    def test_ignores_code_and_clean_sentence(self):
        clean = "Table 2 reports 62.1% on the held-out split under the shared protocol."
        self.assertEqual(check_style.scan_text(clean, ".md"), [])
        fenced = "```\nnovel framework significantly improves\n```\n"
        self.assertEqual(check_style.scan_text(fenced, ".md"), [])

    def test_chinese_hype(self):
        findings = check_style.scan_text(
            "大量实验表明该方法具有很好的鲁棒性，取得了优异性能。", ".md"
        )
        messages = " ".join(item["message"] for item in findings)
        self.assertIn("哪项实验", messages)
        self.assertIn("哪种扰动", messages)

    def test_cli_exit_policy(self):
        path = self.write("bad.md", "Our novel method significantly improves accuracy.\n")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(check_style.main([str(path)]), 0)
            self.assertEqual(check_style.main([str(path), "--fail-on-findings"]), 1)
            self.assertEqual(check_style.main([str(path), "--strict"]), 1)


class TermTests(TempDirCase):
    def ledger(self):
        return self.write("ledger.csv", LEDGER)

    def test_variant_detection(self):
        path = self.write("draft.md", "主干网络和骨干网络混用。\n")
        rules, errors = check_terms.load_ledger(self.ledger())
        self.assertEqual(errors, [])
        warnings, count = check_terms.scan_files(rules, [path])
        self.assertEqual(count, 1)
        self.assertEqual(warnings[0][3], "term-variant")
        self.assertIn("骨干网络", warnings[0][4])
        self.assertIn("主干网络", warnings[0][4])

    def test_preferred_only_is_clean(self):
        path = self.write("draft.md", "所提方法使用主干网络提取特征。\n")
        rules, _ = check_terms.load_ledger(self.ledger())
        warnings, _ = check_terms.scan_files(rules, [path])
        self.assertEqual(warnings, [])

    def test_abbreviation_before_definition(self):
        good = self.write("good.md", "We use a feature pyramid network (FPN) here.\n")
        bad = self.write("bad.md", "We use FPN here.\n")
        rules, _ = check_terms.load_ledger(self.ledger())
        good_warnings, _ = check_terms.scan_files(rules, [good])
        self.assertEqual(good_warnings, [])
        bad_warnings, _ = check_terms.scan_files(rules, [bad])
        self.assertTrue(any(item[3] == "abbrev-first-use" for item in bad_warnings))

    def test_abstract_definition_does_not_cover_main_text(self):
        path = self.write(
            "paper.md",
            "# Abstract\nWe use a feature pyramid network (FPN) here.\n"
            "# 1 Introduction\nWe use FPN again here.\n",
        )
        rules, _ = check_terms.load_ledger(self.ledger())
        warnings, _ = check_terms.scan_files(rules, [path])
        self.assertEqual(len(warnings), 1)
        self.assertEqual(warnings[0][3], "abbrev-first-use")
        self.assertIn("main text", warnings[0][4])

    def test_pair_number_drift(self):
        en = self.write("en.md", "Accuracy is 62.1% on dataset X.\n")
        zh = self.write("zh.md", "在数据集 X 上准确率为 62.2%。\n")
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            code = check_terms.main(
                ["--ledger", str(self.ledger()), "--pair", str(en), str(zh)]
            )
        self.assertEqual(code, 0)
        output = stream.getvalue()
        self.assertIn("only in EN: 62.1%", output)
        self.assertIn("only in ZH: 62.2%", output)

    def test_pair_number_sign_drift(self):
        en = self.write("en.md", "The gain is +2.1% under the shared protocol.\n")
        zh = self.write("zh.md", "在相同协议下增益为 -2.1%。\n")
        stream = io.StringIO()
        with contextlib.redirect_stdout(stream):
            check_terms.main(["--ledger", str(self.ledger()), "--pair", str(en), str(zh)])
        output = stream.getvalue()
        self.assertIn("only in EN: +2.1%", output)
        self.assertIn("only in ZH: -2.1%", output)

    def test_ledger_rejects_duplicate_and_ambiguous_avoid(self):
        bad = self.write(
            "bad.csv",
            "concept_id,en_term,zh_term,abbr,avoid_en,avoid_zh,scope\n"
            "x,foo,主词,,,主词,scope\n"
            "x,foo,主词,,,,again\n",
        )
        _, errors = check_terms.load_ledger(bad)
        self.assertTrue(any("duplicate concept_id" in error for error in errors))
        self.assertTrue(any("avoid_zh" in error for error in errors))

    def test_shipped_ledger_is_valid(self):
        rules, errors = check_terms.load_ledger(ROOT / "assets" / "terminology-ledger.csv")
        self.assertEqual(errors, [])
        self.assertGreaterEqual(len(rules), 60)


class ManifestTests(TempDirCase):
    def make_payload(self):
        return {
            "figures": [
                {
                    "id": "fig1",
                    "kind": "results",
                    "claim": "Method A improves the metric under the shared protocol.",
                    "source": "figures/fig1.yaml",
                    "data": "results/main.csv",
                    "outputs": ["figures/fig1.pdf"],
                    "caption": {
                        "en": "Figure 1. Metric under the shared protocol; error bars show standard deviation over three runs.",
                        "zh": "图 1 相同协议下的指标；误差棒为三次运行的标准差。",
                    },
                    "statistics": {
                        "center": "mean",
                        "spread": "std",
                        "n_seeds": 3,
                        "test": None,
                    },
                    "terms": ["backbone"],
                }
            ]
        }

    def make_files(self):
        for name in ["figures/fig1.yaml", "results/main.csv", "figures/fig1.pdf"]:
            self.write(name, "x")

    def test_complete_bilingual_manifest(self):
        self.make_files()
        errors, warnings = check_figure_manifest.validate(
            self.make_payload(),
            base=self.tmp,
            languages="bilingual",
            check_files=True,
            concept_ids={"backbone"},
        )
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_structural_errors_and_number_warning(self):
        self.make_files()
        payload = self.make_payload()
        figure = payload["figures"][0]
        figure["id"] = "fig2"
        figure["caption"]["zh"] = "图 2 相同协议下的指标；准确率为 62.1%。"
        errors, warnings = check_figure_manifest.validate(
            payload,
            base=self.tmp,
            languages="bilingual",
            check_files=True,
            concept_ids={"backbone"},
        )
        self.assertEqual(errors, [])
        self.assertTrue(any("caption.en says figure 1" in warning for warning in warnings))
        self.assertTrue(any("caption result-like numbers differ" in warning for warning in warnings))

        payload = self.make_payload()
        payload["figures"][0]["caption"].pop("zh")
        payload["figures"][0]["kind"] = "chart"
        payload["figures"][0]["terms"].append("unknown_concept")
        errors, _ = check_figure_manifest.validate(
            payload,
            base=self.tmp,
            languages="bilingual",
            check_files=False,
            concept_ids={"backbone"},
        )
        self.assertTrue(any("kind must be" in error for error in errors))
        self.assertTrue(any("missing caption.zh" in error for error in errors))
        self.assertTrue(any("not in ledger" in error for error in errors))

    def test_missing_file_and_duplicate_id(self):
        payload = self.make_payload()
        payload["figures"].append(dict(payload["figures"][0]))
        errors, _ = check_figure_manifest.validate(
            payload,
            base=self.tmp,
            languages="bilingual",
            check_files=True,
            concept_ids=None,
        )
        self.assertTrue(any("duplicate id" in error for error in errors))
        self.assertTrue(any("not found" in error for error in errors))

    def test_missing_statistics_is_warned(self):
        self.make_files()
        payload = self.make_payload()
        payload["figures"][0].pop("statistics")
        _, warnings = check_figure_manifest.validate(
            payload,
            base=self.tmp,
            languages="bilingual",
            check_files=False,
            concept_ids=None,
        )
        self.assertTrue(any("statistics block" in warning for warning in warnings))

    def test_null_seed_count_needs_reason(self):
        self.make_files()
        payload = self.make_payload()
        stats = payload["figures"][0]["statistics"]
        stats["n_seeds"] = None
        _, warnings = check_figure_manifest.validate(
            payload,
            base=self.tmp,
            languages="bilingual",
            check_files=False,
            concept_ids=None,
        )
        self.assertTrue(any("not_applicable_reason" in warning for warning in warnings))
        stats["not_applicable_reason"] = "Single deterministic rendering; no resampling."
        _, warnings = check_figure_manifest.validate(
            payload,
            base=self.tmp,
            languages="bilingual",
            check_files=False,
            concept_ids=None,
        )
        self.assertFalse(any("not_applicable_reason" in warning for warning in warnings))


class SkillDocumentTests(unittest.TestCase):
    def test_frontmatter_and_file_references(self):
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n", text, flags=re.DOTALL)
        self.assertIsNotNone(match)
        frontmatter = match.group(1)
        self.assertRegex(frontmatter, r"(?m)^name: cv-research-voice$")
        self.assertRegex(frontmatter, r"(?m)^version: 1\.0\.0$")
        description = re.search(r"(?m)^description: (.+)$", frontmatter).group(1)
        self.assertLessEqual(len(description), 1024)
        self.assertIn("不用于", description)
        self.assertEqual((ROOT / "VERSION").read_text(encoding="utf-8").strip(), "1.0.0")

        referenced = set(re.findall(r"`((?:references|assets|scripts)/[A-Za-z0-9._/-]+)`", text))
        for value in referenced:
            if value.endswith("/"):
                continue
            self.assertTrue((ROOT / value).exists(), value)

    def test_no_machine_absolute_paths(self):
        forbidden_user_path = "/" + "Users" + "/"
        forbidden_source_cache = "/" + "tmp/" + "cv-skill-" + "sources"
        for path in ROOT.rglob("*"):
            if path.is_file() and path.suffix.lower() in {".md", ".py", ".yaml", ".json", ".csv", ".mplstyle"}:
                text = path.read_text(encoding="utf-8")
                self.assertNotIn(forbidden_user_path, text)
                self.assertNotIn(forbidden_source_cache, text)

    def test_ledger_headers_and_count(self):
        with (ROOT / "assets" / "terminology-ledger.csv").open(encoding="utf-8") as handle:
            lines = handle.readlines()
        self.assertEqual(
            lines[0].strip(),
            "concept_id,en_term,zh_term,abbr,avoid_en,avoid_zh,scope",
        )
        self.assertGreaterEqual(len(lines) - 1, 60)

    def test_chinese_abstract_examples_have_no_figure_or_table_refs(self):
        text = (ROOT / "references" / "style-zh.md").read_text(encoding="utf-8")
        abstract_section = text.split("## 3. 结构化摘要怎样写", 1)[1].split("## 4.", 1)[0]
        self.assertNotIn("表 [n]", abstract_section)
        self.assertNotIn("图 [n]", abstract_section)


if __name__ == "__main__":
    unittest.main()
