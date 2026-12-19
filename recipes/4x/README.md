# DeepSeek-V4.1-Flash-1214 on four DGX Sparks: what we run (SparkTrack kit, 2026-12-18)

MiaAI-Lab's four-Spark recipe **v1.6** (`b338f88`) with open PRs **37, 38 and 40** applied, plus two small patches of
ours, on four Sparks cabled as a ring without a switch. It is our default four-Spark lane since 18 December.
All numbers are measured on our Sparks with our scripts (two of the four run with clocks capped at 2,100 MHz).

| Same four Sparks, same tests | MiaAI-Lab 4x | Flare 0.7.6 |
|---|---|---|
| One user, code / prose (tok/s) | **110.4 / 76.4** | 97.8 / 60.5 |
| Four users, total | **168 / 130** | 158 / 125 |
| Eight users, total | 186 / 162 | **214 / 164** |
| Reading a 26K-203K prompt (tok/s) | 4,189-4,447 | **5,082-5,629** |

Reasoning set 16/16, tools and images pass on both. Others report about twice our reading speed with this recipe;
Flare shows the same gap on our ring, so it is likely our setup.

## Our two patches (`patches/`, apply with `git apply` on top of v1.6 + PRs 37/38/40)

- **0001 per-rank ring port keys.** Stock 4x expects every cable to run from port f0 of one Spark to port f1 of the
  next. If your ring joins same-letter ports (f0 to f0, f1 to f1), the port facing the next Spark alternates around the
  ring. The patch adds optional `RANK<r>_NEXT_DEV<d>` / `RANK<r>_PREV_DEV<d>` keys; without them fleet files work as
  before. See `fleet-ring.conf.example`.
- **0002 `SKIP_HF_DOWNLOAD=1`.** `prepare-weights.sh` otherwise runs `hf download` every time, which can pull 510 GB
  again at full speed. With the flag it uses the checkpoint you already downloaded and checked.

## Steps

1. Download `deepseek-ai/DeepSeek-V4.1-Flash-1214` once (510 GB) to rank 0 and check it (sizes + sha256).
2. Clone the recipe, check out `b338f88`, apply PRs 37, 38, 40, then `git apply patches/*.patch`.
3. Copy `local.sh.example` to `scripts/local.sh` and your fleet file; fill in every `<...>`.
4. Park everything on all four Sparks, then `./scripts/prepare-weights.sh`. It converts one file per Spark and checks
   each by loading it onto that Spark's GPU, so every Spark must be idle. Ours took 33 minutes.
5. `./start-switchless.sh`. Ours started in 48 s. `./stop.sh` stops all four.

- Each Spark needs about 120 GB of disk for its file, rank 0 the checkpoint plus one more file while converting.
- The image reader only looks for Python in a few fixed places: set `VISION_PYTHON`. Without the `av` package, images
  work and video does not.
- Lowest free memory we saw per Spark under load: 5.9 GiB.

Recipe and engine: MiaAI-Lab. Licences are in their repositories.
