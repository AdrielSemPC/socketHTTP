#cliente.py para fins de teste
import socket

ip = "127.0.0.1"
port = 8080

def enviar_requisicao(metodo, caminho="/", dados=None):

    corpo_bytes = dados.encode("utf-8") if dados else b""

    linhas = [
        f"{metodo} {caminho} HTTP/1.1",
        f"Host: {ip}:{port}",
        "User-Agent: ClienteSocketPython/1.0",
        "Connection: close",
    ]

    if dados:
        linhas.append("Content-Type: application/x-www-form-urlencoded")
        linhas.append(f"Content-Length: {len(corpo_bytes)}")

    requisicao = ("\r\n".join(linhas) + "\r\n\r\n").encode("utf-8") + corpo_bytes

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
        cliente.connect((ip, port))

        cliente.sendall(requisicao)

        resposta = b""
        while True:
            pedaco = cliente.recv(4096)
            if not pedaco:
                break
            resposta += pedaco

    cabecalhos, corpo = resposta.split(b"\r\n\r\n", 1)
    print("Cabecalhos recebidos:\n")
    print(cabecalhos.decode("utf-8"))
    print("Corpo recebido:\n")
    print(corpo.decode("utf-8"))

#GET
enviar_requisicao("GET", "/")

#POST
enviar_requisicao("POST", "/pacientes", "mensagem=Ola")