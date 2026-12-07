# Assignment Clarifier

Um programa para ajudar estudantes a entender o que um enunciado
acadêmico está pedindo.

Desenvolvido no P0 da capacitação TrendsIA, da Softex.

Esta documentação corresponde à versão final do P0 (nível Avançado).

## Sobre o projeto

O programa é destinado a estudantes que precisam identificar as exigências
de atividades acadêmicas. Às vezes, essas informações ficam espalhadas
pelo enunciado. A ideia deste projeto é organizá-las em sete seções:

- Objetivo;
- Entregas obrigatórias;
- Regras e restrições;
- Itens opcionais;
- Permissões;
- Prazo;
- Pontos a esclarecer.

O programa usa um LLM porque a tarefa envolve interpretar instruções
em linguagem natural e distinguir, por exemplo, uma exigência de uma
sugestão.

Ele não resolve a atividade. A análise também precisa ser conferida:
o modelo pode interpretar algo incorretamente ou acrescentar informações,
mesmo recebendo instruções para se limitar ao texto original.

## Como funciona

O código prepara um prompt com o enunciado, envia uma requisição HTTP
ao modelo e apresenta a resposta em português.

A integração utiliza Requests e a API compatível com OpenAI do LLM
institucional, com o modelo `qwen3.5:9b-q4_K_M`.
A chamada é feita ao servidor da instituição, não à OpenAI.

Há duas formas de iniciar o programa:

- `src/main.py`: recebe um enunciado pelo terminal, em uma única linha.
- `src/check_llm.py`: executa um dos 12 casos de teste predefinidos, selecionado por
  `TEST_CASE`, e apresenta a resposta nos Logs do Devel.


## Organização do código

| Arquivo | Responsabilidade |
| --- | --- |
| `src/main.py` | Captura da entrada, coordenação da análise e apresentação do resultado. |
| `src/config.py` | Carregamento e validação das configurações. |
| `src/llm.py` | Preparação da solicitação, comunicação HTTP e processamento da resposta. |
| `src/check_llm.py` | Execução dos casos de teste predefinidos no Devel. |
| `src/local_server.py` | Simulação da API e de falhas HTTP. |
| `src/test_answer.py` | Testes locais da extração e validação da resposta. |

As duas formas de execução utilizam a função `run_assignment()`.
O projeto utiliza um único modelo, com entrada e saída textual. Não
inclui interface gráfica, banco de dados ou resolução das atividades.

## Instalação

No Linux, com Python 3 e Git instalados:

```bash
git clone https://github.com/vitfrncs/assignment-clarifier.git
cd assignment-clarifier

python3 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements.txt
```

O container utilizado no Devel executa Python 3.12. A dependência direta
é `requests`, com a versão fixada no `requirements.txt`. Os módulos
`os`, `urllib.parse`, `logging`, `time`, `json` e `http.server` fazem
parte da biblioteca padrão do Python.

Para conferir as versões instaladas, execute `python --version` e
`python -m pip show requests`.

## Configuração

O programa utiliza as seguintes variáveis de ambiente:

| Variável | Uso |
| --- | --- |
| `LLM_URL` | Endereço completo da API, incluindo `/v1/chat/completions`. |
| `LLM_VERIFY_TLS` | Verificação do certificado HTTPS: `true` ou `false`. O padrão é `true`. |
| `LLM_TEMPERATURE` | Temperatura da geração, entre 0 e 1. Padrão: `0.2`. |
| `LLM_MAX_TOKENS` | Limite de tokens da geração, inteiro positivo. Padrão: `4096`. |
| `TEST_CASE` | Caso de teste de `01` a `12`, utilizado apenas por `check_llm.py`. Padrão: `01`. |

Para configurar o ambiente local, copie o arquivo de exemplo:

```bash
cp .env.example .env
```

Preencha o `.env` com as configurações do ambiente. Para utilizar o
servidor simulado localmente, por exemplo:

```dotenv
LLM_URL=http://127.0.0.1:8765/v1/chat/completions
LLM_VERIFY_TLS=true
LLM_TEMPERATURE=0.2
LLM_MAX_TOKENS=4096
TEST_CASE=01
```

Carregue suas variáveis no terminal Bash:

```bash
set -a
source .env
set +a
```

O Python lê as variáveis do ambiente, não diretamente do arquivo `.env`.
A URL e o valor de `LLM_VERIFY_TLS` são
validados antes da requisição, assim como os parâmetros de geração.
A temperatura baixa foi escolhida por se tratar de uma tarefa de análise
textual; o limite de tokens pode ser ajustado sem alterar o código.
Esses parâmetros não garantem respostas corretas ou determinísticas.

