#!/usr/bin/env bash
# Provision an E2B box for the frontier-harbor QM cells (idempotent). No secrets are printed.
set -uo pipefail
log(){ echo "[setup $(date -u +%H:%M:%S)] $*"; }
P="${HTTPS_PROXY:?}"
export DEBIAN_FRONTEND=noninteractive PATH=$HOME/.bun/bin:$HOME/.local/bin:$PATH
mkdir -p ~/workspace && cd ~/workspace
log "disk: $(df -h / | awk 'NR==2{print $4" free of "$2}') mem: $(free -g | awk 'NR==2{print $2"G"}') cpus: $(nproc)"
# 1. docker
if ! command -v dockerd >/dev/null; then
  sudo rm -f /etc/apt/sources.list.d/nodesource*
  printf 'Acquire::http::Proxy "%s"; Acquire::https::Proxy "%s";\n' "$P" "$P" | sudo tee /etc/apt/apt.conf.d/99proxy >/dev/null
  . /etc/os-release
  if [ "$ID" = debian ]; then
    # Debian images: Docker's own repo, pinned to the engine and compose versions the Ubuntu boxes ran (29.1.3, 2.40.3)
    sudo install -m 0755 -d /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/debian/gpg | sudo tee /etc/apt/keyrings/docker.asc >/dev/null
    echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/debian $VERSION_CODENAME stable" | sudo tee /etc/apt/sources.list.d/docker.list >/dev/null
    sudo apt-get update -qq >/tmp/apt.log 2>&1
    V="5:29.1.3-1~debian.12~$VERSION_CODENAME"
    sudo apt-get install -y -qq --no-install-recommends docker-ce=$V docker-ce-cli=$V containerd.io docker-compose-plugin=2.40.3-1~debian.12~$VERSION_CODENAME iptables >>/tmp/apt.log 2>&1 || { log "apt failed: $(tail -n 3 /tmp/apt.log)"; exit 1; }
  else
    sudo apt-get update -qq >/tmp/apt.log 2>&1
    sudo apt-get install -y -qq docker.io docker-compose-v2 iptables >>/tmp/apt.log 2>&1 || { log "apt failed: $(tail -n 3 /tmp/apt.log)"; exit 1; }
  fi
  sudo pkill -x dockerd 2>/dev/null; sudo pkill -x containerd 2>/dev/null; sleep 2
fi
if ! pgrep -x dockerd >/dev/null; then
  sudo sh -c "HTTPS_PROXY=$P HTTP_PROXY=$P NO_PROXY=localhost,127.0.0.1 nohup setsid dockerd >/tmp/dockerd.log 2>&1 &"
fi
for i in $(seq 60); do sudo docker info >/dev/null 2>&1 && break; sleep 1; done
sudo chmod 666 /var/run/docker.sock
log "$(docker info --format 'docker {{.ServerVersion}} {{.Driver}}' 2>&1 | head -1)"; docker compose version --short || exit 1
# 2. swap as a safety net for memory spikes
if ! grep -q swapfile /proc/swaps 2>/dev/null; then
  avail=$(df -BG --output=avail / | tail -1 | tr -dc 0-9)
  if [ "${avail:-0}" -ge 11 ]; then (sudo fallocate -l 3G /swapfile && sudo chmod 600 /swapfile && sudo mkswap -q /swapfile && sudo swapon /swapfile) >/dev/null 2>&1 && log "swap 3G on" || log "swap unavailable"; fi
