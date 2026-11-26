#!/usr/bin/env python3
"""Small adb/uiautomator helper for driving the v2rayNG debug build."""
import subprocess
import sys
import time
import xml.etree.ElementTree as ET


def adb(*args, timeout=30):
    return subprocess.run(
        ["adb", *args], capture_output=True, text=True, timeout=timeout
    )


def dump():
    adb("shell", "uiautomator", "dump", "/sdcard/ui.xml")
    out = adb("shell", "cat", "/sdcard/ui.xml")
    try:
        root = ET.fromstring(out.stdout)
    except ET.ParseError:
        return []
    nodes = []
    for n in root.iter("node"):
        b = n.get("bounds", "")
        try:
            x1, y1 = b.split("][")[0].strip("[").split(",")
            x2, y2 = b.split("][")[1].strip("]").split(",")
            bounds = (int(x1), int(y1), int(x2), int(y2))
        except Exception:
            bounds = (0, 0, 0, 0)
        nodes.append(
            {
                "text": n.get("text", ""),
                "desc": n.get("content-desc", ""),
                "cls": n.get("class", ""),
                "checked": n.get("checked", ""),
                "bounds": bounds,
                "node": n,
            }
        )
    return nodes


def find(text=None, desc=None, cls=None, exact=True):
    for n in dump():
        if text is not None:
            value = n["text"]
            if (value == text) if exact else (text in value):
                return n
        if desc is not None and n["desc"] == desc:
            return n
        if cls is not None and n["cls"] == cls:
            return n
    return None


def tap_node(n):
    x = (n["bounds"][0] + n["bounds"][2]) // 2
    y = (n["bounds"][1] + n["bounds"][3]) // 2
    adb("shell", "input", "tap", str(x), str(y))
    return x, y


def tap_text(text, exact=True, tries=20):
    for _ in range(tries):
        n = find(text=text, exact=exact)
        if n:
            return tap_node(n)
        time.sleep(0.5)
    raise SystemExit(f"text not found: {text}")


def wait_text(text, exact=True, tries=40):
    for _ in range(tries):
        n = find(text=text, exact=exact)
        if n:
            return n
        time.sleep(0.5)
    raise SystemExit(f"text not found: {text}")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: uihelper.py <command> [args]")
    cmd = sys.argv[1]
    if cmd == "tap":
        print(tap_text(sys.argv[2], exact=(sys.argv[3] if len(sys.argv) > 3 else "exact") != "contains"))
    elif cmd == "wait":
        n = wait_text(sys.argv[2], exact=(sys.argv[3] if len(sys.argv) > 3 else "exact") != "contains")
        print(n["bounds"])
    elif cmd == "dump":
        for n in dump():
            if n["text"] or n["desc"]:
                print(f"{n['cls']} text={n['text']!r} desc={n['desc']!r} checked={n['checked']} {n['bounds']}")
    else:
        raise SystemExit("unknown command")


if __name__ == "__main__":
    main()
