import html
import os
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

HOSTNAME = os.environ["TOYLLM_TAILNET_HOST"]
PORT = int(os.environ.get("TOYLLM_PORTAL_PORT", "8512"))

ROUTES = {
    "/myFinance": f"https://{HOSTNAME}:8443/",
    "/myFinance/": f"https://{HOSTNAME}:8443/",
    "/jellyfin": f"https://{HOSTNAME}:8444/",
    "/jellyfin/": f"https://{HOSTNAME}:8444/",
    "/toyllm": f"https://{HOSTNAME}:8445/",
    "/toyllm/": f"https://{HOSTNAME}:8445/",
}


def portal_html() -> bytes:
    cards = [
        ("myFinance", "/myFinance", "Private household finance dashboard"),
        ("Jellyfin", "/jellyfin", "Private media server"),
        ("ToyLLM", "/toyllm", "Applied LLM learning application"),
    ]
    rendered_cards = "\n".join(
        f"""
        <a class="card" href="{html.escape(path)}">
          <strong>{html.escape(name)}</strong>
          <span>{html.escape(description)}</span>
        </a>
        """
        for name, path, description in cards
    )
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Arushi Mac · Tailnet Apps</title>
    <style>
      :root {{
        color-scheme: light dark;
        font-family: Inter, ui-sans-serif, system-ui, sans-serif;
        --bg: #f5f4ef;
        --text: #20201d;
        --muted: #68675f;
        --card: #ffffff;
        --line: #d9d6cb;
        --accent: #5546b8;
      }}
      * {{ box-sizing: border-box; }}
      body {{
        margin: 0;
        min-height: 100vh;
        background: var(--bg);
        color: var(--text);
      }}
      main {{
        width: min(760px, calc(100% - 32px));
        margin: 0 auto;
        padding: 72px 0;
      }}
      h1 {{
        margin: 0 0 12px;
        font-family: Georgia, serif;
        font-size: clamp(2.5rem, 8vw, 4.8rem);
        letter-spacing: -0.05em;
      }}
      p {{ color: var(--muted); font-size: 1.08rem; }}
      .grid {{
        display: grid;
        gap: 14px;
        margin-top: 40px;
      }}
      .card {{
        display: grid;
        gap: 5px;
        padding: 20px 22px;
        border: 1px solid var(--line);
        border-radius: 14px;
        background: var(--card);
        color: var(--text);
        text-decoration: none;
      }}
      .card:hover {{
        border-color: var(--accent);
        transform: translateY(-1px);
      }}
      .card strong {{ font-size: 1.15rem; }}
      .card span {{ color: var(--muted); }}
      footer {{ margin-top: 40px; color: var(--muted); font-size: .9rem; }}
      @media (prefers-color-scheme: dark) {{
        :root {{
          --bg: #171715;
          --text: #eeece5;
          --muted: #aaa79d;
          --card: #22221f;
          --line: #44423c;
          --accent: #b7adff;
        }}
      }}
    </style>
  </head>
  <body>
    <main>
      <h1>Tailnet apps</h1>
      <p>Private services available from {html.escape(HOSTNAME)}.</p>
      <section class="grid">{rendered_cards}</section>
      <footer>Available only through the configured Tailscale tailnet.</footer>
    </main>
  </body>
</html>""".encode()


class PortalHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        self._handle(send_body=True)

    def do_HEAD(self) -> None:
        self._handle(send_body=False)

    def _handle(self, send_body: bool) -> None:
        path = urlsplit(self.path).path
        if path == "/healthz":
            self._send(
                HTTPStatus.OK,
                b"ok\n",
                "text/plain; charset=utf-8",
                send_body,
            )
            return
        if path in ROUTES:
            self.send_response(HTTPStatus.TEMPORARY_REDIRECT)
            self._security_headers()
            self.send_header("Location", ROUTES[path])
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if path == "/":
            self._send(
                HTTPStatus.OK,
                portal_html(),
                "text/html; charset=utf-8",
                send_body,
            )
            return
        self._send(
            HTTPStatus.NOT_FOUND,
            b"Not found\n",
            "text/plain; charset=utf-8",
            send_body,
        )

    def _send(
        self,
        status: HTTPStatus,
        body: bytes,
        content_type: str,
        send_body: bool,
    ) -> None:
        self.send_response(status)
        self._security_headers()
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if send_body:
            self.wfile.write(body)

    def _security_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; "
            "form-action 'none'; frame-ancestors 'none'",
        )
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")

    def log_message(self, format: str, *args: object) -> None:
        return


def main() -> None:
    server = ThreadingHTTPServer(("127.0.0.1", PORT), PortalHandler)
    print(f"Tailnet portal listening on http://127.0.0.1:{PORT}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
