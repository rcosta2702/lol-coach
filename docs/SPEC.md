# LoL Coach — especificação 1.0

Status: protótipo público em desenvolvimento; não registrado nem aprovado pela Riot.
Idioma: português brasileiro. Plataforma alvo: Windows 10/11.

## Problema e resultado
O jogador precisa comparar picks, runas e builds sem transcrever screenshots ou misturar partidas. O sistema transforma dados públicos do cliente em opções explicadas antes do jogo e revisão após o encerramento. Não toma decisões nem joga pelo usuário.

## Escopo fechado desta entrega
Janela desktop simples; detecção automática do cliente via processo e lockfile; leitura somente GET; identificação local pelo cellId na seleção e nome ativo no pós-jogo; catálogo Data Dragon pt_BR; opções de campeões, página de runas e builds via API OpenAI na seleção; leitura do placar final confirmado; chat contextual fora da partida; custo limitado por quantidade de solicitações; modo demonstração sem rede ou chave; chave em cofre Windows opcional; documentação e testes.

Não inclui overlay, screenshots/OCR, importação automática de runas, cliques no cliente, rastreamento inimigo oculto, timers de ultimate/feitiços, análise tática ao vivo, estatísticas de win rate, replay, voz, app móvel ou garantia de aprovação Riot. Pós-jogo é resumo das amostras observadas, não análise de replay nem resultado final garantido.

## Atores e casos de uso
- Jogador: configurar chave/modelo; iniciar observação; comparar opções de draft; fazer perguntas; revisar partida; pausar; demonstrar interface sem LoL.
- Cliente LoL: fornece fase, seleção, campeão e função local.
- Game Client: fornece estado visível no pós-jogo.
- Data Dragon: fornece catálogo versionado de campeões, itens e runas.
- OpenAI: gera sugestões a partir do contexto saneado.

UC01 Configurar: usuário informa modelo e chave no computador; validação não gasta créditos; chave só é persistida se explicitamente escolhido.
UC02 Acompanhar: jogador inicia observação; aplicativo detecta cliente e se recupera de desconexão; não solicita screenshots.
UC03 Preparar: em ChampSelect estável, coleta composição, bans e picks disponíveis; sugere opções com motivos; desconhecidos permanecem desconhecidos.
UC04 Jogar: em InProgress/Loading/WaitingForStats/Reconnect, nenhuma consulta de coaching é enviada; consulta somente a fase.
UC05 Revisar: em fim de jogo confirmado pela fase LCU, usa placar final identificado pelo gameId para revisão; desconexão isolada não é considerada fim.
UC06 Perguntar: fora da partida, envia pergunta com o estado atual; limite de chamadas e uma solicitação em voo.

## Requisitos funcionais (EARS)
RF01 QUANDO iniciar observação, o sistema DEVE descobrir o cliente automaticamente e mostrar falhas de conexão.
RF02 ENQUANTO a seleção estiver aberta, o sistema DEVE identificar o jogador por localPlayerCellId, nunca pelo apelido presumido.
RF03 QUANDO uma nova seleção for iniciada, o sistema DEVE descartar recomendações e histórico de conversa da partida anterior.
RF04 ONDE uma função ou campeão não estiver disponível, o sistema DEVE marcar desconhecido e proibir inferência pela ordem da lista.
RF05 QUANDO o usuário ativar sugestões automáticas, o sistema DEVE aguardar estabilidade do draft antes de chamar a IA e limitar a frequência.
RF06 ENQUANTO uma partida estiver ativa ou houver estado incerto de conexão, o sistema NÃO DEVE permitir coaching por IA.
RF07 QUANDO o fim da partida for confirmado, o sistema DEVE disponibilizar revisão baseada apenas nas amostras observadas.
RF08 QUANDO o usuário solicitar uma recomendação, o sistema DEVE fornecer alternativas e motivos, sem apresentar uma escolha como ordem obrigatória.
RF09 QUANDO o patch do jogo divergir do catálogo, o sistema DEVE informar a divergência e não afirmar valores atuais como confirmados.
RF10 QUANDO a IA retornar IDs de itens inexistentes no catálogo, o sistema DEVE rejeitar a recomendação, sem exibi-la como válida.
RF11 QUANDO as credenciais forem salvas, o sistema DEVE usar exclusivamente o cofre do Windows; falhas não podem cair para texto simples.
RF12 QUANDO alcançar o limite configurado de chamadas, o sistema DEVE bloquear novas chamadas, inclusive manuais, até reinício explícito de sessão/nova partida.
RF13 QUANDO uma resposta chegar para um contexto substituído, o sistema DEVE descartá-la.
RF14 QUANDO demonstrar o programa, o sistema DEVE usar exclusivamente dados fictícios e não acessar APIs.
RF15 QUANDO serializar contexto para OpenAI, o sistema DEVE remover nomes, PUUIDs, tokens LCU e qualquer dado não necessário ao coaching.
RF16 QUANDO interromper observação, o sistema DEVE parar novas coletas e não apresentar a última amostra como atual.

