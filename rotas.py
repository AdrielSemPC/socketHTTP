import json
from urllib.parse import parse_qs
from paciente import ConflitoEstadoError
from repositorio import (
    carregar_pacientes,
    cadastrar_paciente,
    chamar_paciente,
    finalizar_atendimento,
    buscar_paciente_por_id,
    proximo_id_da_fila,
    ordenar_prioridade
)

def ler_dados_post(corpo_texto: str) -> dict:
    texto = corpo_texto.strip()
    if not texto:
        return {}
    if texto.startswith("{") or texto.startswith("["):
        try:
            dados = json.loads(texto)
        except json.JSONDecodeError:
            raise ValueError("JSON inválido.")
        if not isinstance(dados, dict):
            raise ValueError("O corpo JSON deve ser um objeto.")
        return dados
    return {k: v[0] for k, v in parse_qs(texto).items()}

def obter_estatisticas() -> dict:
    pacientes = carregar_pacientes()
    return {
        "total": len(pacientes),
        "por_estado": {
            "EM_FILA": sum(1 for p in pacientes if p.estado == "EM_FILA"),
            "EM_ATENDIMENTO": sum(1 for p in pacientes if p.estado == "EM_ATENDIMENTO"),
            "ATENDIDO": sum(1 for p in pacientes if p.estado == "ATENDIDO"),
        },
        "por_prioridade": {
            "vermelho": sum(1 for p in pacientes if p.prioridade == "vermelho"),
            "amarelo": sum(1 for p in pacientes if p.prioridade == "amarelo"),
            "verde": sum(1 for p in pacientes if p.prioridade == "verde"),
        },
    }

def formatar_lista(pacientes):
    if not pacientes:
        return '<tr><td colspan="5">Nenhum registro encontrado.</td></tr>'

    return "".join(
        f"""
        <tr>
            <td>{p.nome}</td>
            <td>{p.estado}</td>
            <td>{p.prioridade}</td>
            <td>{p.sintomas}</td>
            <td>{p.chegada}</td>
        </tr>
        """
        for p in pacientes
    )

def resposta_html(arquivo, status="200 OK", lista_pacientes=None):
    try:
        with open(f"src/{arquivo}", "r", encoding="utf-8") as f:
            conteudo = f.read()
    except FileNotFoundError:
        conteudo = f"<h1>{status}</h1>"

    if lista_pacientes:
        for chave, valor in lista_pacientes.items():
            conteudo = conteudo.replace(chave, valor)

    corpo_bytes = conteudo.encode("utf-8")
    cabecalhos = (
        f"HTTP/1.1 {status}\r\n"
        "Content-Type: text/html; charset=utf-8\r\n"
        f"Content-Length: {len(corpo_bytes)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    ).encode("utf-8")

    return cabecalhos + corpo_bytes

def resposta_json(dados: dict, status="200 OK") -> bytes:
    corpo_bytes = json.dumps(dados, ensure_ascii=False, indent=2).encode("utf-8")
    cabecalhos = (
        f"HTTP/1.1 {status}\r\n"
        "Content-Type: application/json; charset=utf-8\r\n"
        f"Content-Length: {len(corpo_bytes)}\r\n"
        "Connection: close\r\n"
        "\r\n"
    ).encode("utf-8")
    return cabecalhos + corpo_bytes

def rotear(metodo: str, caminho: str, corpo_texto: str) -> bytes:
    if metodo == "GET":
        registros = carregar_pacientes()

        if caminho == "/":
            return resposta_html("index.html", lista_pacientes={"{{LISTA}}": formatar_lista(registros)})

        elif caminho == "/fila":
            na_fila = ordenar_prioridade()
            return resposta_html("fila.html", lista_pacientes={"{{LISTA}}": formatar_lista(na_fila)})

        elif caminho == "/pacientes":
            return resposta_html("pacientes.html", lista_pacientes={"{{LINHAS}}": formatar_lista(registros)})

        elif caminho == "/estatisticas":
            return resposta_json(obter_estatisticas())

        elif caminho.startswith("/pacientes/"):
            id_texto = caminho.removeprefix("/pacientes/").strip("/")
            if not id_texto.isdigit():
                return resposta_json({"erro": "ID inválido"}, "400 Bad Request")

            paciente = buscar_paciente_por_id(int(id_texto))
            if not paciente:
                return resposta_json({"erro": "Paciente não encontrado"}, "404 Not Found")

            return resposta_json(paciente.__dict__)

        return resposta_html("404.html", "404 Not Found")

    elif metodo == "POST":
        try:
            post = ler_dados_post(corpo_texto)
        except ValueError as e:
            return resposta_json({"erro": str(e)}, "400 Bad Request")

        if caminho == "/pacientes":
            try:
                novo = cadastrar_paciente(post)
                return resposta_json(novo, "201 Created")
            except ValueError as e:
                return resposta_json({"erro": str(e)}, "400 Bad Request")

        elif caminho.startswith("/pacientes/") and caminho.endswith("/finalizar"):
            id_texto = caminho.removeprefix("/pacientes/").removesuffix("/finalizar").strip("/")
            if not id_texto.isdigit():
                return resposta_json({"erro": "ID inválido"}, "400 Bad Request")

            try:
                finalizado = finalizar_atendimento(int(id_texto), post)
                if not finalizado:
                    return resposta_json({"erro": "Paciente não encontrado"}, "404 Not Found")
                return resposta_json(finalizado)
            except ConflitoEstadoError as e:
                return resposta_json({"erro": str(e)}, "409 Conflict")
            except ValueError as e:
                return resposta_json({"erro": str(e)}, "400 Bad Request")

        elif caminho == "/chamar":
            try:
                proximo_id = proximo_id_da_fila()
                if not proximo_id:
                    return resposta_json({"erro": "Nenhum paciente na fila"}, "404 Not Found")
                chamado = chamar_paciente(proximo_id)
                return resposta_json(chamado)
            except ValueError as e:
                return resposta_json({"erro": str(e)}, "400 Bad Request")

        return resposta_json({"erro": "Rota não encontrada"}, "404 Not Found")

    return resposta_json({"erro": "Método não permitido"}, "405 Method Not Allowed")