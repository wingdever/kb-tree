"""lint.py 的回归测试：在临时树里构造最小节点，验证关键规则。"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

LINT = Path(__file__).resolve().parents[1] / "scripts" / "lint.py"
FRONT = '''---
description: "demo node"
描述: "演示节点"
name: "Demo Node"
名称: "演示节点"
---

# 演示节点

## 小节

正文出现 RAG 与检索增强生成。
'''


class LintTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.demo = self.root / "trees" / "demo"
        self.target = self.demo / "target"
        self.target.mkdir(parents=True)
        (self.target / "target.md").write_text(
            FRONT.replace("演示节点", "目标节点"), encoding="utf-8"
        )
        (self.target / "links.csv").write_text("term,target\n", encoding="utf-8")
        (self.demo / "demo.md").write_text(FRONT, encoding="utf-8")
        for md in (self.demo / "demo.md", self.target / "target.md"):
            (md.parent / "references.csv").write_text(
                "name,url,note\n示例来源,https://example.com,\n", encoding="utf-8"
            )
        (self.demo / "object.json").write_text(json.dumps({
            "realm": "logical", "kind": "event", "generality": "type",
            "canonical": "演示对象", "volatility": "medium", "verify": "示例来源"
        }, ensure_ascii=False), encoding="utf-8")
        (self.demo / "questions.jsonl").write_text(
            json.dumps({"q": "演示问题是什么？", "section": "小节"}, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        self.set_links("{RAG|检索增强生成},trees/demo/target\n")

    def tearDown(self):
        self.tmp.cleanup()

    def set_links(self, body):
        (self.demo / "links.csv").write_text("term,target\n" + body, encoding="utf-8")

    def set_list(self, body, header="name,group,source,url,note"):
        (self.demo / "demo.list.csv").write_text(
            header + "\n" + body, encoding="utf-8"
        )

    def run_lint(self):
        return subprocess.run(
            [sys.executable, str(LINT), str(self.demo)],
            capture_output=True, text=True,
        )

    def assert_lint_error(self, needle):
        proc = self.run_lint()
        self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
        self.assertIn(needle, proc.stdout + proc.stderr)

    def test_valid_group_passes(self):
        proc = self.run_lint()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_group_needs_two_variants(self):
        self.set_links("{RAG},trees/demo/target\n")
        self.assert_lint_error("至少要有两个")

    def test_target_must_exist(self):
        self.set_links("RAG,trees/demo/missing\n")
        self.assert_lint_error("target 目录不存在")

    def test_term_must_appear_in_body(self):
        self.set_links("不存在词,trees/demo/target\n")
        self.assert_lint_error("term 未在正文出现")

    def test_object_enum_rejects_invalid_value(self):
        data = json.loads((self.demo / "object.json").read_text(encoding="utf-8"))
        data["realm"] = "physical"
        (self.demo / "object.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.assert_lint_error("realm")

    def test_question_section_must_match_heading(self):
        (self.demo / "questions.jsonl").write_text(
            json.dumps({"q": "演示问题是什么？", "section": "不存在的小节"}, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        self.assert_lint_error("section")

    def test_valid_list_csv_passes(self):
        self.set_list("示例教程,示例分组,示例机构,https://example.com,一条说明\n")
        proc = self.run_lint()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_valid_list_with_size_passes(self):
        self.set_list(
            "示例教程,示例分组,示例机构,https://example.com,一条说明,≈0.1 MB（网页）\n",
            header="name,group,source,url,note,size",
        )
        proc = self.run_lint()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_size_header_requires_size_column(self):
        self.set_list(
            "示例教程,示例分组,示例机构,https://example.com,一条说明\n",
            header="name,group,source,url,note,size",
        )
        self.assert_lint_error("应为 6 列")

    def test_list_url_must_be_http(self):
        self.set_list("示例教程,示例分组,示例机构,example.com,一条说明\n")
        self.assert_lint_error("url 必须以")

    def test_references_csv_required(self):
        (self.demo / "references.csv").unlink()
        self.assert_lint_error("缺 references.csv")

    def test_legacy_reference_heading_rejected(self):
        with (self.demo / "demo.md").open("a", encoding="utf-8") as f:
            f.write("\n## 参考资料\n\n- 示例来源：https://example.com\n")
        self.assert_lint_error("## 参考资料")

    def test_references_url_must_be_http(self):
        (self.demo / "references.csv").write_text(
            "name,url,note\n示例来源,example.com,\n", encoding="utf-8"
        )
        self.assert_lint_error("url 必须是")

    def test_list_name_must_be_unique(self):
        self.set_list(
            "示例教程,示例分组,示例机构,https://example.com,一条说明\n"
            "示例教程,示例分组,示例机构,https://example.org,另一条\n"
        )
        self.assert_lint_error("name 重复")

    def test_valid_lineage_passes(self):
        (self.demo / "lineage.json").write_text(json.dumps({
            "parent": "trees/demo/target", "relation": "aspect-of", "reason": "示例另立理由"
        }, ensure_ascii=False), encoding="utf-8")
        proc = self.run_lint()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

    def test_lineage_relation_enum_rejects_invalid_value(self):
        (self.demo / "lineage.json").write_text(json.dumps({
            "parent": "trees/demo/target", "relation": "custom", "reason": "示例另立理由"
        }, ensure_ascii=False), encoding="utf-8")
        self.assert_lint_error("relation 非法")

    def test_lineage_parent_must_exist(self):
        (self.demo / "lineage.json").write_text(json.dumps({
            "parent": "trees/demo/missing", "relation": "instance-of", "reason": "示例另立理由"
        }, ensure_ascii=False), encoding="utf-8")
        self.assert_lint_error("parent 目录不存在")

    def test_basic_node_phrase_not_flagged(self):
        with (self.demo / "demo.md").open("a", encoding="utf-8") as f:
            f.write("\n三类基本节点：计算、数据、传输。\n")
        proc = self.run_lint()
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
