from datetime import datetime, timezone
from pathlib import Path


from motor import (
    comparar, criar_evento, montar_boletim, montar_pacote, preparar_eventos,
)
from servicos import (
    carregar_cache, carregar_estado, configuracao, definir_destino,
    escrever_json, salvar_estado,
)


# Lê um número inteiro digitado pelo usuário dentro de um limite válido
def ler_inteiro(mensagem, minimo, maximo):
    while True:
        try:
            texto = input(mensagem).strip()
            numero = int(texto)
            if minimo <= numero <= maximo:
                return numero
        except ValueError:
            pass
        print(f"Entrada inválida. Digite um número entre {minimo} e {maximo}.")



# Salva o cenário atual no arquivo cenario_atual.json
def salvar(estado, config):
    try:
        salvar_estado(estado, config)
    except Exception as erro:
        print(f"Aviso: não foi possível salvar o cenário ({erro}).")


# Mostra o cabeçalho resumido com Origem (FIAP) e Destino (CEP)
def mostrar_cabecalho(estado, config):

    print("\n" + "=" * 60)
    print(f"Origem (A): {config['nome_origem']}")
    if estado is not None:
        destino = estado["destino"]
        print(f"Destino (B): CEP {destino['cep']} — {destino['logradouro']} ({destino['bairro']})")
    print("=" * 60)


# Exibe o comparativo limpo entre as 2 rotas e destaca a vencedora
def mostrar_comparativo(estado, config):
    mostrar_cabecalho(estado, config)
    resultado = comparar(estado["rotas"][:2], estado["eventos"])

    print("\n--- COMPARATIVO ENTRE AS DUAS ROTAS ---")
    nomes_rotas = {1: "Rota 1 (Trajeto Principal)", 2: "Rota 2 (Trajeto Alternativo)"}


    for rota, calculo in zip(estado["rotas"][:2], resultado["rotas"]):
        marca = " ★ [ESCOLHIDA]" if rota["id"] == resultado["recomendada"] else ""
        nome_exibicao = nomes_rotas.get(rota["id"], f"Rota {rota['id']}")
        tempo_min = calculo["tempo_s"] / 60
        indice_medio = (calculo["j"][0] + calculo["j"][1]) / 2

        print(f"\n{nome_exibicao}{marca}")
        print(f"  Situação : {calculo['status']}")
        print(f"  Distância: {calculo['distancia_m']:.0f} m | Tempo estimado: {tempo_min:.1f} min")

        print(f"  Índice de Custo/Risco (J): {indice_medio:.1f} pontos")

        if calculo["barreiras"]:
            print("  Observação: Possui barreira física incompatível (degrau ou interdição).")
        elif calculo["status"] == "Fora do limite":
            print("  Observação: Demora mais de 5 minutos acima da opção mais rápida.")

    print("\n" + "-" * 60)
    if resultado["recomendada"] is not None:
        print(f"DECISÃO: Siga pela {nomes_rotas[resultado['recomendada']]}.")
        print(f"Motivo: {resultado['motivo']}")

    else:
        print(f"DECISÃO: Nenhuma rota recomendada. {resultado['motivo']}")
    print("-" * 60)

    return resultado


