from datetime import datetime

PRIORIDADES = {"vermelho", "amarelo", "verde"}
ESTADOS = {"EM_FILA", "EM_ATENDIMENTO", "ATENDIDO"}
TRANSICOES = {"EM_FILA": "EM_ATENDIMENTO", "EM_ATENDIMENTO": "ATENDIDO", "ATENDIDO": None}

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
            self.nome = str(nome).strip().title()
            if not self.nome:
                raise ValueError("O campo 'nome' é obrigatório.")

        if sintomas is not None:
            self.sintomas = str(sintomas).strip()

        if prioridade is not None:
            p = str(prioridade).strip().lower()
            if p not in PRIORIDADES:
                raise ValueError(f"Prioridade inválida: '{prioridade}'.")
            self.prioridade = p

        if estado is not None:
            novo_estado = str(estado).strip().upper()
            if novo_estado not in ESTADOS:
                raise ValueError(f"Estado inválido: '{estado}'.")

            if novo_estado != self.estado:
                proximo_permitido = TRANSICOES.get(self.estado)
                if novo_estado != proximo_permitido:
                    raise ValueError(
                        f"Transição proibida: não é possível ir de '{self.estado}' para '{novo_estado}'."
                    )
                self.estado = novo_estado

        if prognostico is not None:
            self.prognostico = str(prognostico).strip()