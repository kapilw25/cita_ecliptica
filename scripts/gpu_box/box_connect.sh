#!/bin/bash
# ssh ProxyCommand: joins stdin and stdout to the first address of the GPU box that answers (its line switches between addresses, Dec 27 2026).
#   ProxyCommand /workspace/cita_ecliptica/scripts/gpu_box/box_connect.sh %p 103.42.30.81 23.246.154.113 198.44.181.34
set -u
port=$1; shift
for a in "$@"; do
    if nc -z -w 6 "$a" "$port" 2>/dev/null; then exec nc "$a" "$port"; fi
done
echo "box_connect: no address answers on port $port: $*" >&2
exit 1
