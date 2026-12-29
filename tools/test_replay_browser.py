"""Exercise the two downloadable IR tools in Chrome without a server or source WAVs."""
import csv
from pathlib import Path
import shutil
import sys

import numpy as np
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from virt.generate import decode24, shape, rms


def inspect_download(page, button, curve):
    with page.expect_download() as job:
        page.click(button)
    download = job.value
    assert download.suggested_filename.endswith(".wav")
    samples = decode24(download.path().read_bytes())
    assert len(samples) == (8192 if len(curve) == 25 else 16384)
    error = rms(shape(samples, 100//len(curve)) - np.asarray(curve))
    assert error < .005, (download.suggested_filename, error)


def check_size(page, width, label, shots):
    page.set_viewport_size(dict(width=width, height=900))
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), (label, width)
    if shots:
        page.screenshot(path=shots/f"{label}-{width}.png", full_page=True)


def check_replay(page, shots):
    page.goto((ROOT/"lab/Capture-Replay.html").as_uri())
    page.wait_for_selector("#matrix button")
    assert page.locator("#matrix button").count() == 12
    assert "1.65 dB" in page.inner_text("#outcome")
    for width in (1280, 390, 320):
        check_size(page, width, "transfer", shots)
    page.click("#prev")
    assert "1.94 dB" in page.inner_text("#outcome")
    assert "Check" in page.inner_text("#stage")
    page.click("#next")
    page.uncheck("#reveal")
    assert "hidden" in page.inner_text("#outcome")
    assert "dB" not in page.inner_text("#matrix")
    assert page.locator("#chart polyline").count() == 1
    page.check("#reveal")
    assert page.locator("#chart polyline").count() == 2

    checked = 0
    with (ROOT/"benchmarks/adaptive.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        page.select_option("#cab", "0" if row["target"]=="Marshall" else "1")
        page.select_option("#bands", row["bands"])
        page.select_option("#policy", row["policy"])
        n = int(row["recordings"])
        assert int(page.input_value("#step")) == n
        assert page.locator("button.recorded").count() == n
        assert page.is_disabled("#next")
        if n == 12:
            assert "No omissions" in page.inner_text("#outcome") and page.is_disabled("#export")
            page.click("#prev")
            assert not page.is_disabled("#export")
            inspect_download(page, "#export", page.evaluate("frame.predictions[selected]"))
        else:
            if row["outcome"] == "false_stop":
                assert "False stop" in page.inner_text("#outcome")
                assert "339" in page.inner_text("#pack")
                check_size(page, 1180, "false-stop", shots)
            for cell in page.locator("#matrix button:not(.recorded)").all():
                cell.click()
                inspect_download(page, "#export", page.evaluate("frame.predictions[selected]"))
                checked += 1
        page.locator("button.recorded").first.click()
        assert page.is_disabled("#export")
    assert checked == 14
    page.locator("#step").focus()
    page.keyboard.press("Home")
    assert page.is_disabled("#prev") and page.is_disabled("#export")
    assert page.locator("button.recorded").count() == 0
    print("All 8 schedules, 14 omitted filters, 4 fine-band exports and zero readings passed.")


def check_instrument(page, shots):
    page.goto((ROOT/"virt/Soundwoofer-IR-Lab.html").as_uri())
    page.wait_for_selector("#plot svg")
    check_size(page, 1280, "instrument", shots)
    for plan in ("7", "11"):
        page.select_option("#plan", plan)
        inspect_download(page, "#go", page.evaluate("values().y"))
    page.click("#blend")
    assert page.locator("#a option").count() == 368
    assert page.locator("#b option").count() == 368
    check_size(page, 390, "blend", shots)
    inspect_download(page, "#go", page.evaluate("values().y"))
    print("Fixed plans and the 368-source blend controls passed.")


def main():
    shots = Path(sys.argv[1]) if len(sys.argv)>1 else None
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("google-chrome"))
        page = browser.new_page()
        page.set_default_timeout(12000)
        errors = []
        page.on("pageerror", lambda e:errors.append(str(e)))
        page.on("request", lambda r:errors.append(r.url) if r.url.startswith(("http:","https:")) else None)
        check_replay(page, shots)
        check_instrument(page, shots)
        browser.close()
        assert not errors, errors


if __name__ == "__main__":
    main()
