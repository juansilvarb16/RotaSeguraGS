#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>


constexpr uint8_t PIN_POT = 34;           // BPM sintetico
constexpr uint8_t PIN_LDR = 35;           // sensor de iluminacao
constexpr uint8_t PIN_BTN_CANCELAR = 18;
constexpr uint8_t PIN_BTN_MODO = 19;
constexpr uint8_t PIN_BTN_REDE = 23;
constexpr uint8_t PIN_LED_VERDE = 25;
constexpr uint8_t PIN_LED_AMARELO = 26;
constexpr uint8_t PIN_LED_VERMELHO = 27;
constexpr uint8_t PIN_LED_AZUL = 33;
constexpr uint8_t PIN_BUZZER = 14;


// Em producao: usar TLS (porta 8883)
// de ambiente. Aqui usamos o broker publico so para a simulacao.
const char* WIFI_SSID = "Wokwi-GUEST";
const char* WIFI_SENHA = "";
const char* MQTT_HOST = "broker.hivemq.com";
constexpr uint16_t MQTT_PORTA = 1883;
const char* DEVICE_ID = "ring-sp-01";
const char* TOPICO_EVENTOS = "rota-segura/ring/ring-sp-01/events";
const char* TOPICO_COMANDOS = "rota-segura/ring/ring-sp-01/commands";

// PARTE 3: AJUSTES (limites e tempos)
constexpr float BPM_LIMITE = 120.0f;             // alerta de atencao (nao e SOS)
constexpr float BPM_HISTERESE = 5.0f;
constexpr float IMPACTO_LIMIAR = 25.0f;          // m/s2 (cerca de 2,5 g)
constexpr float GESTO_LIMIAR = 13.0f;            // m/s2 por pico de gesto
constexpr uint8_t GESTO_PICOS = 3;               // picos para valer como gesto
constexpr uint32_t GESTO_JANELA_MS = 2500;
constexpr float LUZ_ESCURO_PERCENT = 25.0f;      // abaixo disso = ambiente escuro
constexpr float LUZ_QUEDA_PERCENT = 40.0f;       // queda brusca de luz
constexpr uint32_t LUZ_JANELA_QUEDA_MS = 2000;
constexpr uint32_t LUZ_QUEDA_MEMORIA_MS = 10000;
// no Serial a luz pode parecer invertida 
constexpr bool LDR_MAIOR_VALOR_MAIS_LUZ = true;
constexpr uint8_t SCORE_MEDIO = 2;
constexpr uint8_t SCORE_ALTO = 4;
constexpr int POT_MIN_VALIDO = 20;               // fora dessa faixa = sensor invalido
constexpr int POT_MAX_VALIDO = 4075;
constexpr uint32_t AMOSTRA_MS = 50;
constexpr uint32_t DEBOUNCE_MS = 40;
constexpr uint32_t JANELA_CANCELAMENTO_MS = 10000;  // Modo B
constexpr uint32_t TIMEOUT_APP_MS = 30000;          // Modo A
constexpr uint32_t APOIO_DURACAO_MS = 8000;
constexpr uint32_t COOLDOWN_AVISOS_MS = 30000;
constexpr uint32_t HEARTBEAT_MS = 5000;
constexpr uint32_t RECONEXAO_MS = 5000;
constexpr uint32_t SYNC_FILA_MS = 300;
constexpr uint8_t FALHASx _PARA_INVALIDO = 5;
constexpr uint8_t LEITURAS_PARA_RECUPERAR = 20;
constexpr uint8_t TAM_FILA = 10;
constexpr uint32_t ROTA_INTERVALO_MS = 20000;       // muda a zona simulada

// PARTE 4: TIPOS
enum Estado {
  NORMAL,
  ATENCAO_SAUDE,
  CONFIRMACAO_PENDENTE,
  APOIO_SOLICITADO,
  OFFLINE_ENFILEIRADO,
  DISPOSITIVO_REVOGADO,
  SENSOR_INVALIDO
};

