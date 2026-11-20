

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
![Contexto](https://img.shields.io/badge/Projeto-acadêmico-2F6F62)

[Python](python/) · [Matemática](matematica/) · [Edge Computing](edge-computing/) · [Software](software/) · [Identidade visual](docs/identidade-visual/) · [LinkedIn de Juan](https://www.linkedin.com/in/juan-sribeiro/)

</div>

## O projeto em um minuto

O Rota Segura investiga como ajudar pessoas a decidir seus trajetos a pé considerando barreiras de mobilidade, informações disponíveis e formas de pedir apoio. O projeto reúne um simulador Python, modelagem de cálculo diferencial e integral, um circuito ESP32 no Wokwi e uma especificação da experiência de uso.

| Ficha CitizenTech | Descrição |
|---|---|
| Território | São Paulo/SP; cenário de experiência Paulista–Consolação |
| Cidadão beneficiado | Pessoas com mobilidade reduzida, pessoas com baixa visão e pessoas em deslocamento noturno |
| Problema | Escolher um percurso acessível e coordenar apoio com informações dispersas ou incompletas |
| Funcionamento | Comparar trajetos candidatos, explicitar restrições e demonstrar fluxos de apoio |
| Papel de cada parte | Python processa; Matemática fundamenta o custo; Edge demonstra leitura e decisão local; Software especifica requisitos, interação e evolução |
| Indicador de impacto proposto | Proporção de cenários com barreira incompatível corretamente sinalizada antes da recomendação; medir em testes controlados e, futuramente, em piloto. Não há impacto real medido |
| ODS relacionados | ODS 11: mobilidade e espaços urbanos acessíveis; ODS 10: inclusão e redução de barreiras de acesso à informação. Contribuições pretendidas, sem validação de impacto |
| Repositório | [juansilvarb16/RotaSeguraGS](https://github.com/juansilvarb16/RotaSeguraGS) |

## Minha contribuição — Juan Silva Ribeiro

Minha responsabilidade no trabalho da equipe concentrou-se em **Python, Matemática, Edge Computing e Software & Total Experience Design**.

| Frente | Trabalho e competências demonstradas | Evidência |
|---|---|---|
| Python | Aplicação de terminal, validação, persistência JSON, consultas a serviços públicos e regras de comparação de trajetos | [Código e execução](python/) |
| Matemática | Custo local e acumulado, limites, derivadas, integrais e interpretação dos resultados e lacunas | [Relatório e GeoGebra](matematica/) |
| Edge Computing | Prototipação com ESP32, sensores, estados, respostas locais e comunicação MQTT | [Firmware, circuito e guia](edge-computing/) |
| Software & Total Experience Design | Problema e escopo, requisitos, regras, casos de uso, fluxos, heurísticas, tom de voz e roadmap | [Documentação e apresentação](software/) |

O projeto é coletivo. Essa responsabilidade não atribui a Juan a autoria exclusiva de todos os arquivos, da identidade visual ou da aplicação web.

## Organização e materiais

```text
RotaSeguraGS/
├── python/                  # Simulador e registro de IA
├── matematica/              # Relatório e GeoGebra
├── edge-computing/          # Firmware, circuito e guia Wokwi
├── software/
│   ├── documentacao/        # Especificação funcional
│   └── apresentacao/        # Slides
├── docs/identidade-visual/  # Prancha, SVGs, ícones e fonte licenciada
├── web/                     # Referência ao projeto web e limitações
├── AI.md                    # Uso de IA nesta organização
└── README.md
```

| Material | Acesso |
|---|---|
| Modelagem matemática | [PDF](matematica/Rota_Segura_Relatorio_Modelagem_Matematica_v1_3.pdf) · [GeoGebra](matematica/geogebra-export.ggb) |
| Experiência e requisitos | [Documentação](software/documentacao/Rota_Segura_Documentacao_Tecnica_v2_1.pdf) · [Slides](software/apresentacao/Rota_Segura_Slides.pdf) |
| Identidade definitiva — Variação A | [Prancha PDF](docs/identidade-visual/Rota_Segura_Identidade_Visual_Definitiva.pdf) · [Prancha HTML](docs/identidade-visual/prancha-final.html) · [Guia](docs/identidade-visual/guia-de-uso.md) |
| Dispositivo de apoio | [Projeto Wokwi](https://wokwi.com/projects/481089605805988865) · [Guia de Edge](edge-computing/README.md) |
| Uso de IA no Python | [Prompts e análise crítica](python/prompts.md) |

## Arquitetura e integração

```text
ViaCEP → Nominatim/OpenStreetMap → OSRM pedonal
                                      ↓
                          Python: rotas candidatas
                                      ↓
                    filtros + custo acumulado → terminal / JSON

Sensores simulados → ESP32 → LEDs / buzzer / Serial
                         └→ publicação MQTT prevista no firmware

Matemática → fundamentos do motor
Software  → requisitos, fluxos e critérios de evolução
```

As frentes compartilham a proposta de produto. Não há integração automática ponta a ponta comprovada entre circuito, Python e aplicativo. O JSON de SOS é acadêmico: não envia emergência nem aciona serviços públicos.

## Como executar o Python

Requisitos: **Python 3.10+** e internet para a primeira consulta. O código usa somente a biblioteca padrão.

```bash
git clone https://github.com/juansilvarb16/RotaSeguraGS.git
cd RotaSeguraGS/python
python main.py
```

1. Escolha **1** e informe um CEP de São Paulo, por exemplo `01310-300`.
2. Compare os trajetos e consulte a justificativa.
3. Aplique um boletim ou registre uma ocorrência simulada e observe a reavaliação.
4. Gere um JSON de SOS ou localização para examinar a saída.

A origem é a FIAP Paulista. O serviço pode devolver menos alternativas que o esperado. Cache e cenário são gerados durante o uso e não são versionados. Consulte o [guia Python](python/README.md).

## Matemática: uma decisão explicável

O estudo adota custo local `c(x)` e acumulado `A(x) = ∫₀ˣ c(s) ds`. No cenário sintético de 1.000 m, `0,20 × 500 + 0,60 × 200 + 0,40 × 300` produz **J = 340 m ponderados** e custo médio **0,34**.

Esses valores demonstram propriedades do modelo. Não medem segurança, probabilidade de crime ou iluminação real. O relatório distingue informação desconhecida de ausência de registro.

## Estado atual

| Frente | Estado verificável |
|---|---|
| Python | Código executável; menu, JSON e APIs verificados. Há ajustes de coerência no índice e no tratamento de empate/lacunas |
| Matemática | Relatório e GeoGebra disponíveis; cenário numérico conferido |
| Software | Especificação e slides disponíveis; capacidades planejadas identificadas nos documentos |
| Identidade visual | Prancha definitiva de seis páginas, SVGs, ícones, fonte e licença disponíveis |
| Edge | Firmware e circuito disponíveis; a versão publicada apresentou falha de compilação. [Detalhes](edge-computing/README.md#estado-da-versão) |
| Aplicação web | Referência Git legada sem configuração de recuperação. [Limitação](web/README.md); o clone não disponibiliza uma aplicação web executável |
| Integração operacional / hardware físico | Não demonstrados; projeto acadêmico |

## Identidade visual

O pin com feixe aberto traduz localização e direção. O sistema utiliza grafite, menta e verde-petróleo, com assinaturas para fundos claros e escuros. A versão incorporada é a **Variação A — Feixe Cirúrgico**, identificada como definitiva nos materiais locais.

[![Capa da identidade visual](docs/identidade-visual/capa.png)](docs/identidade-visual/Rota_Segura_Identidade_Visual_Definitiva.pdf)

## Equipe e contexto

| Integrante | RM | Participação registrada |
|---|---|---|
| [Juan Silva Ribeiro](https://github.com/juansilvarb16) | 574190 | Python, Matemática, Edge e Software |
| Daniel Muniz | 573683 | Integrante da equipe; autoria compartilhada conforme os materiais |

FIAP · Engenharia de Software · Turma ESPU1 · Global Solution 2026.2 — **CitizenTech**. A proposta conecta tecnologia às necessidades de quem vive a cidade. Simulação e planejamento não equivalem à validação de um produto em produção.
