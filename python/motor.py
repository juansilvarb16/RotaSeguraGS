"""Cálculo por trechos do Rota Segura. Usa somente a biblioteca padrão."""
import math


def distancia_m(ponto_a, ponto_b):
    """Distância esférica em metros. As coordenadas seguem (longitude, latitude)."""
    lon_a, lat_a = ponto_a
    lon_b, lat_b = ponto_b
    lat_a = math.radians(lat_a)
    lat_b = math.radians(lat_b)
    d_lat = lat_b - lat_a
    d_lon = math.radians(lon_b - lon_a)
    valor = math.sin(d_lat / 2) ** 2
    valor += math.cos(lat_a) * math.cos(lat_b) * math.sin(d_lon / 2) ** 2
    return 6371008.8 * 2 * math.asin(math.sqrt(min(1, max(0, valor))))


def comprimentos(coordenadas):
    acumulado = [0.0]
    for indice in range(len(coordenadas) - 1):
        acumulado.append(acumulado[-1] + distancia_m(coordenadas[indice], coordenadas[indice + 1]))
    return acumulado


def ponto_na_rota(rota, fracao):
    """Localiza a posição por distância percorrida, sem exigir GPS do usuário."""
    pontos = rota["coordenadas"]
    acumulado = comprimentos(pontos)
    alvo = acumulado[-1] * fracao
    for indice in range(len(pontos) - 1):
        if acumulado[indice + 1] >= alvo:
            extensao = acumulado[indice + 1] - acumulado[indice]
            parte = (alvo - acumulado[indice]) / extensao if extensao else 0
            return (
                pontos[indice][0] + parte * (pontos[indice + 1][0] - pontos[indice][0]),
                pontos[indice][1] + parte * (pontos[indice + 1][1] - pontos[indice][1]),
            )
    return tuple(pontos[-1])


def criar_evento(rota, trecho, tipo, origem):
    """Cada trecho selecionável representa um quarto da extensão da rota."""
    return {
        "tipo": tipo,
        "ponto": list(ponto_na_rota(rota, (trecho - 0.5) / 4)),
        "raio_m": 60.0 if tipo == "assalto" else 40.0,
        "rota_informada": rota["id"],
        "trecho_informado": trecho,
        "origem": origem,
    }


def preparar_eventos(eventos):
    """Dois assaltos a até 100 m ampliam, ambos, o raio para 80 m."""
    preparados = []
    for evento in eventos:
        copia = dict(evento)
        copia["raio_efetivo_m"] = evento["raio_m"]
        preparados.append(copia)
    for primeiro in range(len(preparados)):
        for segundo in range(primeiro + 1, len(preparados)):
            evento_a = preparados[primeiro]
            evento_b = preparados[segundo]
            if evento_a["tipo"] == "assalto" and evento_b["tipo"] == "assalto":
                if distancia_m(evento_a["ponto"], evento_b["ponto"]) <= 100:
                    evento_a["raio_efetivo_m"] = 80.0
                    evento_b["raio_efetivo_m"] = 80.0
    return preparados


def intersecao_circulo(inicio, fim, centro, raio):
    """Resolve segmento/círculo num plano métrico local à ocorrência.

    As raízes são frações da aresta. A integral usa o comprimento esférico
    da aresta original. A aproximação local evita bibliotecas geográficas.
    """
    latitude = math.radians(centro[1])
    fator_x = 6371008.8 * math.cos(latitude) * math.pi / 180
    fator_y = 6371008.8 * math.pi / 180
    x = (inicio[0] - centro[0]) * fator_x
    y = (inicio[1] - centro[1]) * fator_y
    dx = (fim[0] - inicio[0]) * fator_x
    dy = (fim[1] - inicio[1]) * fator_y
    a = dx * dx + dy * dy
    if a == 0:
        return None
    b = 2 * (x * dx + y * dy)
    c = x * x + y * y - raio * raio
    discriminante = b * b - 4 * a * c
    if discriminante <= 0:
        return None
    raiz = math.sqrt(discriminante)
    entrada = max(0.0, (-b - raiz) / (2 * a))
    saida = min(1.0, (-b + raiz) / (2 * a))
    if saida - entrada <= 1e-12:
        return None
    return entrada, saida


def limites_custo(c_base, cadastro, tipos, alfa):
    """Preserva None. O assalto determina apenas o custo do trecho simulado."""
    if "assalto" in tipos:
        return 0.90, 0.90
    penalidade = tipos.count("acidente") * 0.30
    inferior = c_base + penalidade
    if cadastro is None:
        return inferior, inferior + alfa
    custo = inferior + alfa * (1 - cadastro)
    return custo, custo


