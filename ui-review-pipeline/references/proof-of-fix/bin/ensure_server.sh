#!/bin/bash
# Check the target app is serving and healthy before a capture.
# Usage: ensure_server.sh <before|after>
# Exit 0 = healthy; exit 4 = SERVER_NOT_RUNNING.
#
# 2026-12-03 用户口径：agent 默认不自己启动服务器。本脚本只做健康检查——
# 服务器在跑就复用；不在跑就报告（stderr 给出用户需要执行的启动命令），
# 由用户手动启动后重跑。脚本不得 kill 端口、不得代起服务、不得重启。
# （demo/selftest 场景由 selftest.sh 自己把 demo server 起好再跑管线。）
set -uo pipefail
ROOT="${POF_ROOT:-$PWD}"
CFG="$ROOT/.proof-of-fix/config.json"
PHASE="${1:-before}"
# One read, path passed as argv. Interpolating $CFG into `python3 -c` (as this
# did) breaks on any project path containing a quote, and is the pattern the
# rest of the pipeline forbids. NUL-delimited so any value survives verbatim.
CFGV=()
while IFS= read -r -d '' v; do CFGV+=("$v"); done < <(python3 - "$CFG" <<'PY'
import json, sys
c = json.load(open(sys.argv[1]))
for v in (c["port"], c["base_url"].rstrip("/"), c.get("health_path", "/"),
          c.get("app_dir", "."), c["dev_cmd"]):
    sys.stdout.write(f"{v}\0")
PY
)
if [[ ${#CFGV[@]} -ne 5 ]]; then
  echo "config unreadable or missing port/base_url/dev_cmd: $CFG" >&2
  exit 4
fi
PORT="${CFGV[0]}"; BASE="${CFGV[1]}"; HEALTH="$BASE${CFGV[2]}"
APP="$ROOT/${CFGV[3]}"; DEV="${CFGV[4]}"

if curl -sf -m 3 -o /dev/null "$HEALTH"; then
  exit 0
fi

echo "SERVER_NOT_RUNNING — agent 不自己启动服务器（2026-12-03 用户口径）。请用户手动起好后再重跑：" >&2
echo "  cd $APP && $DEV        # 端口 $PORT，健康检查 $HEALTH" >&2
exit 4
