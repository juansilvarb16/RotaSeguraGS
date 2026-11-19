"""Consultas às APIs públicas (ViaCEP, Nominatim, OSRM) e manipulação de JSON."""
import json
import math
import os
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from motor import distancia_m, ponto_na_rota


# Retorna as configurações fixas do projeto (Origem FIAP e URLs das APIs)
def configuracao(pasta):
    return {
        "origem": [-46.6524, -23.5641],
        "nome_origem": "FIAP Paulista — Av. Paulista, 1106",
        "pasta": Path(pasta),
        "viacep": "https://viacep.com.br/ws/",
        "nominatim": os.environ.get("ROTA_NOMINATIM_URL", "https://nominatim.openstreetmap.org/search"),
        "osrm": os.environ.get("ROTA_OSRM_PEDONAL_URL", "https://routing.openstreetmap.de/routed-foot/route/v1/driving"),
        "agente": "RotaSeguraFIAPConsole/1.0",
    }


# Valida e limpa o CEP para conter exatamente 8 dígitos numéricos
def normalizar_cep(texto):
    if not isinstance(texto, str):
        raise ValueError("CEP precisa ser um texto.")
    limpo = texto.strip().replace("-", "")
    if len(limpo) != 8 or not limpo.isdigit():
        raise ValueError("Digite 8 números para o CEP (ex: 01310-200).")
    return limpo


