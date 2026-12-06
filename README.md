# QR da Sala

Sistema web institucional para registrar problemas encontrados em salas e ambientes, acompanhar chamados e organizar agendamentos.

Os usuários acessam o formulário de uma sala por meio de um QR Code e informam o problema em poucos segundos. Uma área administrativa permite cadastrar salas, consultar chamados, alterar o andamento das ocorrências e verificar conflitos de agendamento.

**Versão atual:** MVP 0.2.0  
**Backend:** FastAPI + SQLAlchemy  
**Banco padrão:** SQLite  
**Frontend:** HTML, CSS e JavaScript  
**Documentação da API:** Swagger/OpenAPI

---

## Sumário

- [O que o sistema faz](#o-que-o-sistema-faz)
- [Arquitetura](#arquitetura)
- [Estrutura de pastas](#estrutura-de-pastas)
- [Pré-requisitos](#pré-requisitos)
- [Como iniciar o projeto](#como-iniciar-o-projeto)
- [Acessos locais](#acessos-locais)
- [Como usar o sistema](#como-usar-o-sistema)
- [API](#api)
- [Banco de dados](#banco-de-dados)
- [Testes](#testes)
- [Configuração PostgreSQL](#configuração-postgresql)
- [Infraestrutura](#infraestrutura)
- [Status do projeto](#status-do-projeto)
- [Possíveis melhorias](#possíveis-melhorias)

---

## O que o sistema faz

### Registro de problemas

- Identifica uma sala a partir do parâmetro `?sala=<id>` da URL.
- Busca os dados da sala na API.
- Permite selecionar uma categoria: projetor, internet, iluminação, ar-condicionado, tomada, limpeza ou outro.
- Aceita uma descrição opcional.
- Cria um chamado com status inicial `aberto`.
- Encaminha o chamado automaticamente para uma área responsável:
  - limpeza;
  - informática/TI;
  - manutenção;
  - suporte geral.

### Gestão de chamados

- Exibe indicadores de chamados totais, abertos, em atendimento e resolvidos.
- Lista chamados com sala, categoria, descrição, responsável, data e status.
- Permite alterar o ciclo do chamado:
  - `aberto` → `em_atendimento`;
  - `em_atendimento` → `resolvido`.
- Permite atualizar a lista manualmente.

### Cadastro e consulta de salas

- Cadastra nome, bloco, descrição, código do QR, tipo, capacidade e status.
- Lista os ambientes cadastrados.
- Suporta os tipos laboratório, sala de aula, auditório e laboratório de redes.
- Consulta uma sala pelo ID.
- Permite verificar se uma sala está disponível em um intervalo de datas e horários.

### Agendamento de salas

- Cria agendamentos informando sala, título, descrição, início e fim.
- Impede que o horário final seja anterior ou igual ao inicial.
- Impede a criação de agendamentos conflitantes.
- Lista os agendamentos em ordem cronológica.
- Permite filtrar os agendamentos por sala.

### QR Codes

- Gera uma imagem PNG com um QR Code associado ao ID da sala.
- Disponibiliza uma página administrativa para informar o ID e o nome da sala.
- Permite baixar o QR Code diretamente pelo navegador.

---

## Arquitetura

```text
Usuário no navegador
        |
        | Escaneia QR Code ou abre página administrativa
        v
+---------------------------+
| Frontend estático         |
| HTML + CSS + JavaScript   |
| Porta 5500                |
+------------+--------------+
             |
             | HTTP JSON
             v
+---------------------------+
| API FastAPI               |
| Porta 8000                |
| Swagger em /docs          |
+------------+--------------+
             |
             | SQLAlchemy
             v
+---------------------------+
| Banco SQLite ou PostgreSQL|
+---------------------------+
```

O frontend consulta a API em `http://127.0.0.1:8000`. Por isso, backend e servidor estático precisam estar ativos ao mesmo tempo durante o uso local.

---

## Estrutura de pastas

```text
proj-qrcode/
|
|-- backend/
|   |-- app/
|   |   |-- database/
|   |   |   |-- connection.py       # conexão, sessão e migração SQLite
|   |   |
|   |   |-- models/
|   |   |   |-- sala.py             # entidade Sala
|   |   |   |-- chamado.py          # entidade Chamado
|   |   |   `-- agendamento.py      # entidade AgendamentoSala
|   |   |
|   |   |-- routes/
|   |   |   |-- salas.py            # endpoints de salas e disponibilidade
|   |   |   |-- chamados.py         # criação e ciclo de chamados
|   |   |   |-- agendamentos.py     # criação e consulta de agendamentos
|   |   |   `-- qrcodes.py          # geração de imagem PNG
|   |   |
|   |   |-- schemas/
|   |   |   |-- sala.py
|   |   |   |-- chamado.py
|   |   |   `-- agendamento.py
|   |   |
|   |   `-- main.py                 # inicialização do FastAPI e dos routers
|   |
|   |-- tests/
|   |   |-- test_chamados.py
|   |   `-- test_business_rules.py
|   |
|   |-- .env.example
|   |-- requirements.txt
|   `-- qr_sala.db                  # banco SQLite padrão
|
|-- frontend/
|   |-- index.html                  # formulário principal acessado pelo QR
|   |-- sala.html                   # página alternativa de registro
|   |-- dashboard.html              # painel operacional de chamados
|   |-- gestao.html                 # cadastro de salas e agendamentos
|   |-- gerar_qrcode.html           # interface de geração de QR Codes
|   |-- css/style.css
|   |-- js/
|   |   |-- sala.js
|   |   |-- dashboard.js
|   |   |-- gestao.js
|   |   `-- gerar_qrcode.js
|   `-- print1.png, print2.png, print3.png
|
|-- docs/
|   `-- arquitetura.md
|
|-- infrastructure/
|   `-- terraform/                   # estrutura reservada para infraestrutura
|
|-- venv/
|-- .gitignore
|-- LICENSE
`-- README.md
```

### Principais arquivos do backend

- `app/main.py`: cria a aplicação, configura CORS, cria as tabelas e registra os endpoints.
- `app/database/connection.py`: lê `DATABASE_URL`, cria o engine SQLAlchemy e fornece sessões.
- `app/models/`: representa as tabelas persistidas.
- `app/schemas/`: valida e define os dados enviados e recebidos pela API.
- `app/routes/`: concentra as regras de negócio e os endpoints HTTP.
- `tests/`: valida regras de salas, agendamentos e atribuição de responsáveis.

### Principais arquivos do frontend

- `index.html` e `sala.js`: registro do problema pela URL do QR Code.
- `dashboard.html` e `dashboard.js`: indicadores e atualização dos chamados.
- `gestao.html` e `gestao.js`: cadastro de salas e agendamentos.
- `gerar_qrcode.html` e `gerar_qrcode.js`: geração e download do QR Code no navegador.
- `css/style.css`: estilos visuais compartilhados.

---

## Pré-requisitos

- Windows 10/11 ou outro sistema com PowerShell ou terminal.
- Python 3.10 ou superior.
- Navegador moderno.
- Git opcional para clonagem.
- PostgreSQL opcional para o modo com banco externo.

O projeto já pode possuir uma pasta `venv/` no ambiente local. Ainda assim, recomenda-se criar uma nova `venv` em instalações novas.

---

## Como iniciar o projeto

### 1. Clonar ou acessar o projeto

```powershell
git clone https://github.com/AmandaCampoos/proj-qrcode.git
cd proj-qrcode
```

Caso o projeto já esteja disponível localmente, abra o diretório no terminal:

```powershell
cd C:\Users\amand\proj-qrcode
```

### 2. Criar o ambiente virtual

```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```

Se a política do PowerShell impedir a ativação:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 3. Instalar as dependências do backend

```powershell
python -m pip install --upgrade pip
python -m pip install -r backend\requirements.txt
```

### 4. Configurar o banco

Para iniciar rapidamente, não é necessário criar um arquivo `.env`. Quando `DATABASE_URL` não estiver definida, o sistema utiliza SQLite em `backend/qr_sala.db`.

Os arquivos de configuração podem ser preparados com:

```powershell
Copy-Item backend\.env.example backend\.env
```

Se quiser continuar usando SQLite, mantenha `DATABASE_URL` vazio ou não crie o arquivo `.env`.

### 5. Iniciar o backend

Em um terminal, entre na pasta do backend e execute o Uvicorn:

```powershell
cd backend
..\venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Na primeira execução, o backend cria as tabelas automaticamente. A migração atual do SQLite também adiciona colunas novas usadas por salas e chamados em bancos antigos.

### 6. Iniciar o frontend

Em um segundo terminal, na raiz do projeto:

```powershell
cd C:\Users\amand\proj-qrcode
python -m http.server 5500
```

Mantenha os dois servidores ativos:

- backend em `http://127.0.0.1:8000`;
- frontend em `http://127.0.0.1:5500`.

---

## Acessos locais

| Página | Endereço |
|---|---|
| Identificação da API | `http://127.0.0.1:8000/` |
| Health check | `http://127.0.0.1:8000/health` |
| Swagger interativo | `http://127.0.0.1:8000/docs` |
| Formulário de problema | `http://127.0.0.1:5500/frontend/index.html?sala=1` |
| Dashboard de chamados | `http://127.0.0.1:5500/frontend/dashboard.html` |
| Gestão de salas e agenda | `http://127.0.0.1:5500/frontend/gestao.html` |
| Gerador de QR Codes | `http://127.0.0.1:5500/frontend/gerar_qrcode.html` |

---

## Como usar o sistema

### Cadastrar uma sala

1. Acesse **Gestão de salas**.
2. Preencha nome, bloco, tipo, capacidade, descrição e código do QR.
3. Clique em **Cadastrar sala**.
4. Copie o ID da sala retornado pelo sistema ou exibido pela API.

### Gerar o QR Code

1. Acesse a página **Gerar QR Codes**.
2. Informe o ID e o nome da sala.
3. Clique em **Gerar QR Code**.
4. Baixe a imagem em PNG.
5. Use o QR em um local visível na sala.

Ao escanear o QR, o usuário é levado para:

```text
http://127.0.0.1:5500/frontend/index.html?sala=<ID_DA_SALA>
```

### Registrar um problema

1. Escaneie o QR ou abra a URL da sala.
2. Confirme o nome e a localização exibidos.
3. Selecione uma categoria.
4. Informe uma descrição opcional.
5. Clique em **Registrar problema**.

O chamado é criado com status `aberto` e aparece no dashboard.

### Atender um chamado

1. Abra o dashboard.
2. Consulte os indicadores e a lista de chamados.
3. Em um chamado aberto, clique em **Assumir chamado**.
4. Após finalizar o atendimento, clique em **Marcar como resolvido**.

### Agendar uma sala

1. Acesse **Gestão de salas**.
2. Selecione a sala.
3. Informe título, início, fim e descrição.
4. Clique em **Verificar e agendar**.
5. Se existir conflito, a API informa que o horário já está ocupado.

---

## API

### Identificação

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/` | Informa que a API está ativa |
| `GET` | `/health` | Health check |

### Salas

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/salas/` | Cadastra uma sala |
| `GET` | `/salas/` | Lista todas as salas |
| `GET` | `/salas/{sala_id}` | Busca uma sala |
| `GET` | `/salas/{sala_id}/disponibilidade?inicio=<data>&fim=<data>` | Verifica disponibilidade |

Exemplo de criação de sala:

```json
{
  "nome": "Sala 204",
  "bloco": "Bloco B",
  "descricao": "Laboratório de informática",
  "qr_code": "sala-204",
  "tipo": "laboratorio",
  "capacidade": 30,
  "status": "disponivel"
}
```

### Chamados

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/chamados/` | Cria um chamado |
| `GET` | `/chamados/` | Lista chamados em ordem decrescente |
| `GET` | `/chamados/{chamado_id}` | Busca um chamado |
| `PATCH` | `/chamados/{chamado_id}/status` | Atualiza o status |

Exemplo de criação de chamado:

```json
{
  "sala_id": 1,
  "categoria": "projetor",
  "descricao": "O projetor não está ligando"
}
```

Status válidos:

```text
aberto
em_atendimento
resolvido
```

Exemplo de atualização:

```json
{
  "status": "em_atendimento"
}
```

### Agendamentos

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/agendamentos/` | Cria um agendamento |
| `GET` | `/agendamentos/` | Lista todos os agendamentos |
| `GET` | `/agendamentos/sala/{sala_id}` | Lista agendamentos de uma sala |

Exemplo:

```json
{
  "sala_id": 1,
  "titulo": "Aula de Redes",
  "descricao": "Aula prática",
  "inicio": "2026-12-06T13:00:00",
  "fim": "2026-12-06T15:00:00"
}
```

### QR Codes

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/qrcodes/sala/{sala_id}` | Gera uma imagem PNG |

---

## Banco de dados

### Modelo Sala

- `id`
- `nome`
- `bloco`
- `descricao`
- `qr_code`
- `tipo`
- `capacidade`
- `status`

### Modelo Chamado

- `id`
- `sala_id`
- `categoria`
- `responsavel`
- `descricao`
- `status`
- `created_at`
- `updated_at`

### Modelo AgendamentoSala

- `id`
- `sala_id`
- `titulo`
- `descricao`
- `inicio`
- `fim`
- `status`
- `created_at`
- `updated_at`

O valor padrão usa SQLite. Os bancos de teste possuem nomes temporários e são criados durante os testes.

---

## Testes

Os testes atuais cobrem:

- cadastro de sala e criação de agendamento;
- detecção de conflito entre intervalos;
- atribuição automática do responsável pelo chamado;
- mudanças de status de chamados.

Execute a suíte a partir da raiz do projeto:

```powershell
cd backend
..\venv\Scripts\python.exe -m pytest -v
```

Ou, com o ambiente ativo:

```powershell
cd backend
python -m pytest -v
```

---

## Configuração PostgreSQL

Crie um banco e configure `backend/.env`:

```env
DATABASE_URL=postgresql://usuario:senha@localhost:5432/qr_sala
```

Exemplo para uma instalação local padrão:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/qr_sala
```

O projeto inclui `psycopg2-binary` no arquivo de requisitos. Reinicie o backend após alterar o banco.

---

## Infraestrutura

A pasta `infrastructure/terraform/` existe como base para implementação futura com infraestrutura como código. Os arquivos Terraform atuais estão vazios e não executam recursos da nuvem.

Para utilizar AWS ou outra provedora, serão necessários:

- arquivos Terraform implementados;
- credenciais configuradas;
- banco PostgreSQL gerenciado;
- hospedagem do frontend;
- hospedagem do backend;
- URL pública configurada no frontend e no gerador de QR Codes.

---

## Status do projeto

Implementado:

- cadastro de salas;
- consulta de salas e disponibilidade;
- registro de chamados;
- atribuição automática de responsáveis;
- atualização de status;
- dashboard de chamados;
- agendamento de salas;
- detecção de conflitos;
- geração de QR Codes;
- API documentada;
- testes automatizados;
- suporte a SQLite e PostgreSQL.

Ainda não implementado:

- autenticação e níveis de acesso;
- notificações por e-mail, WhatsApp ou push;
- upload de imagens;
- histórico detalhado de atendimentos;
- métricas avançadas e relatórios;
- infraestrutura Terraform concluída;
- deploy automatizado.

---

## Possíveis melhorias

- autenticação para responsáveis e administradores;
- controle de permissões por área;
- notificações de novos chamados;
- anexos de fotos;
- prioridade e prazo de atendimento;
- dashboard com gráficos;
- histórico por sala e por categoria;
- busca e filtros avançados;
- geração automática de QR Codes após cadastrar uma sala;
- integração com serviços institucionais;
- monitoramento e logs;
- deploy em ambiente produtivo;
- infraestrutura como código completa.

---

## Autor

Amanda Campos Ximenes — Desenvolvedora Júnior.

Projeto em desenvolvimento sob licença MIT.
