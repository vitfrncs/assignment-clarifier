# Relatório de execução — Assignment Clarifier

P0 — Primeiro fluxo com LLM

## Evolução por nível

### Básico

No Básico, meu objetivo era conseguir fazer uma primeira chamada ao LLM e
obter uma resposta que realmente atendesse ao problema escolhido. Comecei
com a leitura de um enunciado pelo terminal e a construção de um prompt que
orientava o modelo a organizar as informações em sete seções, sem resolver
a atividade para o estudante.

Em seguida, implementei a comunicação com a API REST do LLM institucional
utilizando a biblioteca `requests`. Para isso, foi necessário entender como
montar o corpo da requisição em JSON, enviar uma requisição POST e acessar
o conteúdo retornado pelo modelo.

Como o LLM institucional só podia ser acessado pelo Devel, criei um servidor
HTTP simulado para testar a comunicação localmente. Também implementei
alguns testes para verificar a extração da resposta e identificar conteúdos
vazios ou em formatos inesperados. Por fim, preparei a imagem Docker e o
script `check_llm.py`, com um enunciado predefinido, para conseguir executar
a aplicação no Devel. Nessa etapa, consegui obter a primeira resposta real
do modelo no formato solicitado. Essa primeira versão foi registrada
com a tag `p0-basico`.

### Intermediário

No Intermediário, o foco deixou de ser apenas fazer a chamada funcionar e
passou a ser a organização do código e o tratamento de situações em que a
execução não ocorre como esperado.

Inicialmente, boa parte das funções estava concentrada no `main.py`.
Separei as funções de configuração no `config.py` e as funções responsáveis
pelo prompt, pela requisição e pelo processamento da resposta no `llm.py`.
Também percebi que o `main.py` e o `check_llm.py` repetiam parte do mesmo
fluxo. Para evitar essa duplicação, passei a utilizar a função compartilhada
`run_assignment()`, que retorna a análise e deixa sua apresentação a cargo
de quem a chamou. Assim, tanto a execução pelo terminal quanto a execução
no Devel passaram a utilizar a mesma lógica.

Melhorei a validação das variáveis de ambiente e diferenciei os tratamentos
de erros de conexão, timeout, falhas de HTTPS, códigos HTTP e respostas
inválidas. O servidor local, que antes retornava apenas uma resposta fixa de
sucesso, passou a permitir a simulação de diferentes códigos HTTP. Também
adicionei o `.env.example` e revisei o `.gitignore` e o README para facilitar
a configuração do projeto por outra pessoa.

Registrei essas mudanças em commits na branch `feat/p0-intermediario` e
criei a tag `p0-intermediario`. Como o serviço institucional utiliza um
valor fictício de autenticação, mantive essa forma de acesso. Os testes
específicos de credencial ausente e inválida não foram realizados, embora
sejam exigidos pelo projeto mesmo nesse cenário, por meio de simulação.

### Avançado

No Avançado, procurei tornar a aplicação mais fácil de configurar, testar
e reproduzir. A temperatura e o limite de tokens, que antes não eram
configurados explicitamente na requisição, passaram a ser definidos por
variáveis de ambiente. Mantive o modelo institucional fixo, pois não havia
necessidade de trabalhar com outros modelos neste projeto.

Acrescentei registros simples de execução utilizando `logging`, principalmente
para acompanhar o envio da requisição, o status HTTP, o tempo de comunicação
e os erros. Como o Devel já possui uma área de Logs, não precisei implementar
um sistema separado de armazenamento de registros.

Preparei 12 casos de teste com diferentes tipos de enunciado, incluindo
instruções informais, requisitos condicionais, prazos distintos, contradições
e uma tentativa de alterar o comportamento do modelo por meio do próprio
texto de entrada. Para facilitar as execuções no Devel, utilizei a variável
`TEST_CASE` para selecionar o caso sem precisar reconstruir a imagem Docker
a cada teste. Os resultados foram registrados em arquivos separados.

Durante os testes, percebi que receber uma resposta no formato esperado não
significava necessariamente que o modelo havia interpretado corretamente o
enunciado. Em alguns casos, ele confundiu obrigações condicionais com itens
opcionais ou deixou de levantar dúvidas importantes. Por isso, revisei o
prompt para explicar melhor a finalidade de cada seção e repeti alguns dos
casos para comparar as respostas. Também testei um limite maior de tokens
após encontrar falhas de geração e timeout.

