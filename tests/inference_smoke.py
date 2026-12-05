"""Run against the real local Ollama daemon after installing the model."""
from coach.coaching import recommend

if __name__ == "__main__":
    result = recommend("Seleção", {"aliados": [{"eu": True, "funcao": "meio", "campeao": 45}],
                       "inimigos": [{"eu": False, "funcao": "desconhecida", "campeao": 105}]},
                       {"versao": "exemplo", "patch_confere": False, "campeoes": {"45": "Veigar", "105": "Fizz"},
                        "itens": {"1056": ["Anel de Doran"]}, "arvores": {}},
                       "Qual item inicial entre os disponíveis? Responda em uma frase.", "")
    if "Anel de Doran" not in result:
        raise RuntimeError("A resposta não recomendou o item da fixture.")
    print(result)
