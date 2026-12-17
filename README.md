<p align="center">
  <img src="docs/identidade-visual/svg/rota-segura-horizontal-light.svg" alt="Rota Segura" width="420">
</p>

# Rota Segura — CitizenTech

Mobilidade urbana acessível: comparação de trajetos a pé e apoio durante a caminhada.

Global Solution FIAP 2026 · Engenharia de Software · 1º ano

**Demonstração:** [site demonstrativo](https://rota-segura-indol.vercel.app/) · [vídeo de apresentação](https://youtu.be/o_QWkk0Wbfc) · [simulação no Wokwi](https://wokwi.com/projects/481089605805988865)

## O projeto em um minuto

O Rota Segura estuda como ajudar pessoas a escolher trajetos a pé considerando barreiras de mobilidade, informações disponíveis e formas de pedir apoio. O trabalho reúne uma aplicação Python no terminal, modelagem matemática de custo, um protótipo ESP32 no Wokwi e a especificação da experiência de uso.

Cenário estudado: São Paulo/SP, região Paulista–Consolação. Público considerado: pessoas com mobilidade reduzida, pessoas com baixa visão e quem se desloca à noite.

> É um trabalho acadêmico. Não é um serviço público, não garante segurança e não substitui canais oficiais de emergência.

## Minha contribuição

Sou Juan Silva Ribeiro e, no trabalho da equipe, fiquei responsável principalmente por quatro frentes:

| Frente | O que fiz | Evidência |
| --- | --- | --- |
| Python | Aplicação de terminal, validação, persistência em JSON, consultas a serviços públicos e regras de comparação e reavaliação | [`python/`](python/) |
| Matemática | Custo local e acumulado, limites, derivadas, integrais e interpretação dos resultados | [`matematica/`](matematica/) |
| Edge Computing | Protótipo ESP32 com sensores simulados, estados, respostas locais e MQTT | [`edge-computing/`](edge-computing/) |
| Software e experiência | Problema, escopo, requisitos, regras, casos de uso, fluxos e tom de voz | [`software/`](software/) |

O projeto é coletivo; essa divisão não significa autoria exclusiva de todos os arquivos e decisões.

## Materiais

| Material | Acesso |
| --- | --- |
| Modelagem matemática | [PDF](matematica/Rota_Segura_Relatorio_Modelagem_Matematica_v1_3.pdf) · [GeoGebra](matematica/geogebra-export.ggb) |
| Experiência e requisitos | [Documentação técnica](software/documentacao/Rota_Segura_Documentacao_Tecnica_v2_1.pdf) · [Slides](software/apresentacao/Rota_Segura_Slides.pdf) |
| Identidade visual | [Prancha PDF](docs/identidade-visual/Rota_Segura_Identidade_Visual_Definitiva.pdf) · [Prancha HTML](docs/identidade-visual/prancha-final.html) · [Guia](docs/identidade-visual/guia-de-uso.md) |
| Dispositivo de apoio | [Projeto no Wokwi](https://wokwi.com/projects/481089605805988865) · [`edge-computing/`](edge-computing/) |
| Vídeo | [Apresentação do projeto](https://youtu.be/o_QWkk0Wbfc) |

## Arquitetura

```text
ViaCEP → Nominatim/OpenStreetMap → OSRM pedonal
                                      ↓
                           aplicação Python de terminal
                                      ↕
                         JSON de SOS / localização

ESP32 + sensores simulados → decisão local → MQTT (demonstração)
```

As frentes compartilham a mesma proposta, mas não há integração automática ponta a ponta entre Python, dispositivo Edge, site demonstrativo e uma central de atendimento.

## Decisões de projeto

- **Custo, não promessa de segurança:** o modelo compara trajetos por custo local e acumulado e mostra o motivo da recomendação, sem afirmar que uma rota é segura.
- **Acessibilidade como restrição:** barreiras incompatíveis com o perfil de mobilidade devem aparecer antes da recomendação.
- **Dados reais onde há integração:** ViaCEP, Nominatim/OpenStreetMap e OSRM são consultados pela aplicação; o que ainda não foi integrado não é apresentado como funcionamento atual.
- **Reavaliação:** boletins e ocorrências simuladas permitem comparar de novo as alternativas e ver o efeito no custo.
- **Edge local:** o ESP32 simulado lê sensores e decide no dispositivo; MQTT é demonstração, sem integração comprovada com o Python.

## Como executar o Python

Requisitos: Python 3.10+ e internet para as consultas. O código usa somente a biblioteca padrão.

```bash
git clone https://github.com/juansilvarb16/RotaSeguraGS.git
cd RotaSeguraGS/python
python main.py
```

Escolha a opção `1`, informe um CEP de São Paulo, por exemplo `01310-300`, compare os trajetos, aplique um boletim ou ocorrência simulada e gere um JSON de SOS ou localização. A origem usada é a FIAP Paulista.

## Matemática

O estudo usa custo local `c(x)` e custo acumulado `A(x) = ∫₀ˣ c(s) ds`. No cenário sintético de 1.000 m, `0,20 × 500 + 0,60 × 200 + 0,40 × 300` resulta em `J = 340` m ponderados e custo médio `0,34`. Esses números demonstram o modelo; não medem segurança nem foram calibrados em campo.

## Estado atual

| Frente | Estado |
| --- | --- |
| Python | Executável, com menu, JSON e APIs; ajustes de coerência do índice e de dados desconhecidos ainda pendentes |
| Matemática | Relatório e GeoGebra disponíveis, cenário numérico conferido |
| Software | Especificação e slides disponíveis |
| Identidade visual | Prancha, SVGs, ícones e guia disponíveis |
| Edge | Firmware e circuito disponíveis; versão publicada apresentou falha de compilação |
| Web | Site demonstrativo fora do repositório; pasta `web/` é referência legada sem aplicação executável |
| Hardware físico e integração operacional | Não demonstrados |

## Equipe

Juan Silva Ribeiro e Daniel Muniz, turma ESPU1, Global Solution CitizenTech da FIAP. Simulação e planejamento não equivalem a validação com usuários ou implantação municipal.

## Licença

Uso acadêmico. Consulte os autores antes de reutilizar código ou materiais fora do contexto da disciplina.

Última atualização: dezembro de 2026.

*Uso de IA: apoio pontual, sempre com revisão crítica dos autores.*
