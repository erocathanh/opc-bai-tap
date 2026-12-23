"""Build slides from a lesson file, check them, and write one HTML file that opens in any browser.

Usage: python3 make_slides.py <lesson.py> [card id ...]
Needs only Python 3.9 or newer. With Playwright and Pillow installed it also checks every step at
phone width and photographs the named cards. Prints READY or NOT READY; exit code 0 means READY.
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
HEAD = ('<!DOCTYPE html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n')


def run(script, *args):
    r = subprocess.run([sys.executable, "-B", str(HERE / script), *map(str, args)], capture_output=True, text=True, encoding="utf-8", env=ENV)
    return r.returncode, (r.stdout + r.stderr).strip()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    lesson, ids = Path(sys.argv[1]).resolve(), sys.argv[2:]
    page, bad = lesson.with_suffix(".html"), []
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / page.name
        code, text = run("build_slides.py", lesson, raw)
        if code:
            print("NOT READY, the lesson file has an error:\n" + text[-1500:])
            return 1
        jobs = [("chữ và icon", "check_slides.py", [raw])]
        if importlib.util.find_spec("playwright"):
            jobs.append(("khổ điện thoại", "check_phone.py", [raw]))
            if ids and importlib.util.find_spec("PIL"):
                jobs.append(("ảnh chụp", "shoot_slides.py", [raw, lesson.with_name(lesson.stem + "_anh.png"), *ids]))
        else:
            print("bỏ qua: đo trên điện thoại và chụp ảnh, vì máy chưa có Playwright. Slide vẫn dùng được.")
        for name, script, args in jobs:
            code, text = run(script, *args)
            lines = text.splitlines()
            if code and "Executable doesn't exist" in text:
                print(f"bỏ qua: {name}, vì Playwright chưa có trình duyệt (playwright install chromium).")
            elif code:
                bad.append(name)
                print(f"CHƯA ĐẠT {name}:\n" + "\n".join("   " + ln for ln in lines[-14:]))
            else:
                print(f"đạt: {name}" + (f" -> {lines[-1].split('picture: ')[-1]}" if name == "ảnh chụp" else ""))
        page.write_text(HEAD + raw.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"slide: {page}")
    print("NOT READY: " + ", ".join(bad) if bad else "READY")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
