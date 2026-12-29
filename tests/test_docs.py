"""Check the documented interface against the CLI and the published evidence."""
import argparse
import csv
import json
import re
import shlex
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from capture.__main__ import parser
from capture.soundwoofer import BUNDLED_PACK, COUNT, PACK_SHA256
from tools import check_docs
from tools.check_docs import ROOT, markdown_files
from tools.reproduce import STAGES


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def subcommands(cli):
    return next(action.choices for action in cli._actions
                if isinstance(action, argparse._SubParsersAction))


class Documentation(unittest.TestCase):
    def test_command_and_policy_tables(self):
        commands = subcommands(parser())
        reference = read("docs/CLI.md")
        command_table, policy_table = reference.split("## Choose a capture policy")
        rows = r"^\| `([a-z]+)` \|"
        self.assertEqual(set(commands), set(re.findall(rows, command_table, re.M)))
        policies = set(re.findall(rows, policy_table, re.M))
        for name in ("demo", "plan", "simulate"):
            actual = next(a.choices for a in commands[name]._actions if a.dest == "policy")
            self.assertEqual(set(actual), policies)
        flags = {opt for cmd in commands.values() for action in cmd._actions
                 for opt in action.option_strings if opt.startswith("--")}
        self.assertEqual(flags, set(re.findall(r"--[a-z][a-z0-9-]*", reference)))

    def test_capture_examples_parse(self):
        # Parse examples as data. Never execute commands in Markdown.
        cli = parser()
        seen = set()
        for path in markdown_files():
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if not line.startswith("python -m capture "):
                    continue
                args = shlex.split(line, comments=True)[3:]
                if "--help" in args:
                    continue
                with self.subTest(path=path.relative_to(ROOT), line=n):
                    parsed = cli.parse_args(args)
                    seen.add(parsed.action)
        self.assertEqual(set(subcommands(cli)), seen)

    def test_research_entry_points(self):
        guard = re.compile(r"""^if __name__\s*==\s*['"]__main__['"]""", re.M)
        modules = {p.stem for p in (ROOT / "capture").glob("*.py")
                   if p.stem != "__main__" and guard.search(p.read_text(encoding="utf-8"))}
        entries = re.findall(r"^\| `python -m capture\.(\w+)", read("docs/REPRODUCE.md"), re.M)
        self.assertEqual(modules, set(entries))

    def test_soundwoofer_reproduction_guide(self):
        guide = read("docs/REPRODUCE.md")
        table = guide.split("| Stage |", 1)[1].split("\n\n", 1)[0]
        stages = re.findall(r"^\| `([a-z]+)` \|", table, re.M)
        self.assertEqual(stages, list(STAGES))
        source = read("data/soundwoofer/README.md")
        self.assertIn(PACK_SHA256, source)
        self.assertIn(f"{BUNDLED_PACK.stat().st_size:,} bytes", source)
        self.assertRegex(source, rf"(?m)^\| Recordings \| {COUNT}\b")
        self.assertIn(BUNDLED_PACK.relative_to(ROOT).as_posix(), source)

    def test_missing_and_unreachable_pages(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder).resolve()
            nested = root / "Roadmap" / "specs"
            nested.mkdir(parents=True)
            (root / "README.md").write_text("[Specs](Roadmap/specs/)", encoding="utf-8")
            (nested / "README.md").write_text("# Start\n[Home](../../README.md) "
                                              "[Bad](#oops) [Lost](lost.md)", encoding="utf-8")
            (nested / "orphan.md").write_text("[Home](../../README.md)", encoding="utf-8")
            with patch.object(check_docs, "ROOT", root), self.assertRaises(SystemExit) as failure:
                check_docs.main()
            errors = str(failure.exception)
            self.assertIn("missing section #oops", errors)
            self.assertIn("missing lost.md", errors)
            self.assertIn("orphan.md is unreachable", errors)
            self.assertNotIn("README.md is unreachable", errors)

    def test_benchmark_table_sizes(self):
        rows = re.findall(r"^\| \[.*?\]\(([\w.-]+\.csv)\) \| (\d+) \|",
                          read("benchmarks/README.md"), re.M)
        self.assertEqual({name for name, _ in rows},
                         {p.name for p in (ROOT / "benchmarks").glob("*.csv")})
        for name, count in rows:
            with self.subTest(table=name):
                with (ROOT / "benchmarks" / name).open(encoding="utf-8", newline="") as stream:
                    self.assertEqual(int(count), sum(1 for _ in csv.DictReader(stream)))

    def test_sealed_example(self):
        trials = json.loads(read("benchmarks/phase_validation.json"))["trials"]
        trial, = (t for t in trials if t["cabinet"] == "Marshall"
                  and t["bands"] == 100 and t["policy"] == "detail")
        rows = re.findall(r"^\| `(\w+_db)` \| [^|]+ \| ([\d.]+) dB \|",
                          read("docs/EXPERIMENTS.md"), re.M)
        self.assertEqual({key: float(value) for key, value in rows}, trial["worst"])