# Explica em linguagem simples por que o índice escolheu aquela rota
def explicar_decisao_subjetiva(estado):
    resultado = comparar(estado["rotas"][:2], estado["eventos"])

    nomes_rotas = {1: "Rota 1 (Trajeto Principal)", 2: "Rota 2 (Trajeto Alternativo)"}

    print("\n--- POR QUE ESSA ROTA FOI ESCOLHIDA? ---")

    if resultado["recomendada"] is None:
        print("Nenhuma das duas rotas pôde ser " \
        "recomendada porque ambas têm bloqueios físicos ou passam do tempo limite.")
        return

    escolhida = nomes_rotas[resultado["recomendada"]]
    print(f"A {escolhida} foi selecionada pelo motor de decisão pelos seguintes fatores:\n")

    for calculo in resultado["rotas"]:
        nome = nomes_rotas[calculo["id"]]
        j_min, j_max = calculo["j"]

        if not calculo["viavel"]:
            print(f"• {nome}: Descartada imediatamente porque há um degrau ou interdição no caminho.")
        elif calculo["status"] == "Fora do limite":
            print(f"• {nome}: Descartada porque o tempo de caminhada excedeu a tolerância de 5 minutos.")
        elif calculo["assalto"]:
            print(f"• {nome}: Penalizada fortemente pelo índice devido a alerta de risco crítico (assalto) próximo.")
        elif calculo["acidente"]:
            print(f"• {nome}: Recebeu acréscimo no índice de custo por conta de um acidente registrado no percurso.")
        elif j_min != j_max:
            print(f"• {nome}: O índice calculou uma faixa de incerteza entre {j_min:.1f} e {j_max:.1f} pontos por falta de dados da calçada.")
        else:
            print(f"• {nome}: Apresentou trajeto livre e seguro, fechando com índice de custo em {j_min:.1f} pontos.")

    print(f"\nConclusão final: {resultado['motivo']}")


# Permite escolher entre Rota 1 ou Rota 2 e um dos 4 setores do caminho
def escolher_rota_e_setor(estado):
    total_rotas = min(2, len(estado["rotas"]))
    numero = ler_inteiro(f"Escolha a rota (1 = Principal, 2 = Alternativa): ", 1, total_rotas)
    rota = estado["rotas"][numero - 1]
    print("Setores do trajeto: 1 (Início) | 2 (Meio-Início) | 3 (Meio-Fim) | 4 (Chegada)")
    setor = ler_inteiro("Escolha o setor (1 a 4): ", 1, 4)
    return rota, setor


# Atualiza os cenários pré-definidos de boletim urbano
def sincronizar_boletim(estado, config):
    print("\n--- BOLETIM URBANO ---")
    print("1. Via livre (limpa ocorrências do boletim)")
    print("2. Obras com degrau na Rota 1")
    print("3. Alerta crítico (2 assaltos próximos na Rota 1 + 1 acidente)")
    opcao = ler_inteiro("Escolha o boletim (1 a 3): ", 1, 3)

    modos = {1: "via_livre", 2: "obras", 3: "alerta_critico"}
    modo = modos[opcao]

    manuais = [ev for ev in estado["eventos"] if ev["origem"] == "manual"]
    novos = montar_boletim(estado["rotas"][:2], modo)

    if len(manuais) + len(novos) > 24:
        print("Limite de 24 eventos atingido. Remova eventos antes.")
        return

    estado["eventos"] = novos + manuais
    estado["boletim"] = modo
    salvar(estado, config)
    print("\nBoletim aplicado! Recalculando melhor opção...")
    mostrar_comparativo(estado, config)


# Adiciona um problema manual informado pelo usuário em um setor da rota
def reportar_problema(estado, config):
    if len(estado["eventos"]) >= 24:
        print("Limite de 24 eventos atingido.")
        return

    rota, setor = escolher_rota_e_setor(estado)
    print("Tipo de problema: 1. Degrau | 2. Interdição | 3. Acidente | 4. Assalto")
    opcao = ler_inteiro("Escolha o tipo (1 a 4): ", 1, 4)

    tipos = {1: "degrau", 2: "interdicao", 3: "acidente", 4: "assalto"}
    estado["eventos"].append(criar_evento(rota, setor, tipos[opcao], "manual"))
    salvar(estado, config)
    print("\nOcorrência registrada! Recalculando melhor opção...")
    mostrar_comparativo(estado, config)


# Lista e permite remover eventos ativos no cenário atual
def gerenciar_eventos(estado, config):
    preparados = preparar_eventos(estado["eventos"])
    if not preparados:
        print("\nNenhum evento ativo no momento.")
        return

    print("\n--- EVENTOS ATIVOS ---")
    for i, ev in enumerate(preparados, start=1):
        print(
            f"{i}. {ev['tipo'].upper()} | Rota {ev['rota_informada']}, Setor {ev['trecho_informado']} "
            f"| Raio: {ev['raio_efetivo_m']:.0f} m ({ev['origem']})"
        )

    numero = ler_inteiro("\nNúmero do evento para remover (0 para voltar): ", 0, len(estado["eventos"]))
    if numero > 0:
        estado["eventos"].pop(numero - 1)
        salvar(estado, config)
        print("\nEvento removido! Recalculando...")
        mostrar_comparativo(estado, config)


