# ScrappyLabs inference lab

How local models actually run on our own hardware: our recipes, the test harness we measure with,
and every result, measured by us with the same prompts.

| Folder | What's in it |
|---|---|
| [`recipes/`](recipes/) | What we run on 1, 2 and 4 NVIDIA DGX Sparks: launch files, settings with the reason for each, our patches, measured numbers ([`lanes.yaml`](recipes/lanes.yaml)) |
| [`harness/`](harness/) | The test scripts: speed for one user and for many, long-document recall, reasoning levels, tools + image check, an 11-question eyes test |
| [`results/`](results/) | Our test log: scoreboard, settled verdicts, dated entries by month |

## What we run now (2026-12-18)

| Sparks | Model | Engine | One user, code / prose (tok/s) |
|---|---|---|---|
| 1 | Qwen4-35B-A3B | NVIDIA Flare + JMNI-Labs one-Spark core | 99.4 / 62.7 |
| 2 | DeepSeek-V4.1-Flash-1214 | MiaAI-Lab two-Spark recipe v1.4.5 | 86.0 / 54.2 |
| 4 | DeepSeek-V4.1-Flash-1214 | MiaAI-Lab four-Spark recipe v1.6 + 3 upstream PRs + 2 of our patches | 110.4 / 76.4 |

Our Sparks run with GPU clocks capped, so a stock Spark may read long prompts faster than our numbers show.

## Rules for the numbers
- Every number here was measured on our hardware with the scripts in `harness/`. Anything marked ⚠ is someone else's claim.
- Same prompts every time; one user at temperature 0 unless an engine forces otherwise (noted where it does).
- Hardware is named by class (RTX 4090 desktop, RTX PRO 6000 server, DGX Spark, RTX 5090 laptop), not by our machine names.

## Run the battery on your own server
```bash
harness/battery.sh mylane http://YOUR-SERVER:PORT/v1 your-model-name 32 128 220
```
Python 3 standard library only (the eyes test's image generator needs Pillow).

## Licence
MIT (see [`LICENSE`](LICENSE)) for our own work. Files based on upstream recipes keep the upstream licence: the four-Spark patches and examples follow
MiaAI-Lab's four-Spark recipe (MIT), the two-Spark settings template follows MiaAI-Lab's two-Spark recipe (Apache-2.0).
Models and engine binaries are not included; they keep their own licences.

## Credit
The engines and model files belong to their authors: MiaAI-Lab (TensorFold recipes), NVIDIA (Flare), JMNI-Labs (one-Spark core),
DeepSeek and Qwen (models). Our patches are offered upstream. Built and tested with Claude Code.