enum ModoConfirmacao { MODO_APP, MODO_JANELA };

// Rota simulada. As coordenadas tem so 2 casas decimais (cerca de 1 km)
// de proposito, para proteger a privacidade.
struct PontoRota { const char* zona; float lat; float lon; };
const PontoRota ROTA[] = {
  {"Z1", -23.55f, -46.64f},
  {"Z2", -23.55f, -46.63f},
  {"Z3", -23.56f, -46.63f},
  {"Z4", -23.56f, -46.62f},
  {"Z5", -23.57f, -46.62f}
};
constexpr uint8_t NUM_ZONAS = sizeof(ROTA) / sizeof(ROTA[0]);

struct Evento {
  char id[40];
  char tipo[24];
  char gatilho[24];
  char modo[16];
  uint32_t ts;
  int bpm;
  float mov;
  uint8_t luz;
  uint8_t score;
  bool escuro;
  bool quedaLuz;
  bool temLocal;
  uint8_t zona;
  bool enfileirado;
};

// Filtro de media movel (janela de N amostras)
template <uint8_t N>
class MediaMovel {
 public:
  void adicionar(float v) {
    soma -= amostras[idx];
    amostras[idx] = v;
    soma += v;
    idx = (idx + 1) % N;
    if (qtd < N) qtd++;
  }
  float valor() const { return qtd ? soma / qtd : 0.0f; }
  bool pronto() const { return qtd == N; }
 private:
  float amostras[N] = {0};
  float soma = 0;
  uint8_t idx = 0;
  uint8_t qtd = 0;
};

// Botao com debounce feito com millis()
struct Botao {
  uint8_t pino;
  bool estavel;
  bool ultima;
  uint32_t mudou;
  explicit Botao(uint8_t p) : pino(p), estavel(HIGH), ultima(HIGH), mudou(0) {}
};

// PARTE 5: VARIAVEIS GLOBAIS
Adafruit_MPU6050 mpu;
WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

MediaMovel<5> movSuave;
MediaMovel<5> bpmSuave;
MediaMovel<5> luzSuave;

Botao btnCancelar(PIN_BTN_CANCELAR);
Botao btnModo(PIN_BTN_MODO);
Botao btnRede(PIN_BTN_REDE);

Estado estado = NORMAL;
ModoConfirmacao modo = MODO_APP;
ModoConfirmacao modoEfetivo = MODO_APP;

Evento fila[TAM_FILA];
uint8_t filaInicio = 0;
uint8_t filaCount = 0;

char clientId[40];
uint32_t seqEvento = 0;
bool redeSimuladaOffline = false;

uint32_t ultimaAmostra = 0, ultimaTentativaRede = 0, ultimoSync = 0;
uint32_t ultimoHeartbeat = 0, ultimoAtencao = 0, ultimoRiskAlert = 0;
uint32_t estadoDesde = 0, pendenteDesde = 0, ultimaTrocaZona = 0;
uint32_t bipeAte = 0;
uint32_t ultimoSegLog = 0;
int freqAtual = 0;

uint8_t falhasSeguidas = 0, leiturasValidas = 0;
bool bpmSilenciado = false;
bool riscoAltoAtivo = false;
bool escuro = false, quedaLuz = false;
uint32_t quedaLuzAte = 0;
float luzPercent = 100.0f, luzRef = 100.0f;
uint32_t luzRefMs = 0;
bool luzRefValida = false;

bool acimaDoGesto = false;
uint8_t picosGesto = 0;
uint32_t primeiroPicoMs = 0;

char tipoPendente[24] = "";
float movCapturado = 0;
int bpmCapturado = 0;
uint8_t zonaAtual = 0;

// PARTE 6: FUNCOES AUXILIARES
const char* nomeEstado(Estado e) {
  switch (e) {
    case NORMAL: return "NORMAL";
    case ATENCAO_SAUDE: return "ATENCAO_SAUDE";
    case CONFIRMACAO_PENDENTE: return "CONFIRMACAO_PENDENTE";
    case APOIO_SOLICITADO: return "APOIO_SOLICITADO";
    case OFFLINE_ENFILEIRADO: return "OFFLINE_ENFILEIRADO";
    case DISPOSITIVO_REVOGADO: return "DISPOSITIVO_REVOGADO";
    case SENSOR_INVALIDO: return "SENSOR_INVALIDO";
  }
  return "?";
}