# Gera o arquivo JSON de SOS ou Localização para serviços públicos simulados
def exportar_apoio(estado, config):
    print("\n1. Acionar SOS simulado | 2. Enviar localização simulada")
    opcao = ler_inteiro("Escolha (1 ou 2): ", 1, 2)
    rota, setor = escolher_rota_e_setor(estado)

    tipo = "sos" if opcao == 1 else "localizacao"
    pacote = montar_pacote(rota, setor, estado["eventos"], tipo)
    pacote["gerado_em_utc"] = datetime.now(timezone.utc).isoformat()

    nome_arquivo = "sos_gerado.json" if tipo == "sos" else "localizacao_gerada.json"
    caminho = config["pasta"] / nome_arquivo
    escrever_json(caminho, pacote)

    print(f"\nArquivo '{nome_arquivo}' gerado com sucesso!")
    print(f"Destinatários acionados: {', '.join(pacote['destinatarios'])}")


# Consulta o CEP do destino B na API ViaCEP e busca as 2 rotas
def selecionar_destino(estado, config):
    cache = carregar_cache(config)
    if cache:
        print(f"CEPs disponíveis offline: {', '.join(cache.keys())}")

    while True:
        cep = input("Digite o CEP de destino em São Paulo (ex: 01310-300 ou 0 para voltar): ").strip()

        if cep == "0":
            print("Operação cancelada.")
            return estado

        if not cep:
            print("Nenhum CEP digitado. Informe os 8 números do CEP ou digite 0 para voltar.")
            continue

        print("Buscando endereço e calculando as duas rotas...")
        try:
            novo_estado, aviso = definir_destino(cep, config)
            break
        except ValueError as erro:
            print(f"\nErro: {erro}\nTente novamente ou digite 0 para voltar.")

    # Garante que apenas 2 rotas sejam mantidas no estado
    novo_estado["rotas"] = novo_estado["rotas"][:2]
    novo_estado["boletim"] = "via_livre"
    novo_estado["eventos"] = []
    salvar(novo_estado, config)
    print(f"\n{aviso}")
    mostrar_comparativo(novo_estado, config)
    return novo_estado


# Loop principal do menu no terminal
def main():
    config = configuracao(Path(__file__).resolve().parent)
    estado, mensagem = carregar_estado(config)

    if estado is not None:
        estado["rotas"] = estado["rotas"][:2]

    print("ROTA SEGURA — Simulador de Mobilidade Acessível")
    print(mensagem)

    while True:
        mostrar_cabecalho(estado, config)
        print("1. Definir destino B por CEP")
        print("2. Comparar as duas rotas (Ver melhor escolha)")
        print("3. Entender por que essa rota foi escolhida")
        print("4. Sincronizar boletim urbano")
        print("5. Reportar problema na via")
        print("6. Listar ou remover eventos")
        print("7. Gerar SOS ou Localização (JSON)")
        print("0. Sair")

        opcao = ler_inteiro("\nEscolha uma opção: ", 0, 7)

        if opcao >= 2 and estado is None:
            print("\nDefina primeiro o destino B (Opção 1).")
            continue

        match opcao:
            case 1:
                estado = selecionar_destino(estado, config)
            case 2:
                mostrar_comparativo(estado, config)
            case 3:
                explicar_decisao_subjetiva(estado)
            case 4:
                sincronizar_boletim(estado, config)
            case 5:
                reportar_problema(estado, config)
            case 6:
                gerenciar_eventos(estado, config)
            case 7:
                exportar_apoio(estado, config)
            case 0:
                print("Encerrando Rota Segura.")
                break


if __name__ == "__main__":
    main()