"""Exercise both listening modes in a real browser with short synthetic test impulses."""
import json
from pathlib import Path
import shutil
import struct
import tempfile
import wave

from playwright.sync_api import sync_playwright

PAGE = Path(__file__).resolve().parents[1] / "lab/abx.html"


def pulse(path, n, index):
    with wave.open(str(path), "wb") as w:
        w.setparams((1,2,44100,0,"NONE","not compressed"))
        w.writeframes(bytes(index*2)+struct.pack("<h",16384)+bytes((n-index-1)*2))
    return str(path)


def exercise(page, tmp, mode):
    page.select_option("#mode", mode)
    page.set_input_files("#file1", pulse(tmp/"one.wav",4410,13))
    page.set_input_files("#file2", pulse(tmp/"two.wav",4410,480))
    if mode == "irs":
        page.set_input_files("#dry", pulse(tmp/"dry.wav",22050,500))
    page.click("#begin")
    page.wait_for_function("!document.getElementById('trial').hidden || !document.getElementById('message').textContent.includes('Decoding')")
    assert page.is_visible("#trial"), page.inner_text("#message")
    assert page.is_hidden("#setup") and page.is_hidden("#result")
    assert page.evaluate("Math.abs(clips[0].duration-clips[1].duration)<1e-8")
    assert page.evaluate("clips.every(b=>b.getChannelData(0).some(x=>x!==0))")
    assert page.evaluate("clips[0].numberOfChannels") == (2 if mode=="irs" else 1)
    for i in range(16):
        assert page.is_disabled("#pickA")
        assert page.inner_text("#number").lower() == f"trial {i+1} of 16"
        for label in "ABX":
            page.click(f'[data-play="{label}"]')
        assert page.evaluate("sources.length===3 && sources[2].buffer===sources[answer==='A'?0:1].buffer")
        if i==0:
            page.click("#stop")
            assert page.evaluate("sources.length===0")
            page.click("#restart")
        # Inspect internal assignment only in this mechanical test of the scoring UI.
        page.click("#pick"+page.evaluate("answer"))
    assert page.inner_text("#score")=="16 / 16 correct"
    with page.expect_download() as job:
        page.click("#download")
    results = json.loads(job.value.path().read_text())
    assert results["pOneSided"] == 1/65536
    assert len(results["trials"]) == 16 and all(t["correct"] for t in results["trials"])
    assert results["mode"] == mode and results["files"] == ["one.wav","two.wav"]
    page.click("#again")
    assert page.is_visible("#setup")
    print("Completed synthetic browser test",mode)


def main():
    with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which("google-chrome"))
        page = browser.new_page(viewport={"width":390, "height":844})
        page.set_default_timeout(10000)
        errors = []
        page.on("pageerror", lambda e:errors.append(str(e)))
        page.goto(PAGE.as_uri())
        page.click("#begin")
        assert "Select every file" in page.inner_text("#message")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        for mode in ("irs","clips"):
            exercise(page, Path(td), mode)
        browser.close()
        assert not errors, errors


if __name__ == "__main__":
    main()
