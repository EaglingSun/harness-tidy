"""README 설명이 배포본과 같은 버전을 가리키는지 — VERSION 을 올리면 README 설명 절도 같이 고친다.

실행: python -m unittest discover -s tests
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def readme_section(title_prefix):
    """README 에서 `## {title_prefix}` 로 시작하는 절의 본문 줄."""
    lines, inside = [], False
    for line in read("README.md").splitlines():
        if line.startswith("## "):
            inside = line.startswith(f"## {title_prefix}")
            continue
        if inside:
            lines.append(line)
    return lines


class ReadmeMatchesRelease(unittest.TestCase):
    def test_explainer_version_is_current_version(self):
        version = read("VERSION").strip()
        m = re.search(r"설명 기준 버전: (\d+\.\d+\.\d+)", "\n".join(readme_section("0. harness-tidy 란")))
        self.assertIsNotNone(m, "README 「0. harness-tidy 란」 절에 「설명 기준 버전: X.Y.Z」 줄이 없다")
        self.assertEqual(
            m.group(1), version,
            f"VERSION 이 {version} 인데 README 설명은 {m.group(1)} 기준이다 — "
            "「0. harness-tidy 란」 절(하는 일 · 흐름 · 이 버전에서 바뀐 것)을 이 버전에 맞게 고치고 기준 버전 줄을 바꾼다",
        )

    def test_usage_table_lists_every_mode(self):
        modes = set(re.findall(r"^## Mode: ([\w-]+)", read("modes.md"), re.M))
        rows = [l for l in readme_section("4. 사용") if l.startswith("|") and not l.startswith("|---")]
        listed = {cells[2].strip() for cells in (r.split("|") for r in rows[1:]) if len(cells) > 2}
        self.assertEqual(listed, modes, "README 「4. 사용」 표의 모드가 modes.md 의 Mode 절과 다르다")

    def test_rule_range_is_last_rule_id(self):
        last = max(int(n) for n in re.findall(r"^- HT-(\d+)", read("SKILL.md"), re.M))
        m = re.search(r"규칙 HT-01~(\d+)", read("README.md"))
        self.assertIsNotNone(m, "README 「파일」 절에 「규칙 HT-01~NN」 이 없다")
        self.assertEqual(int(m.group(1)), last, f"SKILL.md 규칙은 HT-{last:02d} 까지인데 README 는 HT-{m.group(1)} 까지라고 적었다")


if __name__ == "__main__":
    unittest.main()