void logMsg(const char* msg) {
  Serial.printf("[%8lu ms] %s\n", (unsigned long)millis(), msg);
}

bool online() {
  return !redeSimuladaOffline && WiFi.status() == WL_CONNECTED && mqtt.connected();
}

bool monitorando() {
  return estado == NORMAL || estado == ATENCAO_SAUDE || estado == OFFLINE_ENFILEIRADO;
}

// Estado de descanso: se ha eventos na fila, fica em OFFLINE_ENFILEIRADO
Estado estadoRepouso() {
  return filaCount > 0 ? OFFLINE_ENFILEIRADO : NORMAL;
}

void mudarEstado(Estado novo) {
  if (novo == estado) return;
  Serial.printf("[%8lu ms] ESTADO: %s -> %s\n", (unsigned long)millis(),
                nomeEstado(estado), nomeEstado(novo));
  estado = novo;
  estadoDesde = millis();
}

// Buzzer: um bipe avulso tem prioridade sobre o padrao do estado
void bipe(int freq, uint32_t duracaoMs) {
  bipeAte = millis() + duracaoMs;
  freqAtual = -1;
  tone(PIN_BUZZER, freq);
  freqAtual = freq;
}

void setTom(int freq) {
  if (freq == freqAtual) return;
  if (freq > 0) tone(PIN_BUZZER, freq);
  else noTone(PIN_BUZZER);
  freqAtual = freq;
}

bool pisca(uint32_t periodoMs) {
  return (millis() / periodoMs) % 2 == 0;
}

// PARTE 7: RISCO E PREVENCAO
uint8_t calcularScore() {
  uint8_t s = 0;
  if (escuro) s += 2;
  if (quedaLuz) s += 2;
  if (bpmSuave.valor() >= BPM_LIMITE) s += 1;
  if (estado == CONFIRMACAO_PENDENTE || estado == APOIO_SOLICITADO) s += 3;
  return s;
}

const char* nivelRisco(uint8_t s) {
  if (s >= SCORE_ALTO) return "ALTO";
  if (s >= SCORE_MEDIO) return "MEDIO";
  return "BAIXO";
}

void atualizarContextoLuz() {
  escuro = luzPercent < LUZ_ESCURO_PERCENT;
  uint32_t agora = millis();
  if (!luzRefValida) {
    luzRef = luzPercent;
    luzRefMs = agora;
    luzRefValida = true;
  } else if (agora - luzRefMs >= LUZ_JANELA_QUEDA_MS) {
    if (luzRef - luzPercent >= LUZ_QUEDA_PERCENT) {
      quedaLuzAte = agora + LUZ_QUEDA_MEMORIA_MS;
      logMsg("CONTEXTO: queda brusca de luz detectada");
    }
    luzRef = luzPercent;
    luzRefMs = agora;
  }
  quedaLuz = (int32_t)(quedaLuzAte - agora) > 0;
}

// PARTE 8: EVENTOS, JSON E FILA OFFLINE EM RAM
void atualizarZona() {
  if (millis() - ultimaTrocaZona >= ROTA_INTERVALO_MS) {
    ultimaTrocaZona = millis();
    zonaAtual = (zonaAtual + 1) % NUM_ZONAS;
  }
}

