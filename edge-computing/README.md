# Edge Computing — dispositivo de apoio Rota Segura

Protótipo acadêmico com ESP32 para explorar leitura de sensores, processamento local e estados de um dispositivo de apoio. **Responsável pela frente: Juan Silva Ribeiro**, em projeto de equipe com Daniel Muniz.

[Projeto público no Wokwi](https://wokwi.com/projects/481089605805988865) · [Visão geral](../README.md)

## Arquivos

| Arquivo | Função |
|---|---|
| `sketch.ino` | Firmware Arduino/C++ com sensores, estados, fila e MQTT |
| `diagram.json` | Componentes e conexões do circuito |
| `libraries.txt` | Dependências da simulação |
| `wokwi-project.txt` | Referência ao projeto de origem |

## Estado da versão

Na revisão de 19/11/2026, o projeto público e o fonte apresentaram falha de compilação: `FALHASx _PARA_INVALIDO`, na linha 57, não corresponde a `FALHAS_PARA_INVALIDO`, usado no loop. É necessário corrigir a declaração e validar novamente. Esta reorganização preserva o firmware original.

O fonte contém comunicação MQTT, mas não acompanha backend e dashboard completos verificados. Os comportamentos abaixo descrevem a implementação prevista no código; não certificam funcionamento desta versão.

## Circuito

| Componente | GPIO | Papel |
|---|---|---|
| ESP32 DevKit | — | Leitura, decisão e comunicação |
| Potenciômetro | 34 | BPM sintético, sem finalidade diagnóstica |
| LDR | 35 | Contexto luminoso |
| MPU6050 | SDA 21 / SCL 22 | Movimento representativo do gesto; não valida um anel real |
| Botão vermelho | 18 | Cancelar/resetar conforme o estado |
| Botão amarelo | 19 | Alternar modo de confirmação |
| Botão azul | 23 | Alternar conectividade simulada |
| LEDs verde/amarelo/vermelho/azul | 25 / 26 / 27 / 33 | Estados distintos |
| Buzzer | 14 | Feedback sonoro |

Bibliotecas: WiFi, Wire, PubSubClient, ArduinoJson, Adafruit MPU6050 e Adafruit Sensor. As dependências declaradas estão em `libraries.txt`.

## Decisão na borda

Ciclo previsto: **ler → suavizar → verificar → decidir → sinalizar → publicar ou enfileirar**. Amostragem de 50 ms, média móvel de cinco amostras e debounce de 40 ms, com controle de tempo por `millis()`.

| Estado | Interpretação | Saída prevista |
|---|---|---|
| `NORMAL` | Monitoramento | LED verde |
| `ATENCAO_SAUDE` | BPM sintético alto, sem SOS | Amarelo piscando e aviso sonoro |
| `CONFIRMACAO_PENDENTE` | Aguarda confirmação ou fim da janela | Amarelo |
| `APOIO_SOLICITADO` | Pedido confirmado pelo fluxo | Vermelho e padrão sonoro |
| `OFFLINE_ENFILEIRADO` | Eventos aguardam sincronização | Azul piscando |
| `DISPOSITIVO_REVOGADO` | Suspensão por comando | Vermelho piscando |
| `SENSOR_INVALIDO` | Leitura não confiável | Amarelo rápido; evita novos alertas enquanto inválido |

Parâmetros experimentais: BPM 120 e histerese 5; impacto 25 m/s²; três picos em 2,5 s; janela de cancelamento 10 s; timeout do app 30 s. Não são critérios clínicos nem detecção validada de emergência.

## Comunicação e contingência

- Broker de demonstração: `broker.hivemq.com:1883`.
- Eventos: `rota-segura/ring/ring-sp-01/events`.
- Comandos: `rota-segura/ring/ring-sp-01/commands`.
- Comandos previstos: `confirm`, `cancel`, `revoke`, `restore`, `mode_app`, `mode_window`.
- Fila em RAM para dez eventos; perde conteúdo após desligamento e descarta o mais antigo quando cheia.
- Eventos identificados com leituras e aviso de simulação; coordenadas aproximadas e simuladas.

O broker público sem autenticação/TLS é configuração de demonstração. Não usar dados pessoais reais. Publicação MQTT não comprova entrega de apoio. Não há acionamento real de polícia, ambulância ou contatos.

## Como validar após corrigir a compilação

1. Abra o projeto Wokwi e confira fonte, diagrama e bibliotecas.
2. Compile e inicie; abra o Serial em **115200 baud**.
3. Varie potenciômetro, luz e movimento; observe estados e respostas.
4. Teste cancelamento, troca de modo, perda e retorno da rede.
5. Verifique leitura inválida, recuperação, revogação e restauração.
6. Registre cada estado e valide o consumidor MQTT separadamente antes de declarar integração completa.

A especificação da experiência está em [Software](../software/). Não há hardware certificado, validação clínica ou operação de emergência demonstrada neste repositório.
