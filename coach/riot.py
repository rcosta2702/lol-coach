"""Read-only local adapter. Credentials never leave the loopback transport."""
import base64
import json
import ssl
from pathlib import Path
from urllib.request import build_opener, HTTPRedirectHandler, HTTPSHandler, ProxyHandler, Request
from .domain import draft, review


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def find_lock():
    import psutil
    for proc in psutil.process_iter(["name", "exe"]):
        if (proc.info["name"] or "").lower() in ("leagueclientux.exe", "leagueclient.exe") and proc.info["exe"]:
            path = Path(proc.info["exe"]).parent / "lockfile"
            if path.is_file():
                return path
    raise OSError("Cliente indisponível")


class Riot:
    def __init__(self):
        self.path = None
        self.http = build_opener(ProxyHandler({}), NoRedirect(),
                                 HTTPSHandler(context=ssl._create_unverified_context()))

    def poll(self):
        if not self.path or not self.path.is_file():
            self.path = find_lock()
        _, _, port, token, protocol = self.path.read_text().strip().split(":")
        if protocol != "https" or not 0 < int(port) < 65536:
            raise ValueError("Lockfile inválido")
        auth = base64.b64encode(("riot:" + token).encode()).decode()

        def get(route):
            req = Request(f"https://127.0.0.1:{int(port)}" + route, headers={"Authorization": "Basic " + auth})
            with self.http.open(req, timeout=2) as resp:
                return json.load(resp)

        phase = get("/lol-gameflow/v1/gameflow-phase")
        if phase not in ("ChampSelect", "EndOfGame"):
            label = "Em jogo" if phase in ("InProgress", "GameStart", "Reconnect", "WaitingForStats", "PreEndOfGame") else "Aguardando seleção"
            return label, {}, 0
        flow = get("/lol-gameflow/v1/session")
        game = flow.get("gameData") or {}
        match = int(game.get("gameId") or 0)
        if match <= 0 or game.get("queue", {}).get("mapId", flow.get("map", {}).get("id")) != 11:
            return "Aguardando partida identificada em Summoner’s Rift", {}, 0
        if phase == "ChampSelect":
            session = get("/lol-champ-select/v1/session")
            try:
                available = get("/lol-champ-select/v1/pickable-champion-ids")
            except OSError:
                available = []
            result = draft(session, available)
            if session.get("gameId") and session["gameId"] != match:
                return "Sincronizando", {}, 0
            label = "Seleção"
        else:
            block = get("/lol-end-of-game/v1/eog-stats-block")
            if block.get("gameId") != match:
                return "Aguardando resultado confirmado", {}, 0
            result, label = review(block), "Pós-jogo"
        try:
            result["patch_cliente"] = str(get("/lol-patch/v1/game-version"))[:40]
        except OSError:
            result["patch_cliente"] = ""
        if get("/lol-gameflow/v1/gameflow-phase") != phase:
            return "Sincronizando", {}, 0
        return label, result, match