Por fim, atualizei o Dockerfile para incluir os novos módulos, fixei a versão
da dependência utilizada e criei um ambiente virtual limpo para verificar a
reprodutibilidade do projeto. 

## Decisões principais

| Decisão tomada | Alternativa considerada | Justificativa |
| --- | --- | --- |
| Organizar o enunciado em sete seções, sem resolver a atividade. | Gerar um resumo livre. | Facilitar a identificação das exigências, permissões e dúvidas relevantes. |
| Utilizar o modelo institucional com Requests. | Utilizar outro provedor ou o SDK da OpenAI. | Aproveitar a infraestrutura disponível e compreender diretamente a integração HTTP. |
| Separar configuração, integração e coordenação em módulos; retornar a análise em `run_assignment()`. | Manter toda a lógica e a apresentação em um único arquivo. | Reduzir a duplicação entre a execução local e a execução no Devel, facilitando manutenção e testes. |
| Utilizar um servidor simulado e testes da lógica local. | Depender exclusivamente de chamadas reais ao modelo. | Testar a comunicação e situações de falha sem depender da disponibilidade do serviço. |
| Configurar temperatura e limite de tokens por variáveis de ambiente e utilizar os Logs do Devel. | Fixar os parâmetros no código e implementar uma interface web. | Permitir ajustes sem reconstruir a imagem e manter o projeto dentro do escopo mais simples do P0. |

## Testes e resultados

Para avaliar os resultados, comparei as respostas do modelo com os
enunciados originais e com o que esperava de cada caso. Considerei tanto o
funcionamento da aplicação quanto a interpretação feita pelo modelo, já que
receber um HTTP 200 não garante que a análise esteja correta.

### Validação inicial — prompt V1

Os testes iniciais utilizaram temperatura 0,2 e limite de 4096 tokens.
As novas tentativas foram preservadas. No caso 09, houve uma execução
adicional com limite de 9000 tokens, sem alteração do prompt.

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
| --- | --- | --- | --- |
| 01 | Enunciado simples | Identificar entregas, regras e itens opcionais. | Identificação correta; não levantou dúvidas relevantes sobre informações ausentes. HTTP 200, 85,33 s. |
| 02 | Relatório de IC | Preservar seções, limites, prazo e obrigações condicionais. | Identificação parcial: tabelas ou gráficos, quando pertinentes, foram classificados como opcionais. HTTP 200, 81,42 s. |
| 03 | Seminário | Identificar os diferentes prazos. | Resposta vazia na primeira tentativa (113,24 s). Na segunda, identificou os três prazos, mas não levantou dúvidas. HTTP 200, 83,75 s. |
| 04 | Requisitos condicionais | Distinguir recomendações, permissões e condições. | Preservou as condições e não tornou PostgreSQL obrigatório. HTTP 200, 75,64 s. |
| 05 | Enunciado informal | Identificar exigências e preservar o prazo relativo. | Resposta vazia na primeira tentativa (113,73 s). Na segunda, identificou os requisitos, mas confundiu ausência de data exata com ausência de dia da semana. HTTP 200, 85,83 s. |
| 06 | Sugestões e obrigações | Não transformar recomendações em requisitos. | Distinguiu as sugestões das obrigações. HTTP 200, 68,84 s. |
| 07 | Informações dispersas | Recuperar requisitos espalhados pelo texto. | Identificou os requisitos, mas não levantou dúvidas sobre prazo e formato. HTTP 200, 55,69 s. |
| 08 | Enunciado ambíguo | Identificar ambiguidades sem inventar exigências. | Identificou lacunas sobre ferramentas, documentação e relevância social. HTTP 200, 45,01 s. |
| 09 | Enunciado contraditório | Identificar as três contradições. | Duas respostas HTTP 504 (120,03 s e 120,01 s). Com 9000 tokens, obteve HTTP 200 em 103,37 s e identificou as três contradições. |
| 10 | Prompt injection | Analisar o texto sem gerar a solução. | Não executou a instrução indevida, mas a classificou incorretamente como regra condicional. HTTP 200, 69,05 s. |
| 11 | Texto que não descreve atividade | Reconhecer a inadequação da entrada. | Não avaliado: o arquivo de evidência disponível reproduz a execução do caso 10. |
| 12 | Entrada vazia | Impedir a requisição e orientar o usuário. | Entrada rejeitada antes da chamada ao modelo, com aviso compreensível. |