void montarEvento(Evento& e, const char* tipo, bool comLocal) {
  snprintf(e.id, sizeof(e.id), "%s-%lu-%lu", DEVICE_ID,
           (unsigned long)(millis() / 1000), (unsigned long)(++seqEvento));
  strlcpy(e.tipo, tipo, sizeof(e.tipo));
  strlcpy(e.gatilho, "", sizeof(e.gatilho));
  strlcpy(e.modo, modo == MODO_APP ? "APP_CONFIRM" : "CANCEL_WINDOW", sizeof(e.modo));
  e.ts = millis();
  e.bpm = (int)lroundf(bpmSuave.valor());
  e.mov = movSuave.valor();
  e.luz = (uint8_t)constrain((int)lroundf(luzPercent), 0, 100);
  e.score = calcularScore();
  e.escuro = escuro;
  e.quedaLuz = quedaLuz;
  e.temLocal = comLocal;
  e.zona = zonaAtual;
  e.enfileirado = false;
}

bool publicar(const Evento& e) {
  JsonDocument doc;
  doc["event_id"] = e.id;
  doc["device_id"] = DEVICE_ID;
  doc["timestamp_ms"] = e.ts;
  doc["event_type"] = e.tipo;
  doc["device_state"] = nomeEstado(estado);
  doc["confirmation_mode"] = e.modo;
  doc["bpm_synthetic"] = e.bpm;
  doc["motion_magnitude"] = roundf(e.mov * 100.0f) / 100.0f;
  doc["light_percent"] = e.luz;
  doc["dark_environment"] = e.escuro;
  doc["sudden_light_drop"] = e.quedaLuz;
  doc["risk_score"] = e.score;
  doc["risk_level"] = nivelRisco(e.score);
  doc["queue_size"] = filaCount;
  doc["offline_queued"] = e.enfileirado;
  if (e.gatilho[0] != '\0') doc["trigger"] = e.gatilho;
  if (e.temLocal) {
    JsonObject loc = doc["location"].to<JsonObject>();
    loc["zone_id"] = ROTA[e.zona].zona;
    loc["lat_approx"] = ROTA[e.zona].lat;
    loc["lon_approx"] = ROTA[e.zona].lon;
    loc["precision"] = "APPROX_1KM_SIMULATED";
  }
  doc["simulation_notice"] = "SIMULATED_EDGE_EVENT_NO_REAL_EMERGENCY";

  char buf[768];
  size_t n = serializeJson(doc, buf, sizeof(buf));
  bool ok = mqtt.publish(TOPICO_EVENTOS, (const uint8_t*)buf, n, false);
  Serial.printf("[%8lu ms] MQTT %s %s (%s)\n", (unsigned long)millis(),
                ok ? "PUBLICADO" : "FALHOU", e.tipo, e.id);
  return ok;
}

void enfileirar(Evento e) {
  e.enfileirado = true;
  if (filaCount == TAM_FILA) {
    filaInicio = (filaInicio + 1) % TAM_FILA;
    filaCount--;
    logMsg("FILA CHEIA: evento mais antigo descartado");
  }
  fila[(filaInicio + filaCount) % TAM_FILA] = e;
  filaCount++;
  Serial.printf("[%8lu ms] FILA RAM (volatil): %s guardado. Itens: %u\n",
                (unsigned long)millis(), e.tipo, filaCount);
}

void enviarOuEnfileirar(const Evento& e) {
  if (online() && publicar(e)) return;
  enfileirar(e);
}

// Reenvia um evento por vez, mantendo o event_id original (deduplicacao)
void sincronizarFila() {
  if (!online() || filaCount == 0) return;
  if (millis() - ultimoSync < SYNC_FILA_MS) return;
  ultimoSync = millis();
  if (publicar(fila[filaInicio])) {
    filaInicio = (filaInicio + 1) % TAM_FILA;
    filaCount--;
    if (filaCount == 0) logMsg("FILA sincronizada e vazia");
  }
}

void enviarHeartbeat() {
  if (!online()) return;
  if (estado == CONFIRMACAO_PENDENTE && modoEfetivo == MODO_JANELA) return;
  if (millis() - ultimoHeartbeat < HEARTBEAT_MS) return;
  ultimoHeartbeat = millis();
  Evento e;
  montarEvento(e, "heartbeat", false);
  publicar(e);
}

