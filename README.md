# Rota · Coach de League of Legends

Uma janela em português para preparar a seleção e revisar a partida. O Rota identifica seu campeão pelo assento local, acompanha as escolhas reveladas e usa o catálogo brasileiro da Riot para explicar picks, runas e ordem de compra. Durante a partida a janela pausa as consultas. No pós-jogo você pode perguntar sobre sua build usando o placar final.

## Abrir no Windows

1. Entre na [compilação para Windows](https://github.com/rcosta2702/lol-coach/actions/workflows/windows.yml). Abra a execução verde mais recente e baixe **Rota-Windows-x64** em **Artifacts**. O download pelo GitHub Actions requer login.
2. Extraia o ZIP e abra **Rota.exe**. **Demonstração** abre uma prévia offline. O executável é portátil e não tem assinatura digital.
3. Para usar a IA, abra **Configuração**, informe uma chave da API da OpenAI e um modelo disponível no seu projeto com suporte à Responses API e saída JSON. A cobrança é por uso e separada do ChatGPT Plus. A opção de guardar a chave usa o cofre do Windows.
4. Abra o cliente do LoL e clique em **Acompanhar**. Durante uma seleção de Summoner’s Rift, o Rota pode sugerir picks enquanto seu campeão estiver aberto e preparar runas e compras após sua escolha. Use o campo inferior para uma dúvida específica. A sugestão automática pode ser desmarcada.

O limite é de dez tentativas de consulta por partida ou sessão iniciada explicitamente. O aplicativo envia à OpenAI os campeões, a composição, o catálogo, a pergunta e, na revisão, itens e placar. O texto digitado é enviado como escrito. Nick, PUUID e token local não integram o contexto coletado. Configuração local em %LOCALAPPDATA%/LolCoach. Se o LoL ou a seleção não forem reconhecidos, a janela informa a indisponibilidade e volta a tentar.

## Projeto

- [Especificação, requisitos EARS, casos de uso e UML](docs/SPEC.md)
- [Decisões e roteiro de validação](docs/VALIDACAO.md)
- Python 3.12, Tkinter, cliente HTTP da biblioteca padrão. Para desenvolver no Windows, instale as dependências de requirements.txt em um ambiente virtual e execute `python rota.pyw`.
- Testes offline com `python -m unittest discover -s tests -v`. O workflow repete os testes no Windows, abre a janela em modo de teste e empacota com PyInstaller.

## Situação perante a Riot

Protótipo de desenvolvimento. O registro e a auditoria pela Riot estão pendentes. A integração com a League Client API local pode mudar entre patches. As decisões de produto e as fontes estão na especificação.

Rota is not endorsed by Riot Games and does not reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.
