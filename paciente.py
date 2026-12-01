from datetime import datetime

PRIORIDADES = {"vermelho", "amarelo", "verde"}
ESTADOS = {"EM_FILA", "EM_ATENDIMENTO", "ATENDIDO"}

class Paciente:
    def __init__(
        self,
        id: int,
        nome: str,
        sintomas: str = "Não informados",
        prioridade: str = "verde",
        estado: str = "EM_FILA",
        chegada: str = None,
        prognostico: str = "A ser avaliado",
    ):
        self.id = int(id)
        self.chegada = chegada or datetime.now().strftime("%d-%m-%Y às %H:%M:%S")
        self.atualizar(
            nome=nome,
            sintomas=sintomas,
            prioridade=prioridade,
            estado=estado,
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
            self.prioridade = p if p in PRIORIDADES else "verde"

        if estado is not None:
            e = str(estado).strip().upper()
            self.estado = e if e in ESTADOS else "EM_FILA"

        if prognostico is not None:
            self.prognostico = str(prognostico).strip()