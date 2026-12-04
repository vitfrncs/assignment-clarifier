# Assignment Clarifier

Um programa para ajudar estudantes a entender o que um enunciado
acadêmico está pedindo.

Desenvolvido no P0 da capacitação TrendsIA, da Softex.

Esta documentação corresponde ao nível Intermediário do projeto.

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
- `src/check_llm.py`: utiliza um enunciado definido no arquivo e
  apresenta a resposta nos Logs do Devel.


## Organização do código

| Arquivo | Responsabilidade |
| --- | --- |
| `src/main.py` | Captura da entrada, coordenação da análise e apresentação do resultado. |
| `src/config.py` | Carregamento e validação das configurações. |
| `src/llm.py` | Preparação da solicitação, comunicação HTTP e processamento da resposta. |
| `src/check_llm.py` | Execução com um enunciado predefinido no Devel. |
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

O container utilizado no Devel executa Python 3.12.

## Configuração

O programa lê duas variáveis de ambiente:

| Variável | Uso |
| --- | --- |
| `LLM_URL` | Endereço completo da API, incluindo `/v1/chat/completions`. |
| `LLM_VERIFY_TLS` | Verificação do certificado HTTPS: `true` ou `false`. O padrão é `true`. |

Para configurar o ambiente local, copie o arquivo de exemplo:

```bash
cp .env.example .env
```

Preencha o `.env` com as configurações do ambiente. Para utilizar o
servidor simulado localmente, por exemplo:

```dotenv
LLM_URL=http://127.0.0.1:8765/v1/chat/completions
LLM_VERIFY_TLS=true
```

Carregue suas variáveis no terminal Bash:

```bash
set -a
source .env
set +a
```

O Python lê as variáveis do ambiente, não diretamente do arquivo `.env`.
Não publique esse arquivo. A URL e o valor de `LLM_VERIFY_TLS` são
validados antes da requisição.

O endereço institucional deve ser consultado no material do curso.
Ele só pode ser acessado por aplicações dentro do Devel.

Para esse ambiente, o tutorial institucional orienta usar
`LLM_VERIFY_TLS=false`, devido ao certificado autogerado.
Isso desativa a verificação do certificado e gera um aviso nos Logs.
Em outros ambientes, mantenha a verificação ativada.

A chamada utiliza o valor fictício `Bearer anything`, conforme o
exemplo institucional. Não há uma chave real configurada no projeto.

## Execução e testes locais

Para testar a extração do texto e a validação de respostas inválidas:

```bash
python src/test_answer.py
```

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
LLM_URL="http://127.0.0.1:8765/v1/chat/completions" python src/check_llm.py
```

Reinicie o servidor com `SIMULATED_STATUS=504` para simular um timeout
no gateway. Para testar a falha de conexão, encerre o servidor e execute
novamente o cliente. Para testar a entrada vazia, execute `src/main.py`
e pressione Enter sem digitar um enunciado. Para verificar a configuração:

```bash
LLM_URL="" python src/check_llm.py
LLM_URL="endereco-invalido" python src/check_llm.py
LLM_URL="http://127.0.0.1:8765/v1/chat/completions" LLM_VERIFY_TLS=abc python src/check_llm.py
```

| Cenário | Resultado esperado |
| --- | --- |
| HTTP 200 | Apresentação da resposta simulada. |
| HTTP 503 | Mensagem de indisponibilidade do serviço. |
| HTTP 504 | Mensagem de tempo de espera excedido no gateway. |
| Servidor desligado | Mensagem de falha de conexão. |
| Entrada vazia | Interrupção antes da requisição. |
| URL ausente ou inválida | Mensagem de erro de configuração. |
| Configuração TLS inválida | Mensagem de erro de configuração. |
| Resposta vazia ou inválida | Erro de validação da resposta. |

Esses testes não utilizam o modelo institucional. O servidor local
retorna respostas fixas ou códigos HTTP configurados, não realiza
análise textual. O teste real é realizado no Devel. O registro da execução de 28/11/2026
corresponde à versão Básica, anterior à refatoração do Intermediário.

## Executando no Devel

É necessário ter Docker instalado e acesso ao portal institucional.

O container executa `src/check_llm.py`. Para analisar outro enunciado,
altere a variável `assignment` nesse arquivo antes de construir a imagem.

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
5. Inicie o container e acompanhe os Logs.

O programa não possui uma página web; o resultado aparece nos Logs.
A porta é informada porque o formulário exige esse preenchimento.

Quando o script termina, o container pode aparecer como parado.
Isso não indica, por si só, uma falha: confira a saída nos Logs.

Se alterar o código, será necessário reconstruir a imagem e enviar
um novo TAR. O Devel não recebe automaticamente as alterações feitas
no computador.

## Exemplo

Enunciado utilizado na validação real:

> Em duplas, desenvolvam um programa em Python. Entreguem o código
> e um README. A interface gráfica é opcional.

Trecho da saída real:

```text
Objetivo: Desenvolver um programa em Python.
Entregas obrigatórias: Código do programa; Arquivo README.
Regras e restrições: O trabalho deve ser realizado em duplas. A linguagem de implementação deve ser Python.
Itens opcionais: Inclusão de interface gráfica no programa.
Permissões: Não informado no enunciado.
Prazo: Não informado no enunciado.
```

A resposta também apresentou pontos a esclarecer sobre a funcionalidade
esperada, bibliotecas permitidas e critérios de avaliação.

O registro completo está em `logs/teste02.txt`, com o endereço interno
ocultado. Essa chamada foi realizada em 28/11/2026 e levou
aproximadamente 62 segundos.

## Limitações e problemas encontrados

A validação da resposta verifica sua estrutura e se o conteúdo é
um texto não vazio. Ela ainda não verifica se todas as sete seções
estão presentes nem se a análise está correta.

Durante os testes no Devel, uma chamada retornou HTTP 504.
Uma nova tentativa, com a mesma imagem, funcionou. A causa exata
da falha não foi confirmada.

O programa trata entrada vazia, configurações ausentes ou inválidas,
falhas de comunicação, timeout, indisponibilidade e respostas inválidas.
O acesso real ao modelo depende da infraestrutura institucional.
O tratamento de HTTP 401 e 403 está previsto, mas os testes específicos
de credenciais ausente e inválida não foram concluídos.

