"""Antigravity ACP provider. Uses an explicitly chosen executable and workspace."""
import json
import os
import queue
import subprocess
import threading
import time


class AcpClient:
    def __init__(self, executable, workspace):
        self.process = subprocess.Popen(
            [os.fspath(executable), "acp", "--stdio", "--sandbox"],
            cwd=workspace, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
        )
        self.inbox = queue.Queue()
        self.next_id = 0
        self.output = []
        threading.Thread(target=self.read, daemon=True).start()

    def read(self):
        for line in self.process.stdout:
            try:
                self.inbox.put(json.loads(line))
            except ValueError:
                continue
        self.inbox.put(None)

    def send(self, message):
        self.process.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
        self.process.stdin.flush()

    def request(self, method, params):
        request_id = self.next_id
        self.next_id += 1
        self.send({"id": request_id, "method": method, "params": params})
        deadline = time.monotonic() + 180
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(method)
            message = self.inbox.get(timeout=remaining)
            if message is None:
                raise RuntimeError("ACP interrompido")
            if message.get("id") == request_id and "method" not in message:
                if "error" in message:
                    raise RuntimeError("ACP recusou " + method)
                return message.get("result") or {}
            if message.get("method") == "session/update":
                update = message.get("params", {}).get("update", {})
                content = update.get("content", {})
                if update.get("sessionUpdate") == "agent_message_chunk" and content.get("type") == "text":
                    self.output.append(content.get("text", ""))
            elif "id" in message and "method" in message:
                if message["method"] == "session/request_permission":
                    self.send({"id": message["id"], "result": {"outcome": {"outcome": "cancelled"}}})
                else:
                    self.send({"id": message["id"], "error": {"code": -32601, "message": "Unsupported client method"}})

    def close(self):
        if self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=5)


class Antigravity:
    def __init__(self, executable, workspace, settings):
        self.executable = executable
        self.workspace = workspace
        self.settings = settings
        self.lock = threading.Lock()
        self.state = {"connection": "Antigravity ACP", "sessionId": None,
                      "model": None, "modelId": None, "modelOptions": [],
                      "running": False, "events": [], "turns": [], "quotas": []}
        self.check_billing()

    def initialize(self):
        client = AcpClient(self.executable, self.workspace)
        try:
            self.session(client, False)
            self.refresh_quotas()
        finally:
            client.close()

    def check_billing(self):
        config = json.loads(self.settings.read_text(encoding="utf-8-sig"))
        if config.get("useG1Credits", False) is not False:
            raise RuntimeError("Créditos extras ativos")

    def event(self, label, detail=""):
        from demo import timestamp
        self.state["events"].append({"time": timestamp(), "label": label, "detail": detail})

    def snapshot(self):
        with self.lock:
            return json.loads(json.dumps(self.state))

    def session(self, client, fresh):
        client.request("initialize", {"protocolVersion": 1, "clientCapabilities": {},
                                      "clientInfo": {"name": "vibedroid", "version": "0.1.0"}})
        params = {"cwd": os.fspath(self.workspace), "mcpServers": []}
        with self.lock:
            session_id = None if fresh else self.state["sessionId"]
        if session_id:
            result = client.request("session/load", {**params, "sessionId": session_id})
        else:
            result = client.request("session/new", params)
            session_id = result["sessionId"]
        models = result.get("models", {})
        with self.lock:
            self.state["sessionId"] = session_id
            self.state["modelOptions"] = models.get("availableModels", [])
            self.state["modelId"] = models.get("currentModelId")
            self.state["model"] = next((m["name"] for m in self.state["modelOptions"]
                                        if m["modelId"] == self.state["modelId"]), None)
            self.event("Sessão ACP confirmada")
        return session_id, result

    def refresh_quotas(self):
        try:
            result = subprocess.run([os.fspath(self.executable), "usage", "--json"], capture_output=True,
                                    encoding="utf-8", timeout=30, check=True)
            groups = json.loads(result.stdout)["command"]["data"]["groups"]
            quotas = [{"group": group["name"], "window": bucket["window"],
                       "remaining": bucket["remaining_fraction"], "reset": bucket.get("reset_time")}
                      for group in groups for bucket in group["buckets"]]
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            quotas = []
        with self.lock:
            self.state["quotas"] = quotas

    def start(self, prompt, fresh):
        with self.lock:
            if self.state["running"]:
                return False
            self.state["running"] = True
            turn = {"prompt": prompt, "status": "Executando"}
            self.state["turns"].append(turn)
            self.event("Solicitação recebida")
        threading.Thread(target=self.run, args=(turn, fresh), daemon=True).start()
        return True

    def run(self, turn, fresh):
        client = None
        try:
            self.check_billing()
            client = AcpClient(self.executable, self.workspace)
            session_id, _ = self.session(client, fresh)
            client.output.clear()
            result = client.request("session/prompt", {"sessionId": session_id, "prompt": [
                {"type": "text", "text": turn["prompt"]}]})
            with self.lock:
                turn.update(response="".join(client.output), status="Concluído", stopReason=result.get("stopReason"))
                self.event("Resposta ACP recebida")
            self.refresh_quotas()
        except Exception:
            with self.lock:
                turn.update(status="Erro", error="Solicitação ACP não concluída")
                self.event("Falha na solicitação")
        finally:
            try:
                if client:
                    client.close()
            finally:
                with self.lock:
                    self.state["running"] = False

    def change_model(self, requested):
        with self.lock:
            if self.state["running"] or not any(m["modelId"] == requested for m in self.state["modelOptions"]):
                return False
            self.state["running"] = True
        threading.Thread(target=self.configure, args=(requested,), daemon=True).start()
        return True

    def configure(self, requested):
        client = None
        try:
            self.check_billing()
            client = AcpClient(self.executable, self.workspace)
            session_id, session = self.session(client, False)
            options = {item["category"]: item for item in session.get("configOptions", [])}
            option = options["model"]
            base = max((item["value"] for item in option["options"] if requested == item["value"]
                        or requested.startswith(item["value"] + "-")), key=len)
            def set_option(option, value):
                result = client.request("session/set_config_option", {
                    "sessionId": session_id, "configId": option["id"], "value": value})
                return {item["category"]: item for item in result["configOptions"]}
            if option["currentValue"] != base:
                options = set_option(option, base)
            effort = requested[len(base):].lstrip("-")
            if effort and options["thought_level"]["currentValue"] != effort:
                options = set_option(options["thought_level"], effort)
            if options["model"]["currentValue"] != base or (effort and options["thought_level"]["currentValue"] != effort):
                raise RuntimeError("Troca não confirmada")
            with self.lock:
                self.state["modelId"] = requested
                self.state["model"] = next(m["name"] for m in self.state["modelOptions"] if m["modelId"] == requested)
                self.event("Modelo confirmado")
        except Exception:
            with self.lock:
                self.event("Modelo não confirmado")
        finally:
            try:
                if client:
                    client.close()
            finally:
                with self.lock:
                    self.state["running"] = False
