import io
import json
from unittest import TestCase
from unittest.mock import patch
from coach import local
from coach.coaching import recommend


def response(data):
    return io.BytesIO(json.dumps(data).encode())


class LocalCoachTests(TestCase):
    def test_request_stays_on_loopback_and_uses_local_model(self):
        ctx = {"aliados": [{"campeao": 45, "eu": True}], "disponiveis": [45, 12]}
        cat = {"campeoes": {"45": "Veigar"}, "itens": {"1056": ["Anel de Doran"]},
               "arvores": {}, "versao": "fixture", "patch_confere": True}
        answer = {"leitura": "Veigar", "compras": [{"id": 1056, "motivo": "Mana"}], "plano": "Farme com Q"}
        with patch.object(local.LOCAL, "open", side_effect=[
            response({"details": {"parameter_size": "4B"}}),
            response({"done": True, "message": {"content": json.dumps(answer)}})
        ]) as send:
            self.assertIn("Anel de Doran", recommend("Seleção", ctx, cat, "Início?", ""))
        req = send.call_args.args[0]
        self.assertEqual(req.full_url, "http://127.0.0.1:11434/api/chat")
        body = json.loads(req.data)
        self.assertEqual(body["model"], "qwen3:4b")
        self.assertNotIn("disponiveis", json.loads(body["messages"][1]["content"])["observado"])
        self.assertFalse(req.has_header("Authorization"))

    def test_cloud_backed_model_blocks_before_prompt(self):
        with patch.object(local.LOCAL, "open", return_value=response(
                {"details": {"parameter_size": "4B"}, "remote_host": "example"})) as send:
            with self.assertRaises(ValueError):
                local.generate("private", {}, {})
            self.assertEqual(send.call_count, 1)
