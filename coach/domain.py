"""Only the fields built here may cross the Riot / coaching boundary."""
from dataclasses import dataclass, field
from time import monotonic

ROLES = {"top": "topo", "jungle": "selva", "middle": "meio", "bottom": "bot", "utility": "suporte"}


def draft(session, available):
    local = session.get("localPlayerCellId")
    def slot(raw, ally):
        return {"campeao": int(raw.get("championId") or 0),
                "funcao": ROLES.get(raw.get("assignedPosition"), "desconhecida") if ally else "desconhecida",
                "eu": ally and local is not None and raw.get("cellId") == local}
    allies = [slot(p, True) for p in session.get("myTeam", [])]
    enemies = [slot(p, False) for p in session.get("theirTeam", [])]
    if not any(p["eu"] for p in allies):
        raise ValueError("Jogador local ainda não identificado.")
    bans = sorted({a["championId"] for group in session.get("actions", []) for a in group
                   if a.get("type") == "ban" and a.get("completed") and a.get("championId", 0) > 0})
    return {"aliados": allies, "inimigos": enemies, "banidos": bans, "disponiveis": available}


def review(block):
    mine = block.get("localPlayer") or {}
    ident = mine.get("summonerId")
    if not ident:
        raise ValueError("Resultado pessoal ainda indisponível.")
    players = []
    for team in block.get("teams", []):
        for p in team.get("players", []):
            stats = p.get("stats") or {}
            players.append({"campeao": p.get("championId"), "time": team.get("teamId"),
                            "eu": p.get("summonerId") == ident, "vitoria": team.get("isWinningTeam"),
                            "itens": [i for i in p.get("items", []) if type(i) is int and i > 0],
                            "abates": stats.get("CHAMPIONS_KILLED"), "mortes": stats.get("NUM_DEATHS"),
                            "assistencias": stats.get("ASSISTS")})
    if sum(p["eu"] for p in players) != 1:
        raise ValueError("Resultado pessoal ainda indisponível.")
    return {"placar_final": players}


@dataclass
class State:
    phase: str = "Parado"
    context: dict = field(default_factory=dict)
    match: int = 0
    last_match: int = 0
    revision: int = 0
    calls: int = 0
    stable: float = 0
    last_call: float = float("-inf")
    last_auto: int = -1
    seen: float = 0

    def update(self, phase, context, match, now=None):
        now = monotonic() if now is None else now
        self.seen = now
        if (phase, context, match) == (self.phase, self.context, self.match):
            return False
        if match > 0 and match != self.last_match:
            self.last_match = match
            self.calls = 0
            self.last_call = float("-inf")
        self.phase, self.context, self.match = phase, context, match
        self.revision += 1
        self.stable = now
        return True

    def allowed(self, now):
        return self.phase in ("Seleção", "Pós-jogo") and bool(self.context) and now - self.seen < 8

    def reserve(self, auto=False, now=None):
        now = monotonic() if now is None else now
        if not self.allowed(now) or self.calls >= 10:
            return False
        if auto and (now - self.stable < 6 or now - self.last_call < 30 or self.last_auto == self.revision):
            return False
        self.calls += 1
        self.last_call = now
        self.last_auto = self.revision
        return True
