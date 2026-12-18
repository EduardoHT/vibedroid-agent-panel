import json
import threading
import time
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from demo import Demo, make_handler


class DashboardTests(unittest.TestCase):
    def setUp(self):
        self.provider = Demo()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler("test-token", self.provider))
        self.worker = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.worker.start()
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.worker.join()

    def call(self, route, data=None, token="test-token"):
        request = Request(self.url + route, headers={"X-Local-Token": token})
        if data is not None:
            request.data = json.dumps(data).encode()
        with urlopen(request, timeout=2) as response:
            return response.status, json.load(response)

    def test_requires_authentication(self):
        with self.assertRaises(HTTPError) as error:
            self.call("/api/state", token="incorrect")
        self.assertEqual(error.exception.code, 403)

    def test_message_and_session(self):
        self.assertEqual(self.call("/api/send", {"prompt": "teste", "newSession": True})[0], 202)
        _, state = self.call("/api/state")
        self.assertEqual(state["turns"][0]["prompt"], "teste")
        self.assertTrue(state["sessionId"])
        self.assertEqual(state["quotas"], [])
        self.assertTrue(state["events"])

    def test_resume_and_new_session(self):
        def send(fresh):
            self.call("/api/send", {"prompt": "teste", "newSession": fresh})
            for _ in range(20):
                _, state = self.call("/api/state")
                if not state["running"]:
                    return state
                time.sleep(0.02)
            self.fail("A operação permaneceu em execução")

        first = send(True)
        resumed = send(False)
        fresh = send(True)
        self.assertEqual(first["sessionId"], resumed["sessionId"])
        self.assertNotEqual(resumed["sessionId"], fresh["sessionId"])
        self.assertEqual(fresh["turns"][-1]["response"], "Eco local: teste")

    def test_invalid_model(self):
        with self.assertRaises(HTTPError) as error:
            self.call("/api/model", {"modelId": "unavailable"})
        self.assertEqual(error.exception.code, 400)

    def test_post_requires_authentication(self):
        with self.assertRaises(HTTPError) as error:
            self.call("/api/send", {"prompt": "test"}, token="invalid")
        self.assertEqual(error.exception.code, 403)
        self.assertEqual(self.provider.snapshot()["turns"], [])

    def test_invalid_prompt(self):
        with self.assertRaises(HTTPError) as error:
            self.call("/api/send", {"prompt": " "})
        self.assertEqual(error.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
