"""清理 src 中指向已删除旧 family 的引用（Map 键条目 / 对象数组项 / 字符串数组项 / 单行 URL）。"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"

LEG = [
    "hex-socket-head-cap-screw", "hex-nut", "countersunk-head-cap-screws",
    "hex-head-bolts-fully-threaded", "plain-washers", "hex-socket-head-cap-bolts-full-thread",
    "hexagon-head-bolts-full-thread", "hexagon-head-bolts-partial-thread", "hexagon-flange-bolts",
    "hex-socket-head-cap-bolts", "hex-socket-button-head-bolts",
    "hex-socket-countersunk-flat-head-bolts", "torx-flange-head-bolts", "double-end-stud-bolts",
    "12-point-flange-bolts",
]
alt = "|".join(re.escape(s) for s in LEG)
URL_RE = re.compile(r"/products/[a-z0-9\-]+/(?:" + alt + r")/")
STR_RE = re.compile(r"^\s*['\"](?:" + alt + r")['\"]\s*,?\s*$")


def consumed(lines, start, depth):
    k = start
    while k < len(lines) and depth > 0:
        depth += lines[k].count("{") - lines[k].count("}")
        k += 1
    return k


def clean(path):
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    n, out, i = 0, [], 0
    while i < len(lines):
        ln = lines[i]
        st = ln.strip()
        if STR_RE.match(ln):
            n += 1
            i += 1
            continue
        if URL_RE.search(ln):
            if st[:1] in ("'", '"'):  # Map 键："<url>": { ... },
                depth = ln.count("{") - ln.count("}")
                k = consumed(lines, i + 1, depth)
                n += 1
                i = k
                continue
            j = len(out) - 1
            while j >= 0 and not out[j].strip():
                j -= 1
            if j >= 0 and out[j].strip() == "{":  # 对象数组项
                depth = sum(l.count("{") - l.count("}") for l in out[j:])
                del out[j:]
                depth += ln.count("{") - ln.count("}")
                k = consumed(lines, i + 1, depth)
                n += 1
                i = k
                continue
            n += 1  # 单行对象 / 单行属性 / 行内文本：整行删除
            i += 1
            continue
        out.append(ln)
        i += 1
    if n:
        path.write_text("".join(out), encoding="utf-8")
    return n


def main():
    total, files = 0, []
    for p in SRC.rglob("*"):
        if p.suffix not in (".ts", ".astro", ".json", ".js", ".mjs"):
            continue
        try:
            t = p.read_text(encoding="utf-8")
        except Exception:
            continue
        if URL_RE.search(t) or re.search(r"['\"](?:" + alt + r")['\"]", t):
            c = clean(p)
            if c:
                files.append((str(p.relative_to(ROOT)), c))
                total += c
    print("cleaned", total, "refs in", len(files), "files")
    for f, c in files[:40]:
        print(" ", f, c)


if __name__ == "__main__":
    main()
