# AgroÁgua — plataforma de irrigação de precisão

O **AgroÁgua** é uma plataforma SaaS de irrigação de precisão voltada para pequenos e médios produtores rurais, integrada a uma simulação completa de automação com ESP32 e ao assistente virtual **LiaIA**.

A plataforma ajuda produtores a decidir **quando irrigar, quanto aplicar e qual sistema tem melhor custo-benefício**, combinando informações de solo, clima e cultura. As recomendações incluem lâmina (mm), volume (m³), horas de bomba, custo estimado (R$) e comparativo entre sistemas de irrigação.

> Esta é uma demonstração com sensores simulados. Com o Neon configurado, usuários e áreas são persistidos no PostgreSQL através do Flask. Preferências e histórico detalhado de irrigações ficam no navegador. Sem `DATABASE_URL`, o aplicativo utiliza o modo local.

---

## Estrutura da aplicação

| Módulo | Arquivo de entrada | Descrição |
|---|---|---|
| **SaaS AgroÁgua** | `templates/index.html` | Aplicação principal com Visão geral, Calculadora agronômica, Base de dados, Planos e assistente LiaIA. |
| **Automação ESP32** | `templates/automacao-esp32.html` | Simulação interativa de hardware (ESP32, sensores capacitivos, relés, válvulas solenoides e bomba), integrada ao painel e acessível em tela cheia. |

---

## Entrega de Banco de Dados

Integrantes: **Higor Silva Ferreira Soares** e **Miguel Ângelo Conceição de Oliveira**.

Repositório GitHub: **a informar pelos integrantes**.

Aplicação no Render: **publicação e URL ainda não verificadas**.

O documento da professora Evelyn exige CRUD completo, API Flask, documentação no README e envio dos links do GitHub e do Render. A apresentação de Banco de Dados está indicada para **03/12**, com duração de **até 15 minutos**. Essas orientações são específicas dessa disciplina.

Em 28/11/2026, passaram os sete testes de contrato e o teste de integração real no Neon, executados sobre esta cópia organizada. Foram verificadas criação, consulta, edição, exclusão, recuperação em nova sessão, isolamento entre contas, conflito de versão e reversão de cadastro inválido. As contas temporárias foram removidas pelo teste. Isso não comprova o deploy no Render.

### Organização

```text
app.py               Entrada WSGI do servidor
config.py            Configuração do ambiente e da sessão
models.py            Validação e representação dos registros
backend/             Rotas Flask, persistência e contexto da LiaIA
templates/           Páginas HTML do SaaS e da simulação
static/css/          Folhas de estilo
static/js/           JavaScript e catálogos do navegador
static/img/          Imagens
static/dados/        Arquivos JSON e CSV
sql/                 Criação das tabelas e consultas
tests/               Testes de contrato e integração
requirements.txt     Dependências Python
render.yaml          Configuração de publicação
```

### Publicação no Render

Importe este projeto como um Web Service, ou use o Blueprint `render.yaml`. O build instala `requirements.txt` e o servidor é iniciado com `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 90`. Gunicorn é instalado somente em sistemas que não sejam Windows.

Configure `DATABASE_URL` com a conexão Neon, `GROQ_API_KEY`, `GROQ_MODEL`, `SECRET_KEY` persistente e `COOKIE_SECURE=1`. O Blueprint gera a chave de sessão e solicita as credenciais ausentes. O arquivo `.env.example` contém apenas os nomes das variáveis; as credenciais não devem ser enviadas ao GitHub.

Antes do primeiro uso, prepare o banco com `python -m flask --app backend.app init-db` usando a mesma conexão. Esse comando é repetível e preserva os registros. Depois da publicação, confirme `/api/health` e execute o fluxo de cadastro, edição, atualização e exclusão de uma área fictícia no site publicado. O health check só confirma que o processo está acessível e as variáveis estão configuradas; o CRUD confirma a conexão com o banco.

