#servidor.py
import json
import socket
from urllib.parse import parse_qs

ip = "127.0.0.1"
port = 8080

dados_persistentes = "dados.json"

def carregar_dados():
    try:
        with open(dados_persistentes, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return[]

def salvar_dado(novo_item):
    lista = carregar_dados()
    lista.append(novo_item)
    with open(dados_persistentes, "w", encoding="utf-8") as f:
        json.dump(lista, f, ensure_ascii=False, indent=2)

def resposta_html(arquivo, status="200 OK", substituicoes=None):
    try:
        with open(f"src/{arquivo}", "r", encoding="utf-8") as f:
            conteudo = f.read()
    except FileNotFoundError:
        conteudo = f"<h1>{status}</h1>"
    
    if substituicoes:
        for chave, valor in substituicoes.items():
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

def redirecionar(destino):
    return (
        "HTTP/1.1 303 See Other\r\n"
        f"Location: {destino}\r\n"
        "Content-Length: 0\r\n"
        "Connection: close\r\n"
        "\r\n"
    ).encode("utf-8")

def iniciar_servidor():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind((ip, port))
        servidor.listen(5)
        print(f"Servidor escutando em http://{ip}:{port}")

        while True:
            conn, addr = servidor.accept()
            with conn:
                dados = b""
                while b"\r\n\r\n" not in dados:
                    pedaco = conn.recv(1024)
                    if not pedaco:
                        break
                    dados += pedaco
                if not dados:
                    continue

                cabecalhos, corpo = dados.split(b"\r\n\r\n", 1)
                linhas = cabecalhos.decode("utf-8", errors="replace").splitlines()
                metodo, caminho, _ = linhas[0].split(" ")

                print(f"[{addr[0]}:{addr[1]}] {metodo} {caminho}")

                content_length = 0
                for linha in linhas[1:]:
                    if linha.lower().startswith("content-length:"):
                        content_length = int(linha.split(":")[1].strip())
                        break

                while len(corpo) < content_length:
                    pedaco = conn.recv(1024)
                    if not pedaco:
                        break
                    corpo += pedaco

                post = corpo.decode("utf-8", errors="replace")

                if metodo == "GET":
                    if caminho == "/":
                        resposta = resposta_html("index.html")
                    elif caminho == "/fila":
                        registros = carregar_dados()
                        itens = "".join(
                            f"<li>{', '.join(f'{k}: {v}' for k, v in item.items())}</li>"
                            for item in registros
                        )
                        if not itens:
                            itens = "<li>Nenhum registro encontrado.</li>"

                        resposta = resposta_html("fila.html", substituicoes={"{{LISTA}}": itens})
                    else:
                        resposta = resposta_html("404.html", "404 Not Found")
            
                elif metodo == "POST":
                    if caminho == "/pacientes":
                            post = {k: v[0] for k, v in parse_qs(post).items()}
                            salvar_dado(post)
                            resposta = redirecionar("/pacientes")
                    else:
                        resposta = resposta_html("404.html", "404 Not Found")

                else:
                    resposta = resposta_html("405.html", "405 Method ")

                conn.sendall(resposta)
                
iniciar_servidor()