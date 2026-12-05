import json
import unittest
from unittest.mock import Mock, patch
from coach.domain import draft, review, State
from coach.coaching import render
from coach.riot import Riot


class CoachTests(unittest.TestCase):
    def test_draft_privacy_and_identity(self):
        ctx = draft({"localPlayerCellId": 4, "myTeam": [{"championId": 45, "cellId": 4, "puuid": "secret"}],
                     "theirTeam": [{"cellId": 4, "assignedPosition": "top", "summonerName": "secret"}]}, [])
        self.assertTrue(ctx["aliados"][0]["eu"])
        self.assertFalse(ctx["inimigos"][0]["eu"])
        self.assertEqual(ctx["inimigos"][0]["funcao"], "desconhecida")
        self.assertNotIn("secret", json.dumps(ctx))

    def test_unidentified(self):
        with self.assertRaises(ValueError):
            draft({"myTeam": [{}]}, [])

    def test_live_never_opens_draft_or_game_data(self):
        riot = Riot()
        riot.path = Mock()
        riot.path.read_text.return_value = "LeagueClient:1:12345:fake:https"
        response = riot.http = Mock()
        from io import BytesIO
        response.open.return_value = BytesIO(b'"InProgress"')
        self.assertEqual(riot.poll(), ("Em jogo", {}, 0))
        response.open.assert_called_once()

    def test_expiry_and_reconnect_budget(self):
        s = State()
        s.update("Seleção", {"a": 2}, 34, 1)
        self.assertFalse(s.reserve(auto=True, now=5))
        self.assertTrue(s.reserve(auto=True, now=7))
        self.assertFalse(s.reserve(auto=True, now=8))
        self.assertFalse(s.reserve(now=12))
        for _ in range(9):
            self.assertTrue(s.reserve(now=8))
        s.update("Desconectado", {}, 0, 10)
        self.assertFalse(s.reserve(now=10))
        s.update("Seleção", {"a": 2}, 34, 14)
        self.assertFalse(s.reserve(now=15))
        old = s.revision
        s.update("Seleção", {"a": 2}, 35, 18)
        self.assertNotEqual(old, s.revision)
        self.assertTrue(s.reserve(now=18))

    def test_review_strips_identifiers(self):
        data = review({"localPlayer": {"summonerId": 11111}, "teams": [{"teamId": 100, "isWinningTeam": True,
                       "players": [{"championId": 45, "summonerId": 11111, "items": [0, 3089]}]}]})
        self.assertTrue(data["placar_final"][0]["eu"])
        self.assertEqual(data["placar_final"][0]["itens"], [3089])
        self.assertNotIn("11111", json.dumps(data))

    def test_unknown_item_rejects_entire_answer(self):
        with self.assertRaises(ValueError):
            render('{"leitura":"x","compras":[{"id":1,"motivo":"x"}],"plano":"x"}', {"itens": {}})
