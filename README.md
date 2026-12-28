# Agente de Tarefas no Trello (Google ADK + Gemini)

Agente conversacional em Python construído com **Google ADK**, **Gemini** usando modelo `gemini-3.5-flash-lite` e **py-trello** para organizar tarefas diárias diretamente em um quadro do Trello.

## Ferramentas do Agente
- `get_temporal_context`: retorna o dia da semana e a data/hora atual.
- `adicionar_tarefa`: cria um card na lista **A fazer** com nome, descrição e vencimento.
- `listar_tarefas`: lista todas as tarefas ou filtra por status (`a fazer`, `em andamento`, `concluído`).
- `mudar_status_tarefa`: move um card entre **A fazer**, **Em andamento** e **Concluído**.
- `remover_tarefa`: exclui um card do quadro pelo nome.

## Melhorias Implementadas e Correção do `D-1`
1. **Correção do `D-1` (dia da semana e vencimento):**
   - `get_temporal_context()`: antes o agente retornava o dia da semana com um dia de atraso (por exemplo, se era segunda, retornava domingo); agora passou a retornar o dia da semana via `weekday()`, evitando que o modelo erre o dia atual.
   - `adicionar_tarefa()`: antes, ao cadastrar uma tarefa pelo agente, no Trello aparecia com data errada (por exemplo, se era dia 28/12/2026, aparecia 27/12/2026); agora a data é normalizada para `{YYYY-MM-DD}T15:00:00Z` (12:00 UTC-3), evitando que o Trello registre o vencimento no dia anterior.
2. **Helper de conexão (`_get_board_lists`):** centraliza a autenticação e busca das listas do quadro `DIO`.
3. **Normalização de status (`_normalizar_status`):** aceita variações com e sem acento, por exemplo `concluído` e `concluido`.
4. **Tratamento de erros (`try/except`):** todas as ferramentas retornam mensagens amigáveis em caso de falha.
5. **Remoção de tarefas (`remover_tarefa`):** implementada para cumprir a instrução do agente.

## Como Configurar e Rodar
1. Crie e ative o ambiente virtual:
   ```bash
   python3 -m venv lab04
   source lab04/bin/activate
   pip install -r requirements.txt
   ```
2. Copie `.env.exemplo` para `.env` e preencha suas chaves do Google AI Studio e do Trello (Power-Ups).
3. No Trello, crie um quadro chamado `DIO` com as listas: `A fazer`, `Em andamento` e `Concluído`.
4. Inicie o agente:
   ```bash
   adk web --port 8050
   ```
5. Acesse `http://localhost:8050`, selecione `trello_task_agent` e converse com o agente.

## Evidências (Prints)

### Listagem e Conclusão
![Listagem no agente](prints/lista_tarefas_agente1.png)
![Listagem no Trello](prints/lista_tarefas_trello1.png)
![Conclusão no agente](prints/etapa1_conclusao_agente.png)
![Conclusão no Trello](prints/etapa1_conclusao_trello.png)

### Correção do D-1 e Melhorias
![Correção do dia da semana](prints/correcao_dia.png)
![Listagem com acento em status](prints/lista_tarefas_acento.png)
![Criar tarefa no agente](prints/criar_tarefa_testarexclusao_agente.png)
![Criar tarefa no Trello](prints/criar_tarefa_testarexclusao_trello.png)
![Remover tarefa no agente](prints/teste_remover_tarefa_agente.png)