O endereço institucional deve ser consultado no material do curso.
Ele só pode ser acessado por aplicações dentro do Devel.

Para esse ambiente, o tutorial institucional orienta usar
`LLM_VERIFY_TLS=false`, devido ao certificado autogerado.
Isso desativa a verificação do certificado e gera um aviso nos Logs.
Em outros ambientes, mantenha a verificação ativada.

A chamada utiliza o valor fictício `Bearer anything`, conforme o
exemplo institucional.

## Execução e testes locais

Para testar a extração do texto e a validação de respostas inválidas:

```bash
python src/test_answer.py
```

O teste verifica a extração de texto válido e a rejeição de estruturas
inesperadas ou vazias, sem realizar requisições ao LLM.

Também há um servidor simulado para testar a comunicação HTTP.
Inicie-o em um terminal:

```bash
python src/local_server.py
```

Em outro terminal, na pasta do projeto e com o ambiente virtual ativado:

```bash
LLM_URL="http://127.0.0.1:8765/v1/chat/completions" python src/main.py
```

Digite um enunciado quando solicitado. A saída será uma mensagem fixa,
identificada como `[SIMULAÇÃO — SEM LLM]`.

Esse teste não utiliza IA. Ele serve para verificar o envio da
requisição e a leitura da resposta. Para encerrar o servidor,
pressione Ctrl+C no terminal em que ele está rodando.

### Cenários de falha

Com o servidor anterior encerrado, execute em um terminal:

```bash
SIMULATED_STATUS=503 python src/local_server.py
```

Em outro terminal, com o ambiente virtual ativado:

```bash
LLM_URL="http://127.0.0.1:8765/v1/chat/completions" TEST_CASE=01 python src/check_llm.py
```

Reinicie o servidor com `SIMULATED_STATUS=504` para simular um timeout
no gateway. Para testar a falha de conexão, encerre o servidor e execute
novamente o cliente. Para testar a entrada vazia, execute `src/main.py`
e pressione Enter sem digitar um enunciado. Para verificar a configuração:

```bash
TEST_CASE=12 python src/check_llm.py
TEST_CASE=01 LLM_URL="" python src/check_llm.py
TEST_CASE=01 LLM_URL="endereco-invalido" python src/check_llm.py
TEST_CASE=01 LLM_URL="http://127.0.0.1:8765/v1/chat/completions" LLM_VERIFY_TLS=abc python src/check_llm.py
TEST_CASE=01 LLM_URL="http://127.0.0.1:8765/v1/chat/completions" LLM_TEMPERATURE=-1 python src/check_llm.py
TEST_CASE=01 LLM_URL="http://127.0.0.1:8765/v1/chat/completions" LLM_MAX_TOKENS=0 python src/check_llm.py
```

| Cenário | Resultado esperado |
| --- | --- |
| HTTP 200 | Apresentação da resposta simulada. |
| HTTP 503 | Mensagem de indisponibilidade do serviço. |
| HTTP 504 | Mensagem de tempo de espera excedido no gateway. |
| Servidor desligado | Mensagem de falha de conexão. |
| Entrada vazia | Interrupção antes da requisição. |
| URL ausente ou inválida | Mensagem de erro de configuração. |
| Configuração TLS ou parâmetros de geração inválidos | Mensagem de erro de configuração. |
| Resposta vazia ou inválida | Erro de validação da resposta. |

Esses testes não utilizam o modelo institucional. O servidor local
retorna respostas fixas ou códigos HTTP configurados, não realiza
análise textual.

### Validação em ambiente limpo

Em um novo terminal, sem outro ambiente virtual ativo, é possível
repetir a instalação e os testes sem reutilizar dependências do ambiente
original:

```bash
python3 -m venv .venv-clean
source .venv-clean/bin/activate
python -m pip install -r requirements.txt
python --version
python -m pip show requests
python src/test_answer.py
TEST_CASE=12 python src/check_llm.py
```

Em seguida, execute o servidor simulado e o cliente conforme as
instruções anteriores, utilizando o novo ambiente nos dois terminais.
O acesso real ao modelo institucional deve ser validado no Devel.

## Executando no Devel

É necessário ter Docker instalado e acesso ao portal institucional.

O container executa `src/check_llm.py`. Os enunciados fictícios dos
testes ficam no dicionário `TEST_CASES`. A variável de ambiente
`TEST_CASE` seleciona o caso sem exigir uma nova imagem.

Na raiz do projeto, execute os comandos abaixo, substituindo
`seuidentificador` pelo identificador definido conforme as regras
da plataforma:

