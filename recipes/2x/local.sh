# scripts/local.sh: the settings our two pairs run (MiaAI-Lab two-Spark recipe v1.4.5). Replace every <...>.
WORKER=<user>@<other-spark-link-ip>
FABRIC_PEER=<other-spark-link-ip>
MODEL_DIR=$HOME/models/dsv41-1214-exl3-2.9bpw-mia
WORKER_MODEL_DIR=$MODEL_DIR
# Only if you already packed the 1214 Engram tables (our earlier kit, step 3). Otherwise leave these out.
# HEAD_ENGRAM_DIR=$HOME/models/dsv41-engram-1214
# WORKER_ENGRAM_DIR=$HOME/models/dsv41-engram-1214
SERVED_NAME=DeepSeek-V4.1-Flash-1214-MIA   # give it its own name; it answers to ANY name, so test this one
PORT=8888
POOL_TOKENS=524288       # 512K shared by up to 4 chats. At 1M one of our Sparks dipped near the memory guard in a 137K read
VISION_ON_WORKER=1       # image reader on the second Spark: more room on the head
SESSION_DISK_GIB=32      # saved chats on disk per Spark (default 64 nearly filled one of ours)
GRAPHS_MAX=24            # caps cached GPU plans; at the default one Spark slid from 5.1 to 2.3 GiB free in an hour
# KV_SPLIT: we leave the default (0). On our pairs KV_SPLIT=1 would save only ~0.4 GiB.
