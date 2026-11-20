# Registro de Uso de Inteligência Artificial (`prompts.md`)

**Projeto:** Rota Segura — CitizenTech  
**Disciplina:** Computational Thinking with Python (Global Solution FIAP 2026.2)

Neste arquivo, registro como utilizei ferramentas de Inteligência Artificial durante o desenvolvimento da lógica em Python do projeto **Rota Segura**. Usei a IA como apoio para desenhar a estrutura inicial do código, traduzir as regras da modelagem matemática para programação, investigar erros de console e enxugar funções, mantendo a validação manual sobre cada saída gerada.

## 1. Ferramentas de IA utilizadas e finalidades

| Ferramenta | Como utilizei no projeto |
| :--- | :--- |
| **ChatGPT (GPT)** | Usei no início do desenvolvimento para montar um esboço da arquitetura da solução em Python, definindo o que o sistema deveria ter e o motivo de cada divisão. |
| **Google Gemini** | Usei ao longo da implementação para explorar possibilidades de uso do JSON de saída, traduzir o documento matemático para lógica de programação, entender erros de execução no console e deixar o código mais limpo e legível. |

## 2. Prompts utilizados

Abaixo estão os prompts principais que utilizei nas etapas de arquitetura, ideação técnica, implementação da lógica matemática, depuração e revisão do código.

### Esboço da arquitetura (ChatGPT)

> *"Com base no contexto do projeto Rota Segura, faça um esboço da arquitetura da solução em Python, detalhando o que o sistema deve ter e o porquê de cada parte."*

### Exploração de ideias, estrutura do JSON e cenários de uso (Gemini)

1. **Aplicação da modelagem matemática e geração de JSON único:**
   > *"Pensando em todo o contexto do Rota Segura e também na interface intuitiva, não mostrando só o motor do Python, mas também uma interação: qual seria o melhor projeto para aplicar a modelagem matemática dentro do código, mostrando outros aspectos do projeto e gerando um arquivo JSON único e utilizável?"*

2. **Consumo do JSON, obstáculos fictícios e peso de relatos:**
   > *"Pensando em uma estrutura de dados, como eu utilizaria o JSON em outra aplicação que consiga traduzir isso e deixar algo visível em um dashboard? O dashboard teria uma aba técnica mostrando como a fórmula se comporta entre o ponto A e o ponto B de acordo com os obstáculos fictícios cadastrados, mas também mudando o comportamento da rota. Você pode verificar se os relatos de outros usuários conseguem interceptar o cálculo, considerando esse peso dentro do escopo do projeto?"*

3. **Adaptação do JSON em acionamentos de SOS:**
   > *"O JSON exportado também atuaria a depender do SOS ativado. Preciso validar se existe a possibilidade desse JSON ser alterado para cada tipo de cenário: ao ativar o SOS, ele enviaria a coordenada atual da pessoa e dados do mapa ao redor (como relatos cadastrados) para a rede de confiança. Caso a rede de confiança não inclua órgãos públicos como polícia ou ambulância, como estruturar esse cenário pensando em um protótipo futuro integrado ao SAMU, diferenciando o fluxo normal de uma situação de emergência?"*

### Tradução da modelagem matemática para Python (Gemini)

> *"Traduza para mim em lógica de programação o documento matemático enviado. Me ajude a entender regras para aplicar a fórmula dentro da linguagem para conseguir aplicar a lógica e traduzir o comportamento do motor sensível à fórmula."*

### Correção e ajuste de erros no console (Gemini)

> *"Trecho do código enviado: [trecho do código Python]*  
> *Explicação do problema/erro no console: [mensagem de erro ou comportamento inesperado]*  
> *Corrija e me mostre o porquê da alteração e decisão, e no que eu errei."*

### Revisão e limpeza do código (Gemini)

> *"Analise esse código e como posso deixar mais limpo e enxuto para que outras pessoas consigam entender? Quais partes são desnecessárias e por quê?"*

## 3. O que foi desenvolvido, sugerido ou modificado com auxílio da IA

Com base nessas interações, construí e ajustei as seguintes partes do projeto em Python:

- Separação da estrutura do código entre entrada de parâmetros e obstáculos fictícios, processamento das regras matemáticas e geração da saída final.
- Implementação das condicionais e cálculos que comparam trajetos entre o ponto A e o ponto B, aplicando os pesos das condições urbanas e tratando fatores sem dados informados.
- Definição de um arquivo JSON único de saída contendo os resultados do cálculo das rotas, os fatores considerados e os campos preparados para simular cenários de SOS e rede de confiança.
- Remoção de estruturas condicionais repetidas e variáveis intermediárias que deixavam a leitura do script desnecessariamente longa.

## 4. Como eu verifiquei, testei e ajustei os resultados

Não aproveitei nenhuma sugestão diretamente sem antes testar e confrontar com as regras do projeto. Para validar o que foi gerado, segui quatro etapas:

- **Filtragem de escopo:** Durante as conversas de ideação com o Gemini, surgiram caminhos como integrar o envio direto de SOS com órgãos públicos (SAMU ou polícia) e alterar rotas automaticamente a partir de qualquer relato novo. Como isso foge do escopo real do protótipo e das regras de moderação do projeto, mantive o envio automático restrito aos contatos de confiança simulados e deixei a integração com órgãos públicos apenas como ideia futura, sem implementar no motor atual.
- **Testes com cenários controlados:** Para os trechos mais complexos da fórmula, criei contextos de teste específicos com trajetos fictícios entre dois pontos, variando obstáculos e dados ausentes. Depois, conferi manualmente se os valores calculados pelo Python batiam com as equações definidas na disciplina de Matemática.
- **Depuração passo a passo no console:** Sempre que surgia um erro de execução ou um retorno inesperado, isolei o trecho com problema, li a explicação do motivo da falha antes de aceitar a correção e rodei os testes novamente para garantir que o ajuste não quebrava outras funções.
- **Revisão de leitura:** Ao final, reli todo o script para cortar linhas supérfluas e ter certeza de que eu conseguia explicar cada linha e estrutura de dados utilizada.

## 5. Análise crítica sobre o uso da IA

Usar ferramentas de IA ajudou bastante a destravar o início da codificação, mas exigiu cuidado constante para não deixar erros silenciosos passarem no projeto.

- **Benefícios:** A principal vantagem foi a agilidade para transformar ideias e fórmulas em um primeiro código funcional. Ter um apoio para tirar dúvidas de sintaxe, estruturar o JSON e entender a causa de erros específicos no console economizou tempo na escrita inicial.
- **Limitações e dificuldades:** O maior desafio foi validar se o código realmente fazia o que o problema pedia. Em vários momentos, a IA entregou trechos que rodavam sem erro de sintaxe no Python, mas que não tinham coerência lógica com a fórmula matemática ou misturavam regras fora do contexto do Rota Segura. Acabei perdendo um bom tempo revisando e arrumando trechos sem lógica antes de chegar na versão final. Ficou claro na prática que a IA acelera a escrita do código, mas a validação lógica e o domínio sobre o funcionamento do sistema continuam dependendo totalmente de mim.