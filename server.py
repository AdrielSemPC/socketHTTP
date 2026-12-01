import socket
from rotas import rotear

ip = "127.0.0.1"
port = 8080

def iniciar_servidor():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
        servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        servidor.bind((ip, port))
        servidor.listen(5)
        print(f"Servidor escutando em http://{ip}:{port}")

        while True:
            conn, addr = servidor.accept()
            with conn:
                conn.settimeout(5.0)
                try:
                    dados = b""
                    while b"\r\n\r\n" not in dados:
                        pedaco = conn.recv(1024)
                        if not pedaco:
                            break
                        dados += pedaco
                    if b"\r\n\r\n" not in dados:
                        continue

                    cabecalhos, corpo = dados.split(b"\r\n\r\n", 1)
                    linhas = cabecalhos.decode("utf-8", errors="replace").splitlines()
                    metodo, caminho, _ = linhas[0].split(" ")

                    print(f"[{addr[0]}:{addr[1]}] {metodo} {caminho}")

                    content_length = 0
                    for linha in linhas[1:]:
                        if linha.lower().startswith("content-length:"):
                            content_length = int(linha.split(":", 1)[1].strip())
                            break

                    while len(corpo) < content_length:
                        pedaco = conn.recv(1024)
                        if not pedaco:
                            break
                        corpo += pedaco

                    corpo_texto = corpo.decode("utf-8", errors="replace")
                    resposta = rotear(metodo, caminho, corpo_texto)
                    conn.sendall(resposta)
                except Exception as erro:
                    print(f"Erro ao processar requisição de {addr}: {erro}")

if __name__ == "__main__":
    iniciar_servidor()