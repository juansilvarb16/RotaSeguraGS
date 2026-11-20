# Python — simulador de mobilidade acessível

**Responsável pela frente: Juan Silva Ribeiro**, no projeto coletivo Rota Segura.

[Visão geral](../README.md) · [Registro de uso de IA](prompts.md)

Simulador acadêmico de mobilidade acessível desenvolvido para a Global Solution CitizenTech. O sistema modela o deslocamento de uma pessoa com mobilidade reduzida (como cadeirante) que precisa evitar degraus e interdições, comparando **duas opções de rotas** (Trajeto Principal e Trajeto Alternativo) diretamente no terminal, utilizando exclusivamente Python e sua biblioteca padrão.

---

## Funcionalidades

*"O programa abre um menu com 7 opções:"*

**1 - Buscar destino por CEP:** consulta o CEP na API ``ViaCEP``, busca duas rotas e zera o cenário (sem eventos, boletim "via livre")

**2 - Comparar as duas rotas:** Mostra distância, tempo, situação e índice J de cada rota e indica a escolhida

**3 - Entender por que essa rota foi escolhida:** Explica em linguagem simples por que cada rota foi aceita ou descartada

**4 - Sincronizar boletim urbano:** Aplica um cenário pronto: via livre, obras com degrau ou alerta crítico

**5 - Reportar problema na via:** Adiciona um evento manual (degrau, interdição, acidente ou assalto) em um setor de uma rota

**6 - Listar ou remover eventos:** Mostra os eventos ativos com o raio efetivo e permite remover um deles

**7 - Gerar SOS ou Localização (JSON):** Cria um arquivo JSON simulado com os destinatários que seriam acionados

**0 - Sair:** Encerra o programa

O cenário é salvo em cenario_atual.json, então o programa retoma de onde parou na próxima execução. Os CEPs já consultados ficam em cache e podem ser usados offline.

---

## Como a decisão é calculada
**1. Setores e eventos**
    Cada rota é dividida em 4 setores de mesmo comprimento (1 = início, 2 = meio-início, 3 = meio-fim, 4 = chegada).
    Um evento é posicionado no centro do setor escolhido e tem um raio de influência: 60 m para assalto e 40 m para os demais.
    Dois assaltos a até 100 m um do outro ampliam o raio dos dois para 80 m.
    O programa aceita no máximo 24 eventos por cenário.

**2. Custo por trecho**

    A rota é fatiada nos pontos onde muda a faixa cadastral, o setor ou a área de algum evento. Em cada fatia, o custo é calculado assim:

    • Assalto na área: custo fixo de 0,90.
    • Acidente na área: soma 0,30 por acidente ao custo base da faixa.
    • Calçada cadastrada: o custo depende do cadastro (c_base + penalidades + α × (1 − cadastro)).
    • Calçada sem dado: o custo vira uma faixa de incerteza, de c_base + penalidades até esse valor + α. A falta de dado não é      tratada  como segurança.

    O parâmetro padrão é α = 0,45.

**3. Índice J**

    O índice é a soma do custo pelo comprimento de cada fatia, o equivalente discreto de uma integral ao longo da rota. Ele é guardado como um intervalo [J−, J+]. O terminal mostra a média dos dois e, na explicação, a faixa de incerteza quando existe.

    Também são calculados a cobertura cadastral (parte da rota com dado) e a fração da rota com calçada adequada.

    4. Comparação das rotas
    •Filtro físico: rotas que passam por degrau ou interdição são excluídas ("Excluída por barreira").
    •Filtro de tempo: só ficam elegíveis as rotas com tempo de até 5 minutos (300 s) acima da mais rápida entre as viáveis ("Fora do limite" para as demais).
    •Desempate, nesta ordem: evita assalto → evita acidente → menor J− → menor J+ → maior cobertura cadastral.
    •Se ainda houver empate, o programa não escolhe nenhuma rota e informa isso, sem desempate artificial.


**5. Boletins prontos**
    `Via livre:` remove os eventos do boletim, mantendo os manuais.
    Obras: um degrau na Rota 1, na via da Paulista quando ela existe, ou no primeiro setor.
    Alerta crítico: dois assaltos próximos no setor 2 da Rota 1 (o segundo a cerca de 30 m do primeiro) e um acidente no setor 3.

**6. SOS e localização simulados**

    O pacote JSON traz a posição simulada do setor escolhido, o raio de varredura de 100 m, os eventos próximos e os destinatários:

    •sempre a rede_de_confianca_simulada
    •policia_simulada, se houver assalto a até 100 m
    •atendimento_medico_simulado, se houver acidente a até 100 m

    O arquivo sai com "simulacao_academica": true e "envio_realizado": false.
---



## Como Executar

O projeto requer **Python 3.10 ou superior** (devido ao uso de `match/case`) e conexão com a internet para consultar as APIs públicas. Não há necessidade de instalar bibliotecas externas.

1. Abra o terminal na pasta `python` deste repositorio.
2. Execute o programa principal:
```bash
python main.py
```

O repositorio inicia sem cenarios e destinos salvos. Defina um destino pela opcao 1 do menu. As consultas iniciais precisam de internet; o cache passa a ser criado em `dados/`.

## Exemplo de uso
1. Escolha 1 e digite um CEP de São Paulo, por exemplo 01310-300.
2. Escolha 2 para ver o comparativo entre as rotas.
3. Escolha 4 e aplique o boletim 2 ("Obras com degrau na Rota 1") para ver a rota excluída.
4. Escolha 3 para ler a explicação da decisão.
5. Escolha 7 para gerar o SOS em JSON.

---

## Integrantes do grupo 

*"Daniel Muniz - RM: 573683"*
*"Juan Silva Ribeiro - RM:574190"*