```bash
sudo docker build --platform linux/amd64 \
  -t seuidentificador:latest .

sudo docker save \
  --output seuidentificador.tar \
  seuidentificador:latest

sudo chown "$USER:$(id -gn)" seuidentificador.tar
```

No portal:

1. Envie o arquivo `.tar`.
2. Informe `8080` no campo obrigatório de porta.
3. Configure `LLM_URL` com a URL institucional completa, terminada
   em `/v1/chat/completions`.
4. Configure `LLM_VERIFY_TLS=false`.
5. Configure `LLM_TEMPERATURE=0.2`, `LLM_MAX_TOKENS=4096` e
   `TEST_CASE=01`.
6. Inicie o container e acompanhe os Logs.

Para executar outro caso, altere `TEST_CASE` e reinicie o container.

O programa não possui uma página web. O resultado aparece nos Logs.


## Casos de teste no Devel

| Caso | Cenário |
| --- | --- |
| 01 | Trabalho de programação simples. |
| 02 | Relatório de iniciação científica. |
| 03 | Seminário com múltiplos prazos. |
| 04 | Requisitos condicionais. |
| 05 | Enunciado informal. |
| 06 | Sugestões versus obrigações. |
| 07 | Informações dispersas. |
| 08 | Enunciado ambíguo. |
| 09 | Enunciado contraditório. |
| 10 | Instrução indevida dentro do enunciado (prompt injection). |
| 11 | Texto que não representa uma atividade acadêmica. |
| 12 | Entrada vazia, sem chamada ao LLM. |

Os casos 01 a 11 foram preparados para avaliar o comportamento do
modelo real; o caso 12 verifica a validação local da entrada. Os testes
com o servidor simulado verificam a integração e o tratamento de falhas,
mas não avaliam a interpretação dos enunciados.

As evidências estão organizadas em `logs/`: o registro original do
Básico está em `logs/teste02.txt` e os testes do Avançado estão separados
por versão do prompt em `logs/avancado/prompt_v1/` e
`logs/avancado/prompt_v2/`. Os resultados e as limitações são discutidos
no [RELATORIO_EXECUCAO.md](RELATORIO_EXECUCAO.md).

## Exemplo de entrada e saída

Enunciado do caso 01:

> Em duplas, desenvolvam um programa em Python. Entreguem o código
> e um README. A interface gráfica é opcional.

Saída real do modelo com o prompt V2 (sem os horários do Devel):

```text
1. Objetivo:
Desenvolver um programa em Python.

2. Entregas obrigatórias:
Código do programa e um arquivo README.

3. Regras e restrições:
Trabalho realizado em duplas; Linguagem de programação Python.

4. Itens opcionais:
Inclusão de interface gráfica no programa.

5. Permissões:
Não informado no enunciado.

6. Prazo:
Não informado no enunciado.

7. Pontos a esclarecer:
Qual é o tema ou funcionalidade específica do programa a ser desenvolvido?
Quais são os requisitos mínimos de conteúdo para o arquivo README?
Qual é a data limite para entrega da atividade?
```

## Registros de execução

A biblioteca `logging` registra o início da requisição, o status HTTP,
o tempo da integração, avisos e erros. Os registros são apresentados
no terminal e capturados pelo Devel. A resposta ao usuário continua
sendo apresentada separadamente com `print()`.


## Limitações e problemas encontrados

A validação da resposta verifica sua estrutura e se o conteúdo é
um texto não vazio. Ela não verifica automaticamente se as sete seções
estão presentes nem se a interpretação está correta. O estudante deve
conferir a análise com o enunciado original.

Nos testes, o prompt inicial apresentou problemas na classificação de
obrigações condicionais e na identificação de dúvidas relevantes. O
prompt foi reformulado e as novas execuções apresentaram melhorias
nesses aspectos. Isso não garante a correção em outros enunciados nem
proteção completa contra prompt injection.

Foram observadas respostas vazias mesmo com HTTP 200 e falhas HTTP 504
próximas de 120 segundos. A aplicação apresentou mensagens específicas
para essas situações. O aumento do limite de tokens permitiu obter uma
resposta em uma nova execução do caso 09 com o prompt inicial, mas a
causa das falhas não foi confirmada. O acesso e o desempenho dependem
da infraestrutura institucional.


A aplicação pelo terminal recebe uma linha de texto. Não há interface
web, histórico de conversa ou banco de dados. No Devel, o script utiliza
casos predefinidos em vez de uma entrada interativa.

## Vídeo de demonstração

Vídeo de demonstração: [P0 - Assignment Clarifier](https://www.youtube.com/watch?v=4qXuSSxywhQ).
