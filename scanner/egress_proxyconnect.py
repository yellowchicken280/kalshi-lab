#!/usr/bin/env python3
"""ProxyCommand helper for ssh: CONNECT through the platform HTTP proxy.

The sandbox VM can only reach the internet via the HTTP proxy named in the
HTTPS_PROXY env var (credentials embedded). OpenBSD nc's proxy auth is not
usable non-interactively, so this does the CONNECT itself: it reads the proxy
URL from the environment at runtime (never hardcode or log it), issues
CONNECT <host>:<port> with Basic auth, then relays stdin/stdout raw.

Usage (from ssh):  ProxyCommand="python3 egress_proxyconnect.py %h %p"
"""
import base64
import os
import select
import socket
import sys
from urllib.parse import unquote, urlparse


def main() -> int:
    host, port = sys.argv[1], int(sys.argv[2])
    proxy_url = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy")
    if not proxy_url:
        print("egress_proxyconnect: HTTPS_PROXY not set", file=sys.stderr)
        return 1
    u = urlparse(proxy_url)
    proxy_port = u.port or 80
    sock = socket.create_connection((u.hostname, proxy_port), timeout=30)
    lines = [f"CONNECT {host}:{port} HTTP/1.1", f"Host: {host}:{port}"]
    if u.username:
        raw = f"{unquote(u.username)}:{unquote(u.password or '')}".encode()
        lines.append("Proxy-Authorization: Basic "
                     + base64.b64encode(raw).decode())
    sock.sendall(("\r\n".join(lines) + "\r\n\r\n").encode())
    buf = b""
    while b"\r\n\r\n" not in buf:
        chunk = sock.recv(4096)
        if not chunk:
            print("egress_proxyconnect: proxy closed during CONNECT",
                  file=sys.stderr)
            return 1
        buf += chunk
        if len(buf) > 65536:
            print("egress_proxyconnect: proxy response header too large",
                  file=sys.stderr)
            return 1
    status = buf.split(b"\r\n", 1)[0].decode("latin1")
    parts = status.split()
    if len(parts) < 2 or parts[1] != "200":
        print(f"egress_proxyconnect: CONNECT refused: {status}",
              file=sys.stderr)
        return 1
    leftover = buf.split(b"\r\n\r\n", 1)[1]
    if leftover:
        sys.stdout.buffer.write(leftover)
        sys.stdout.buffer.flush()
    # Relay: stdin -> socket, socket -> stdout. The socket keeps the 30s
    # timeout from create_connection: sendall then fails loudly on a
    # stalled connection instead of hanging forever or dying with
    # BlockingIOError, and select() says when a recv returns immediately.
    # stdin EOF means ssh is done with us: exit.
    stdin_fd = sys.stdin.buffer.fileno()
    watched = [sock, stdin_fd]
    while True:
        r, _, _ = select.select(watched, [], [])
        for fd in r:
            if fd is sock:
                data = sock.recv(65536)
                if not data:
                    return 0
                sys.stdout.buffer.write(data)
                sys.stdout.buffer.flush()
            else:
                data = os.read(stdin_fd, 65536)
                if not data:
                    return 0
                sock.sendall(data)


if __name__ == "__main__":
    sys.exit(main())
