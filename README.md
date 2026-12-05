# Rota · Coach de League of Legends

Uma janela em português para preparar a seleção e revisar a partida. O Rota identifica seu campeão pelo assento local, acompanha as escolhas reveladas e usa o catálogo brasileiro da Riot para explicar picks, runas e ordem de compra. Durante a partida a janela pausa as consultas. No pós-jogo você pode perguntar sobre sua build usando o placar final.

## Abrir no Windows

1. Entre na [compilação para Windows](https://github.com/rcosta2702/lol-coach/actions/workflows/windows.yml). Abra a execução verde mais recente e baixe **Rota-Windows-x64** em **Artifacts**. O download pelo GitHub Actions requer login.
2. Extraia o ZIP e abra **Rota.exe**. **Demonstração** abre uma prévia offline. O executável é portátil e não tem assinatura digital.
3. Abra **Preparar IA → Instalar Ollama para Windows**, conclua a instalação e abra o Ollama. Volte ao Rota e clique em **Baixar modelo (2,5 GB)**. Quando aparecer **Modelo pronto**, feche essa janela. Nas próximas vezes basta abrir o Ollama e o Rota.
4. Abra o cliente do LoL e clique em **Acompanhar**. Durante uma seleção de Summoner’s Rift, o Rota pode sugerir picks enquanto seu campeão estiver aberto e preparar runas e compras após sua escolha. Use o campo inferior para uma dúvida específica. A sugestão automática pode ser desmarcada.

As recomendações são geradas pelo Qwen3 4B em seu computador, sem assinatura ou cobrança por consulta. O Rota fala com o Ollama em 127.0.0.1. A internet é usada para instalar o modelo e consultar o catálogo público da Riot. Mantenha o driver NVIDIA atualizado. O tempo de resposta depende da memória disponível, do tamanho da seleção e de outros programas usando a GPU.

## Projeto

- [Especificação, requisitos EARS, casos de uso e UML](docs/SPEC.md)
- [Decisões e roteiro de validação](docs/VALIDACAO.md)
- Python 3.12, Tkinter, cliente HTTP da biblioteca padrão. Para desenvolver no Windows, instale as dependências de requirements.txt em um ambiente virtual e execute `python rota.pyw`.
- Testes offline com `python -m unittest discover -s tests -v`. O workflow repete os testes no Windows, abre a janela em modo de teste e empacota com PyInstaller.

## Situação perante a Riot

Protótipo de desenvolvimento. O registro e a auditoria pela Riot estão pendentes. A integração com a League Client API local pode mudar entre patches. As decisões de produto e as fontes estão na especificação.

Rota is not endorsed by Riot Games and does not reflect the views or opinions of Riot Games or anyone officially involved in producing or managing Riot Games properties. Riot Games, and all associated properties are trademarks or registered trademarks of Riot Games, Inc.
