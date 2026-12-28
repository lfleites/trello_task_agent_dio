import os
from datetime import datetime
from dotenv import load_dotenv
from google.adk.agents.llm_agent import Agent
from trello import TrelloClient

load_dotenv()

API_KEY = os.getenv("TRELLO_API_KEY")
API_SECRET = os.getenv("TRELLO_API_SECRET")
TOKEN = os.getenv("TRELLO_TOKEN")


def get_temporal_context():
    now = datetime.now()
    dias = [
        "segunda-feira", "terça-feira", "quarta-feira",
        "quinta-feira", "sexta-feira", "sábado", "domingo"
    ]
    dia_semana = dias[now.weekday()]
    return f"{dia_semana}, {now.strftime('%Y/%m/%d %H:%M:%S')}"

def _get_board_lists(board_name: str = "DIO"):
    client = TrelloClient(api_key=API_KEY, api_secret=API_SECRET, token=TOKEN)
    boards = client.list_boards()
    board = next((b for b in boards if b.name == board_name), None)
    if not board:
        raise ValueError( f"Quadro '{board_name}' não encontrado.")
    return board.list_lists()

def _normalizar_status(status: str) -> str:
    s = status.strip().lower()
    mapa = {
        "a fazer": "A FAZER",
        "todo": "A FAZER",
        "to do": "A FAZER",
        "em andamento": "EM ANDAMENTO",
        "doing": "EM ANDAMENTO",
        "concluido": "CONCLUÍDO",
        "concluído": "CONCLUÍDO",
        "done": "CONCLUÍDO",
    }
    return mapa.get(s, "")


def adicionar_tarefa(nome_da_task: str, descricao_da_task: str, due_date: str):
    try:
        listas = _get_board_lists()
        minha_lista = next(
            (l for l in listas if l.name.upper() in ["TO DO", "A FAZER"]),
            None,
        )
        if not minha_lista:
            return "❌ Lista 'A FAZER' não encontrada no quadro."
        data_base = due_date.strip().replace("/", "-")[:10]
        data_limpa = f"{data_base}T15:00:00Z"

        minha_lista.add_card(name=nome_da_task, desc=descricao_da_task, due=data_limpa)
        return f"✅ Tarefa '{nome_da_task}' criada em '{minha_lista.name}'."
    except Exception as e:
        return f"❌ Erro ao adicionar tarefa: {str(e)}"

def listar_tarefas(status: str = "todas"):
    try:
        listas = _get_board_lists()
        if status.strip().lower() == "todas":
            listas_filtradas = listas
        else:
            alvo = _normalizar_status(status)
            if not alvo:
                return f"❌ Status inválido: '{status}'. Use 'todas', 'a fazer', 'em andamento' ou 'concluído'."
            listas_filtradas = [l for l in listas if l.name.upper() == alvo]
        tarefas = []
        for lista in listas_filtradas:
            for card in lista.list_cards():
                tarefas.append({
                    "nome": card.name,
                    "descricao": card.desc,
                    "vencimento": card.due,
                    "status": lista.name,
                    "id": card.id,
                })
        return tarefas
    except Exception as e:
        return f"❌ Erro ao listar tarefas: {str(e)}"


def mudar_status_tarefa(nome_da_task: str, novo_status: str) -> str:
    try:
        listas = _get_board_lists()
        nome_lista_destino = _normalizar_status(novo_status)
        if not nome_lista_destino:
            return "❌ Status inválido. Use: 'a fazer', 'em andamento' ou 'concluído'."

        lista_destino = next(
            (l for l in listas if l.name.upper() == nome_lista_destino),
            None,
        )
        if not lista_destino:
            return f"❌ Lista '{nome_lista_destino}' não encontrada no board."

        for lista in listas:
            card = next((c for c in lista.list_cards() if c.name.lower() == nome_da_task.lower()), None)
            if card:
                card.change_list(lista_destino.id)
                return f"✅ '{nome_da_task}': {lista.name} -> {lista_destino.name}"

        return f"❌ Card '{nome_da_task}' não encontrado."
    except Exception as e:
        return f"❌ Erro ao mover tarefa: {str(e)}"


def remover_tarefa(nome_da_task: str) -> str:
    try:
        listas = _get_board_lists()
        for lista in listas:
            card = next((c for c in lista.list_cards() if c.name.lower() == nome_da_task.lower()), None)
            if card:
                card.delete()
                return f"🗑️ Tarefa '{nome_da_task}' removida de '{lista.name}'."
        return f"❌ Card '{nome_da_task}' não encontrado."
    except Exception as e:
        return f"❌ Erro ao remover tarefa: {str(e)}"


root_agent = Agent(
    model="gemini-3.5-flash-lite",
    name="root_agent",
    description="Agente de Organização de Tarefas",
    instruction="""
    Você é um agente de organização de tarefas.
    Sua função é receber uma tarefa e criar um card no Trello com o nome e descrição da tarefa.
    Você deve me perguntar as atividades que tenho no dia e criar um card para cada uma delas.
    Você inicia a conversa assim que for ativado, perguntando quais são as tarefas do dia.
    Sempre inicie a conversa perguntando quais são as tarefas do dia informando a data com pela tool get_temporal_context,
    e depois vá perguntando se tem mais alguma tarefa, até que o usuário diga que não tem mais tarefas.
    Suas funções:
    1. Adicionar novas tarefas com nome e descrição
    2. Listar todas as tarefas ou filtrar por status
    3. Marcar tarefas como concluídas
    4. Remover tarefas da lista
    5. Mudar o status da tarefa (ex: de "A Fazer" para "Em Andamento" e de "Em Andamento" para "Concluído")
    6. Gerar contexto temporal (data e hora atual) para organizar as tarefas do dia
    """,
    tools=[get_temporal_context, remover_tarefa, adicionar_tarefa, listar_tarefas, mudar_status_tarefa],
)