# Grava um dicionário em arquivo JSON
def escrever_json(caminho, dados):
    with caminho.open("w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, indent=2, ensure_ascii=False)


# Lê um arquivo JSON do disco
def ler_json(caminho):
    with caminho.open("r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


# Faz uma requisição GET e converte a resposta JSON
def consultar_json(url, config):
    req = urllib.request.Request(url, headers={"User-Agent": config["agente"]})
    with urllib.request.urlopen(req, timeout=12) as resposta:
        conteudo = resposta.read().decode("utf-8")
    return json.loads(conteudo)


# Verifica se o valor é um número finito dentro do intervalo permitido
def numero_valido(valor, minimo, maximo):
    return type(valor) in (int, float) and minimo <= valor <= maximo and math.isfinite(valor)


# Valida se uma coordenada está dentro da região metropolitana de São Paulo
def validar_ponto(ponto):
    if not isinstance(ponto, (list, tuple)) or len(ponto) != 2:
        raise ValueError("Coordenada inválida.")
    if not numero_valido(ponto[0], -47, -46) or not numero_valido(ponto[1], -24.1, -23.2):
        raise ValueError("Coordenada fora da área de São Paulo.")


# Valida a estrutura de uma rota antes de salvar ou usar (aceita IDs 1 ou 2)
def validar_rota(rota, config, destino):
    if not isinstance(rota, dict) or not 1 <= rota.get("id", 0) <= 2:
        raise ValueError("ID de rota inválido.")
    coords = rota.get("coordenadas")
    if not isinstance(coords, list) or len(coords) < 2:
        raise ValueError("Geometria de rota inválida.")
    for ponto in coords:
        validar_ponto(ponto)
    if distancia_m(coords[0], config["origem"]) > 150:
        raise ValueError("A rota não inicia na FIAP.")
    if distancia_m(coords[-1], destino) > 150:
        raise ValueError("A rota não chega ao destino.")


# Valida os dados completos de um destino (garantindo entre 1 e 2 rotas)
def validar_destino(dados, config):
    if not isinstance(dados, dict) or dados.get("versao") != "console-1.0":
        raise ValueError("Versão de dados incompatível.")
    destino = dados.get("destino", {})
    validar_ponto(destino.get("coordenadas"))
    rotas = dados.get("rotas", [])
    if not 1 <= len(rotas) <= 2:
        raise ValueError("Quantidade de rotas inválida.")
    for rota in rotas:
        validar_rota(rota, config, destino["coordenadas"])
    return dados


# Valida o estado completo do cenário (destino + boletim + eventos)
def validar_estado(estado, config):
    validar_destino(estado, config)
    if estado.get("boletim") not in ("via_livre", "obras", "alerta_critico"):
        raise ValueError("Boletim inválido.")
    eventos = estado.get("eventos", [])
    if not isinstance(eventos, list) or len(eventos) > 24:
        raise ValueError("Limite de 24 eventos excedido.")
    return estado


# Carrega os destinos salvos no cache offline (dados/cache_destinos.json)
def carregar_cache(config):
    caminho = config["pasta"] / "dados" / "cache_destinos.json"
    if not caminho.exists():
        return {}
    try:
        cache = ler_json(caminho)
        validos = {}
        for cep, dados in cache.items():
            try:
                # Ajusta caches antigos que tenham 3 rotas para manter apenas as 2 primeiras
                if isinstance(dados, dict) and isinstance(dados.get("rotas"), list):
                    dados["rotas"] = dados["rotas"][:2]
                validar_destino(dados, config)
                validos[cep] = dados
            except ValueError:
                continue
        return validos
    except Exception:
        return {}


# Consulta o endereço pelo CEP na API ViaCEP
def consultar_endereco(cep, config):
    dados = consultar_json(f"{config['viacep']}{cep}/json/", config)
    if dados.get("erro"):
        raise ValueError("CEP não encontrado no ViaCEP.")
    if dados.get("uf") != "SP" or dados.get("localidade") != "São Paulo":
        raise ValueError("Informe um CEP da cidade de São Paulo/SP.")
    if not dados.get("logradouro"):
        raise ValueError("O CEP informado não possui nome de rua.")
    return dados


# Remove acentos simples para comparar nomes de ruas
def limpar_texto(texto):
    trocas = {
        "á": "a", "à": "a", "ã": "a", "â": "a",
        "é": "e", "ê": "e", "í": "i",
        "ó": "o", "ô": "o", "õ": "o",
        "ú": "u", "ç": "c"
    }
    resultado = texto.lower().strip()
    for acento, sem_acento in trocas.items():
        resultado = resultado.replace(acento, sem_acento)
    return resultado


# Converte o endereço do ViaCEP em coordenada (lon, lat) usando Nominatim
def geocodificar(endereco, config):
    parametros = {
        "street": endereco["logradouro"],
        "postalcode": endereco["cep"],
        "city": "São Paulo",
        "state": "São Paulo",
        "country": "Brasil",
        "format": "jsonv2",
        "addressdetails": 1,
        "limit": 10,
    }

    # Tenta primeiro com o CEP exato; se não achar, busca apenas pelo nome da rua
    for tentativa in range(2):
        if tentativa == 1:
            parametros.pop("postalcode", None)
        time.sleep(1.05)
        url = f"{config['nominatim']}?{urllib.parse.urlencode(parametros)}"
        dados = consultar_json(url, config)

        aproximados = []
        for local in dados:
            osm = local.get("address", {})
            if osm.get("city", osm.get("municipality")) != "São Paulo":
                continue
            rua = osm.get("road", osm.get("pedestrian", local.get("name", "")))
            if limpar_texto(rua) != limpar_texto(endereco["logradouro"]):
                continue

            ponto = [float(local["lon"]), float(local["lat"])]
            validar_ponto(ponto)
            if str(osm.get("postcode", "")).replace("-", "") == endereco["cep"].replace("-", ""):
                return ponto, "Localização exata confirmada."
            aproximados.append(ponto)

        if aproximados:
            return aproximados[0], "Localização aproximada na via."

    raise ValueError("Não foi possível localizar esta rua no mapa.")


# Solicita rotas reais de caminhada ao servidor OSRM
def requisitar_rotas(pontos, config, alternativas):
    coords_str = ";".join(f"{p[0]},{p[1]}" for p in pontos)
    parametros = {
        "alternatives": alternativas,
        "overview": "full",
        "geometries": "geojson",
        "steps": "true",
        "radiuses": ";".join("100" for _ in pontos),
    }
    time.sleep(1.05)
    url = f"{config['osrm'].rstrip('/')}/{coords_str}?{urllib.parse.urlencode(parametros)}"
    resposta = consultar_json(url, config)

    if resposta.get("code") != "Ok":
        raise ValueError("Nenhuma rota pedonal encontrada.")
    return resposta.get("routes", [])


# Converte a resposta do OSRM para o formato padrão do projeto
def converter_rota(dados, numero):
    pontos = dados["geometry"]["coordinates"]
    ruas = []
    vias = []
    percorrido = 0.0
    distancia_total = dados["distance"]

    for perna in dados["legs"]:
        for passo in perna["steps"]:
            nome = (passo.get("name") or "").strip() or "Via sem nome"
            if not ruas or ruas[-1] != nome:
                ruas.append(nome)
            tamanho = passo["distance"]
            if tamanho > 0 and distancia_total > 0:
                vias.append({
                    "nome": nome,
                    "inicio_fracao": min(1.0, percorrido / distancia_total),
                    "fim_fracao": min(1.0, (percorrido + tamanho) / distancia_total),
                })
            percorrido += tamanho

    return {
        "id": numero,
        "coordenadas": pontos,
        "ruas": ruas or ["Via sem nome"],
        "vias": vias,
        "distancia_osrm_m": distancia_total,
        "duracao_s": dados["duration"],
        "cadastro": [{"fim_fracao": 1.0, "estado": None, "c_base": 0.20}],
    }


# Busca até 2 alternativas de caminhada entre a FIAP e o destino
def buscar_candidatas(destino, config):
    bruto = requisitar_rotas([config["origem"], destino], config, "2")
    rotas = []
    geometrias = []

    for candidata in bruto:
        if len(rotas) == 2:
            break
        rota = converter_rota(candidata, len(rotas) + 1)
        validar_rota(rota, config, destino)
        chave = tuple(tuple(p) for p in rota["coordenadas"])
        if chave not in geometrias:
            geometrias.append(chave)
            rotas.append(rota)

    # Caso o OSRM retorne apenas 1 rota direta, gera 1 alternativa passando por um desvio lateral
    if len(rotas) < 2 and rotas:
        meio = ponto_na_rota(rotas[0], 0.5)
        inicio = config["origem"]
        dx = (destino[0] - inicio[0]) * math.cos(math.radians(meio[1]))
        dy = destino[1] - inicio[1]
        norma = math.hypot(dx, dy)

        if norma > 0:
            ponto_desvio = [
                meio[0] - (dy / norma) * 0.0015 / math.cos(math.radians(meio[1])),
                meio[1] + (dx / norma) * 0.0015,
            ]
            try:
                extras = requisitar_rotas([inicio, ponto_desvio, destino], config, "false")
                for candidata in extras:
                    if len(rotas) == 2:
                        break
                    rota = converter_rota(candidata, len(rotas) + 1)
                    validar_rota(rota, config, destino)
                    chave = tuple(tuple(p) for p in rota["coordenadas"])
                    if chave not in geometrias:
                        geometrias.append(chave)
                        rotas.append(rota)
            except Exception:
                pass

    if not rotas:
        raise ValueError("Nenhuma rota válida retornada.")
    return rotas


# Orquestra a busca do CEP, geocodificação e rotas (com fallback offline)
def definir_destino(cep_digitado, config):
    cep = normalizar_cep(cep_digitado)
    cache = carregar_cache(config)

    if cep in cache:
        return json.loads(json.dumps(cache[cep])), "Destino carregado do cache offline."

    try:
        endereco = consultar_endereco(cep, config)
        coordenadas, precisao = geocodificar(endereco, config)
        rotas = buscar_candidatas(coordenadas, config)

        dados = {
            "versao": "console-1.0",
            "origem": config["origem"],
            "destino": {
                "cep": cep,
                "logradouro": endereco["logradouro"],
                "bairro": endereco["bairro"],
                "cidade": endereco["localidade"],
                "uf": endereco["uf"],
                "coordenadas": coordenadas,
                "fonte_geocodificacao": "Nominatim / OpenStreetMap",
                "precisao": precisao,
            },
            "rotas": rotas,
            "fonte_rotas": "OSRM pedonal / OpenStreetMap",
            "consultado_em_utc": datetime.now(timezone.utc).isoformat(),
        }
        validar_destino(dados, config)
    except Exception as erro:
        raise ValueError(f"Não foi possível consultar o CEP: {erro}")

    cache[cep] = dados
    try:
        escrever_json(config["pasta"] / "dados" / "cache_destinos.json", cache)
    except Exception:
        pass

    return dados, "Endereço e rotas obtidos com sucesso!"


# Carrega o último cenário salvo ao abrir o programa
def carregar_estado(config):
    caminho = config["pasta"] / "cenario_atual.json"
    if not caminho.exists():
        return None, "Nenhum cenário anterior. Use a opção 1 para começar."
    try:
        estado = ler_json(caminho)
        if isinstance(estado, dict) and isinstance(estado.get("rotas"), list):
            estado["rotas"] = estado["rotas"][:2]
        return validar_estado(estado, config), "Cenário anterior restaurado."
    except Exception:
        return None, "Cenário salvo inválido. Defina um novo destino."


# Salva o cenário atual em cenario_atual.json
def salvar_estado(estado, config):
    validar_estado(estado, config)
    escrever_json(config["pasta"] / "cenario_atual.json", estado)