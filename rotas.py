import json
from urllib.parse import parse_qs
from repositorio import carregar_pacientes, cadastrar_paciente, finalizar_atendimento, buscar_paciente_por_id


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

def redirecionar(destino):
    return (
        "HTTP/1.1 303 See Other\r\n"
        f"Location: {destino}\r\n"
        "Content-Length: 0\r\n"
        "Connection: close\r\n"
        "\r\n"
    ).encode("utf-8")

def rotear(metodo: str, caminho: str, corpo_texto: str) -> bytes:
    if metodo == "GET":
        registros = carregar_pacientes()

        if caminho == "/":
            return resposta_html("index.html", lista_pacientes={"{{LISTA}}": formatar_lista(registros)})

        elif caminho == "/fila":
            na_fila = [p for p in registros if p.estado == "EM_FILA"]
            return resposta_html("fila.html", lista_pacientes={"{{LISTA}}": formatar_lista(na_fila)})

        elif caminho == "/pacientes":
            return resposta_html("pacientes.html", lista_pacientes={"{{LINHAS}}": formatar_lista(registros)})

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
        post = {k: v[0] for k, v in parse_qs(corpo_texto).items()}

        if caminho == "/pacientes":
            try:
                cadastrar_paciente(post)
                return redirecionar("/")
            except ValueError:
                return resposta_html("400.html", "400 Bad Request")

        elif caminho.startswith("/pacientes/") and caminho.endswith("/finalizar"):
            id_texto = caminho.removeprefix("/pacientes/").removesuffix("/finalizar").strip("/")
            
            if not id_texto.isdigit():
                return resposta_html("400.html", "400 Bad Request")

            try:
                if finalizar_atendimento(int(id_texto), post):
                    return redirecionar("/pacientes")
                return resposta_html("404.html", "404 Not Found")
            except ValueError:
                return resposta_html("400.html", "400 Bad Request")

        return resposta_html("404.html", "404 Not Found")

    return resposta_html("405.html", "405 Method Not Allowed")