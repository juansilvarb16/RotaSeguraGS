Simulador acadêmico de mobilidade acessível desenvolvido para a Global Solution CitizenTech. O sistema modela o deslocamento de uma pessoa com mobilidade reduzida (como cadeirante) que precisa evitar degraus e interdições, comparando **duas opções de rotas** (Trajeto Principal e Trajeto Alternativo) diretamente no terminal, utilizando exclusivamente Python e sua biblioteca padrão.

---

## Origem A e Destino B

- **Origem A (Fixa):** FIAP Paulista — Av. Paulista, 1106 (longitude `-46.6524`, latitude `-23.5641`).
- **Destino B (Dinâmico):** Definido pelo usuário no menu por meio de um **CEP** válido da cidade de São Paulo/SP.

A partir do CEP informado, o sistema valida o endereço na API **ViaCEP**, obtém as coordenadas geográficas no **Nominatim (OpenStreetMap)** e solicita **duas alternativas reais de caminhada** ao roteador pedonal **OSRM**.

---

## Como Executar

O projeto requer **Python 3.10 ou superior** (devido ao uso de `match/case`) e conexão com a internet para consultar as APIs públicas. Não há necessidade de instalar bibliotecas externas.

1. Abra o terminal na pasta `python` deste repositorio.
2. Execute o programa principal:
```bash
python main.py
```

O repositorio inicia sem cenarios e destinos salvos. Defina um destino pela opcao 1 do menu. As consultas iniciais precisam de internet; o cache passa a ser criado em `dados/`.

---

## Integrantes do grupo 

*"Daniel Muniz - RM: 573683"*
*"Juan Silva Ribeiro - RM:574190"*