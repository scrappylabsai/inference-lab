# DeepSeek-V4.1-Flash-1214 on two DGX Sparks: what we run (SparkTrack kit, 2026-12-18)

MiaAI-Lab's public two-Spark recipe, **v1.4.5** (`e3571c7`), with the settings that run on both of our pairs.
All numbers are measured on our Sparks with our scripts. Nothing here has run on your Sparks.

| Measured (one user code / prose, tok/s) | Our pair with clocks capped at 2,100 MHz | Our uncapped pair |
|---|---|---|
| One user | 86.0 / 54.2 | 86.2 / 53.4 |
| Four users, total | 156-163 / 111-117 | 147 / 114-119 |
| Reading a 26K-203K prompt | 2,011-2,458 tok/s | |

Upstream released **v1.4.6** on 18 December (memory guardrails, steadier restarts, image-reader memory; no engine
changes). We have not run it yet; SparkTrack shows when we have.

## 1. Turn the Linux desktop off, on both Sparks

On a Spark the processor and the GPU share one 128 GB memory, and the desktop holds 1.6-1.9 GB of it even with no
monitor. Without turning it off the engine would not start on ours (`PoolDoesNotFit`).

    sudo loginctl enable-linger $USER     # keeps your systemctl --user services running without a desktop session
    ./spark-desktop.sh off                # stop it now and after reboots; `on` / `restore` bring it back

Nothing is uninstalled. SSH, Docker and the DGX Dashboard still work with the desktop off.

## 2. Install, on the head

    git clone https://github.com/MiaAI-Lab/DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks.git
    cd DeepSeek-V4.1-Flash-1214-2x-DGX-Sparks && git checkout e3571c7
    cp <this folder>/local.sh scripts/local.sh && $EDITOR scripts/local.sh     # fill in every <...>
    ./scripts/prepare.sh        # downloads the weights (213 GB) and the Engram tables, copies to the other Spark
    ./start.sh

- `SHA256SUMS.pack` lists the weight files of `Mia-AiLab/DeepSeek-V4.1-Flash-1214-EXL3-v3-2.9bpw` as we checked them:
  `(cd ~/models/dsv41-1214-exl3-2.9bpw-mia && sha256sum --quiet -c <this folder>/SHA256SUMS.pack && echo OK)`.
- Disk: about 600 GB free on the head and 300 GB on the other Spark.
- The first start (build + GPU check) took us 38 minutes without the downloads. Later starts take 4 to 4.5 minutes.

## 3. Connect it

- The API is on port 8888 of the head (OpenAI and Anthropic forms). **It has no login and listens on every network**:
  put a firewall in front of it.
- Four chats share the pool. Four people who each load a long document are served one after the other.

## If it does not start

`PoolDoesNotFit` means one Spark is short of memory; the `error: kv:` line shows by how much. Look for other model
servers first, then the desktop, then lower `POOL_TOKENS`.

Recipe, engine patches and weights: MiaAI-Lab. Licences are in their repositories.
