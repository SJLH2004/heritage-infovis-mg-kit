#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""heritage-infovis-mg-kit self-test (no AE / Illustrator required).

1. every script compiles
2. SKILL.md has valid frontmatter (name / description)
3. all five references exist and are non-empty
4. SKILL.md routes: both route A (AI vector) and route C (board camera motion) documented
5. no personal paths / identity strings leaked in
"""
import os
import py_compile
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REFS = ["psd-to-ai.md", "ae-build.md", "board-to-ae-motion.md", "audio.md", "delivery.md",
        "ring-layout-and-audio-swap.md", "course-submission-a3-qr.md"]
FORBIDDEN = ["时间轮回", "许志源", "湖南软件", "C:/Users/", "C:\\Users\\", "E:/ai", "F:/.dsh", ".workbuddy"]

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

failures = []


def check(name, fn):
    try:
        fn()
    except Exception as exc:  # noqa: BLE001
        failures.append(name)
        print("  FAIL  %s" % name)
        print("        %s" % exc)
    else:
        print("  PASS  %s" % name)


def require(cond, msg):
    if not cond:
        raise AssertionError(msg)


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def t_compile():
    d = os.path.join(ROOT, "scripts")
    py_files = [f for f in os.listdir(d) if f.endswith(".py")]
    require(len(py_files) >= 6, "expected >= 6 python scripts, got %d" % len(py_files))
    for f in py_files:
        py_compile.compile(os.path.join(d, f), doraise=True)


def t_frontmatter():
    text = read("SKILL.md")
    require(text.startswith("---"), "SKILL.md missing frontmatter")
    head = text.split("---", 2)[1]
    for key in ("name:", "description:"):
        require(key in head, "frontmatter missing %s" % key)


def t_refs():
    for r in REFS:
        p = os.path.join(ROOT, "references", r)
        require(os.path.exists(p) and os.path.getsize(p) > 200, "missing or empty reference: %s" % r)


def t_routes():
    text = read("SKILL.md")
    for token in ("路线 A", "路线 C", "board-to-ae-motion.md"):
        require(token in text, "SKILL.md missing route doc: %s" % token)


def t_no_leaks():
    hits = []
    for dirpath, _dirs, files in os.walk(ROOT):
        if ".git" in dirpath:
            continue
        for f in files:
            if f == os.path.basename(__file__) or f == "LICENSE":
                continue
            p = os.path.join(dirpath, f)
            try:
                text = open(p, encoding="utf-8").read()
            except UnicodeDecodeError:
                continue
            for bad in FORBIDDEN:
                if bad in text:
                    hits.append("%s <- %s" % (os.path.relpath(p, ROOT), bad))
    require(not hits, "leaks: " + "; ".join(hits))


def main():
    print("heritage-infovis-mg-kit self-test")
    print()
    check("python scripts compile", t_compile)
    check("SKILL.md frontmatter", t_frontmatter)
    check("five references present", t_refs)
    check("routes A and C documented", t_routes)
    check("no personal paths", t_no_leaks)
    print()
    if failures:
        print("FAILED %d check(s): %s" % (len(failures), ", ".join(failures)))
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())