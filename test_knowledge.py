from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from unittest.mock import patch
import unittest
from urllib.request import urlopen
import json

from knowledge import db, history, load, make_server, model_draft, plan, publish, review, search


ROOT = Path(__file__).parent / "examples/sharing"


def apply(connection, name):
    return publish(connection, ROOT/f"{name}.json", load(ROOT/f"{name}.review.json"), "test-reviewer")


class KnowledgeTests(unittest.TestCase):
    def test_ingestion_reuses_unchanged_sections_and_updates_review(self):
        with closing(db(":memory:")) as connection:
            for source in ("policy","procedure","evidence-v1"):
                apply(connection, source)
            self.assertEqual([c["status"] for c in review(connection,"support-export")["controls"]],
                             ["ready-for-review","needs-evidence"])
            packet, _ = plan(connection, ROOT/"evidence-v2.json")
            self.assertEqual(packet["unchanged"], ["用途复核"])
            self.assertEqual([c["anchor"] for c in packet["to_extract"]], ["留存证明"])
            entry = apply(connection,"evidence-v2")
            self.assertEqual(entry["reused"], ["用途复核"])
            rows = review(connection,"support-export")["controls"]
            self.assertEqual([c["status"] for c in rows], ["ready-for-review"]*2)
            self.assertEqual(rows[1]["evidence"][0]["version"], 2)
            self.assertEqual(apply(connection,"evidence-v2")["status"], "already-published")
            self.assertEqual(len(history(connection)), 4)
            self.assertEqual(search(connection,"工单迁移")[0]["topic"], "data-sharing")

    def test_rejects_unchecked_quotes_and_rolls_back(self):
        with closing(db(":memory:")) as connection:
            draft = load(ROOT/"policy.review.json")
            draft["sections"][0]["facts"][0]["quote"] = "不在原文"
            with self.assertRaisesRegex(ValueError, "定位"):
                publish(connection, ROOT/"policy.json", draft, "reviewer")
            self.assertEqual(history(connection), [])
            self.assertEqual(review(connection,"support-export")["controls"], [])

    def test_stale_draft_cannot_publish(self):
        with closing(db(":memory:")) as connection:
            with self.assertRaisesRegex(ValueError,"草稿"):
                apply(connection, "evidence-v2")
            self.assertEqual(history(connection), [])

    def test_reextract_can_correct_a_published_interpretation(self):
        with closing(db(":memory:")) as connection:
            apply(connection, "evidence-v1")
            packet, _ = plan(connection, ROOT/"evidence-v2.json", ["用途复核"])
            self.assertEqual(len(packet["to_extract"]), 2)
            self.assertEqual(packet["unchanged"], [])
            with self.assertRaisesRegex(ValueError,"版本号"):
                plan(connection, ROOT/"evidence-v1.json", ["用途复核"])

    def test_model_adapter_sends_changed_sections_and_checks_quotes(self):
        import io
        with closing(db(":memory:")) as connection:
            apply(connection, "evidence-v1")
            packet, _ = plan(connection, ROOT/"evidence-v2.json")
        fixture = load(ROOT/"evidence-v2.review.json")
        response = {"message":{"content":json.dumps({"sections":fixture["sections"]})}}
        with patch("knowledge.build_opener") as opener:
            opener.return_value.open.return_value = io.BytesIO(json.dumps(response).encode())
            draft = model_draft(packet, "test-model", [])
            request = opener.return_value.open.call_args.args[0]
        sent=json.loads(json.loads(request.data)["messages"][1]["content"])
        self.assertEqual([s["anchor"] for s in sent["sections"]], ["留存证明"])
        self.assertEqual(draft,fixture)

    def test_http_serves_current_approved_snapshot(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"wiki.db"
            with closing(db(path)) as connection:
                apply(connection,"policy")
            with make_server(path,0) as server:
                thread = Thread(target=server.serve_forever, daemon=True)
                thread.start()
                try:
                    root = f"http://127.0.0.1:{server.server_port}"
                    with urlopen(root+"/") as response:
                        self.assertIn("数据共享评审", response.read().decode())
                    with urlopen(root+"/api/review?scope=support-export") as response:
                        result = json.load(response)
                    self.assertEqual(len(result["controls"]), 2)
                    self.assertEqual(result["controls"][1]["status"],"needs-evidence")
                finally:
                    server.shutdown()
                    thread.join(timeout=2)


if __name__ == "__main__":
    unittest.main()
