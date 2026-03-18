# AmbTech — Monitoramento Ambiental Industrial
**Flask · ThingSpeak · MySQL · Docker**

---

## 📁 Estrutura do Projeto

```
projeto_monitoramento/
├── app/
│   ├── app.py              ← Rotas Flask (envio, leitura, dashboard)
│   ├── banco.py            ← Conexão e operações MySQL
│   ├── templates/
│   │   └── index.html      ← Dashboard HTML
│   ├── static/
│   │   └── css/
│   │       └── style.css   ← Estilo industrial dark theme
│   └── requirements.txt    ← Dependências Python
├── db/
│   └── init.sql            ← Script de criação do banco
├── Dockerfile              ← Imagem da aplicação
├── docker-compose.yml      ← Orquestração dos serviços
├── .env                    ← Variáveis de ambiente (credenciais)
└── README.md               ← Este arquivo
```

---

## ⚙️ Pré-requisitos

| Ferramenta | Versão mínima | Download |
|---|---|---|
| Docker Desktop | 24+ | https://www.docker.com/products/docker-desktop |
| Docker Compose | v2 (incluso no Desktop) | — |

> **Obs:** No Windows, abra o Docker Desktop antes de executar os comandos.

---

## 🚀 Como rodar o projeto

### Passo 1 — Abra o terminal na pasta do projeto

```bash
cd projeto_monitoramento
```

### Passo 2 — Suba os contêineres

```bash
docker compose up --build
```

> Na **primeira execução**, o Docker vai baixar as imagens (MySQL ~500 MB, Python ~200 MB).  
> Aguarde até ver a mensagem `Running on http://0.0.0.0:5000`.

### Passo 3 — Acesse o dashboard

Abra o navegador em: **http://localhost:5000**

---

## 🧪 Como testar

### Teste 1 — Enviar dados simulados
1. Clique no botão **"⚡ Enviar nova leitura"**
2. Uma mensagem de sucesso aparecerá no topo
3. Acesse https://thingspeak.com/channels/3304192 e confirme o novo ponto no gráfico

### Teste 2 — Ver dados na tabela
1. Clique em **"↺ Atualizar dashboard"** (ou recarregue a página)
2. A tabela da esquerda mostra os dados lidos do ThingSpeak
3. A tabela da direita mostra o que foi salvo no MySQL

### Teste 3 — Verificar o banco MySQL
Abra outro terminal enquanto os contêineres estão rodando:

```bash
docker exec -it ambtech_db mysql -u ambtech -pambtech123 monitoramento
```

Dentro do MySQL:
```sql
SELECT * FROM leituras ORDER BY data_hora DESC LIMIT 10;
```

---

## 🔧 Credenciais configuradas (`.env`)

| Variável | Valor |
|---|---|
| CHANNEL_ID | 3304192 |
| WRITE_API_KEY | 6RC51RCA16OT60GS |
| READ_API_KEY | DUP591K2V2SOBHU7 |
| MYSQL_HOST | db |
| MYSQL_USER | ambtech |
| MYSQL_PASSWORD | ambtech123 |
| MYSQL_DATABASE | monitoramento |

---

## 🛑 Como parar os contêineres

```bash
# Para e mantém os dados:
docker compose down

# Para e APAGA tudo (incluindo o banco):
docker compose down -v
```

---

## 🔄 Fluxo da aplicação

```
Usuário acessa /
    └─▶ app.py lê os últimos 20 registros do ThingSpeak
           └─▶ Salva novos registros no MySQL (sem duplicar)
                  └─▶ Busca histórico do MySQL
                         └─▶ Renderiza index.html com ambas as tabelas

Usuário clica "Enviar nova leitura"
    └─▶ app.py gera temp e umidade aleatórios
           └─▶ Envia para ThingSpeak via HTTP GET
                  └─▶ Redireciona para / com mensagem de feedback
```

---

## 📦 Tecnologias utilizadas

- **Flask** — framework web Python
- **ThingSpeak API** — plataforma IoT em nuvem para envio/leitura de dados
- **MySQL 8** — banco de dados relacional para histórico local
- **Docker + Docker Compose** — conteinerização e orquestração
- **python-dotenv** — gerenciamento de variáveis de ambiente
- **requests** — requisições HTTP para a API do ThingSpeak
- **mysql-connector-python** — driver MySQL para Python

---

## ❓ Problemas comuns

| Problema | Solução |
|---|---|
| `Connection refused` no banco | Aguarde o healthcheck do MySQL (até 60 s na 1ª vez) |
| Tabela vazia no ThingSpeak | Clique em "Enviar nova leitura" pelo menos uma vez |
| Porta 5000 em uso | Mude `5000:5000` para `5001:5000` no `docker-compose.yml` |
| Porta 3306 em uso | Mude `3306:3306` para `3307:3306` no `docker-compose.yml` |