Documentação: [Flask no Render](https://render.com/docs/deploy-flask).

## Como executar

### Publicar no Vercel

O arquivo `app.py` na raiz expõe o Flask para o runtime Python do Vercel. Os HTML ficam em `templates/` e os arquivos públicos em `static/`. O mesmo Flask serve o site, a simulação ESP32 e as rotas `/api`; escolha a **raiz deste projeto** ao importar o repositório em [vercel.com/new](https://vercel.com/new). Não configure uma pasta de saída nem um comando de build.

1. Envie o projeto ao GitHub, sem o `.env` (ele está no `.gitignore`).
2. No Vercel, clique em **Add New → Project**, importe o repositório e deixe **Root Directory** como a raiz do projeto.
3. Em **Environment Variables**, adicione `DATABASE_URL` (conexão do Neon), `SECRET_KEY` (valor aleatório persistente), `GROQ_API_KEY`, `GROQ_MODEL` e `COOKIE_SECURE=1`. Aplique as variáveis aos ambientes que pretende usar, especialmente **Production**.
4. Clique em **Deploy**. Depois, abra a URL `.vercel.app`, teste `/api/health`, cadastre uma área fictícia e converse com a LiaIA.

As tabelas e os catálogos do Neon precisam existir antes do cadastro. Se ainda não foram inicializados, execute localmente `.venv\Scripts\python.exe -m flask --app backend.app init-db` usando a mesma `DATABASE_URL`. Não coloque credenciais no repositório.

---

### 1. Servidor Flask e Assistente LiaIA (Recomendado)

Requer Python 3.10 ou superior. Na pasta do projeto, prepare o ambiente uma única vez:

~~~powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
~~~

Inicie o servidor pelo terminal:

~~~powershell
.venv\Scripts\python.exe backend/app.py
~~~

Abra no navegador: [http://127.0.0.1:8124](http://127.0.0.1:8124). Para encerrar, pressione `Ctrl+C`.

#### Configuração da LiaIA com Groq

O backend em `backend/app.py` expõe:
- `GET /api/health`: informa a disponibilidade do servidor e o provedor ativo.
- `POST /api/chat`: processa mensagens de até 2000 caracteres e o histórico recente, consultando o modelo com a persona técnica em `backend/agroia.txt`.

A **LiaIA** orienta pequenos e médios produtores no uso do AgroÁgua, explica termos e cálculos com unidades e solicita os dados necessários antes de estimar valores. Seu contexto inclui menus, planos, persistência e limites da simulação. Ela recebe as mensagens da conversa e pede ao usuário os valores da lavoura quando precisar deles. O contexto também orienta o retorno ao tema de irrigação diante de perguntas externas.

Para ativar as respostas da IA:

1. Obtenha uma chave de API no [Groq Console](https://console.groq.com/keys).
2. Configure o arquivo `.env` (copie de `.env.example` se necessário):
   ~~~env
   GROQ_API_KEY=sua_chave_groq_aqui
   GROQ_MODEL=qwen/qwen3.8-27b
   ~~~
3. Reinicie o servidor com `python -m backend.app`.

As chaves são configuradas no ambiente local ou nas variáveis do servidor publicado. O arquivo `.env` está no `.gitignore`.

---

### 2. Prévia da interface

Abrir `templates/index.html` diretamente permite visualizar a interface. Para utilizar o banco Neon e a LiaIA, execute o servidor Flask conforme indicado acima.

---

## Funcionalidades do SaaS AgroÁgua

### Visão geral (Painel do produtor)
- **Recomendação diária:** irrigar agora, irrigar hoje ou aguardar, com lâmina (mm), volume (m³), custo estimado, tempo de bomba e janela horária recomendada.
- **Alertas por área:** lista interativa das áreas cadastradas que requerem irrigação imediata.
- **Leituras de sensores de solo:** simulação de umidade em três profundidades (20 cm, 40 cm e 60 cm), nível de bateria, sinal e telemetria.
- **Saúde do solo:** água disponível atual, capacidade de campo, ponto de murcha permanente e déficit hídrico.
- **Métricas consolidadas:** áreas monitoradas, sensores ativos, umidade média e estimativa de água e custos economizados.
- **Balanço hídrico e previsão:** projeção de umidade para 7 dias combinando evapotranspiração da cultura e chuva prevista.

### Calculadora agronômica
Processo guiado em 3 etapas para recomendação precisa:
1. **Dados da lavoura:** seleção entre os 224 municípios do Piauí, nome da área, área (ha), vazão da motobomba, tipo de solo, data de plantio e cultura (17 culturas cadastradas com Kc FAO-56).
2. **Umidade do solo:** leitura manual de sensores ou estimativa baseada no balanço hídrico local.
3. **Recomendação e comparativo de sistemas:** lâmina necessária e tabela comparativa dos quatro métodos:
   - Gotejamento (eficiência típica 90%)
   - Microaspersão (eficiência típica 85%)
   - Aspersão convencional (eficiência típica 70%)
   - Sulco / Inundação (eficiência típica 55%)

### Simulação de Automação ESP32
Disponível em **Operação → Automação ESP32** ou pelo arquivo `templates/automacao-esp32.html`:
- Simulação de reservatório, bomba, filtro de disco, válvula mestre e 3 setores de irrigação.
- Controles interativos de chuva simulada, velocidade do relógio e limites de acionamento.
- Esquema de ligação completo: fonte 12V, conversor buck 5V, microcontrolador ESP32, módulo relé de 4 canais, diodos de proteção e sensores capacitivos.
- Código-fonte conceitual em C++/Arduino e documentação de calibração.

### Planos demonstrativos
- **Plano Gratuito:** até 2 ha, 1 sensor, 1 área, recomendação básica e previsão de 7 dias.
- **Plano Pro:** até 20 ha, 8 sensores, áreas ilimitadas, histórico de consumo e comparativo financeiro.

---

## Bases de dados municipais

A plataforma inclui uma base climática para todos os **224 municípios do Piauí**:

| Arquivo | Descrição |
|---|---|
| `static/dados/municipios_pi.json` | Base estruturada em JSON com totais anuais de chuva, ETo Penman-Monteith (FAO-56), temperatura e meses secos. |
| `static/js/municipios_pi.js` | Mesma base formatada em JavaScript para carregamento local no navegador. |
| `static/dados/municipios_pi.csv` | Exportação tabular para uso em planilhas e análises externas. |
| `static/js/base_dados.js` e `static/dados/base_dados.json` | Parâmetros agronômicos (culturas, solos, sistemas) e estatísticas do Censo Agropecuário do IBGE. |
| `static/dados/indicadores_pi.csv` | Resumo de indicadores rurais e econômicos do Estado do Piauí. |

---

## Arquivos principais do projeto

| Arquivo | Função |
|---|---|
| `templates/index.html` | Interface do SaaS AgroÁgua (painel, calculadora, relatórios e chat LiaIA). |
| `templates/automacao-esp32.html` | Simulação interativa da bancada de automação ESP32. |
| `app.py` | Entrada WSGI para publicação. |
| `config.py` | Configuração do ambiente e da sessão. |
| `models.py` | Validação e representação dos dados. |
| `backend/app.py` | Servidor Flask, páginas HTML e rotas da API (`/api/health` e `/api/chat`). |
| `backend/agroia.txt` | Persona e diretrizes agronômicas do assistente virtual. |

---

## Banco de dados PostgreSQL no Neon

A integração usa Flask e Psycopg 3. O esquema está em `sql/schema.sql` e as consultas para a apresentação estão em `sql/consultas.sql`. O cadastro de agricultor grava a conta e suas plantações em uma transação. A Calculadora cria e atualiza áreas. A tabela da Visão geral oferece o botão **Excluir**, e a barra lateral permite **Atualizar áreas do banco**.

### Configuração

1. Crie um projeto no Neon e copie a connection string da opção **Connect**, incluindo `sslmode=require`.
2. No `.env`, preencha `DATABASE_URL` com essa string. Mantenha `SECRET_KEY` preenchida com um valor aleatório persistente. O `.env` está excluído do Git.
3. Instale as dependências e inicialize as tabelas usando os comandos abaixo.

~~~powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m flask --app backend.app init-db
~~~

O comando é repetível, cria as tabelas e carrega os 224 municípios e as 17 culturas. Depois reinicie o servidor Flask.

As contas públicas de demonstração `admin` e `agricultor`, com senha `2026`, são opcionais e criadas explicitamente pelo comando abaixo. Use essas contas somente com dados fictícios em uma demonstração controlada. A conta admin consegue consultar as fazendas cadastradas.

~~~powershell
.venv\Scripts\python.exe -m flask --app backend.app seed-demo
~~~

Em uma publicação HTTPS, configure `COOKIE_SECURE=1`. Cada conta cadastrada recebe acesso às suas áreas por uma sessão validada no servidor. As senhas são armazenadas como hashes produzidos pelo Werkzeug.

### Modelo lógico

~~~mermaid
erDiagram
    MUNICIPIO ||--o{ USUARIO : localiza
    MUNICIPIO ||--o{ AREA : localiza
    CULTURA ||--o{ AREA : classifica
    USUARIO ||--o{ AREA : possui
    MUNICIPIO {
        integer codigo_ibge PK
        text nome
    }
    CULTURA {
        text codigo PK
        text nome
    }
    USUARIO {
        bigint id PK
        varchar username UK
        text password_hash
        varchar nome
        varchar fazenda
        integer municipio_id FK
        varchar comunidade
        text tratamento
        text papel
        timestamptz criado_em
    }
    AREA {
        bigint id PK
        bigint usuario_id FK
        varchar client_key "unico por usuario"
        varchar nome
        integer municipio_id FK
        text cultura_id FK
        float hectares
        float vazao_m3h
        text solo
        text sistema
        text fase
        date plantio
        date ultima_irrigacao
        integer sensores
        integer versao
        timestamptz criado_em
        timestamptz atualizado_em
    }
~~~

Municípios e culturas formam os catálogos referenciados pelas áreas. `usuario_id` define o proprietário. `client_key`, única por proprietário, torna repetível uma criação ou importação sem duplicar registros. `versao` impede sobrescrita e exclusão a partir de uma versão antiga. As datas usam DATE, os instantes de criação e atualização usam TIMESTAMPTZ e as medidas permitem valores fracionários. O DDL contém as restrições de preenchimento, domínios de solo, sistema e fase e limites numéricos.

### Rotas e persistência

| Método | Rota | Função |
|---|---|---|
| POST | `/api/auth/register` | Criar agricultor e suas plantações |
| POST | `/api/auth/login` | Autenticar no banco |
| GET | `/api/auth/me` | Recuperar o perfil da sessão |
| POST | `/api/auth/logout` | Encerrar a sessão |
| GET | `/api/areas` | Listar as áreas da conta |
| GET | `/api/areas/<id>` | Consultar uma área da conta |
| POST | `/api/areas` | Criar uma área |
| PUT | `/api/areas/<id>` | Editar uma área usando sua versão atual |
| DELETE | `/api/areas/<id>` | Excluir uma área usando sua versão atual |
| POST | `/api/areas/import` | Importar áreas locais em uma transação |
| GET | `/api/farms` | Consultar as fazendas, restrito à conta administradora |

As escritas utilizam JSON e o cabeçalho `X-Agroagua-Request: 1`. As rotas de áreas exigem a sessão do proprietário. A API usa parâmetros SQL, valida números e datas e retorna mensagens de erro sem revelar a conexão.

Na primeira entrada com o banco ativo, o aplicativo preserva uma cópia local com sufixo `::backup-pre-neon` e importa as áreas anteriores. Contas locais podem migrar ao entrar com suas credenciais. Usuários já cadastrados no banco são autenticados pelo servidor. Leituras simuladas, planos demonstrativos, preferências e histórico detalhado de irrigações continuam armazenados no navegador. O cadastro da área e a data da última irrigação são persistidos no PostgreSQL.

Sem `DATABASE_URL`, o aplicativo mantém o modo local. Quando a conexão está configurada, uma falha do banco é mostrada ao usuário e o formulário conserva os dados para nova tentativa. O site só confirma a gravação após a resposta da API.

### Verificação para a AV3

Após conectar o Neon, cadastre um agricultor com uma plantação pelo formulário e execute `sql/consultas.sql` no SQL Editor. Confirme nome, ID, município, cultura e hectares. Edite a área pela Calculadora, salve e consulte novamente. Recarregue o site para confirmar a recuperação. Exclua uma área fictícia pela Visão geral e confira sua remoção. Registre essas telas para o relatório.

~~~powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
~~~

Os testes de contrato verificam validação, autorização, conflitos de versão e mensagens de falha com uma conexão simulada. O teste de integração real fica desativado por padrão. Para executá-lo explicitamente no banco configurado, use:

~~~powershell
$env:AGRO_TEST_NEON = '1'
.venv\Scripts\python.exe -m unittest discover -s tests -p test_neon_integration.py -v
Remove-Item Env:AGRO_TEST_NEON
~~~

Esse teste cria contas fictícias temporárias, confere a gravação com consultas SQL e remove apenas os registros que criou. Em 24/11/2026, o fluxo real de cadastro, edição, recuperação e exclusão foi verificado no Neon e também pelo formulário no navegador. Foram verificados o isolamento entre contas, a reversão de cadastro inválido e o tratamento de versões antigas. A LiaIA respondeu à apresentação, ao cálculo de 480,3 m³ a 30 m³/h e à pergunta fora do contexto.

Referências técnicas: [Psycopg 3](https://www.psycopg.org/psycopg3/docs/basic/usage.html) e [conexão PostgreSQL no Neon](https://neon.com/docs/connect/connect-from-any-app).

## Aviso de uso

As recomendações e dados fornecidos pela plataforma são estimativas para demonstração e apoio à tomada de decisão. Elas não substituem a assistência técnica agronômica presencial nem a realização de projeto executivo de irrigação.
