# Soundwoofer research

[All guides](../docs/README.md) · [Benchmark data](../benchmarks/README.md) · [New experiments](../docs/EXPERIMENTS.md)

This directory contains the original paper and the code used to find witnesses for the library study. The [roadmap research](../Roadmap/README.md#keep-the-experiments-distinct) covers player requests, loss tests and the RE2 preview.

[Sequential capture paper](PAPER.md) · [Printable summary](Soundwoofer-Capture-Study.pdf) · [Prior work](../PRIOR_ART.md)

## Which report should I read?

| Report | Scope |
| --- | --- |
| [Original concept](../docs/Soundwoofer-RE2.pdf) | Two-page engineering proposal for cabinet blends |
| [Pilot results](../pilot/Soundwoofer-RE2-results.pdf) | Three pages on approximating known responses with different source pairs |
| [Virtual IRs](../virt/Soundwoofer-Virtual-IRs.pdf) | Four pages on shared palettes, waveform mixtures and fixed mic positions |
| [Sequential capture brief](Soundwoofer-Capture-Study.pdf) and [paper](PAPER.md) | The classic planner, masked replay and reference-only control |

The later ten-take, split and detail results are in [the experimental guide](../docs/EXPERIMENTS.md) and [benchmarks](../benchmarks/README.md). The PDFs describe their respective stages of the research.

The [brief generator](brief.py) uses the published CSVs and ReportLab 4.4.10. Set `DM_SANS` to a directory containing the static font files `DMSans_400Regular.ttf` and `DMSans_700Bold.ttf`. From the repository root, `python research/brief.py` writes directly to the tracked `research/Soundwoofer-Capture-Study.pdf`. Use a disposable checkout when checking reproducibility. The paper describes the protocol, control experiment, scope of RE2 verification and unresolved questions.

## How to continue the search

The exact verifier needs no numerical solver. The code here shows how the candidate solutions were discovered and how to rebuild their certificates. Work from the repository root with Python 3.12, Node.js 24 and `python -m pip install -r research/requirements.txt`. See the [dependency list](requirements.txt).

## Rebuild the research snapshot

```sh
python research/rebuild.py --out work/rebuild
```

Choose a new directory each time. Without `--out` the script uses a temporary folder. It takes the pilot measurements, search code, saved candidate sets and RE2 runtime. It removes the final cap, feature and waveform files in the work copy, reconstructs the proposals and proof data, runs the exact verifier and compares 16 rebuilt outputs with the originals. The 50 seven-position least-squares certificates used by the verifier are checked separately by the numerical layout replay.

## Candidate generation

The [seeds](seeds) directory preserves the selected zero-based indices, separating directions and incidence matrices that the numerical search reached. The arrays have been stored with lossless compression. The shorter runtimes depend on these intermediate states. The proof of the minimum is independent of the path the numerical solver took to find a candidate.

| Scripts in [search](search) | Job |
|---|---|
| [tone.py](search/tone.py) | Active-set projection on a convex hull and individual exclusion distances |
| [cut.py](search/cut.py), [refine.py](search/refine.py) | Alternate between choosing a small set of profiles and finding required sets that it misses |
| [findsol.py](search/findsol.py) | Explore exchanges for the three largest tolerances |
| [tonebuild.py](search/tonebuild.py) | Convert selected profiles and directions into rational recipes and weighted lower bounds |
| [bnb.py](search/bnb.py), [buildbr.py](search/buildbr.py), [up.py](search/up.py) | Branch on including or excluding a profile, verify rational leaves and assemble the final results |
| [adv.py](search/adv.py), [plan2.py](search/plan2.py), [explore.py](search/explore.py), [cross.py](search/cross.py) | Examine cancellation and conflicts between simultaneous waveform substitutions |
| [tryspn.py](search/tryspn.py), [wavebuild.py](search/wavebuild.py) | Construct the matrix certificates and explicit forced sets, pairs and recipes |

The original discovery scripts are tailored to this archive. They assume the working layout prepared by rebuild.py. The replay reconstructs the waveform witnesses for the selected groups and the tone palettes for the saved candidates. The exploratory mixed-integer search is time-limited, so starting over can yield a different answer or no certified candidate.

For a new search at the existing 2 dB threshold, start with a disposable copy. The two arguments to cut.py are the threshold in dB and a search budget in seconds.

```sh
python research/rebuild.py --out work/explore
cd work/explore
python cut.py 2.0 60
```

Inspect the remaining misses before using the candidate. A time limit is never a proof. The authoritative checks live in [check.py](../virt/audit/check.py) and [re2.mjs](../virt/audit/re2.mjs). Adapting to a different archive requires new inventory parsing, dimensions, response grids and witnesses. To test the fixed layouts on a new cabinet, use [session.py](../virt/session.py) directly.

## Rebuild the reports

The [reports](reports) directory includes source for the two results PDFs and the first HTML index. The earlier concept brief is preserved as a PDF in docs. From the repository root, create a directory named output. Set the environment variable DM_SANS_DIR to a folder containing DMSans_400Regular.ttf and DMSans_700Bold.ttf. The two PDF scripts use ReportLab and read `DM_SANS_DIR`. The sequential brief above uses `DM_SANS`. Set both variables to the same font folder to regenerate all reports. The following commands write the two historical reports and HTML index into `output/`.

```sh
mkdir -p output
python research/reports/report.py
python research/reports/vr.py
python research/reports/index.py
```

The [summary script](reports/summary.py) reads the original pilot tables. Run `python research/reports/summary.py` to inspect the distributions and selected pairs. The generated index uses paths relative to the pilot folder. For auditioning use the [preserved index](../pilot/index.html) with the adjacent IRs folder. The later offline generator has its own [build script](../lab/build.py).
