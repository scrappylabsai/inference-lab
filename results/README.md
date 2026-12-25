# Results

Model tests measured on our own hardware with one same-prompt harness. This is the public copy of our working test log: what we ran, how fast it was, what worked, and what we decided.

Numbers marked ⚠ are claims by others (model cards, vendors, videos), not ours.

| File | What's in it |
|---|---|
| [scoreboard.md](scoreboard.md) | 106 models and serving setups: hardware, quant, tok/s, tools, thinking, vision/audio, context, status |
| [verdicts.md](verdicts.md) | 196 settled questions ("which engine", "does X beat Y"), each with its evidence |
| [entries/2026-12.md](entries/2026-12.md) | 104 dated test entries |
| [entries/2026-11.md](entries/2026-11.md) | 73 dated test entries |
| [entries/2026-10.md](entries/2026-10.md) | 46 dated test entries |
| [entries/2026-09.md](entries/2026-09.md) | 68 dated test entries |
| [entries/2026-08.md](entries/2026-08.md) | 109 dated test entries |
| [entries/2026-07.md](entries/2026-07.md) | 52 dated test entries |

The test scripts are in [`../harness/`](../harness/).

## Hardware classes

Machines are named by class, not by our host names.

| Class | What it is |
|---|---|
| RTX 4090 desktop | desktop, one NVIDIA RTX 4090 (24 GB) |
| RTX PRO 6000 (96 GB) server | server, one NVIDIA RTX PRO 6000 Blackwell (96 GB) |
| DGX Spark | NVIDIA DGX Spark (GB10, 128 GB unified memory). We run four: A1 + A2 (Spark pair A, GPU clocks capped at 2,100 MHz) and B1 + B2 (Spark pair B, uncapped), cabled as two pairs or as one ring of four |
| RTX 5090 laptop | laptops with an RTX 5090 Laptop GPU (24 GB) |
| RTX 4070 laptop | laptops with an RTX 4070 Laptop GPU (8 GB) |
| Mac | Apple silicon Macs (M4 Max 128 GB for most Mac rows) |
| Jetson Orin Nano | NVIDIA Jetson Orin Nano / Orin Nano Super (8 GB) |
| cloud VM | a small rented cloud VM (CPU) |
| cloud API | a hosted model API, timed from our side |

## How to read it

- tok/s is decode speed for one user unless the cell says otherwise.
- "Spark pair A" and "Spark pair B" are two pairs of DGX Sparks; "all four Sparks" is both pairs as one ring.
- Dates are when the test ran (US Eastern). Entries are copied from our log with internal details removed, so some sentences are shorter than the originals.

Generated from our working notes by a private export script; do not edit these files by hand.
