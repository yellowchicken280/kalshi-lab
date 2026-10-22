"""Minimal signed Kalshi API client (demo + prod).

Auth: Kalshi requires every request to be signed. Message = timestamp_ms + METHOD + path,
signed with RSA-PSS (SHA256, MGF1-SHA256, max salt) and base64-encoded into headers.
Docs: https://docs.kalshi.com

Egress (prod only): this VM's direct traffic exits via a proxy pool that
geolocates to NY / Washington DC, and Kalshi 403s whole market categories
(Sports, Elections, Politics, ...) for "Washington" sessions. Prod
sessions therefore MUST route through the California egress tunnel
(SSH SOCKS5 via the kalshi-egress-1 VM in GCP us-west2 / Los Angeles,
systemd unit kalshi-egress-tunnel): if 127.0.0.1:11080 is not accepting
connections at construction time, prod construction FAILS LOUDLY rather
than silently falling back to the DC path. Set KALSHI_EGRESS_OFF=1 to
deliberately use the direct path anyway. Demo sessions never use it.
"""
import base64
import json
import os
import socket
import time
from pathlib import Path

import requests
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

HOSTS = {
    "demo": "https://demo-api.kalshi.co",
    "prod": "https://api.elections.kalshi.com",
}

KEY_DIR = Path.home() / ".kalshi"

EGRESS_HOST, EGRESS_PORT = "127.0.0.1", 11080
EGRESS_SOCKS = f"socks5h://{EGRESS_HOST}:{EGRESS_PORT}"


def _egress_port_open():
    try:
        with socket.create_connection((EGRESS_HOST, EGRESS_PORT), timeout=2):
            return True
    except OSError:
        return False


class KalshiClient:
    def __init__(self, env="demo", key_id=None, key_path=None):
        if env not in HOSTS:
            raise ValueError(f"env must be one of {list(HOSTS)}")
        self.env = env
        self.base = HOSTS[env]
        self.key_id = key_id or self._load_key_id(env)
        key_path = Path(key_path or KEY_DIR / f"{env}-key.pem")
        with open(key_path, "rb") as f:
            self.private_key = serialization.load_pem_private_key(f.read(), password=None)
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json"})
        if env == "prod" and os.environ.get("KALSHI_EGRESS_OFF") != "1":
            if _egress_port_open():
                # trust_env=False is load-bearing: with it True, requests
                # lets the HTTPS_PROXY env var override session.proxies
                # and prod traffic silently exits via the DC proxy pool.
                self.session.trust_env = False
                self.session.proxies = {"http": EGRESS_SOCKS,
                                        "https": EGRESS_SOCKS}
            else:
                raise RuntimeError(
                    "prod requires the CA egress tunnel (127.0.0.1:11080 "
                    "not accepting connections); refusing the direct/DC "
                    "path. Start kalshi-egress-tunnel or set "
                    "KALSHI_EGRESS_OFF=1 to override deliberately.")

    @staticmethod
    def _load_key_id(env):
        cfg = Path(__file__).parent / "config.json"
        if cfg.exists():
            return json.loads(cfg.read_text())["key_ids"][env]
        raise ValueError("no key id: pass key_id or create config.json")

    def _auth_headers(self, method, path):
        ts = str(int(time.time() * 1000))
        message = (ts + method.upper() + path).encode("utf-8")
        signature = self.private_key.sign(
            message,
            padding.PSS(mgf=padding.MGF1(hashes.SHA256()),
                        salt_length=padding.PSS.MAX_LENGTH),
            hashes.SHA256(),
        )
        return {
            "KALSHI-ACCESS-KEY": self.key_id,
            "KALSHI-ACCESS-TIMESTAMP": ts,
            "KALSHI-ACCESS-SIGNATURE": base64.b64encode(signature).decode("utf-8"),
        }

    def _request(self, method, path, params=None, body=None):
        # NOTE: Kalshi signs the path; query params are passed via `params`
        # and are NOT part of the signed path for these read endpoints.
        headers = self._auth_headers(method, path)
        resp = self.session.request(method, self.base + path, headers=headers,
                                    params=params,
                                    data=json.dumps(body) if body is not None else None,
                                    timeout=20)
        try:
            data = resp.json()
        except Exception:
            data = {"_raw": resp.text}
        if resp.status_code >= 400:
            raise RuntimeError(f"{method} {path} -> {resp.status_code}: {data}")
        return data

    # ---- public (no auth needed, but harmless to sign) ----
    def exchange_status(self):
        r = self.session.get(self.base + "/trade-api/v2/exchange/status",
                             timeout=20)
        r.raise_for_status()
        return r.json()

    # ---- authed reads ----
    def get_balance(self):
        return self._request("GET", "/trade-api/v2/portfolio/balance")

    def get_positions(self, **params):
        return self._request("GET", "/trade-api/v2/portfolio/positions", params=params)

    def list_events(self, **params):
        return self._request("GET", "/trade-api/v2/events", params=params)

    def list_markets(self, **params):
        return self._request("GET", "/trade-api/v2/markets", params=params)

    def get_market(self, ticker):
        return self._request("GET", f"/trade-api/v2/markets/{ticker}")

    def get_orderbook(self, ticker, depth=10):
        return self._request("GET", f"/trade-api/v2/markets/{ticker}/orderbook",
                             params={"depth": depth})

    # ---- authed writes (demo paper-trading only; see paper_trade.py limits) ----
    def create_order(self, ticker, side, action, count, type="limit",
                     yes_price=None, no_price=None, **kw):
        """V2 order endpoint. side=yes|no, action=buy|sell.
        V2 quotes everything from the YES leg: bid=buy YES, ask=sell YES."""
        if side == "yes":
            v2_side = "bid" if action == "buy" else "ask"
            price_c = yes_price
        else:
            # buy NO @ p  == sell YES @ (100-p); sell NO @ p == buy YES @ (100-p)
            v2_side = "ask" if action == "buy" else "bid"
            if no_price is None:
                raise ValueError("no_price required for side=no")
            price_c = 100 - no_price
        if price_c is None or not (1 <= price_c <= 99):
            raise ValueError(f"bad limit price: {price_c}")
        body = {
            "ticker": ticker,
            "side": v2_side,
            "type": type,
            "count": f"{count:.2f}",
            "price": f"{price_c / 100:.4f}",
            "time_in_force": "good_till_canceled",
            "self_trade_prevention_type": "taker_at_cross",
        }
        body.update(kw)
        return self._request("POST", "/trade-api/v2/portfolio/events/orders",
                             body=body)

    def cancel_order(self, order_id):
        return self._request(
            "DELETE", f"/trade-api/v2/portfolio/orders/{order_id}")

    def get_order(self, order_id):
        return self._request(
            "GET", f"/trade-api/v2/portfolio/orders/{order_id}")