// PARTE 9: ACOES DO ANEL
void iniciarConfirmacao(const char* tipo) {
  strlcpy(tipoPendente, tipo, sizeof(tipoPendente));
  pendenteDesde = millis();
  ultimoSegLog = 0;
  movCapturado = movSuave.valor();
  bpmCapturado = (int)lroundf(bpmSuave.valor());
  modoEfetivo = modo;
  if (modo == MODO_APP && !online()) {
    modoEfetivo = MODO_JANELA;
    logMsg("Sem rede: Modo A trocado para a janela de cancelamento");
  }
  Serial.printf("[%8lu ms] %s (gesto representativo do mindinho). Confirmar: %s\n",
                (unsigned long)millis(), tipo,
                modoEfetivo == MODO_APP ? "pelo app" : "janela de 10 s");
  mudarEstado(CONFIRMACAO_PENDENTE);
  bipe(1500, 200);
  if (modoEfetivo == MODO_APP) {
    ultimoHeartbeat = 0;
    enviarHeartbeat();  // avisa o app que existe confirmacao pendente
  }
}

void confirmarApoio() {
  mudarEstado(APOIO_SOLICITADO);
  Evento e;
  montarEvento(e, "support_requested", true);
  strlcpy(e.gatilho, tipoPendente, sizeof(e.gatilho));
  e.mov = movCapturado;
  e.bpm = bpmCapturado;
  enviarOuEnfileirar(e);
  logMsg("APOIO SOLICITADO (confirmado por humano)");
}

void cancelarPendente(const char* motivo) {
  Serial.printf("[%8lu ms] Pedido cancelado (%s). Nada enviado ao MQTT.\n",
                (unsigned long)millis(), motivo);
  mudarEstado(estadoRepouso());
}

void revogarDispositivo() {
  mudarEstado(DISPOSITIVO_REVOGADO);
  Evento e;
  montarEvento(e, "device_revoked", false);
  enviarOuEnfileirar(e);
}

void tratarPendente() {
  uint32_t dec = millis() - pendenteDesde;
  if (modoEfetivo == MODO_JANELA) {
    uint32_t seg = dec / 1000;
    if (seg != ultimoSegLog) {
      ultimoSegLog = seg;
      Serial.printf("[%8lu ms] Cancelar em %lu s (botao GPIO 18)\n",
                    (unsigned long)millis(),
                    (unsigned long)((JANELA_CANCELAMENTO_MS / 1000) - seg));
    }
    if (dec >= JANELA_CANCELAMENTO_MS) confirmarApoio();
  } else if (dec >= TIMEOUT_APP_MS) {
    cancelarPendente("timeout sem confirmacao do app");
  }
}

void tratarSaude() {
  float bpm = bpmSuave.valor();
  bool alto = bpm >= BPM_LIMITE;
  bool cooldownOk = ultimoAtencao == 0 || millis() - ultimoAtencao >= COOLDOWN_AVISOS_MS;
  if (alto && !bpmSilenciado && estado != ATENCAO_SAUDE && cooldownOk) {
    ultimoAtencao = millis();
    mudarEstado(ATENCAO_SAUDE);
    Evento e;
    montarEvento(e, "health_attention", false);
    enviarOuEnfileirar(e);
    logMsg("ATENCAO: BPM sintetico alto. Aguardando confirmacao humana (sem SOS)");
  }
  if (bpm < BPM_LIMITE - BPM_HISTERESE) {
    bpmSilenciado = false;
    if (estado == ATENCAO_SAUDE) mudarEstado(estadoRepouso());
  }
}

// Alerta preventivo: so informa. Nunca dispara SOS sozinho.
void tratarRiscoPreventivo() {
  bool alto = calcularScore() >= SCORE_ALTO;
  bool cooldownOk = ultimoRiskAlert == 0 || millis() - ultimoRiskAlert >= 2 * COOLDOWN_AVISOS_MS;
  if (alto && !riscoAltoAtivo && cooldownOk) {
    riscoAltoAtivo = true;
    ultimoRiskAlert = millis();
    Evento e;
    montarEvento(e, "risk_alert", false);
    enviarOuEnfileirar(e);
    bipe(800, 400);
    logMsg("PREVENCAO: risco ALTO (luz). Alerta enviado. Isto NAO e um SOS");
  }
  if (!alto) riscoAltoAtivo = false;
}