def calcular_rota(rota, eventos, alfa):
    preparados = preparar_eventos(eventos)
    pontos = rota["coordenadas"]
    acumulado = comprimentos(pontos)
    total = acumulado[-1]
    if total <= 0:
        raise ValueError("A rota precisa ter extensão positiva.")
    faixas = rota["cadastro"]
    partes = []
    j_inferior = 0.0
    j_superior = 0.0
    extensoes = {1: 0.0, 0: 0.0, None: 0.0}
    eventos_atingidos = []
    barreiras = []
    for indice in range(len(pontos) - 1):
        extensao = acumulado[indice + 1] - acumulado[indice]
        if extensao <= 0:
            continue
        cortes = [0.0, 1.0]
        for fracao in [0.25, 0.5, 0.75]:
            corte = (fracao * total - acumulado[indice]) / extensao
            if 0 < corte < 1:
                cortes.append(corte)
        for faixa in faixas:
            corte = (faixa["fim_fracao"] * total - acumulado[indice]) / extensao
            if 0 < corte < 1:
                cortes.append(corte)
        intersecoes = []
        for numero, evento in enumerate(preparados, start=1):
            intervalo = intersecao_circulo(
                pontos[indice], pontos[indice + 1], evento["ponto"], evento["raio_efetivo_m"])
            if intervalo is not None:
                cortes.extend(intervalo)
                intersecoes.append((numero, intervalo))
        ordenados = sorted(cortes)
        for parte in range(len(ordenados) - 1):
            entrada, saida = ordenados[parte], ordenados[parte + 1]
            tamanho = (saida - entrada) * extensao
            if tamanho <= 1e-8:
                continue
            centro = (entrada + saida) / 2
            inicio_m = acumulado[indice] + entrada * extensao
            fim_m = acumulado[indice] + saida * extensao
            meio_m = acumulado[indice] + centro * extensao
            faixa_atual = faixas[-1]
            for faixa in faixas:
                if meio_m < faixa["fim_fracao"] * total:
                    faixa_atual = faixa
                    break
            indices = []
            tipos = []
            for numero, intervalo in intersecoes:
                if intervalo[0] < centro < intervalo[1]:
                    indices.append(numero)
                    tipos.append(preparados[numero - 1]["tipo"])
                    if numero not in eventos_atingidos:
                        eventos_atingidos.append(numero)
                    if preparados[numero - 1]["tipo"] in ("degrau", "interdicao") and numero not in barreiras:
                        barreiras.append(numero)
            cadastro = faixa_atual["estado"]
            c_base = faixa_atual["c_base"]
            c_menos, c_mais = limites_custo(c_base, cadastro, tipos, alfa)
            extensoes[cadastro] += tamanho
            trecho = min(4, int(meio_m / total * 4) + 1)
            # Une apenas sub-trechos contíguos com os mesmos atributos.
            if (partes and partes[-1]["trecho"] == trecho
                    and partes[-1]["eventos"] == indices
                    and partes[-1]["cadastro"] == cadastro
                    and partes[-1]["c_base"] == c_base
                    and abs(partes[-1]["fim_m"] - inicio_m) < 1e-6):
                partes[-1]["fim_m"] = fim_m
                partes[-1]["a_fim"] = [j_inferior + c_menos * tamanho, j_superior + c_mais * tamanho]
            else:
                partes.append({
                    "trecho": trecho, "inicio_m": inicio_m, "fim_m": fim_m,
                    "cadastro": cadastro, "c_base": c_base, "eventos": indices,
                    "c": [c_menos, c_mais], "a_inicio": [j_inferior, j_superior],
                    "a_fim": [j_inferior + c_menos * tamanho, j_superior + c_mais * tamanho],
                })
            j_inferior += c_menos * tamanho
            j_superior += c_mais * tamanho
    cobertura = (extensoes[1] + extensoes[0]) / total
    tipos_atingidos = [preparados[numero - 1]["tipo"] for numero in eventos_atingidos]
    return {
        "id": rota["id"], "distancia_m": total, "tempo_s": rota["duracao_s"],
        "j": [j_inferior, j_superior], "cobertura": cobertura,
        "h": [extensoes[1] / total, (extensoes[1] + extensoes[None]) / total],
        "d1": extensoes[1], "d0": extensoes[0], "du": extensoes[None],
        "viavel": not barreiras, "barreiras": sorted(barreiras),
        "assalto": "assalto" in tipos_atingidos, "acidente": "acidente" in tipos_atingidos,
        "eventos": sorted(eventos_atingidos), "partes": partes,
        "status": "Aguardando comparação",
    }