fi
# 3. tools
command -v bun >/dev/null || curl -fsSL https://bun.sh/install | bash -s "bun-v1.4.5" >/tmp/bun.log 2>&1
command -v gost >/dev/null || { V=3.2.6; curl -fsSL -o /tmp/gost.tgz "https://github.com/go-gost/gost/releases/download/v$V/gost_${V}_linux_amd64.tar.gz" && tar -C /tmp -xzf /tmp/gost.tgz gost && sudo mv /tmp/gost /usr/local/bin/; }
command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/0.13.4/install.sh | UV_NO_MODIFY_PATH=1 sh >/tmp/uv.log 2>&1
log "bun $(bun --version) $(gost -V 2>&1 | head -1 | cut -c1-20) $(uv --version)"
# 4. repos, Harbor 0.24.0 from the hashed lock, bun deps
[ -d g-harness-evals ] || { git clone -q --depth 1 -b sanity/tb21-qm-gateway https://github.com/farzaank/g-harness-evals && rm -rf g-harness-evals/docs; } || exit 1
[ -d tb41 ] || git clone -q --depth 1 -b v4.1.0 https://github.com/harbor-framework/terminal-bench tb41 2>/dev/null || exit 1
[ -x ~/.fh-venv/bin/harbor ] || { uv venv -q -p 3.12 ~/.fh-venv && VIRTUAL_ENV=~/.fh-venv uv pip install -q --require-hashes --only-binary :all: -r g-harness-evals/scripts/frontier-harbor/harbor-requirements.txt; } || exit 1
(cd g-harness-evals && bun install --frozen-lockfile >/tmp/buninstall.log 2>&1) || exit 1
log "harbor $(~/.fh-venv/bin/python -c 'import importlib.metadata as m;print(m.version("harbor"))') shim-patched=$(grep -c CapDrop g-harness-evals/scripts/frontier-harbor/qm-docker-shim.sh)"
# 4b. local-only: let qm-call.mjs pass a turn deadline (turn <thread-ref> [turnWallClockMs])
python3 - <<'PY'
p='g-harness-evals/scripts/frontier-harbor/qm-call.mjs'; s=open(p).read()
if 'turnWallClockMs' not in s:
    a="} else if (mode === 'turn' && rest.length === 1) {"
    b="text: await stdin() });"
    assert a in s and b in s
    s=s.replace(a,"} else if (mode === 'turn' && (rest.length === 1 || rest.length === 2)) {").replace(b,"text: await stdin(), ...(rest[1] ? { turnWallClockMs: Number(rest[1]) } : {}) });")
    open(p,'w').write(s)
PY
grep -q turnWallClockMs g-harness-evals/scripts/frontier-harbor/qm-call.mjs || exit 1
# 5. transparent egress for containers through the sandbox egress proxy, with Garry's blocklist
if ! pgrep -x gost >/dev/null; then
  U=$(python3 -c 'import sys,urllib.parse as u;p=u.urlparse(sys.argv[1]);print(u.unquote(p.username or ""));print(u.unquote(p.password or ""));print(p.hostname);print(p.port or 443)' "$P"); set -- $U
  sudo mkdir -p /etc/gost; sudo cp g-harness-evals/scripts/frontier-harbor/egress-sidecar/blocklist.txt /etc/gost/blocklist.txt
  sudo tee /etc/gost/gost.yaml >/dev/null <<YAML
services:
  - name: red
    addr: ":12399"
    bypass: blocklist
    handler:
      type: red
      chain: up
      metadata: {sniffing: true, sniffing.timeout: 5s, sniffing.fallback: true, readTimeout: 900s}
    listener:
      type: red
chains:
  - name: up
    hops:
      - name: h0
        nodes:
          - name: egress
            addr: "$3:$4"
            connector: {type: http, auth: {username: "$1", password: "$2"}}
            dialer: {type: tls, tls: {serverName: "$3"}}
bypasses:
  - name: blocklist
    whitelist: false
    file:
      path: /etc/gost/blocklist.txt
YAML
  sudo chmod 600 /etc/gost/gost.yaml; sudo sh -c 'nohup setsid gost -C /etc/gost/gost.yaml >/tmp/gost.log 2>&1 &'; sleep 2
fi
sudo iptables -t nat -N EGRESS 2>/dev/null; sudo iptables -t nat -F EGRESS
for n in 172.16.0.0/12 10.0.0.0/8 192.168.0.0/16 127.0.0.0/8; do sudo iptables -t nat -A EGRESS -d $n -j RETURN; done
sudo iptables -t nat -A EGRESS -p tcp -j REDIRECT --to-ports 12399
sudo iptables -t nat -C PREROUTING -s 172.16.0.0/12 -j EGRESS 2>/dev/null || sudo iptables -t nat -I PREROUTING 1 -s 172.16.0.0/12 -j EGRESS
# 6. QM images at both commits (Garry's harnesses/qm/Dockerfile), Postgres by digest
NODE=$(sed -n 's/^ARG NODE_IMAGE=//p' g-harness-evals/harnesses/qm/Dockerfile | head -1)
PG=$(jq -r .harnesses.qm.postgres_image g-harness-evals/scripts/frontier-harbor/pin.json)
pull(){ for i in 1 2 3 4 5 6; do docker pull -q "$1" >/dev/null 2>/tmp/pull.err && return 0; log "pull retry $i: $(tail -n 1 /tmp/pull.err | cut -c1-120)"; sleep $((i*45)); done; return 1; }
pull "$NODE" || exit 1; pull "$PG" || exit 1
e1=$(docker run --rm "$NODE" sh -c 'wget -q -T 20 -O /dev/null https://registry.npmjs.org/ && echo ok || echo fail' 2>/dev/null | tail -1)
e2=$(docker run --rm "$NODE" sh -c 'wget -q -T 20 -O /dev/null https://api.anthropic.com/ 2>/dev/null && echo reachable || echo refused' 2>/dev/null | tail -1)
log "container egress: npm=$e1 api.anthropic.com=$e2"
build(){ C=$1; V=$2; S=${C:0:12}; docker image inspect harness-eval/qm:$S >/dev/null 2>&1 && return 0; (cd g-harness-evals/harnesses/qm && docker build -q --build-arg QM_COMMIT=$C --build-arg QM_VERSION=$V@$S --target src -t harness-eval/qm-src:$S -f Dockerfile . && docker build -q --build-arg QM_COMMIT=$C --build-arg QM_VERSION=$V@$S -t harness-eval/qm:$S -f Dockerfile .) >/tmp/build-$S.log 2>&1; }
build e03c8f6643e234b119e96b514855f83a5a73a23a farzaan/coding-pack-2-parity; r1=$?; r2=0
docker image prune -f >/dev/null 2>&1
log "builds: coding-pack-2 rc=$r1; images: $(docker images --format '{{.Repository}}:{{.Tag}}' | grep -c harness-eval/qm) of 2; disk free $(df -h / | awk 'NR==2{print $4}')"
[ "$r1" = 0 ] && [ "$r2" = 0 ] && [ "$e1" = ok ] && [ "$e2" = refused ] && log "SETUP-OK" || { log "SETUP-FAILED"; tail -n 5 /tmp/build-*.log 2>/dev/null | cut -c1-200; exit 1; }
