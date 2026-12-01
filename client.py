#cliente.py para fins de teste
import socket
import json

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

# ==============================================================================
# 1. ESTADO INICIAL E FILA VAZIA
# ==============================================================================
enviar_requisicao("GET", "/fila")           # 200 OK (HTML vazio)
enviar_requisicao("GET", "/estatisticas")   # 200 OK (JSON zerado)
enviar_requisicao("POST", "/chamar")        # 404 Not Found (nenhum paciente EM_FILA)

# ==============================================================================
# 2. CADASTRO EM LOTE (TESTE DA HEAP: PRIORIDADE + FIFO)
# ==============================================================================
# Ordem de chegada:
# ID 1: Ana (verde)      -> deve ser a 4ª chamada
# ID 2: Carlos (verde)   -> deve ser o 5º chamado (FIFO após Ana)
# ID 3: Mariana (amarelo)-> deve ser a 3ª chamada
# ID 4: Joao (vermelho)  -> deve ser o 1º chamado (emergência + chegou antes)
# ID 5: Beatriz (vermelho)-> deve ser a 2ª chamada (emergência + FIFO após Joao)

enviar_requisicao("POST", "/pacientes", json.dumps({"nome": "Ana Silva", "sintomas": "Dor de cabeca leve", "prioridade": "verde"}))
enviar_requisicao("POST", "/pacientes", json.dumps({"nome": "Carlos Souza", "sintomas": "Tosse seca", "prioridade": "verde"}))
enviar_requisicao("POST", "/pacientes", json.dumps({"nome": "Mariana Costa", "sintomas": "Febre alta", "prioridade": "amarelo"}))
enviar_requisicao("POST", "/pacientes", "nome=Joao+Pereira&sintomas=Dor+no+peito+intensa&prioridade=vermelho")
enviar_requisicao("POST", "/pacientes", "nome=Beatriz+Lima&sintomas=Falta+de+ar+severa&prioridade=vermelho")

# Verifica se /fila exibe: Joao (1º), Beatriz (2º), Mariana (3º), Ana (4º), Carlos (5º)
enviar_requisicao("GET", "/fila")

# ==============================================================================
# 3. TESTES DE VALIDAÇÃO DE ENTRADA (400 BAD REQUEST)
# ==============================================================================
enviar_requisicao("POST", "/pacientes", '{"nome": "Incompleto"}')                                      # 400 (campos faltando)
enviar_requisicao("POST", "/pacientes", '{"nome": "Teste", "sintomas": "Dor", "prioridade": "roxo"}')    # 400 (prioridade inválida)
enviar_requisicao("POST", "/pacientes", '{json quebrado')                                               # 400 (JSON malformado)

# ==============================================================================
# 4. FLUXO DA HEAP E MÁQUINA DE ESTADOS (EM_FILA -> EM_ATENDIMENTO -> ATENDIDO)
# ==============================================================================
# Chama o 1º da heap (deve retornar ID 4 - Joao Pereira, vermelho)
enviar_requisicao("POST", "/chamar")        # 200 OK (estado -> EM_ATENDIMENTO)

# Tenta finalizar SEM prognóstico (deve falhar com 400 Bad Request)
enviar_requisicao("POST", "/pacientes/4/finalizar", '{}')

# Finaliza corretamente o ID 4 (EM_ATENDIMENTO -> ATENDIDO)
enviar_requisicao("POST", "/pacientes/4/finalizar", '{"prognostico": "Estabilizado e encaminhado"}')  # 200 OK

# Consulta individual do paciente atendido (deve conter o prognostico)
enviar_requisicao("GET", "/pacientes/4")    # 200 OK

# Chama o 2º da heap (deve retornar ID 5 - Beatriz Lima, vermelho, desempate FIFO)
enviar_requisicao("POST", "/chamar")        # 200 OK

# ==============================================================================
# 5. TESTES DE VIOLAÇÃO DA MÁQUINA DE ESTADOS (DEVEM RETORNAR 409 CONFLICT)
# ==============================================================================
# Caso A: Tentar finalizar paciente que ainda está EM_FILA (ID 1 - Ana)
enviar_requisicao("POST", "/pacientes/1/finalizar", '{"prognostico": "Tentativa invalida"}')          # 409 Conflict

# Caso B: Tentar finalizar novamente paciente que já está ATENDIDO (ID 4 - Joao)
enviar_requisicao("POST", "/pacientes/4/finalizar", '{"prognostico": "Tentativa duplicada"}')           # 409 Conflict

# ==============================================================================
# 6. ERROS DE ROTA E MÉTODO (404 / 405) + PAINEL FINAL
# ==============================================================================
enviar_requisicao("GET", "/pacientes/999")  # 404 Not Found (ID inexistente)
enviar_requisicao("GET", "/rota_invalida")  # 404 Not Found
enviar_requisicao("DELETE", "/pacientes")   # 405 Method Not Allowed
enviar_requisicao("GET", "/estatisticas")   # 200 OK (3 EM_FILA, 1 EM_ATENDIMENTO, 1 ATENDIDO)