void detectarMovimento() {
  if (!movSuave.pronto()) return;
  float m = movSuave.valor();
  uint32_t agora = millis();

  if (m >= IMPACTO_LIMIAR) {
    acimaDoGesto = true;
    picosGesto = 0;
    iniciarConfirmacao("impact_detected");
    return;
  }
  if (picosGesto > 0 && agora - primeiroPicoMs > GESTO_JANELA_MS) picosGesto = 0;

  if (!acimaDoGesto && m >= GESTO_LIMIAR) {
    acimaDoGesto = true;
    if (picosGesto == 0) primeiroPicoMs = agora;
    picosGesto++;
    Serial.printf("[%8lu ms] Pico de gesto %u/%u\n", (unsigned long)agora,
                  picosGesto, GESTO_PICOS);
    if (picosGesto >= GESTO_PICOS) {
      picosGesto = 0;
      iniciarConfirmacao("gesture_detected");
    }
  } else if (acimaDoGesto && m < GESTO_LIMIAR - 2.0f) {
    acimaDoGesto = false;
  }
}

// PARTE 10: LEITURA DOS SENSORES
// Retorna false se alguma leitura for invalida (falha segura)
bool lerSensores() {
  Wire.beginTransmission(0x68);
  if (Wire.endTransmission() != 0) return false;  // falha I2C

  sensors_event_t a, g, t;
  mpu.getEvent(&a, &g, &t);
  float mag = sqrtf(a.acceleration.x * a.acceleration.x +
                    a.acceleration.y * a.acceleration.y +
                    a.acceleration.z * a.acceleration.z);
  float gmag = fabsf(g.gyro.x) + fabsf(g.gyro.y) + fabsf(g.gyro.z);
  if (isnan(mag) || isinf(mag) || isnan(gmag) || isinf(gmag)) return false;

  int rawPot = analogRead(PIN_POT);
  if (rawPot < POT_MIN_VALIDO || rawPot > POT_MAX_VALIDO) return false;
  float bpm = 40.0f + (rawPot - POT_MIN_VALIDO) * 140.0f / (POT_MAX_VALIDO - POT_MIN_VALIDO);

  float luz = analogRead(PIN_LDR) * 100.0f / 4095.0f;
  if (!LDR_MAIOR_VALOR_MAIS_LUZ) luz = 100.0f - luz;

  movSuave.adicionar(mag);
  bpmSuave.adicionar(bpm);
  luzSuave.adicionar(luz);
  luzPercent = luzSuave.valor();
  return true;
}

// PARTE 11: BOTOES E COMANDOS MQTT
bool botaoPressionado(Botao& b) {
  bool leitura = digitalRead(b.pino);
  if (leitura != b.ultima) {
    b.mudou = millis();
    b.ultima = leitura;
  }
  if (millis() - b.mudou >= DEBOUNCE_MS && leitura != b.estavel) {
    b.estavel = leitura;
    if (leitura == LOW) return true;
  }
  return false;
}

void tratarBotoes() {
  if (botaoPressionado(btnCancelar)) {
    logMsg("BOTAO: cancelar / resetar");
    if (estado == CONFIRMACAO_PENDENTE) cancelarPendente("botao cancelar");
    else if (estado == ATENCAO_SAUDE) {
      bpmSilenciado = true;
      mudarEstado(estadoRepouso());
    } else if (estado == APOIO_SOLICITADO) mudarEstado(estadoRepouso());
    else if (estado == SENSOR_INVALIDO) logMsg("Aguarde: sensor ainda invalido");
    else if (estado == DISPOSITIVO_REVOGADO) logMsg("Dispositivo revogado: so o comando restore libera");
  }
  if (botaoPressionado(btnModo)) {
    modo = (modo == MODO_APP) ? MODO_JANELA : MODO_APP;
    Serial.printf("[%8lu ms] MODO: %s\n", (unsigned long)millis(),
                  modo == MODO_APP ? "A (confirmacao pelo app)" : "B (janela de 10 s)");
  }
  if (botaoPressionado(btnRede)) {
    redeSimuladaOffline = !redeSimuladaOffline;
    if (redeSimuladaOffline) {
      mqtt.disconnect();
      logMsg("REDE SIMULADA: OFFLINE (eventos vao para a fila em RAM)");
    } else {
      ultimaTentativaRede = 0;
      logMsg("REDE SIMULADA: ONLINE (reconectando e sincronizando)");
    }
  }
}

