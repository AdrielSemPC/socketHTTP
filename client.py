#cliente.py para fins de teste
import socket
import json

dados = {
    "nome": "Carlos Souza",
    "sintomas": "Tosse seca",
    "prioridade": "verde"
}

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
        linhas.append("Content-Type: application/json; charset=utf-8")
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
    print("\n=== Cabecalhos recebidos ===\n")
    print(cabecalhos.decode("utf-8"))
    print("\n=== Corpo recebido ===\n")
    print(corpo.decode("utf-8"))


# 1. GET de /
enviar_requisicao("GET", "/")

# 2. GET de /fila
enviar_requisicao("GET", "/fila")

# 3. GET de /pacientes
enviar_requisicao("GET", "/pacientes")

# 4. GET de /pacientes/<id> (exemplo com id 1)
enviar_requisicao("GET", "/pacientes/1")

# 5. 5 registros novos em POST (2 verdes, 1 amarelo, 1 vermelho + 1 extra para fechar os 5)
enviar_requisicao("POST", "/pacientes", "nome=Ana+Silva&sintomas=Dor+de+cabeca+leve&prioridade=verde")
enviar_requisicao("POST", "/pacientes", "nome=Carlos+Souza&sintomas=Tosse+seca&prioridade=verde")
enviar_requisicao("POST", "/pacientes", "nome=Mariana+Costa&sintomas=Febre+alta+e+calafrios&prioridade=amarelo")
enviar_requisicao("POST", "/pacientes", "nome=Joao+Pereira&sintomas=Dor+no+peito+intensa&prioridade=vermelho")
enviar_requisicao("POST", "/pacientes", "nome=Beatriz+Lima&sintomas=Corte+superficial+no+dedo&prioridade=verde")

# 6. 2 registros novos em POST usando JSON (um via import, outro manual)
enviar_requisicao("POST", "/pacientes", '{"nome": "Mariana Lima", "sintomas": "Dor torácica intensa", "prioridade": "vermelho"}')
enviar_requisicao("POST", "/pacientes", '{"nome": "Roberto Alves", "sintomas": "Febre alta e tontura", "prioridade": "laranja"}')

# 7. GET de /fila novamente
enviar_requisicao("GET", "/fila")

# 8. POST /chamar (sem corpo de dados, apenas dispara a ação)
enviar_requisicao("POST", "/chamar")

# 9. POST /pacientes/<id>/finalizar (exemplo finalizando o id 4, que era vermelho)
enviar_requisicao("POST", "/pacientes/4/finalizar")

# 10. POST /pacientes/<id>/finalizar (enviando o prognóstico na finalização do atendimento)
enviar_requisicao("POST", "/pacientes/4/finalizar", "prognostico=Paciente+estabilizado+e+encaminhado+para+internacao")

# 11. POST /pacientes/<id> (atualizando dados e prognóstico de um paciente existente, ex: id 3)
enviar_requisicao("POST", "/pacientes/3", "nome=Mariana+Costa&sintomas=Febre+controlada&prioridade=verde&prognostico=Alta+apos+medicacao")

# 12. GET /pacientes/<id> em um endereço inexistente (999)
enviar_requisicao("GET", "/pacientes/999")

# 13. GET /estatisticias (obtém os dados sobre as consultas)
enviar_requisicao("GET", "/estatisticas")