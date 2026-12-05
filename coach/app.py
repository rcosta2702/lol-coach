import json
import os
import queue
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText
from .coaching import Catalog, recommend
from .domain import State
from .riot import Riot

BASE = "#101922"
PANEL = "#192936"
INK = "#ecf3ee"
MINT = "#87dfc0"
SETTINGS = Path(os.getenv("LOCALAPPDATA") or Path.home()) / "LolCoach" / "settings.json"
DEMO = """VEIGAR  ·  MEIO     /     seleção fictícia

Contra Fizz, a Jaula ganha valor quando ele já gastou o E. Use o Q para farmar e deixe o Nautilus iniciar a troca.

Compare dano e sobrevivência no segundo item. Se o primeiro avanço do Fizz estiver decidindo a luta, a opção defensiva ganha prioridade.

Esta prévia é fixa e funciona sem chave ou conexão."""


def read_model():
    try:
        return json.loads(SETTINGS.read_text())["model"]
    except (OSError, ValueError, KeyError):
        return "gpt-4.1-mini"


def vault():
    from keyring.backends.Windows import WinVaultKeyring
    return WinVaultKeyring()


class Window:
    def __init__(self, root):
        self.root = root
        root.title("Rota • Coach de League of Legends")
        root.geometry("840x660")
        root.minsize(690, 570)
        root.configure(bg=BASE)
        self.stop = threading.Event()
        self.epoch = 0
        self.state = State()
        self.events = queue.Queue()
        self.busy = False
        self.history = ""
        self.catalog = Catalog()
        self.model = tk.StringVar(value=read_model())
        self.key = tk.StringVar(value=os.getenv("OPENAI_API_KEY", ""))
        try:
            saved = vault().get_password("RotaLoLCoach", "openai")
            if saved:
                self.key.set(saved)
        except Exception:
            pass
        self.remember = tk.BooleanVar(value=False)
        self.auto = tk.BooleanVar(value=True)
        self.status = tk.StringVar(value="Pronto para acompanhar")
        self.usage = tk.StringVar(value="")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", padding=(12, 7), font=("Segoe UI", 10), background=PANEL, foreground=INK)
        style.map("TButton", background=[("active", "#375068")], foreground=[("disabled", "#819591")])
        style.configure("Accent.TButton", background=MINT, foreground=BASE)
        style.configure("TCheckbutton", background=BASE, foreground=INK)
        panel = tk.Frame(root, bg=BASE, padx=24, pady=18)
        panel.pack(fill="both", expand=True)
        def label(text, size, color=INK):
            tk.Label(panel, text=text, bg=BASE, fg=color, font=("Segoe UI", size)).pack(anchor="w")
        label("Rota", 25, MINT)
        label("Preparação e revisão de partidas", 12)
        bar = tk.Frame(panel, bg=BASE)
        bar.pack(fill="x", pady=(12, 5))
        ttk.Button(bar, text="Acompanhar", style="Accent.TButton", command=self.start).pack(side="left")
        ttk.Button(bar, text="Pausar", command=self.pause).pack(side="left", padx=5)
        ttk.Button(bar, text="Demonstração", command=self.demo).pack(side="left")
        ttk.Button(bar, text="Configuração", command=self.settings).pack(side="right")
        ttk.Checkbutton(panel, text="Sugerir ao estabilizar a seleção", variable=self.auto).pack(anchor="w")
        tk.Label(panel, textvariable=self.status, bg=BASE, fg=MINT, font=("Segoe UI", 11)).pack(anchor="w", pady=5)
        self.output = ScrolledText(panel, wrap="word", font=("Segoe UI", 12), bg=PANEL, fg=INK,
                                   relief="flat", padx=16, pady=12)
        self.output.pack(fill="both", expand=True)
        self.write("Abra Configuração para inserir sua chave da OpenAI ou experimente a demonstração.")
        footer = tk.Frame(panel, bg=BASE)
        footer.pack(fill="x", pady=8)
        self.question = ttk.Entry(footer, font=("Segoe UI", 11))
        self.question.pack(side="left", fill="x", expand=True, ipady=4)
        self.question.bind("<Return>", lambda e: self.ask())
        self.send = ttk.Button(footer, text="Consultar coach", command=self.ask)
        self.send.pack(side="right", padx=(8, 0))
        tk.Label(panel, textvariable=self.usage, bg=BASE, fg=INK).pack(anchor="w")
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.after(150, self.tick)

    def settings(self):
        win = tk.Toplevel(self.root)
        win.title("Configuração • Rota")
        win.transient(self.root)
        frame = ttk.Frame(win, padding=18)
        frame.pack()
        for title, var, mask in [("Modelo da API", self.model, ""), ("Chave da OpenAI", self.key, "•")]:
            ttk.Label(frame, text=title).pack(anchor="w")
            ttk.Entry(frame, textvariable=var, show=mask, width=44).pack(fill="x", pady=4)
        ttk.Checkbutton(frame, text="Guardar chave no cofre do Windows", variable=self.remember).pack(anchor="w")
        ttk.Label(frame, text="A seleção, o placar final e o texto que você enviar vão para a OpenAI.\nA API tem cobrança separada do ChatGPT Plus.").pack(pady=10)
        def save():
            try:
                SETTINGS.parent.mkdir(exist_ok=True, parents=True)
                SETTINGS.write_text(json.dumps({"model": self.model.get().strip()}))
                if self.remember.get():
                    vault().set_password("RotaLoLCoach", "openai", self.key.get().strip())
                elif os.name == "nt":
                    store = vault()
                    if store.get_password("RotaLoLCoach", "openai"):
                        store.delete_password("RotaLoLCoach", "openai")
            except Exception:
                self.status.set("Falha ao salvar configuração. Confira o cofre do Windows.")
            win.destroy()
        ttk.Button(frame, text="Salvar", command=save).pack(anchor="e")

    def write(self, text):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", text)
        self.output.configure(state="disabled")

    def pause(self):
        self.stop.set()
        self.epoch += 1
        self.state = State()
        self.history = ""
        self.status.set("Pausado")
        self.write("Acompanhamento pausado.")

    def close(self):
        self.stop.set()
        self.root.destroy()

    def demo(self):
        self.pause()
        self.status.set("Demonstração offline")
        self.write(DEMO)

    def start(self):
        self.pause()
        self.stop = threading.Event()
        epoch, stop = self.epoch, self.stop
        self.status.set("Procurando cliente do League…")
        def watch():
            riot = Riot()
            while not stop.is_set():
                try:
                    snapshot = riot.poll()
                except Exception:
                    snapshot = ("Cliente indisponível ou dados incompletos", {}, 0)
                self.events.put(("poll", epoch, time.monotonic(), snapshot))
                stop.wait(3)
        threading.Thread(target=watch, daemon=True).start()

    def ask(self, auto=False):
        key, model = self.key.get().strip(), self.model.get().strip()
        if not (key and model):
            if not auto:
                self.settings()
            return
        if self.busy or not self.state.reserve(auto):
            return
        self.busy = True
        epoch, revision = self.epoch, self.state.revision
        phase, context, match = self.state.phase, self.state.context, self.state.match
        previous = self.history
        question = "" if auto else self.question.get().strip()[:600]
        if not auto:
            self.question.delete(0, "end")
        stop = self.stop
        def analyze():
            try:
                cat = self.catalog.load(context.get("patch_cliente", ""))
                if stop.is_set() or Riot().poll() != (phase, context, match):
                    raise ValueError("Contexto mudou. Aguarde a próxima leitura.")
                answer = recommend(key, model, phase, context, cat, question, previous)
                notice = "" if cat["patch_confere"] else " • patch do cliente não confirmado"
                msg = f"Catálogo {cat['versao']}{notice}\n\n{answer}"
                if stop.is_set() or Riot().poll() != (phase, context, match):
                    raise ValueError("Contexto mudou. Resposta descartada.")
                ok = True
            except ValueError as exc:
                msg = str(exc) if type(exc) is ValueError else "Resposta incompleta. Tente novamente."
                ok = False
            except Exception:
                msg, ok = "Serviço indisponível ou dados incompatíveis. Nenhuma repetição automática.", False
            self.events.put(("reply", epoch, revision, (ok, msg)))
        threading.Thread(target=analyze, daemon=True).start()

    def tick(self):
        while not self.events.empty():
            kind, epoch, stamp, payload = self.events.get()
            if kind == "reply":
                self.busy = False
            if epoch != self.epoch:
                continue
            if kind == "poll":
                changed = self.state.update(*payload, now=stamp)
                self.status.set(self.state.phase)
                if changed:
                    self.history = ""
                    self.write({"Seleção": "Lendo os picks. Você pode perguntar sobre a rota ou a composição.",
                                "Pós-jogo": "Resultado disponível. Consulte o coach para revisar a partida.",
                                "Em jogo": "Partida em andamento. Revisão disponível após o encerramento."}.get(self.state.phase, self.state.phase))
            elif stamp == self.state.revision and self.state.allowed(time.monotonic()):
                ok, msg = payload
                self.write(msg)
                if ok:
                    self.history = msg[:3000]
        if self.auto.get() and self.state.phase == "Seleção":
            self.ask(auto=True)
        enabled = self.state.allowed(time.monotonic()) and self.state.calls < 10 and not self.busy
        self.send.configure(state="normal" if enabled else "disabled")
        self.usage.set("Consultando…" if self.busy else f"{self.state.calls}/10 consultas nesta sessão")
        self.root.after(250, self.tick)