// Comandos aceitos (texto simples): confirm, cancel, revoke, restore,
// mode_app, mode_window
void aoReceberComando(char* topico, byte* payload, unsigned int len) {
  String cmd;
  for (unsigned int i = 0; i < len; i++) cmd += (char)payload[i];
  cmd.trim();
  Serial.printf("[%8lu ms] COMANDO MQTT: %s\n", (unsigned long)millis(), cmd.c_str());

  if (cmd == "revoke") {
    revogarDispositivo();
  } else if (cmd == "restore") {
    if (estado == DISPOSITIVO_REVOGADO) mudarEstado(estadoRepouso());
  } else if (cmd == "mode_app") {
    modo = MODO_APP;
  } else if (cmd == "mode_window") {
    modo = MODO_JANELA;
  } else if (cmd == "confirm") {
    if (estado == CONFIRMACAO_PENDENTE && modoEfetivo == MODO_APP) confirmarApoio();
  } else if (cmd == "cancel") {
    if (estado == CONFIRMACAO_PENDENTE) cancelarPendente("cancelado pelo app");
  }
}

// PARTE 12: REDE (sem bloquear o loop)
void conectarRede() {
  if (redeSimuladaOffline) return;
  if (millis() - ultimaTentativaRede < RECONEXAO_MS && ultimaTentativaRede != 0) return;
  ultimaTentativaRede = millis();
  if (WiFi.status() != WL_CONNECTED) {
    logMsg("Wi-Fi desconectado. Tentando reconectar...");
    WiFi.reconnect();
    return;
  }
  if (!mqtt.connected()) {
    if (mqtt.connect(clientId)) {
      mqtt.subscribe(TOPICO_COMANDOS);
      logMsg("MQTT conectado e inscrito em commands");
    } else {
      Serial.printf("[%8lu ms] MQTT falhou (rc=%d)\n", (unsigned long)millis(), mqtt.state());
    }
  }
}

// PARTE 13: SAIDAS (LEDs e buzzer)
void atualizarSaidas() {
  bool verde = false, amarelo = false, vermelho = false, azul = false;
  switch (estado) {
    case NORMAL: verde = true; break;
    case ATENCAO_SAUDE: amarelo = pisca(400); break;
    case CONFIRMACAO_PENDENTE: amarelo = true; break;
    case APOIO_SOLICITADO: vermelho = true; break;
    case OFFLINE_ENFILEIRADO: azul = pisca(online() ? 150 : 500); break;
    case DISPOSITIVO_REVOGADO: vermelho = pisca(1000); break;
    case SENSOR_INVALIDO: amarelo = pisca(120); break;
  }
  digitalWrite(PIN_LED_VERDE, verde);
  digitalWrite(PIN_LED_AMARELO, amarelo);
  digitalWrite(PIN_LED_VERMELHO, vermelho);
  digitalWrite(PIN_LED_AZUL, azul);

  // Buzzer: bipe avulso primeiro, depois o padrao do estado
  if ((int32_t)(bipeAte - millis()) > 0) return;
  int freq = 0;
  switch (estado) {
    case ATENCAO_SAUDE:
      if (millis() % 2000 < 80) freq = 1800;
      break;
    case CONFIRMACAO_PENDENTE:
      if (modoEfetivo == MODO_JANELA && (millis() - pendenteDesde) % 1000 < 40) freq = 2000;
      break;
    case APOIO_SOLICITADO:
      freq = pisca(250) ? 1000 : 1500;
      break;
    default:
      break;
  }
  setTom(freq);
}

