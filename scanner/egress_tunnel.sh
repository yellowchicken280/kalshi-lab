#!/bin/bash
# Kalshi egress tunnel: SOCKS5 on 127.0.0.1:11080 via kalshi-egress-1
# (GCP us-west2, Los Angeles). Run by the kalshi-egress-tunnel systemd unit.
# HTTPS_PROXY must be in the environment (the unit loads it from
# /etc/kalshi-egress/proxy.env) for egress_proxyconnect.py to reach the VM.
HATCH_HOME=/home/hatch
exec /usr/bin/ssh -N -D 127.0.0.1:11080 -p 443 \
  -i "$HATCH_HOME/.ssh/id_ed25519" \
  -o ProxyCommand="/usr/bin/python3 $HATCH_HOME/workspace/kalshi/scanner/egress_proxyconnect.py %h %p" \
  -o ExitOnForwardFailure=yes \
  -o ServerAliveInterval=30 -o ServerAliveCountMax=3 \
  -o StrictHostKeyChecking=yes -o BatchMode=yes \
  -o UserKnownHostsFile="$HATCH_HOME/workspace/kalshi/scanner/egress_known_hosts" \
  hatch@34.102.110.135