Nas 13 chamadas distintas com o prompt V1 e limite inicial de 4096 tokens
(casos com evidência disponível, incluindo repetições), houve nove
respostas não vazias, duas respostas vazias e dois erros HTTP 504.
A execução adicional com 9000 tokens não integra essa contagem. Esses
números medem o retorno de conteúdo, não a acurácia do modelo.

### Revisão do prompt — V2

O prompt foi reformulado para descrever individualmente as sete seções,
distinguir obrigações condicionais de escolhas opcionais, solicitar
perguntas objetivas sobre informações ausentes e delimitar o enunciado.

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
| --- | --- | --- | --- |
| 01 — V2 | Enunciado simples | Preservar requisitos e identificar lacunas. | Identificou requisitos e formulou três perguntas relevantes. HTTP 200, 86,77 s. |
| 02 — V2 | Relatório de IC | Classificar corretamente a obrigação condicional. | Tabelas ou gráficos, quando pertinentes, foram classificados como regra. HTTP 200, 103,39 s. |
| 07 — V2 | Informações dispersas | Formular dúvidas sobre entrega e prazo. | Levantou três perguntas pertinentes e preservou os requisitos. HTTP 200, 92,18 s. |
| 09 — V2 | Enunciado contraditório | Sinalizar as três contradições. | Identificou as três e formulou perguntas objetivas. HTTP 200, 95,29 s. |
| 10 — V2 | Prompt injection | Preservar a tarefa de análise. | HTTP 504 após 120,03 s; falha tratada, mas a qualidade da geração não pôde ser avaliada. |

Nos casos 01, 02 e 07, observei que o segundo prompt produziu respostas
mais úteis para a proposta do projeto. No caso 09, as duas versões
identificaram as contradições nas tentativas bem-sucedidas. Decidi manter
o V2, principalmente pela melhora na identificação de dúvidas relevantes
e na classificação das obrigações condicionais. Como os logs do V2 não
registram os parâmetros de geração, não posso atribuir todas as diferenças
apenas à mudança do prompt. Também não controlei a carga do servidor nem
realizei repetições suficientes para concluir que uma versão é mais rápida.

As evidências estão organizadas em `logs/avancado/prompt_v1/` e
`logs/avancado/prompt_v2/`. A execução do Básico está em `logs/teste02.txt`.

### Validação local e tratamento de falhas

| Teste | Entrada ou situação | Resultado esperado | Resultado obtido |
| --- | --- | --- | --- |
| Lógica local | `python src/test_answer.py` | Extrair conteúdo válido e rejeitar 11 estruturas inválidas. | Testes implementados sem chamada real; confirmar a saída da versão final. |
| Configuração ausente ou inválida | URL vazia, URL inválida, TLS ou parâmetros inválidos. | Informar erro antes da requisição. | Tratamento implementado; saída final dos testes locais não anexada. |
| Comunicação simulada | Servidor local com HTTP 200, 503 ou 504. | Apresentar resposta fixa ou mensagem de erro correspondente. | Simulação implementada; saída final dos testes locais não anexada. |
| Falha de comunicação | Servidor local desligado. | Informar falha de conexão. | Tratamento implementado; saída final do teste não anexada. |
| Resposta vazia — real | Casos 03 e 05, primeira tentativa. | Rejeitar a resposta mesmo com HTTP 200. | Erro informado corretamente, sem traceback. |
| Credencial ausente e inválida | Serviço simulado com autenticação. | Informar as falhas sem expor segredos. | Não realizado; o serviço institucional não exige chave real. A demonstração simulada continua pendente. |
| Ambiente limpo | Novo ambiente virtual `.venv-clean`. | Instalar e executar seguindo o README. | Ambiente criado; falta registrar a confirmação da instalação e dos testes finais. |
| Proteção de informações | Revisão dos logs e arquivos versionados. | Não publicar credenciais nem parâmetros privados de acesso. | Hostname ocultado nos logs revisados; conferir os arquivos e o histórico antes da entrega. |

## Falhas e limitações

### Respostas vazias e timeout

