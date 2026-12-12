# -*- coding: utf-8 -*-
"""Boze fastener site crawl -> CSV audit (politeness: delay, UA, limited concurrency)."""
import csv, os, re, sys, time, json
from urllib.parse import urljoin, urlparse, urldefrag
from collections import deque
import requests
from bs4 import BeautifulSoup

BASE = "https://fastener.bozemetal.com"
OUT_CSV = "fastener_bozemetal_url_audit.csv"
OUT_JSON = os.path.join(os.environ.get("TEMP", "."), "boze_audit_data.json")
DELAY = 0.6
MAX_PAGES = 400
UA = "Mozilla/5.0 (compatible; SEO-Audit-Bot/1.0)"

session = requests.Session()
session.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
seen = {}
order = []
SKIP_EXT = re.compile(r"\.(jpg|jpeg|png|gif|webp|svg|pdf|zip|mp4|ico|css|js|xml|txt)$", re.I)


def fetch(url):
    try:
        r = session.get(url, timeout=30, allow_redirects=True)
        return r
    except Exception as e:
        return e


def norm(u):
    u = urldefrag(u)[0]
    p = urlparse(u)
    path = p.path or "/"
    if not path.endswith("/") and "." not in path.split("/")[-1]:
        path += "/"
    return f"{p.scheme}://{p.netloc}{path}"


def in_scope(u):
    p = urlparse(u)
    return p.netloc == "fastener.bozemetal.com"


def extract(url, r):
    html = r.text
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title and soup.title.string else ""
    if not title and soup.title:
        title = soup.title.get_text(" ", strip=True)
    h1s = [h.get_text(" ", strip=True) for h in soup.find_all("h1")]
    md = soup.find("meta", attrs={"name": "description"})
    md = md.get("content", "").strip() if md else ""
    canon = soup.find("link", attrs={"rel": "canonical"})
    canon_href = canon.get("href", "").strip() if canon else ""
    # name from breadcrumbs / og
    name = ""
    og = soup.find("meta", attrs={"property": "og:title"})
    if og and og.get("content"):
        name = og["content"].strip()
    crumb = soup.find(attrs={"class": re.compile(r"breadcrumb", re.I)})
    if crumb:
        name = name or " / ".join(crumb.stripped_strings)
    if not name:
        name = h1s[0] if h1s else (title.split("|")[0].strip() if title else "")
    return dict(
        name=name,
        title=title,
        title_len=len(title),
        h1s=h1s,
        meta_desc=md,
        canonical=canon_href,
        status=r.status_code,
        final_url=r.url,
        redirects=[(h.status_code, h.url) for h in r.history],
        h1_count=len(h1s),
    )


def main():
    q = deque()
    # seed from sitemap
    sm = fetch(BASE + "/sitemap-index.xml")
    maps = []
    if not isinstance(sm, Exception):
        for m in re.findall(r"<loc>(.*?)</loc>", sm.text):
            maps.append(m)
        s0 = fetch(maps[0])
        if not isinstance(s0, Exception):
            raw = s0.text
            locs = re.findall(r"<loc>([^<]+)</loc>", raw)
            for l in locs:
                l = l.strip()
                if l.startswith("http"):
                    q.append(norm(l))
    q.append(BASE + "/")
    for u in q:
        seen.setdefault(u, None)
    order = []
    visited = set()
    results = {}

    def worker(u):
        r = fetch(u)
        if isinstance(r, Exception):
            results[u] = dict(error=str(r)[:80], status="ERR")
            return []
        d = extract(u, r)
        d["error"] = ""
        results[u] = d
        soup = BeautifulSoup(r.text, "html.parser")
        links = []
        for a in soup.find_all("a", href=True):
            href = a["href"].strip()
            if not href or href.startswith("#") or href.startswith("mailto:") or href.startswith("tel:") or href.startswith("javascript:"):
                continue
            full = norm(urljoin(r.url, href))
            if not in_scope(full) or SKIP_EXT.search(urlparse(full).path):
                continue
            if "?" in full:
                continue
            links.append(full)
        return links

    while q and len(order) < MAX_PAGES:
        u = q.popleft()
        if u in visited:
            continue
        visited.add(u)
        links = worker(u)
        order.append(u)
        print(f"[{len(order)}] {u} -> {results[u].get('status')}")
        for l in links:
            if l not in visited:
                q.append(l)
        time.sleep(DELAY)

    json.dump({"order": order, "results": results}, open(OUT_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("DONE", len(order))
    print("NON200:", json.dumps([(u, results[u].get("status"), results[u].get("final_url")) for u in order if results[u].get("status") != 200], ensure_ascii=False))


if __name__ == "__main__":
    main()
