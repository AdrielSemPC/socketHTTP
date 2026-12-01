from datetime import datetime

PRIORIDADES = {"vermelho", "amarelo", "verde"}
ESTADOS = {"EM_FILA", "EM_ATENDIMENTO", "ATENDIDO"}
TRANSICOES = {"EM_FILA": "EM_ATENDIMENTO", "EM_ATENDIMENTO": "ATENDIDO", "ATENDIDO": None}

class ConflitoEstadoError(Exception):
    pass

class Paciente:
    def __init__(
        self,
        id: int,
        nome: str,
        sintomas: str = "",
        prioridade: str = "verde",
        estado: str = "EM_FILA",
        chegada: str = None,
        prognostico: str = "",
    ):
        self.id = int(id)
        self.chegada = chegada or datetime.now().strftime("%d-%m-%Y às %H:%M:%S")

        estado_inicial = str(estado).strip().upper()
        if estado_inicial not in ESTADOS:
            raise ValueError(f"Estado inicial inválido: '{estado}'.")
        self.estado = estado_inicial

        self.atualizar(
            nome=nome,
            sintomas=sintomas,
            prioridade=prioridade,
            prognostico=prognostico,
        )

    def atualizar(self, nome=None, sintomas=None, prioridade=None, estado=None, prognostico=None):
        if nome is not None:
            if not isinstance(nome, str) or not nome.strip():
                raise ValueError("O campo 'nome' é obrigatório e deve ser texto.")
            self.nome = nome.strip().title()

        if sintomas is not None:
            if not isinstance(sintomas, str) or not sintomas.strip():
                raise ValueError("O campo 'sintomas' é obrigatório e deve ser texto.")
            self.sintomas = sintomas.strip()

        if prioridade is not None:
            if not isinstance(prioridade, str):
                raise ValueError("O campo 'prioridade' deve ser texto.")
            p = prioridade.strip().lower()
            if p not in PRIORIDADES:
                raise ValueError(f"Prioridade inválida: '{prioridade}'.")
            self.prioridade = p

        if estado is not None:
            if not isinstance(estado, str):
                raise ValueError("O campo 'estado' deve ser texto.")
            novo_estado = estado.strip().upper()
            if novo_estado not in ESTADOS:
                raise ValueError(f"Estado inválido: '{estado}'.")

            proximo_permitido = TRANSICOES.get(self.estado)
            if novo_estado != proximo_permitido:
                raise ConflitoEstadoError(
                    f"Transição proibida: '{self.estado}' -> '{novo_estado}'."
                )
            self.estado = novo_estado

        if prognostico is not None:
            if not isinstance(prognostico, str):
                raise ValueError("O campo 'prognostico' deve ser texto.")
            self.prognostico = prognostico.strip()