def comparar(rotas, eventos, alfa=0.45, tolerancia_s=300):
    resultados = []
    for rota in rotas:
        resultados.append(calcular_rota(rota, eventos, alfa))
    viaveis = []
    for resultado in resultados:
        if resultado["viavel"]:
            viaveis.append(resultado)
        else:
            resultado["status"] = "Excluída por barreira"
    if not viaveis:
        return {"rotas": resultados, "recomendada": None, "finalistas": [],
                "motivo": "Todas as candidatas cruzam barreiras incompatíveis.", "t0": None}
    t0 = min(rota["tempo_s"] for rota in viaveis)
    elegiveis = []
    for resultado in viaveis:
        if resultado["tempo_s"] <= t0 + tolerancia_s + 1e-6:
            resultado["status"] = "Elegível"
            elegiveis.append(resultado)
        else:
            resultado["status"] = "Fora do limite"
    finalistas = elegiveis[:]
    motivo = "Única rota elegível após os filtros físico e temporal."
    criterios = [
        ("assalto", "Evita ocorrência crítica ativa no cenário.", "menor"),
        ("acidente", "Evita acidente simulado.", "menor"),
        ("j_menos", "Menor limite inferior J-.", "menor"),
        ("j_mais", "Menor limite superior J+.", "menor"),
        ("cobertura", "Maior cobertura cadastral.", "maior"),
    ]
    if len(finalistas) > 1:
        for campo, justificativa, direcao in criterios:
            valores = []
            for rota in finalistas:
                if campo == "j_menos":
                    valores.append(rota["j"][0])
                elif campo == "j_mais":
                    valores.append(rota["j"][1])
                else:
                    valores.append(rota[campo])
            melhor = max(valores) if direcao == "maior" else min(valores)
            anteriores = len(finalistas)
            finalistas = [rota for rota, valor in zip(finalistas, valores) if abs(valor - melhor) <= 1e-6]
            if len(finalistas) < anteriores:
                motivo = justificativa
            if len(finalistas) == 1:
                break
    recomendada = finalistas[0]["id"] if len(finalistas) == 1 else None
    if recomendada is None:
        motivo = "Empate técnico em todos os critérios, sem desempate artificial."
    return {
        "rotas": resultados, "recomendada": recomendada,
        "finalistas": [rota["id"] for rota in finalistas], "motivo": motivo, "t0": t0,
    }


def montar_boletim(rotas, modo):
    """Eventos são sintéticos e se apoiam nas geometrias disponíveis."""
    if modo == "via_livre":
        return []
    rota = rotas[0]
    if modo == "obras":
        for via in rota.get("vias", []):
            if "Paulista" in via["nome"]:
                fracao = (via["inicio_fracao"] + via["fim_fracao"]) / 2
                evento = criar_evento(rota, min(4, int(fracao * 4) + 1), "degrau", "boletim")
                evento["ponto"] = list(ponto_na_rota(rota, fracao))
                return [evento]
        return [criar_evento(rota, 1, "degrau", "boletim")]
    assalto = criar_evento(rota, 2, "assalto", "boletim")
    segundo = dict(assalto)
    # A segunda ocorrência fica até 30 m adiante, medida ao longo da rota.
    total = comprimentos(rota["coordenadas"])[-1]
    fracao = min(1.0, .375 + 30 / total)
    segundo["ponto"] = list(ponto_na_rota(rota, fracao))
    segundo["trecho_informado"] = min(4, int(fracao * 4) + 1)
    segundo["origem"] = "boletim_segunda_ocorrencia"
    return [assalto, segundo, criar_evento(rota, 3, "acidente", "boletim")]


def montar_pacote(rota, trecho, eventos, tipo):
    ponto = ponto_na_rota(rota, (trecho - 0.5) / 4)
    proximos = []
    destinatarios = ["rede_de_confianca_simulada"]
    for numero, evento in enumerate(eventos, start=1):
        distancia = distancia_m(ponto, evento["ponto"])
        if distancia <= 100 + 1e-6:
            proximos.append({"evento": numero, "tipo": evento["tipo"], "distancia_m": round(distancia, 3)})
            if evento["tipo"] == "assalto" and "policia_simulada" not in destinatarios:
                destinatarios.append("policia_simulada")
            elif evento["tipo"] == "acidente" and "atendimento_medico_simulado" not in destinatarios:
                destinatarios.append("atendimento_medico_simulado")
    return {
        "versao_modelo": "console-1.0", "simulacao_academica": True, "envio_realizado": False,
        "tipo": tipo, "rota": rota["id"], "trecho": trecho,
        "posicao_simulada_lon_lat": list(ponto), "raio_varredura_m": 100,
        "eventos_proximos": proximos, "destinatarios": destinatarios,
    }
