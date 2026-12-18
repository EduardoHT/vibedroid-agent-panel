"""Authenticated loopback dashboard with an explicit, offline demonstration provider."""
import argparse
import hmac
import json
import secrets
import threading
import uuid
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Demo:
    def __init__(self):
        self.lock = threading.Lock()
        self.state = {
            "connection": "Demonstração local",
            "sessionId": None,
            "model": "Eco local",
            "modelId": "echo",
            "modelOptions": [{"modelId": "echo", "name": "Eco local"}],
            "running": False,
            "events": [],
            "turns": [],
            "quotas": [],
        }

    def event(self, label, detail=""):
        self.state["events"].append({"time": timestamp(), "label": label, "detail": detail})

    def snapshot(self):
        with self.lock:
            return json.loads(json.dumps(self.state))

    def change_model(self, requested):
        return requested == "echo"

    def start(self, prompt, fresh):
        with self.lock:
            if self.state["running"]:
                return False
            if fresh or self.state["sessionId"] is None:
                self.state["sessionId"] = str(uuid.uuid4())
                self.event("Nova sessão de demonstração")
            self.state["running"] = True
            turn = {"prompt": prompt, "status": "Executando"}
            self.state["turns"].append(turn)
            self.event("Mensagem recebida")
        threading.Thread(target=self.complete, args=(turn,), daemon=True).start()
        return True

    def complete(self, turn):
        with self.lock:
            turn.update(status="Concluído", response="Eco local: " + turn["prompt"])
            self.event("Resposta local concluída")
            self.state["running"] = False


def make_handler(token, provider):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def reply(self, status, data):
            body = json.dumps(data, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def authorized(self):
            host = self.headers.get("Host", "")
            return host == f"127.0.0.1:{self.server.server_port}" and hmac.compare_digest(
                self.headers.get("X-Local-Token", "").encode(), token.encode()
            )

        def do_GET(self):
            if not self.authorized():
                return self.reply(403, {"error": "Acesso negado"})
            if self.path == "/api/state":
                return self.reply(200, provider.snapshot())
            return self.reply(404, {"error": "Rota inválida"})

        def do_POST(self):
            if not self.authorized():
                return self.reply(403, {"error": "Acesso negado"})
            try:
                length = int(self.headers["Content-Length"])
                if not 0 < length <= 100000:
                    raise ValueError()
                payload = json.loads(self.rfile.read(length))
                if not isinstance(payload, dict):
                    raise ValueError()
                if self.path == "/api/send":
                    prompt = payload.get("prompt")
                    fresh = payload.get("newSession", False)
                    if not isinstance(prompt, str) or not 0 < len(prompt.strip()) <= 20000 or not isinstance(fresh, bool):
                        raise ValueError()
                    if not provider.start(prompt.strip(), fresh):
                        return self.reply(409, {"error": "Operação em andamento"})
                    return self.reply(202, {"status": "Executando"})
                if self.path == "/api/model":
                    if not provider.change_model(payload.get("modelId")):
                        raise ValueError()
                    return self.reply(202, {"status": "Modelo confirmado"})
                return self.reply(404, {"error": "Rota inválida"})
            except (ValueError, TypeError, KeyError):
                return self.reply(400, {"error": "Entrada inválida"})
    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=4401)
    parser.add_argument("--antigravity", type=str)
    parser.add_argument("--workspace", type=str)
    parser.add_argument("--settings", type=str)
    args = parser.parse_args()
    provider = Demo()
    if args.antigravity:
        from pathlib import Path
        from antigravity import Antigravity
        if not args.workspace or not args.settings:
            parser.error("--antigravity requer --workspace e --settings")
        provider = Antigravity(Path(args.antigravity).resolve(strict=True),
                               Path(args.workspace).resolve(strict=True),
                               Path(args.settings).resolve(strict=True))
        provider.initialize()
    token = secrets.token_urlsafe(32)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(token, provider))
    print(f"Painel local — porta {args.port}\nToken temporário: {token}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()

