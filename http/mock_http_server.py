#!/usr/bin/env python3
"""
Portable stateless HTTP/HTTPS test server.

Configuration (flags take precedence over env vars):
  --host / SERVER_HOST        bind address        (default: 0.0.0.0)
  --http-port / HTTP_PORT     HTTP port           (default: 8080)
  --https-port / HTTPS_PORT   HTTPS port          (default: 8443)
  --cert / TLS_CERT           certificate file    (default: cert.pem)
  --key  / TLS_KEY            private key file    (default: key.pem)
  --no-tls                    disable HTTPS entirely
  --json-logs                 emit logs as JSON lines

Routes:
  GET /           HTML status page
  GET /healthz    JSON health check
  GET /headers    JSON echo of request headers
  GET|POST /echo  JSON echo of method, headers, and body (POST only reads body)
  HEAD *          204 with X-Request-Id
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import signal
import ssl
import subprocess
import sys
import threading
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Dict, Optional, Tuple


LOG_FORMAT = "%(asctime)s %(levelname)s %(message)s"


class _JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        doc = {
            "time": datetime.fromtimestamp(record.created, tz=timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            doc["exception"] = self.formatException(record.exc_info)
        return json.dumps(doc)


def _configure_logging(json_logs: bool) -> logging.Logger:
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(_JsonFormatter() if json_logs else logging.Formatter(LOG_FORMAT))
    logging.root.setLevel(logging.INFO)
    logging.root.addHandler(handler)
    return logging.getLogger("server")



def _env(key: str, default: str) -> str:
    return os.environ.get(key, default)


def _build_config() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Stateless HTTP/HTTPS test server",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--host",       default=_env("SERVER_HOST",  "0.0.0.0"))
    p.add_argument("--http-port",  default=int(_env("HTTP_PORT",  "8080")), type=int)
    p.add_argument("--https-port", default=int(_env("HTTPS_PORT", "8443")), type=int)
    p.add_argument("--cert",       default=_env("TLS_CERT", "cert.pem"))
    p.add_argument("--key",        default=_env("TLS_KEY",  "key.pem"))
    p.add_argument("--no-tls",     action="store_true",
                   help="disable HTTPS even if cert/key are present")
    p.add_argument("--json-logs",  action="store_true",
                   help="emit log lines as JSON")
    return p.parse_args()



def _certs_exist(cert: str, key: str) -> bool:
    return os.path.isfile(cert) and os.path.isfile(key)


def _generate_cert(cert: str, key: str, logger: logging.Logger) -> bool:
    """Generate a self-signed certificate. Returns True on success."""
    cmd = [
        "openssl", "req", "-x509",
        "-newkey", "rsa:2048",
        "-nodes",
        "-keyout", key,
        "-out",    cert,
        "-days",   "365",
        "-subj",   "/CN=localhost",
    ]
    try:
        subprocess.run(
            cmd, check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        logger.info("Generated self-signed certificate: %s / %s", cert, key)
        return True
    except FileNotFoundError:
        logger.warning("openssl not found — HTTPS disabled")
    except subprocess.CalledProcessError:
        logger.warning("openssl failed — HTTPS disabled")
    return False


def _build_ssl_context(cert: str, key: str) -> ssl.SSLContext:
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile=cert, keyfile=key)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    # Prefer ALPN h2/http1.1 where the interpreter supports it
    try:
        ctx.set_alpn_protocols(["http/1.1"])
    except AttributeError:
        pass
    return ctx



class _Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version   = "StatelessServer/2.0"
    sys_version      = ""          # suppress Python version disclosure

    _logger: logging.Logger = logging.getLogger("server")
    _scheme: str = "http"


    def log_message(self, fmt: str, *args: object) -> None:  # noqa: D401
        pass  # all logging is done inside the do_* methods


    def _request_id(self) -> str:
        return uuid.uuid4().hex[:12]

    def _now(self) -> str:
        return datetime.now(timezone.utc).isoformat()

    def _send(
        self,
        code: int,
        content_type: str,
        body: bytes,
        extra: Optional[Dict[str, str]] = None,
    ) -> None:
        self.send_response(code)
        self.send_header("Date", self.date_time_string())
        self.send_header("Server", self.server_version)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, code: int, payload: object, extra: Optional[Dict[str, str]] = None) -> None:
        body = json.dumps(payload, indent=2, sort_keys=True).encode()
        self._send(code, "application/json; charset=utf-8", body, extra)

    def _html(self, code: int, body: str, extra: Optional[Dict[str, str]] = None) -> None:
        self._send(code, "text/html; charset=utf-8", body.encode(), extra)

    def _read_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", 0) or 0)
        return self.rfile.read(length) if length > 0 else b""


    def _route(self) -> None:
        rid  = self._request_id()
        now  = self._now()
        path = self.path.split("?", 1)[0]  # strip query string for routing

        self._logger.info(
            "[%s] %s %s from %s via %s",
            rid, self.command, self.path,
            self.client_address[0], self._scheme,
        )

        if path == "/healthz":
            return self._json(200, {
                "status": "ok",
                "request_id": rid,
                "scheme": self._scheme,
                "time": now,
            }, extra={"X-Request-Id": rid})

        if path == "/headers":
            return self._json(200, {
                "headers": dict(self.headers),
                "request_id": rid,
                "scheme": self._scheme,
                "time": now,
            }, extra={"X-Request-Id": rid})

        if path == "/echo":
            body_bytes = self._read_body()
            body_text: object
            try:
                body_text = json.loads(body_bytes) if body_bytes else None
            except (ValueError, UnicodeDecodeError):
                body_text = body_bytes.decode("utf-8", errors="replace") or None
            return self._json(200, {
                "method": self.command,
                "path": self.path,
                "scheme": self._scheme,
                "headers": dict(self.headers),
                "body": body_text,
                "request_id": rid,
                "time": now,
            }, extra={"X-Request-Id": rid})

        html = (
            "<!doctype html><html><head>"
            '<meta charset="utf-8"><title>Server OK</title>'
            "</head><body>"
            "<h1>Server OK</h1>"
            f"<p>Time: {now}</p>"
            f"<p>Scheme: {self._scheme}</p>"
            f"<p>Path: {self.path}</p>"
            f"<p>Protocol: {self.request_version}</p>"
            f"<p>Request-ID: {rid}</p>"
            "</body></html>"
        )
        self._html(
            200, html,
            extra={"X-Request-Id": rid, "Cache-Control": "no-store"},
        )


    def do_GET(self)  -> None: self._route()
    def do_POST(self) -> None: self._route()
    def do_PUT(self)  -> None: self._route()
    def do_PATCH(self)-> None: self._route()

    def do_HEAD(self) -> None:
        rid = self._request_id()
        self._logger.info(
            "[%s] HEAD %s from %s", rid, self.path, self.client_address[0]
        )
        self.send_response(204)
        self.send_header("X-Request-Id", rid)
        self.send_header("Content-Length", "0")
        self.send_header("Connection", "close")
        self.end_headers()


def _handler_factory(scheme: str, logger: logging.Logger) -> type:
    """Return a Handler subclass pre-bound to the given scheme and logger."""
    return type("Handler", (_Handler,), {"_scheme": scheme, "_logger": logger})



class _Server(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def _make_http_server(host: str, port: int, logger: logging.Logger) -> _Server:
    return _Server((host, port), _handler_factory("http", logger))


def _make_https_server(
    host: str, port: int, cert: str, key: str, logger: logging.Logger
) -> Optional[_Server]:
    try:
        ctx = _build_ssl_context(cert, key)
    except ssl.SSLError as exc:
        logger.warning("Cannot load TLS certs (%s) — HTTPS disabled", exc)
        return None

    srv = _Server((host, port), _handler_factory("https", logger))
    srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
    return srv


def _serve(server: _Server, label: str, logger: logging.Logger) -> None:
    host, port = server.server_address[:2]
    logger.info("%s listening on %s:%s", label, host, port)
    try:
        server.serve_forever(poll_interval=0.5)
    except Exception:
        logger.exception("%s crashed", label)
    finally:
        server.server_close()
        logger.info("%s stopped", label)



def _install_shutdown(servers: list[_Server], logger: logging.Logger) -> None:
    """Register SIGINT/SIGTERM handlers; skip signals unavailable on Windows."""

    def _shutdown(*_: object) -> None:
        logger.info("Shutdown requested")
        for s in servers:
            threading.Thread(target=s.shutdown, daemon=True).start()

    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            signal.signal(sig, _shutdown)
        except (OSError, ValueError):
            pass



def main() -> None:
    cfg    = _build_config()
    logger = _configure_logging(cfg.json_logs)

    tls_ready = False
    if not cfg.no_tls:
        if _certs_exist(cfg.cert, cfg.key):
            logger.info("Using existing TLS certificates")
            tls_ready = True
        else:
            tls_ready = _generate_cert(cfg.cert, cfg.key, logger)

    servers: list[_Server]  = []
    threads: list[threading.Thread] = []

    http_srv = _make_http_server(cfg.host, cfg.http_port, logger)
    servers.append(http_srv)

    https_srv: Optional[_Server] = None
    if tls_ready:
        https_srv = _make_https_server(
            cfg.host, cfg.https_port, cfg.cert, cfg.key, logger
        )
        if https_srv:
            servers.append(https_srv)

    _install_shutdown(servers, logger)

    for srv, label in zip(
        [http_srv] + ([https_srv] if https_srv else []),
        ["HTTP"]    + (["HTTPS"]  if https_srv else []),
    ):
        t = threading.Thread(target=_serve, args=(srv, label, logger), daemon=True)
        threads.append(t)
        t.start()

    for t in threads:
        t.join()


if __name__ == "__main__":
    try:
        main()
    except PermissionError as exc:
        logging.getLogger("server").error("Permission denied: %s", exc)
        sys.exit(1)
    except KeyboardInterrupt:
        pass
