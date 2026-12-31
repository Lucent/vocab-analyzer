"""Run: python -m unittest discover test     (needs flask and requests; spaCy and the network are faked)"""
import os, sys, tempfile, unittest
from types import SimpleNamespace
from unittest import mock

tmp = tempfile.TemporaryDirectory()
os.environ["CACHE_PATH"] = os.path.join(tmp.name, "cache")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "public"))
with mock.patch("threading.Thread.start"):      # no worker: jobs stay queued
    import app

RESULT = SimpleNamespace(mtld=80, hdd=.84, mattr=.79, maas=.045, ntokens=100, ntypes=60, ttr=.6)
PUBLIC, PRIVATE = [[0, 0, 0, "", ("8.8.8.8", 443)]], [[0, 0, 0, "", ("192.168.1.1", 443)]]


class Site(unittest.TestCase):
    def setUp(self): self.web = app.app.test_client()

    def article(self, url, ip=PUBLIC, status=200):
        reply = mock.Mock(status_code=status, json=lambda: {"title": "A <b>", "wordcount": 9, "body_html": "<p>hi</p>"})
        with mock.patch("socket.getaddrinfo", return_value=ip), mock.patch("requests.get", return_value=reply) as get, mock.patch.object(app, "analyze_text", return_value=RESULT):
            return self.web.get("/substack", query_string={"url": url}).text, [c.args[0] for c in get.call_args_list]

    def test_handles(self):
        for bad in ("", "--help", "../etc/passwd", "a b.c", "<b>.com", "nodots", "a." * 200 + "com"):
            self.assertEqual(self.web.get("/mtld", query_string={"handle": bad}).status_code, 400, bad)
        first, again = (self.web.get("/mtld", query_string={"handle": h}).location for h in ("jay.bsky.team", " @Jay.bsky.team"))
        self.assertIn("job=", first); self.assertEqual(first, again)
        self.assertIn("jay.bsky.team", self.web.get(first).text)

    def test_cached_handle(self):
        app.write_cache("a.example.com", {"handle": "a.example.com", "date": "2026-01-01T0", "posts": 500, "mtld": 91.2})
        self.assertTrue(self.web.get("/mtld?handle=a.example.com").location.endswith("hl=a.example.com")); self.assertIn("91.2", self.web.get("/").text)

    def test_article_addresses(self):
        for url, api in (("https://lucent.substack.com/p/x", "https://lucent.substack.com/api/v1/posts/x"), ("https://open.substack.com/pub/lucent/p/x?r=1", "https://lucent.substack.com/api/v1/posts/x"),
                         ("https://www.example.com/p/x/", "https://www.example.com/api/v1/posts/x")):
            page, asked = self.article(url); self.assertEqual(asked, [api]); self.assertIn("A &lt;b&gt;", page)

    def test_article_stays_off_our_network(self):
        for url in ("https://router.example.com/p/x", "https://x.substack.com.example.com/p/x"): self.assertEqual(self.article(url, PRIVATE)[1], [])
        for url in ("https://localhost/p/x", "https://h.com:8080/p/x", "https://a@h.com/p/x"): self.assertEqual(self.article(url)[1], [])
        self.assertIn("No Substack article", self.article("https://h.com/p/x", status=302)[0])

    def test_errors_are_escaped(self):
        page = self.article("<script>1</script>")[0]; self.assertNotIn("<script>1", page); self.assertIn("&lt;script&gt;1", page)

    def test_pasted_text(self):
        with mock.patch.object(app, "analyze_text", return_value=RESULT): self.assertIn("MTLD: 80", self.web.post("/substack", data={"text": "word " * 200000}).text)
        self.assertEqual(self.web.post("/substack", data={"text": "x" * 2_100_000}).status_code, 413)


if __name__ == "__main__": unittest.main()
