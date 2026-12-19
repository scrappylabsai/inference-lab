# One DGX Spark: what we run (SparkTrack kit, 2026-12-18)

**Qwen4-35B-A3B** on NVIDIA's Flare engine, using JMNI-Labs' prebuilt, signed one-Spark core
(`JMNI-Labs/Qwen4-35B-A3B-FLARE`, branch `gb10-tp1`). DeepSeek-V4.1-Flash does not fit on one Spark: it needs two or more.

| Measured on one of our Sparks (12-05, Flare v0.6.2, core `655cb1eb`) | |
|---|---|
| One user, code / prose (tok/s) | 99.4 / 62.7 |
| Four users, total code / prose | 239 / 156 |
| Sixteen users, total code / prose | 433 / 338 |
| Reading a long prompt (tok/s) | 4,332-4,583 |
| Context | 1M native (we proved recall to 208K on one Spark) |
| Images, tools, reasoning levels | yes, yes, off / low / high / xhigh per request |
| Start, free memory | 14 s; 39 GiB left free per Spark at `--memory-limit 0.62` |

JMNI-Labs has since published a **v3** core (12-08, for Flare v0.7.0). We have not measured it yet.

## Steps
1. Install Flare (NVIDIA hyperflare-inference) and check its signature.
2. `flare pull JMNI-Labs/Qwen4-35B-A3B-FLARE --revision gb10-tp1`; save their `publisher.json` next to `serve-flare.sh` as `jmni-publisher.json`.
3. `./serve-flare.sh` (OpenAI API on port 8099). It refuses to start beside another model server, drops the page cache first,
   and stops Flare if free memory falls under 10 GiB (a Spark tends to freeze rather than kill a process when memory runs out).

- Flare holds temperature between 0.7 and 1.0 and ignores some "thinking off" switches; use `reasoning_effort` instead.
- The API has no login: put a firewall in front of it.

Engine: NVIDIA Flare. Core and signing key: JMNI-Labs. Model: Qwen (Apache-2.0).
