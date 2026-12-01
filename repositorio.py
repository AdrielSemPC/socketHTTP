import heapq
import json
import os

from datetime import datetime
from paciente import Paciente

ARQUIVO_JSON = "pacientes.json"

PESO_PRIORIDADE = {
    "vermelho": 1,
    "laranja": 2,
    "verde": 3,
}

def chave_prioridade(p: Paciente) -> tuple:
    dt_chegada = datetime.strptime(p.chegada, "%d-%m-%Y às %H:%M:%S")
    peso = PESO_PRIORIDADE.get(p.prioridade, 3)
    return (peso, dt_chegada, p.id)

def carregar_pacientes() -> list[Paciente]:
    if not os.path.exists(ARQUIVO_JSON):
        return []
    with open(ARQUIVO_JSON, "r", encoding="utf-8") as f:
        try:
            return [Paciente(**item) for item in json.load(f)]
        except json.JSONDecodeError:
            return []


def buscar_paciente_por_id(id_paciente: int) -> Paciente | None:
    for p in carregar_pacientes():
        if p.id == int(id_paciente):
            return p
    return None


def salvar_pacientes(pacientes: list[Paciente]):
    with open(ARQUIVO_JSON, "w", encoding="utf-8") as f:
        json.dump([p.__dict__ for p in pacientes], f, ensure_ascii=False, indent=2)


def proximo_id(pacientes: list[Paciente]) -> int:
    return max((p.id for p in pacientes), default=0) + 1


def buscar_paciente_por_id(id_paciente: int) -> Paciente | None:
    for p in carregar_pacientes():
        if p.id == int(id_paciente):
            return p
    return None


def cadastrar_paciente(dados_post: dict) -> dict:
    pacientes = carregar_pacientes()
    novo = Paciente(
        id=proximo_id(pacientes),
        nome=dados_post.get("nome", ""),
        sintomas=dados_post.get("sintomas", ""),
        prioridade=dados_post.get("prioridade", "verde"),
    )
    pacientes.append(novo)
    salvar_pacientes(pacientes)
    return novo.__dict__


def proximo_id_da_fila() -> int | None:
    heap = []
    for p in carregar_pacientes():
        if p.estado == "EM_FILA":
            heapq.heappush(heap, (chave_prioridade(p), p.id))

    if not heap:
        return None

    _, id_escolhido = heapq.heappop(heap)
    return id_escolhido


def ordenar_prioridade() -> list[Paciente]:
    heap = []
    for p in carregar_pacientes():
        if p.estado == "EM_FILA":
            heapq.heappush(heap, (chave_prioridade(p), p))

    fila_ordenada = []
    while heap:
        _, paciente = heapq.heappop(heap)
        fila_ordenada.append(paciente)

    return fila_ordenada


def chamar_paciente(id_paciente: int) -> dict | None:
    pacientes = carregar_pacientes()
    for p in pacientes:
        if p.id == int(id_paciente):
            p.atualizar(estado="EM_ATENDIMENTO")
            salvar_pacientes(pacientes)
            return p.__dict__
    return None


def finalizar_atendimento(id_paciente: int, dados_post: dict) -> dict | None:
    prognostico = str(dados_post.get("prognostico", "")).strip()
    if not prognostico:
        raise ValueError("O prognóstico é obrigatório para finalizar o atendimento.")
    
    pacientes = carregar_pacientes()
    for p in pacientes:
        if p.id == int(id_paciente):
            p.atualizar(
                estado="ATENDIDO",
                prognostico=prognostico
            )
            salvar_pacientes(pacientes)
            return p.__dict__
    return None;


#função base para testar o post. não é mais utilizada.
def editar_paciente(id_paciente: int, dados_post: dict) -> dict | None:
    pacientes = carregar_pacientes()
    for p in pacientes:
        if p.id == int(id_paciente):
            p.atualizar(
                nome=dados_post.get("nome"),
                sintomas=dados_post.get("sintomas"),
                prioridade=dados_post.get("prioridade"),
                estado=dados_post.get("estado"),
                prognostico=dados_post.get("prognostico"),
            )
            salvar_pacientes(pacientes)
            return p.__dict__
    return None