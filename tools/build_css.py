#!/usr/bin/env python3
"""
Build css/site.min.css from css/fonts.css + css/style.css.

- drops rules whose selectors only target classes/ids that no page or script uses
- strips comments and whitespace

Edit css/style.css (the readable source), then run:  python3 tools/build_css.py
(tools/sitegen.py runs it automatically.)
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def used_tokens():
    classes, ids = set(), set()
    for f in list(ROOT.glob("*.html")) + list(ROOT.glob("services/*.html")):
        s = f.read_text(encoding="utf-8")
        for m in re.finditer(r'class="([^"]*)"', s):
            classes.update(m.group(1).split())
        ids.update(re.findall(r'id="([^"]+)"', s))
    # anything a script might add or query
    for f in ROOT.glob("js/*.js"):
        for lit in re.findall(r"'([^']*)'|\"([^\"]*)\"|`([^`]*)`", f.read_text(encoding="utf-8")):
            for part in lit:
                for w in re.findall(r"[A-Za-z][\w-]*", part):
                    classes.add(w)
                    ids.add(w)
    return classes, ids


def selector_used(sel, classes, ids):
    sel = re.sub(r"::?[\w-]+(\([^)]*\))?", lambda m: m.group(0) if m.group(0).startswith((":has", ":not", ":is", ":where")) else "", sel)
    for c in re.findall(r"\.([A-Za-z_][\w-]*)", sel):
        if c not in classes:
            return False
    for i in re.findall(r"#([A-Za-z_][\w-]*)", sel):
        if i not in ids:
            return False
    return True


def split_blocks(css):
    """Yield (prelude, body) for each top-level block."""
    i, n = 0, len(css)
    while i < n:
        j = css.find("{", i)
        if j == -1:
            break
        prelude = css[i:j].strip()
        depth, k = 1, j + 1
        while k < n and depth:
            if css[k] == "{":
                depth += 1
            elif css[k] == "}":
                depth -= 1
            k += 1
        yield prelude, css[j + 1:k - 1]
        i = k


def purge(css, classes, ids):
    out = []
    for prelude, body in split_blocks(css):
        if prelude.startswith("@media") or prelude.startswith("@supports"):
            inner = purge(body, classes, ids)
            if inner.strip():
                out.append(f"{prelude}{{{inner}}}")
        elif prelude.startswith("@"):
            out.append(f"{prelude}{{{body}}}")
        else:
            sels = [s.strip() for s in prelude.split(",")]
            keep = [s for s in sels if selector_used(s, classes, ids)]
            if keep:
                out.append(f"{','.join(keep)}{{{body}}}")
    return "".join(out)


def minify(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css)
    css = re.sub(r":\s+", ":", css)
    css = css.replace(";}", "}")
    return css.strip()


def build():
    src = (ROOT / "css/fonts.css").read_text(encoding="utf-8") + "\n" + (ROOT / "css/style.css").read_text(encoding="utf-8")
    src = re.sub(r"/\*.*?\*/", "", src, flags=re.S)
    src = re.sub(r"@import[^;]+;", "", src)
    classes, ids = used_tokens()
    out = minify(purge(src, classes, ids))
    (ROOT / "css/site.min.css").write_text(out + "\n", encoding="utf-8")
    return len(src), len(out)


if __name__ == "__main__":
    a, b = build()
    print(f"css/site.min.css: {a // 1024} KB source -> {b // 1024} KB")
