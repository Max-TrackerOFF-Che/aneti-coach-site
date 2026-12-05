#!/usr/bin/env python3
"""Turns results.json from site_check.py into a PASS/FAIL matrix (markdown).

Usage: python3 tests/summarize.py qa/after/results.json [qa/before/results.json] > matrix.md
"""
import json, sys

DEPTH_EXPECTED = lambda vp, touch: (not touch) and int(vp.split("x")[0]) >= 1024 and int(vp.split("x")[1]) >= 720


def ok(v):
    return "PASS" if v is True else ("FAIL" if v is False else "n/a")


def row(r):
    if "error" in r:
        return [r["viewport"], "ERROR: " + r["error"][:60]] + [""] * 9
    vp, touch = r["viewport"], r.get("touch")
    m = r.get("menu") or {}
    menu = None
    if m:
        keys = ["expanded", "focusTrapped", "escCloses", "focusRestored", "outsideCloses", "linkCloses"]
        menu = all(m.get(k) for k in keys) if m.get("toggle") else False
    hash_back = (m.get("hashNav") and m.get("backNav")) if m.get("toggle") else None
    cta = r.get("cta") or {}
    face = r.get("face") or {}
    mode_ok = r.get("depth") == (DEPTH_EXPECTED(vp, touch) and not r.get("reduced") and not r.get("nojs"))
    mode = ("depth" if r.get("depth") else "native") + ("" if mode_ok else " (!)")
    stage = None
    if r.get("tabSelected") is not None:
        stage = r["tabSelected"] and r.get("playingAfterTab", 0) <= 1 and r.get("spaceOnTabKeepsPage", True)
    return [
        vp + (" reduced" if r.get("reduced") else "") + (" no-JS" if r.get("nojs") else ""),
        mode,
        ok(r.get("overflowX", 1) <= 0),
        ok(bool(cta.get("inView") and cta.get("unobstructed"))),
        ok(bool(face.get("inView") and face.get("notCovered", face.get("belowHeader")))),
        ok(r.get("h1") == 1),
        ok(menu),
        ok(hash_back),
        ok(stage),
        ok(r.get("placeholders") == 0),
        ok(not r.get("jsErrors") and not r.get("failedRequests")),
        str(len(r.get("small24", []))) + " / " + str(r.get("small44", "")),
        str(r.get("rafPerSec", "")),
    ]


HEAD = ["Viewport", "Mode", "No h-overflow", "Hero CTA visible", "Face visible, uncovered", "1×H1",
        "Menu (open/trap/Esc/restore/outside/link)", "Hash + Back", "Stage tabs/video", "No placeholders",
        "No JS errors / 404", "Targets <24 / <44 px", "rAF/s idle"]


def table(results):
    out = ["| " + " | ".join(HEAD) + " |", "|" + "---|" * len(HEAD)]
    for r in results:
        out.append("| " + " | ".join(row(r)) + " |")
    return "\n".join(out)


def main():
    after = json.load(open(sys.argv[1]))
    print("## After (branch `optimization`)\n")
    print(table(after))
    if len(sys.argv) > 2:
        print("\n## Before (`main`)\n")
        print(table(json.load(open(sys.argv[2]))))
    print("\n`n/a`: check not applicable (e.g. no menu toggle or stage test in that run). "
          "`(!)` after the mode: depth mode differs from the rule (≥1024×720, mouse, no reduced motion).")


if __name__ == "__main__":
    main()
