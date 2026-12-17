<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/identidade-visual/svg/rota-segura-horizontal-dark.svg">
  <img src="docs/identidade-visual/svg/rota-segura-horizontal-light.svg" width="480" alt="Rota Segura">
</picture>

# Rota Segura — CitizenTech

**Mobilidade urbana acessível, comparação explicável de trajetos e apoio durante a caminhada.**

Global Solution 2026.2 · FIAP · Engenharia de Software · 1º ano

![Python](https://img.shields.io/badge/Python_3.10+-3776AB?logo=python&logoColor=white)
![ESP32](https://img.shields.io/badge/ESP32-E7352C?logo=espressif&logoColor=white)
![C++](https://img.shields.io/badge/C++-00599C?logo=cplusplus&logoColor=white)
![GeoGebra](https://img.shields.io/badge/GeoGebra-6557D2)
![Contexto](https://img.shields.io/badge/Projeto-acad%C3%AAmico-2F6F62)

[Python](python/) · [Matemática](matematica/) · [Edge Computing](edge-computing/) · [Software](software/) · [Identidade visual](docs/identidade-visual/) · [LinkedIn de Juan](https://www.linkedin.com/in/juan-sribeiro)

</div>

## O projeto em um minuto

O Rota Segura investiga como ajudar pessoas a decidir seus trajetos a pé considerando barreiras de mobilidade, informações disponíveis e formas de pedir apoio. O projeto reúne um simulador Python, modelagem de cálculo diferencial e integral, um circuito ESP32 no Wokwi e uma especificação da experiência de uso.

| Ficha CitizenTech | Descrição |
|---|---|
| Território | São Paulo/SP; cenário de experiência Paulista–Consolação |
| Cidadão beneficiado | Pessoas com mobilidade reduzida, pessoas com baixa visão e pessoas em deslocamento noturno |
| Problema | Escolher um percurso acessível e coordenar apoio com informações dispersas ou incompletas |
| Funcionamento | Comparar trajetos candidatos, explicitar restrições e demonstrar fluxos de apoio |
| Papel de cada parte | Python processa; Matemática fundamenta o custo; Edge demonstra leitura e decisão local; Software especifica a experiência |
| Indicador de impacto proposto | Proporção de cenários com barreira incompatível corretamente sinalizada antes da recomendação; medir em estudo futuro |
| ODS relacionados | ODS 11: mobilidade e espaços urbanos acessíveis; ODS 10: inclusão e redução de barreiras de acesso à cidade |
| Repositório | [juansilvarb16/RotaSeguraGS](https://github.com/juansilvarb16/RotaSeguraGS) |

O repositório apresenta o trabalho acadêmico e seus limites. Ele não é um serviço público, não garante segurança e não substitui canais oficiais de emergência.

## Minha contribuição — Juan Silva Ribeiro

Minha responsabilidade no trabalho da equipe concentrou-se em **Python, Matemática, Edge Computing e Software & Total Experience Design**.

| Frente | Trabalho e competências demonstradas | Evidência |
|---|---|---|
| Python | Aplicação de terminal, validação, persistência JSON, consultas a serviços públicos e regras de comparação e reavaliação | [Código e execução](python/README.md) |
| Matemática | Custo local e acumulado, limites, derivadas, integrais e interpretação dos resultados e lacunas | [Relatório e GeoGebra](matematica/README.md) |
| Edge Computing | Prototipação com ESP32, sensores, estados, respostas locais e comunicação MQTT | [Firmware, circuito e guia](edge-computing/README.md) |
| Software & Total Experience Design | Problema e escopo, requisitos, regras, casos de uso, fluxos, heurísticas, tom de voz e roadmap | [Documentação e apresentação](software/README.md) |

O projeto é coletivo. Essa responsabilidade não atribui a Juan a autoria exclusiva de todos os arquivos, decisões ou materiais produzidos pela equipe.

## Organização e materiais

```text
RotaSeguraGS/
├── python/                  # Simulador e registro de IA
├── matematica/              # Relatório e construção no GeoGebra
├── edge-computing/          # Firmware ESP32 e circuito Wokwi
├── software/                # Requisitos, experiência e apresentação
├── docs/identidade-visual/  # Marca, pranchas, ícones, fonte e licença
├── web/                     # Referência legada; consulte a limitação
└── README.md
```

| Material | Acesso |
|---|---|
| Modelagem matemática | [PDF](matematica/modelagem-matematica.pdf) · [GeoGebra](matematica/rota-segura.ggb) |
| Experiência e requisitos | [Documentação](software/documentacao/README.md) · [Slides](software/apresentacao/README.md) |
| Identidade definitiva — Variação A | [Prancha PDF](docs/identidade-visual/prancha-identidade-visual.pdf) · [Prancha HTML](docs/identidade-visual/prancha-identidade-visual.html) · [Guia](docs/identidade-visual/guia.md) |
| Dispositivo de apoio | [Projeto Wokwi](https://wokwi.com/projects/471104442677771265) · [Guia de Edge](edge-computing/README.md) |
| Uso de IA no Python | [Prompts e análise crítica](python/AI.md) |
| Vídeo de storytelling | [Assistir ao vídeo](https://youtu.be/o_QWkk0Wbfc?is=Het3mAJYO46dR5i9) |

## Arquitetura e integração

```text
ViaCEP → Nominatim/OpenStreetMap → OSRM pedonal
                                      ↓
                           aplicação Python de terminal
                                      ↕
                         JSON de SOS / localização

ESP32 + sensores simulados → decisão local → MQTT (demonstração)

Matemática e Software documentam o modelo e a experiência proposta.
```

As frentes compartilham a proposta de produto. Não há integração automática ponta a ponta comprovada entre aplicação Python, dispositivo Edge, aplicação web e uma central de atendimento.

## Decisões de projeto

- **Custo explicável, não promessa de segurança:** o modelo matemático usa custo local e acumulado por integral para comparar trajetos e justificar a recomendação, sem afirmar que uma rota é segura.
- **Acessibilidade como restrição, não enfeite:** barreiras incompatíveis com o perfil de mobilidade devem ser sinalizadas antes da recomendação.
- **Dados reais onde há integração:** ViaCEP, Nominatim/OpenStreetMap e OSRM são consultados pela aplicação Python; fontes futuras não integradas não são apresentadas como funcionamento atual.
- **Reavaliação diante de mudança:** boletins e ocorrências simuladas permitem comparar novamente as alternativas e observar o efeito no custo.
- **Edge como demonstração local:** o ESP32 simulado lê sensores e decide localmente, com MQTT apenas como demonstração; não há integração ponta a ponta comprovada com a aplicação Python ou com uma central.
- **Limites explícitos:** ajustes de coerência no índice e no tratamento de dados desconhecidos seguem pendentes, e o estado de cada frente está descrito em "Estado atual".

## Como executar o Python

Requisitos: **Python 3.10+** e internet para a primeira consulta. O código usa somente a biblioteca padrão.

```bash
git clone https://github.com/juansilvarb16/RotaSeguraGS.git
cd RotaSeguraGS/python
python main.py
```

1. Escolha `1` e informe um CEP de São Paulo, por exemplo `01310-300`.
2. Compare os trajetos e consulte a justificativa.
3. Aplique um boletim ou registre uma ocorrência simulada e observe a reavaliação.
4. Gere um JSON de SOS ou localização para examinar a saída.

A origem é a FIAP Paulista. O serviço pode devolver menos alternativas que o esperado. Cache e cenários de contingência estão descritos no [guia Python](python/README.md).

## Matemática: uma decisão explicável

O estudo adota custo local $c(x)$ e acumulado $A(x) = \int_0^x c(s)\,ds$. No cenário sintético de 1.000 m, $0{,}20 \times 500 + 0{,}60 \times 200 + 0{,}40 \times 300$ produz $J = 340$ m ponderados e custo médio $0{,}34$.

Esses valores demonstram propriedades do modelo. Não medem segurança, probabilidade de crime ou iluminação real, nem foram calibrados com dados de campo. Consulte o [relatório](matematica/README.md).

## Estado atual

| Frente | Estado verificável |
|---|---|
| Python | Código executável; menu, JSON e APIs verificados. Há ajustes de coerência no índice e no tratamento de dados desconhecidos ainda pendentes |
| Matemática | Relatório e GeoGebra disponíveis; cenário numérico conferido |
| Software | Especificação e slides disponíveis; capacidades planejadas identificadas nos documentos |
| Identidade visual | Prancha definitiva de seis páginas, SVGs, ícones, fonte e licença disponíveis |
| Edge | Firmware e circuito disponíveis; a versão publicada apresentou falha de compilação. [Detalhes](edge-computing/README.md) |
| Aplicação web | Referência Git legada sem configuração de recuperação. [Limitação](web/README.md); o clone não disponibiliza uma aplicação web executável |
| Integração operacional / hardware físico | Não demonstrados; projeto acadêmico |

## Identidade visual

O pin com feixe aberto traduz localização e direção. O sistema utiliza grafite, menta e verde-petróleo e adota a **Variação A — Feixe Cirúrgico**, identificada como definitiva nos materiais locais.

[![Capa da identidade visual](docs/identidade-visual/prancha-capa.png)](docs/identidade-visual/guia.md)

## Equipe e contexto

| Integrante | Participação registrada |
|---|---|
| [Juan Silva Ribeiro](https://github.com/juansilvarb16) | Python, Matemática, Edge e Software |
| Daniel Muniz | Integrante da equipe; autoria compartilhada conforme os materiais |

FIAP · Engenharia de Software · Turma ESPU1 · Global Solution 2026.2 — **CitizenTech**. A proposta conecta tecnologia às necessidades de quem vive a cidade. Simulação e planejamento não equivalem a validação com usuários, implantação municipal ou garantia de segurança.
