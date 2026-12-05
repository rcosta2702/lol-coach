# Decisões de implementação

| Decisão | Motivo | Consequência |
|---|---|---|
| Monólito Python com janela Tkinter | Um usuário, um processo e nenhuma conta adicional de serviço | A distribuição requer uma compilação Windows |
| Consultar somente seleção, fase e placar final | O gameId permite associar o placar ao draft sem coletar telemetria ao vivo | Uma desconexão ou ausência de resultado mantém a revisão fechada |
| Separar adaptador Riot, política de sessão e provedor de IA | A fronteira de dados e o bloqueio de fase podem ser exercitados sem uma partida real | A IA recebe apenas os campos construídos pelo domínio |
| Catálogo pt_BR por versão | Rastrear a origem de nomes e preços | A correspondência é feita pela versão maior e menor. A interface indica divergência ou patch desconhecido |
| Revalidar fase antes e depois da consulta | Um draft pode acabar enquanto a API está respondendo | Uma tentativa já enviada pode consumir processamento e sua resposta ser descartada |

| Cenário | Evidência |
|---|---|
| Identificação sem nick, posição inimiga desconhecida e dados privados removidos | test_draft_privacy_and_identity, test_unidentified |
| Jogo ativo, desconexão, troca de partida e orçamento de consultas | test_live_never_opens_draft_or_game_data, test_expiry_and_reconnect_budget |
| Placar final pessoal e item inexistente | test_review_strips_identifiers, test_unknown_item_rejects_entire_answer |
| Inicialização e demonstração do executável | Etapa de smoke test do workflow Windows |
| Integração real por patch | Teste manual pendente com cliente e Ollama do jogador |

## Aceitação no PC de jogo

Abra a demonstração sem o jogo. Inicie acompanhamento em seleção personalizada no mapa Summoner’s Rift. Confira campeão, posição e picks disponíveis. Verifique o rótulo do patch e uma página de runas. Ao começar o jogo, confirme que Consultar coach fica desabilitado. Ao terminar, aguarde o placar final e peça a revisão. Abra uma segunda seleção e confira o novo contexto. Teste também uma seleção cancelada e um cliente desconectado.

## Registro

Antes de distribuir a jogadores, descreva o uso da League Client API no Riot Developer Portal. Informe os endpoints GET em coach/riot.py, o processamento local pelo Ollama, o bloqueio durante a partida e o descarte de identificadores. O registro deve ser feito pelo responsável pelo produto. A disposição de uma API local não comprova aprovação da Riot.

O CI executa tests/inference_smoke.py com Ollama, pesos locais de Qwen3 4B e seleção fictícia. Os testes de unidade cobrem a recusa de um modelo remoto e o endereço da consulta.