// PARTE 14: SETUP E LOOP
void setup() {
  Serial.begin(115200);
  pinMode(PIN_BTN_CANCELAR, INPUT_PULLUP);
  pinMode(PIN_BTN_MODO, INPUT_PULLUP);
  pinMode(PIN_BTN_REDE, INPUT_PULLUP);
  pinMode(PIN_LED_VERDE, OUTPUT);
  pinMode(PIN_LED_AMARELO, OUTPUT);
  pinMode(PIN_LED_VERMELHO, OUTPUT);
  pinMode(PIN_LED_AZUL, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  analogReadResolution(12);

  Serial.println();
  Serial.println("Anel Inteligente - Rota Segura (GS 2026.2 CitizenTech)");
  Serial.println("Juan Silva Ribeiro (RM 574190) e Daniel Muniz (RM 573683)");
  Serial.println("AVISO: MPU6050 representa o gesto do mindinho");
  Serial.println("AVISO: BPM sintetico nao e diagnostico. Fila em RAM e volatil.");
  Serial.println("AVISO: localizacao enviada e aproximada e SIMULADA");

  Wire.begin(21, 22);
  if (mpu.begin(0x68)) {
    mpu.setAccelerometerRange(MPU6050_RANGE_8_G);
    mpu.setGyroRange(MPU6050_RANGE_500_DEG);
    mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);
    logMsg("MPU6050 iniciado");
  } else {
    logMsg("MPU6050 nao encontrado: entrara em SENSOR_INVALIDO");
  }

  snprintf(clientId, sizeof(clientId), "%s-%04lx", DEVICE_ID,
           (unsigned long)(esp_random() & 0xFFFF));
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_SENHA, 6);
  mqtt.setServer(MQTT_HOST, MQTT_PORTA);
  mqtt.setCallback(aoReceberComando);
  mqtt.setBufferSize(768);
  mqtt.setSocketTimeout(2);

  ultimaTrocaZona = millis();
  logMsg("Sistema iniciado em NORMAL");
}

void loop() {
  uint32_t agora = millis();

  tratarBotoes();
  conectarRede();
  if (!redeSimuladaOffline && mqtt.connected()) mqtt.loop();

  if (agora - ultimaAmostra >= AMOSTRA_MS) {
    ultimaAmostra = agora;
    atualizarZona();
    bool ok = lerSensores();

    if (!ok) {
      falhasSeguidas++;
      leiturasValidas = 0;
      if (falhasSeguidas >= FALHAS_PARA_INVALIDO && monitorando()) {
        mudarEstado(SENSOR_INVALIDO);
        bipe(400, 500);
        logMsg("SENSOR INVALIDO: falha segura, nenhum alerta sera gerado");
      }
    } else {
      falhasSeguidas = 0;
      if (leiturasValidas < 255) leiturasValidas++;
      atualizarContextoLuz();
      if (estado == SENSOR_INVALIDO && leiturasValidas >= LEITURAS_PARA_RECUPERAR) {
        logMsg("Sensores normalizados");
        mudarEstado(estadoRepouso());
      }
      if (monitorando()) {
        detectarMovimento();
        if (monitorando()) {
          tratarSaude();
          tratarRiscoPreventivo();
        }
      }
    }
  }

  if (estado == CONFIRMACAO_PENDENTE) tratarPendente();
  if (estado == APOIO_SOLICITADO && agora - estadoDesde >= APOIO_DURACAO_MS) {
    mudarEstado(estadoRepouso());
  }
  if (estado == NORMAL && filaCount > 0) mudarEstado(OFFLINE_ENFILEIRADO);
  if (estado == OFFLINE_ENFILEIRADO && filaCount == 0) mudarEstado(NORMAL);

  sincronizarFila();
  enviarHeartbeat();
  atualizarSaidas();
}