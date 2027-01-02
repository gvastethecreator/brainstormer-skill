"""The board builder: what must never break. Run: python -m unittest discover -s tests"""
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import board  # noqa: E402

HEAD = "---\ntitle: T\nproduct: P\nlang: es\n---\n"
IDEA = "# S\ntext\nGuess: g\n## I001 One\nNow you can.\nNew: n\nFails: f\nAsk: a\nFake: x; y\n"


class BoardTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def build(self, text, **demos):
        (self.folder / "ideas.md").write_text(text, encoding="utf-8")
        for name, content in demos.items():
            (self.folder / "demos").mkdir(exist_ok=True)
            (self.folder / "demos" / f"{name}.html").write_text(content, encoding="utf-8")
        checks = board.build(self.folder)[0]
        return (self.folder / "index.html").read_text(encoding="utf-8"), checks

    def test_the_example_of_the_guide_builds_without_checks(self):
        text = (ROOT / "references" / "format.md").read_text(encoding="utf-8")
        page, checks = self.build(re.search(r"````text\n(.*?)````", text, re.S)[1])
        self.assertEqual(checks, [])
        self.assertEqual(page.count('class="moment"'), 3)

    def test_text_and_sketches_cannot_become_markup(self):
        bad = "<img src=x onerror=alert(1)>"
        page, _ = self.build(HEAD + IDEA.replace("One", bad).replace("New: n", "New: " + bad) + f"```sketch\n- {bad} | {bad}\n```\n")
        self.assertNotIn("<img src=x", page)

    def test_decided_ideas_step_aside_and_keep_their_reason(self):
        page, _ = self.build(HEAD + IDEA + "Status: no, too slow\n## I002 Two\nx\nStatus: keep\n")
        self.assertLess(page.index('id="I002"'), page.index('id="I001"'))
        self.assertTrue("Too slow" in page)

    def test_a_demo_gets_its_frame_and_must_be_able_to_fail(self):
        text = HEAD + IDEA + "Demo: play\n"
        demo = "<p></p><script>stage.controls({}, () => {})</script>"
        page, checks = self.build(text, I001=demo)
        self.assertIn('src="pages/I001.html?mode=poster"', page)
        self.assertTrue(any("stage.fail" in c for c in checks))
        _, checks = self.build(text, I001=demo + "<script>stage.fail(() => {})</script>")
        self.assertEqual(checks, [])

    def test_a_look_is_a_screen_that_cannot_run_scripts(self):
        (self.folder / "looks").mkdir()
        (self.folder / "looks" / "I001.html").write_text("<style>h1{background:url(//x.y/a.png)}</style><h1>x</h1><script>1</script>", encoding="utf-8")
        page, checks = self.build(HEAD + IDEA)
        self.assertRegex(page, r'<iframe class="look"[^>]+src="looks/I001.html" sandbox="allow-same-origin"')
        self.assertEqual(len(checks), 2)

    def test_a_chain_shows_the_link_that_is_cut_and_the_one_added(self):
        page, _ = self.build(HEAD + IDEA + "```sketch\nOrder -> x Email -> + Ticket\n- PNG -> WebP | 3 MB\n```\n")
        self.assertIn('<span class="cut">Email</span><span class="new">Ticket</span>', page)
        self.assertIn("<span>PNG -&gt; WebP</span><span>3 MB</span>", page)

    def test_errors_write_nothing(self):
        for text in ("no head", HEAD + "## I001 One\n", HEAD + IDEA + "## I001 Again\n", HEAD + IDEA + "Status: maybe\n", HEAD + IDEA + "From: I009\n", HEAD + IDEA + "```sketch\n- a\n"):
            with self.subTest(text[-30:]), self.assertRaises(board.Stop):
                self.build(text)
        self.assertFalse((self.folder / "index.html").exists())


if __name__ == "__main__":
    unittest.main()
