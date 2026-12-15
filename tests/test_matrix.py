"""Round-trip the existing Canvas without depending on a client or a user's checkout."""
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from test_docs_lint import DocsLintCase, HOOK, SR, NFR, TC, valid_repo

sys.path.insert(0, str(HOOK.parent))
import docs_lint as lint

CANVAS = """// Пользовательский заголовок
const REQUIREMENTS: Requirement[] = [];
// Область представления
const TESTS: TestCase[] = [];
const OTHER = [1, 2, 3];
"""


class MatrixTests(DocsLintCase):
    def setUp(self):
        super().setUp()
        files = valid_repo()
        files[SR]["title"] = 'Доступ к "системе" ]; [ ]'
        files[TC]["title"] = "Вход"
        self.root = self.build(files)
        self.canvas = self.root / lint.MATRIX
        self.original = CANVAS.replace("\n", "\r\n").encode()
        self.canvas.write_bytes(self.original)

    def test_check_sync_check(self):
        code, result = self.lint(self.root)
        self.assertEqual(code, 1)
        for key in ("ACME-3", "ACME-4", "ACME-T-1"):
            self.assertIn(key, result)
        self.assertEqual(self.canvas.read_bytes(), self.original)
        self.assertEqual(self.lint(self.root, "docs/tests/" + TC)[0], 0)
        self.assertEqual(self.lint(self.root, "--sync")[0], 0)
        self.assertEqual(self.lint(self.root)[0], 0)
        content = self.canvas.read_bytes()
        self.assertNotIn(b"\n", content.replace(b"\r\n", b""))
        text = content.decode()
        start, end, rows = lint.matrix_block(text, "REQUIREMENTS", "Requirement")
        self.assertEqual([r["id"] for r in rows], ["ACME-3", "ACME-4"])
        self.assertEqual(rows[1]["status"], "draft")
        self.assertEqual(rows[1]["epicId"], rows[1]["storyId"])
        self.assertEqual(rows[0]["title"], 'Доступ к "системе" ]; [ ]')
        text = text[:start] + "[]" + text[end:]
        start, end, tests = lint.matrix_block(text, "TESTS", "TestCase")
        self.assertEqual(tests[0]["verifies"], ["ACME-3"])
        self.assertEqual((text[:start] + "[]" + text[end:]).encode(), self.original)
        stamp = self.canvas.stat().st_mtime_ns
        self.assertEqual(self.lint(self.root, "--sync")[0], 0)
        self.assertEqual(self.canvas.stat().st_mtime_ns, stamp)

    def test_existing_rows_and_orphans(self):
        self.assertEqual(self.lint(self.root, "--sync")[0], 0)
        text = self.canvas.read_text(encoding="utf-8")
        start, end, rows = lint.matrix_block(text, "TESTS", "TestCase")
        rows[0].update(status="draft", verifies=["ACME-4"])
        rows.append(dict(rows[0], id="ACME-T-99"))
        self.canvas.write_text(text[:start] + json.dumps(rows) + text[end:], encoding="utf-8")
        code, out = self.lint(self.root)
        self.assertEqual(code, 1)
        self.assertIn("лишний ACME-T-99", out)
        self.assertIn("status, verifies", out)
        self.assertEqual(self.lint(self.root, "--sync")[0], 0)
        self.assertEqual(self.lint(self.root)[0], 0)

    def test_unsupported_format_preserved(self):
        for text in (CANVAS * 2, CANVAS.replace("[];", "getData();"),
                     CANVAS.replace("[];", "[] as const;"),
                     CANVAS.replace("[];", '[{"id":"one","custom":true}];'),
                     CANVAS.replace("[];", '[{"id":"one"},{"id":"one"}];')):
            with self.subTest(text=text):
                self.canvas.write_bytes(text.encode())
                self.assertEqual(self.lint(self.root, "--sync")[0], 1)
                self.assertEqual(self.canvas.read_bytes(), text.encode())

    def test_no_matrix_and_no_partial_sync(self):
        self.assertEqual(self.lint(self.root, "--sync", "docs")[0], 2)
        self.assertEqual(self.canvas.read_bytes(), self.original)
        self.canvas.unlink()
        self.assertEqual(self.lint(self.root)[0], 0)
        self.assertEqual(self.lint(self.root, "--sync")[0], 1)
        self.assertFalse(self.canvas.exists())

    def test_bad_sources_and_lock(self):
        lock = self.canvas.with_suffix(".tsx.lock")
        lock.write_text("owner")
        self.assertEqual(self.lint(self.root, "--sync")[0], 1)
        self.assertEqual(lock.read_text(), "owner")
        lock.unlink()
        (self.root / "docs/requirements" / NFR).write_text("bad")
        self.assertEqual(self.lint(self.root, "--sync")[0], 1)
        self.assertEqual(self.canvas.read_bytes(), self.original)

    def test_optimistic_conflict_checks(self):
        with patch.object(lint, "ROOT", self.root.resolve(), create=True):
            for target in (self.root / "docs/tests" / TC, self.canvas):
                before = lint.matrix_inputs()
                target.write_bytes(target.read_bytes() + b"\n")
                with self.assertRaisesRegex(ValueError, "изменились"):
                    lint.write_matrix(self.canvas, self.original, b"wrong", before)
                self.assertNotEqual(self.canvas.read_bytes(), b"wrong")
                self.assertFalse(self.canvas.with_suffix(".tsx.lock").exists())