## Requisitos não funcionais
RNF01 Rede fora da thread da interface; uma thread coletora e uma de análise, sem UI em workers.
RNF02 Timeout de chamadas locais <= 3 s e remoto <= 60 s; sem repetição automática de chamadas cobradas.
RNF03 Polling local de 3 s; draft estável por 6 s; sugestões separadas por pelo menos 30 s; limite padrão 10 solicitações/sessão. São limites de aplicação, não garantia de gasto em reais.
RNF04 TLS validado em OpenAI e Data Dragon. Exceção exclusivamente para HTTPS loopback LCU/Live Client, por certificado local autoassinado; redirecionamentos proibidos.
RNF05 Python 3.12; monólito modular; dependências de domínio somente biblioteca padrão.
RNF06 Testes unitários independentes de LoL, rede e chave; integração real Windows permanece teste de aceitação manual.
RNF07 Tela de configuração deve mostrar o envio de dados à OpenAI e cobrança separada do Plus. Não registrar chave ou respostas HTTP de erro brutas.

## Modelo de domínio
Partida contém fase, geração e amostra; Amostra contém JogadorLocal e Participantes; Participante contém campeão, função observada, inventário e placar. Catálogo versionado resolve IDs. Política decide se uma solicitação é permitida. CoachService depende de uma porta IA, não da GUI. Repositório de configuração guarda apenas preferências não secretas; SecretStore é separado.

```mermaid
classDiagram
  class Snapshot {phase; generation; players; self_slot; patch}
  class Player {champion; role; items; scores}
  class Catalog {version; champions; items; runes}
  class Gate {allow(); reserve()}
  class CoachService {ask()}
  class AIProvider {<<interface>>\ncomplete()}
  Snapshot "1" *-- "0..10" Player
  CoachService --> Gate
  CoachService --> Catalog
  CoachService --> AIProvider
```

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> ChampSelect: cliente em seleção
  ChampSelect --> Live: jogo iniciado
  Live --> Uncertain: conexão perdida
  Uncertain --> Live: conexão restaurada
  Live --> PostGame: fim confirmado por LCU
  Uncertain --> PostGame: fim confirmado por LCU
  ChampSelect --> Idle: dodge ou fila
  PostGame --> ChampSelect: nova seleção / reset
```

```mermaid
sequenceDiagram
  participant UI as Janela
  participant Service as Aplicação
  participant Riot as APIs locais
  participant AI as OpenAI
  UI->>Service: iniciar observação
  Service->>Riot: GET fase e dados
  Riot-->>Service: snapshot
  Service-->>UI: estado saneado
  UI->>Service: comparar opções
  Service->>Service: política + limite + catálogo
  Service->>AI: contexto sem identificadores
  AI-->>Service: JSON de recomendações
  Service->>Service: validar IDs e geração
  Service-->>UI: recomendações ou erro explícito
```

## Critérios de aceitação
CA01 Sem LoL, permanece responsivo e informa ausência; não inventa partida.
CA02 Em draft com apelido diferente, identifica o campeão pelo cellId.
CA03 Em InProgress ou conexão perdida, botão e serviço bloqueiam IA.
CA04 Nova seleção apaga contexto anterior; resposta antiga é descartada.
CA05 Falha do cofre não escreve chave em arquivo; chave digitada não aparece em logs.
CA06 Build com ID desconhecido é recusada; catálogos indisponíveis bloqueiam análise.
CA07 Demonstração abre sem LoL e sem chamadas externas.
CA08 Executável Windows empacotado abre GUI por duplo clique.
CA09 Erros 401/429/timeout são explicados e não geram retry cobrado.
CA10 Após fim confirmado, revisão explicita lacunas de amostragem e não inventa vitória ou causa de morte.

## Política Riot como requisito de produto
Fontes consultadas em 2026-12-05: https://support-developer.riotgames.com/hc/en-us/articles/22698698001939-League-of-Legends e https://support-developer.riotgames.com/hc/en-us/articles/22698591841939-General-Policies . Exigem registro/auditoria; restringem informações previamente desconhecidas e aplicativos que ditam decisões. A desativação de coaching durante o jogo é uma escolha conservadora deste projeto, não uma afirmação de que toda recomendação ao vivo seja expressamente proibida. Usar APIs locais NÃO equivale a aprovação. Submeter o protótipo ao Developer Portal antes de disponibilizar a jogadores; aprovação depende da Riot.
