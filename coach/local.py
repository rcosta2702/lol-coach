"""Ollama on the user's PC. No configurable host, proxies or redirects."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener

from .riot import NoRedirect

MODEL = "qwen3:4b"
LOCAL = build_opener(ProxyHandler({}), NoRedirect())


def request(route, payload, timeout):
    req = Request("http://127.0.0.1:11434/api/" + route, data=json.dumps(payload).encode(),
                  headers={"Content-Type": "application/json"})
    try:
        return LOCAL.open(req, timeout=timeout)
    except HTTPError as exc:
        if exc.code == 404:
            raise ValueError("Abra Preparar IA e baixe o modelo local.") from None
        raise ValueError(f"Ollama respondeu com erro {exc.code}. Confira a instalação local.") from None
    except (URLError, TimeoutError):
        raise ValueError("Abra o Ollama no Windows e tente de novo. Se necessário, instale-o em Preparar IA.") from None


def verify():
    with request("show", {"model": MODEL}, 5) as response:
        info = json.load(response)
    if not info.get("details", {}).get("parameter_size") or info.get("remote_model") or info.get("remote_host"):
        raise ValueError("Use a versão local do Qwen3 4B no Ollama.")


def download(report):
    with request("pull", {"model": MODEL, "stream": True}, 120) as response:
        for line in response:
            event = json.loads(line)
            if event.get("error"):
                raise ValueError("Download interrompido. Confira conexão e espaço em disco e tente novamente.")
            if event.get("total"):
                report(f"Baixando modelo • {100 * event.get('completed', 0) // event['total']}% do arquivo atual")
    verify()


def generate(prompt, data, schema):
    verify()
    payload = {"model": MODEL, "stream": False, "think": False, "keep_alive": 0, "format": schema,
               "options": {"num_ctx": 8192, "num_predict": 900, "temperature": 0.2},
               "messages": [{"role": "system", "content": prompt},
                            {"role": "user", "content": json.dumps(data, ensure_ascii=False, separators=(",", ":"))}]}
    with request("chat", payload, 120) as response:
        result = json.load(response)
    if not result.get("done") or result.get("done_reason") == "length":
        raise ValueError("Resposta local incompleta. Tente uma pergunta mais específica.")
    return result["message"]["content"]
