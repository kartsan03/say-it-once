"""python3 tests/test_check_links.py      no network: the page loader is replaced"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "free"))
import check_links as c


class Links(unittest.TestCase):
    def test_punctuation_around_a_link_is_not_part_of_it(self):
        self.assertEqual([c.tidy(l) for l in ("https://a.b/c).", "https://a.b/c_(d)", "https://a.b/c_(d)),", "https://a.b/?q=1**")],
                         ["https://a.b/c", "https://a.b/c_(d)", "https://a.b/c_(d)", "https://a.b/?q=1"])

    def test_a_quote_is_looked_for_on_the_page_it_stands_next_to(self):
        c.look, kept = (lambda link: ("ok", "", "<p>It <b>opens</b> at nine &amp; closes at five</p>")), c.look
        try:
            text = 'He wrote "opens at nine & closes at five" https://a.b/1\nand "never closes on a sunny day" https://a.b/2\nplain https://a.b/3 https://a.b/3'
            self.assertEqual(list(c.check(text)), [("ok", "https://a.b/1", "quote found"), ("ok", "https://a.b/2", "QUOTE NOT ON THE PAGE"), ("ok", "https://a.b/3", "")])
        finally:
            c.look = kept

    def test_posts_are_recognised_on_both_domains(self):
        self.assertTrue(c.POST.match("https://x.com/jack/status/20") and c.POST.match("https://mobile.twitter.com/jack/status/20?s=1"))
        self.assertFalse(c.POST.match("https://x.com/jack"))


if __name__ == "__main__":
    unittest.main()
