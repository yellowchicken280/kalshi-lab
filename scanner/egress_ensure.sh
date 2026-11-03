#!/bin/bash
# egress_ensure.sh — idempotent: make sure the Kalshi CA egress tunnel exists and is up.
#
# Why this exists: /etc is wiped on VM replacement, which deletes the
# kalshi-egress-tunnel systemd unit, its proxy env file, and any local
# SSH state. The tunnel then stays down and kalshi_client's fail-loud
# prod routing refuses every live read. Run this at the start of any job
# that needs prod Kalshi access (the 2h thesis watch does); it reinstalls
# everything from persistent sources and is a no-op when the tunnel is
# already healthy.
#
# Persistent inputs (all under /home/hatch, which survives replacement):
#   scanner/egress_tunnel.sh       — the ssh -N -D invocation (points ssh at
#                                    scanner/egress_known_hosts via
#                                    UserKnownHostsFile, so no key copying)
#   scanner/egress_proxyconnect.py — CONNECT-through-platform-proxy helper
#   scanner/egress_known_hosts     — pinned ED25519 host key of kalshi-egress-1
#                                    (verified 2026-10-21: GCP API confirmed the
#                                    instance RUNNING at 34.102.110.135)
#   ~/.ssh/id_ed25519              — client key authorized on the VM
# Ephemeral outputs (rebuilt here): /etc/kalshi-egress/proxy.env,
#   /etc/systemd/system/kalshi-egress-tunnel.service
set -euo pipefail
umask 077
REPO=/home/hatch/workspace/kalshi
PORT=11080

# A listening socket is NOT proof the tunnel serves: a freshly restarted
# ssh accepts TCP before the handshake completes, and a wedged session can
# hold the port while SOCKS is dead. Seen 2026-11-02 23:12 PT: nc -z passed
# the fast path, then live_trade.py refused "127.0.0.1:11080 not accepting
# connections" — the ensure script had false-passed on a dead tunnel.
# Prove it with a real SOCKS5 request instead. Without --fail, curl exits 0
# on ANY received HTTP response (2xx/3xx/4xx/5xx, including Cloudflare
# 504/520-526) and non-zero only on transport/proxy/TLS failure or timeout
# — so the exit code alone is the signal; no status whitelist.
# tunnel_ok retries 3x so one latency spike cannot trigger a needless
# tunnel restart (root caller) or a permission-denied abort (non-root
# caller, which cannot take the lock below).
socks_ok() {
    curl -s -o /dev/null --socks5-hostname 127.0.0.1:"$PORT" --max-time 5 \
        https://api.elections.kalshi.com/trade-api/v2/exchange/status
}

tunnel_ok() {
    for _ in 1 2 3; do
        if socks_ok; then
            return 0
        fi
        sleep 1
    done
    return 1
}

# Fast path before taking the lock: the lock file lives in root-owned /run,
# so a non-root caller can still succeed here when the tunnel is healthy.
if tunnel_ok; then
    exit 0
fi

# Serialize installers: a second caller waits, then re-checks the port
# (the first may have finished the install while it waited).
# Single probe here: the pre-lock tunnel_ok already retried 3x, so this
# only needs to catch a peer having fixed it during the wait.
exec 9>/run/kalshi-egress-ensure.lock
flock 9
if socks_ok; then
    exit 0
fi

if [ -z "${HTTPS_PROXY:-}" ]; then
    echo "egress_ensure: HTTPS_PROXY not set in environment" >&2
    exit 1
fi
for f in "$REPO/scanner/egress_tunnel.sh" "$REPO/scanner/egress_proxyconnect.py" \
         "$REPO/scanner/egress_known_hosts" /home/hatch/.ssh/id_ed25519; do
    [ -r "$f" ] || { echo "egress_ensure: missing persistent input $f" >&2; exit 1; }
done

# Proxy credentials for the ProxyCommand (root-only; rebuilt after wipes).
mkdir -p /etc/kalshi-egress
printf 'HTTPS_PROXY=%s\n' "$HTTPS_PROXY" > /etc/kalshi-egress/proxy.env
chmod 600 /etc/kalshi-egress/proxy.env

# Systemd unit (idempotent rewrite).
cat > /etc/systemd/system/kalshi-egress-tunnel.service <<'UNIT'
[Unit]
Description=Kalshi CA egress SSH tunnel (SOCKS5 127.0.0.1:11080 via GCP us-west2)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
EnvironmentFile=/etc/kalshi-egress/proxy.env
ExecStart=/home/hatch/workspace/kalshi/scanner/egress_tunnel.sh
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
# restart (not start): an already-active unit in auto-restart backoff would
# otherwise ignore the rewritten proxy.env.
systemctl enable kalshi-egress-tunnel
systemctl restart kalshi-egress-tunnel

# Wait for the CONNECT + SSH handshake (can take ~10-20s through the proxy).
# Poll the real SOCKS check, not nc -z: the socket listens before the
# handshake completes, so a port check would declare victory too early.
for _ in $(seq 1 40); do
    if socks_ok; then
        exit 0
    fi
    sleep 1
done
echo "egress_ensure: tunnel did not come up within 60s" >&2
systemctl status kalshi-egress-tunnel --no-pager 2>&1 | tail -5 >&2 || true
exit 1
