#!/usr/bin/env python3
"""Checks the live site's real server answers. Read only: it never submits a form. Standard library only."""
import http.client, json, re, sys
from html.parser import HTMLParser
from urllib.parse import urlparse

H = "accelpro.academy"; S = f"https://{H}"
UA = "Mozilla/5.0 (compatible; accelpro-site-check)"
out, bad = [], 0

def get(url, ua=UA):
    u = urlparse(url)
    c = (http.client.HTTPSConnection if u.scheme == "https" else http.client.HTTPConnection)(u.netloc, timeout=40)
    c.request("GET", (u.path or "/") + (f"?{u.query}" if u.query else ""), headers={"User-Agent": ua, "Accept": "text/html,*/*"})
    r = c.getresponse()
    return r.status, {k.lower(): v for k, v in r.getheaders()}, r.read().decode("utf-8", "replace")

def report(ok, item, detail=""):
    global bad
    bad += not ok
    out.append(f"{'PASS' if ok else 'FAIL'} | {item} | {detail}")

class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.meta, self.links, self.heads, self.ld, self.canon, self.title = {}, [], [], [], "", ""
        self._t = self._ld = False; self.feed(text)
    def handle_starttag(self, t, a):
        a = dict(a)
        if t == "meta": self.meta[a.get("name") or a.get("property") or ""] = a.get("content", "")
        if t == "a" and a.get("href"): self.links.append(a["href"])
        if re.fullmatch("h[1-6]", t): self.heads.append(int(t[1]))
        if t == "link" and a.get("rel") == "canonical": self.canon = a["href"]
        self._t = self._t or (t == "title" and not self.title)
        if t == "script" and a.get("type") == "application/ld+json": self._ld = True; self.ld.append("")
    def handle_endtag(self, t):
        if t == "title": self._t = False
        if t == "script": self._ld = False
    def handle_data(self, d):
        if self._t: self.title += d
        if self._ld: self.ld[-1] += d

for src, to in [(f"https://www.{H}/", S + "/"), (S + "/index.html", S + "/"), (f"https://www.{H}/privacy.html", S + "/privacy.html"), (f"http://{H}/", S + "/")]:
    st, h, _ = get(src); report(st in (301, 308) and h.get("location") == to, src, f"{st} -> {h.get('location', '-')}")
st, h, _ = get(f"http://www.{H}/"); report(st in (301, 308), f"http://www.{H}/", f"{st} -> {h.get('location', '-')}")
report(get(S + "/no-such-page-check")[0] == 404, "wrong address returns 404")
st, h, r = get(S + "/robots.txt"); report(st == 200 and S + "/sitemap.xml" in r and "Allow: /" in r, "AP-01 robots.txt", str(st))
st, h, sm = get(S + "/sitemap.xml"); urls = re.findall(r"<loc>(.*?)</loc>", sm); report(st == 200 and urls == [S + "/", S + "/privacy.html"], "AP-01 sitemap.xml", f"{st}, {len(urls)} pages")
for u in urls:
    st, h, t = get(u); p = Page(t); lt = [json.loads(x) for x in p.ld]
    bad_links = [l for l in p.links if "index.html" in l or "netlify" in l]
    report(st == 200 and p.canon == u and p.heads.count(1) == 1 and not bad_links and "noindex" not in p.meta.get("robots", "") + h.get("x-robots-tag", ""), u.replace(S, ""), f"{st}, title {len(p.title)}, h1 {p.heads.count(1)}, old links {bad_links or 'none'}")
    report(p.meta.get("og:image") == S + "/img/share.png" and p.meta.get("twitter:card") == "summary_large_image", "ALL-04 share tags " + u.replace(S, ""))
    report(len(lt) == 1 and lt[0].get("@id") == S + "/#org" and lt[0].get("telephone") == "+91 93303 52283", "ALL-05 structured data " + u.replace(S, ""))
    if u == S + "/":
        report(p.title == "AccelPro Academy | AI and Leadership Training, Kolkata", "AP-05 title", p.title)
        report("make you <span" in t, "AP-06 space in heading"); report("AccelPro Academy, based in Kolkata" in t, "ALL-06 based in Kolkata")
        report("netlify" not in t, "AP-02 Netlify link gone")
PT = "Privacy notice | AccelPro Academy"
st, h, t = get(S + "/privacy.html"); p = Page(t); m = p.meta
report(p.title == PT == m.get("og:title") and m.get("og:url") == S + "/privacy.html" == p.canon, "AP-11 privacy share title and address", m.get("og:title", "") + " " + m.get("og:url", ""))
report(m.get("description", "").startswith("What AccelPro Academy collects") and m.get("og:description") == m.get("description"), "AP-09 privacy description", f"{len(m.get('description', ''))} characters")
for z in ("accelpro-seo-update.zip", "2%20accelpro.academy-hostinger.zip"):
    seen = {}
    for i in range(30):  # repeated, because the CDN has several edge servers with their own copies
        st, hd, _ = get(S + "/" + z); k = f"{st} from {hd.get('x-hcdn-request-id', '-')[-12:]}"; seen[k if st != 404 else 404] = seen.get(k if st != 404 else 404, 0) + 1
    report(set(seen) == {404}, "deleted zip " + z + ", 30 requests", str(seen))
st, h, _ = get(S + "/img/share.png"); report(st == 200, "share image", f"{st} {h.get('content-type')}")
report(get(S + "/contact.php")[0] == 405, "form handler is running (no message sent)")
report(all(get(S + "/" + f)[0] == 200 for f in ("styles.css?v=2", "script.js?v=3", "img/amit.jpg", "img/logo-mark.svg", "img/accelpro-logo.png")), "styles, script and images load")
WANT = {"x-frame-options": "SAMEORIGIN", "strict-transport-security": "max-age=86400", "content-security-policy": "upgrade-insecure-requests; frame-ancestors 'self'",
        "x-content-type-options": "nosniff", "referrer-policy": "strict-origin-when-cross-origin"}
for n in ("", "privacy.html"):
    h = get(f"{S}/{n}")[1]; wrong = {k: h.get(k) for k, v in WANT.items() if h.get(k) != v}
    report(not wrong, "AP-P1 five security headers /" + n, str(wrong or "all five"))
    t = get(f"{S}/{n}")[2]; report("<h4" not in t and t.count('class="fh"') == 3, "AP-P2 footer labels are text /" + n)
report("The cost and length of an AccelPro Academy programme depend on which programme you choose" in get(S + "/")[2], "AP-P3 cost answer")
report("AI at work with Microsoft 365 Copilot" not in get(S + "/")[2] and get(S + "/")[2].count("<li>AI for executives and managers</li>") == 1, "course name corrected on the AI Academy card")
named = [w for w in ("copilot", "chatgpt", "claude", "gemini") for n in ("", "privacy.html") if w in get(f"{S}/{n}")[2].lower()]
report(not named, "no AI tool is named on the pages", str(named or "none"))
out.append(f"INFO | ALL-08 GPTBot request | {get(S + '/', 'Mozilla/5.0 (compatible; GPTBot/1.2; +https://openai.com/gptbot)')[0]}")
print("\n".join(out))
print("::notice title=Live check::" + f"{bad} failed%0A" + "%0A".join(x.replace("%", "%25") for x in out))
sys.exit(1 if bad else 0)