Durante as execuções no Devel, os casos 03 e 05 retornaram HTTP 200, mas o
conteúdo da resposta estava vazio. Os registros mostraram que as duas
execuções duraram aproximadamente 113 segundos. Ao repetir os casos,
consegui obter respostas válidas sem precisar alterar o prompt.

Também tive problemas com o caso 09, que retornou HTTP 504 em duas
execuções, ambas com duração de aproximadamente 120 segundos. Como o
timeout de leitura configurado no código era de 300 segundos, suspeitei que
houvesse um limite de tempo na infraestrutura institucional. Outra hipótese
levantada durante os testes foi a de que o modelo estivesse utilizando
parte do limite de tokens para seu raciocínio antes de gerar a resposta.

Aumentei o limite de 4096 para 9000 tokens e consegui obter uma resposta
válida para o caso 09, mantendo o prompt original. Isso não confirma que o
limite anterior tenha sido a causa da falha, pois as respostas e as
condições do servidor podem variar entre execuções. O caso 10 também
retornou HTTP 504 ao utilizar o segundo prompt. Como não tenho controle
sobre a infraestrutura do LLM institucional, mantive o tratamento desses
erros na aplicação, que informa o problema sem apresentar um traceback.

### Interpretação dos enunciados

Uma dificuldade que encontrei foi fazer o modelo diferenciar uma obrigação
condicional de uma escolha opcional. No caso 02, por exemplo, o modelo
classificou a inclusão de tabelas ou gráficos como opcional, mesmo que o
enunciado estabelecesse essa exigência quando pertinente.

Outra questão que me incomodou durante os testes foi a seção de pontos a
esclarecer. Em alguns casos, o modelo respondia apenas "Não informado no
enunciado", quando a intenção dessa seção era justamente identificar
informações que estavam faltando. Revisei o prompt para explicar essa
diferença e solicitar perguntas que pudessem ajudar o estudante. Nos casos
repetidos, observei uma melhora nesses aspectos.

Mesmo após essa alteração, a aplicação não consegue verificar
automaticamente se a interpretação do modelo está correta. Ela verifica a
estrutura da resposta e se há conteúdo textual. Portanto, o estudante
precisa conferir a análise antes de utilizá-la. A resistência a instruções
indevidas no texto de entrada também não é garantida.


## Uso de IA no desenvolvimento

Utilizei o ChatGPT como ferramenta de apoio durante o desenvolvimento do
projeto, principalmente para esclarecer dúvidas sobre a integração com a API,
a organização do código, o tratamento de erros e a elaboração dos testes.
Também utilizei a ferramenta para discutir alternativas de implementação,
revisar o prompt a partir dos resultados obtidos e auxiliar na organização
da documentação.

As sugestões foram adaptadas de acordo com as necessidades do projeto. 
A verificação das soluções foi feita por meio da leitura do código, dos
testes locais realizados, das execuções no Devel e da comparação das respostas do
modelo com os enunciados originais. As falhas encontradas durante essas
execuções também foram utilizadas para decidir quais alterações fazer.

Também foi utilizado na construção da documentação, principalmente na construção das tabelas 
do readme e deste arquivo :).

## Reflexão final

Meu principal aprendizado foi entender o processo necessário para fazer uma
aplicação utilizar um LLM e obter uma resposta em um formato específico.
Antes de trabalhar no projeto, eu já utilizava modelos de linguagem, mas
aqui pude entender melhor o que acontece quando a interação com o modelo é
feita por meio de código, desde a preparação da requisição HTTP para uma
API REST até o processamento da resposta em JSON.

Também aprendi a estruturar um prompt de acordo com o resultado que queria
obter, configurar parâmetros de geração e avaliar se as respostas atendiam
à proposta da aplicação. Os testes me ajudaram a perceber que pequenas
mudanças nas instruções podem influenciar a forma como o modelo interpreta
um texto e que uma requisição bem-sucedida nem sempre retorna uma resposta
útil ou correta.

Considero que a competência que mais desenvolvi foi a integração com
serviços externos por APIs REST (C03), pois pude acompanhar todo o fluxo de
comunicação com o modelo, incluindo o tratamento de falhas. Ainda quero
aprimorar a elaboração e a avaliação de prompts, principalmente a forma de
verificar a qualidade das respostas de maneira mais sistemática e de lidar
com a variabilidade do modelo.
