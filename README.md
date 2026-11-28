# Assignment Clarifier

Um programa para ajudar estudantes a entender o que um enunciado
acadêmico está pedindo.

Desenvolvido no P0 da capacitação TrendsAI, da Softex.

## Sobre o projeto

Às vezes, as exigências de uma atividade ficam espalhadas pelo enunciado.
A ideia deste projeto é organizar essas informações em sete seções:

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

O endereço institucional deve ser consultado no material do curso.
Ele só pode ser acessado por aplicações dentro do Devel.

Para esse ambiente, o tutorial institucional orienta usar
`LLM_VERIFY_TLS=false`, devido ao certificado autogerado.
Isso desativa a verificação do certificado e gera um aviso nos Logs.
Em outros ambientes, mantenha a verificação ativada.

A chamada utiliza o valor fictício `Bearer anything`, conforme o
exemplo institucional. Não há uma chave real configurada no projeto.

## Testes locais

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

O modelo identificou o código e o README como entregas obrigatórias,
o trabalho em duplas e o uso de Python como regras, e a interface
gráfica como opcional. Também indicou que o prazo não foi informado.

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

O programa já trata entrada vazia, URL ausente, falhas de comunicação,
status HTTP de erro e respostas inválidas. Os testes específicos
de credenciais ficam para a etapa intermediária.
