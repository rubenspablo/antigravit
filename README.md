# FinDash - Dashboard Financeiro com FastAPI, Cloudflare D1 e Redis

Este projeto é uma aplicação web completa para monitoramento de preços de ativos (Ações, FX e Cripto), utilizando FastAPI no backend, Redis para rate limiting e Cloudflare D1 como banco de dados SQL.

## 🚀 Funcionalidades

- **Autenticação Segura**: Registro e login com hash de senha (BCrypt) e sessões via JWT em HttpOnly Cookies.
- **Segurança (Rate Limit)**: Bloqueio temporário de tentativas de login abusivas usando Redis (5 tentativas em 15 minutos).
- **Painel Administrativo**: Interface para aprovação de novos usuários.
- **Dashboard Financeiro**: Visualização de preços históricos normalizados (Base 100) com Chart.js.
- **Persistência Inteligente**: Dados da Financial Modeling Prep (FMP) persistidos no Cloudflare D1, atualizados no máximo 1 vez por dia por símbolo.

## 🛠️ Tecnologias Utilizadas

- **Backend**: Python 3.11, FastAPI, Uvicorn.
- **Banco de Dados**: Cloudflare D1 (via REST API).
- **Cache/Rate Limit**: Redis.
- **Frontend**: HTML5, CSS3 (Vanilla), JavaScript, Jinja2, Chart.js.
- **DevOps**: Docker, Docker Compose.

## 📋 Pré-requisitos

- Docker e Docker Compose instalados.
- Conta na Cloudflare com um banco D1 criado.
- Chave de API da Financial Modeling Prep (FMP).

## ⚙️ Configuração

1. Clone o repositório.
2. Copie o arquivo `.env.example` para `.env`:
   ```bash
   cp .env.example .env
   ```
3. Preencha as variáveis no `.env`:
   - `CF_ACCOUNT_ID`: Seu Account ID da Cloudflare.
   - `CF_D1_DB_ID`: O ID do seu banco D1.
   - `CF_D1_TOKEN`: Token de API com permissão de edição no D1.
   - `FMP_API_KEY`: Sua chave da FMP.
   - `SECRET_KEY`: Uma string aleatória para assinar tokens JWT.

## 🏃 Como Rodar

### Com Docker (Recomendado)

```bash
docker-compose up --build
```
A aplicação estará disponível em `http://localhost:8000`.

### Localmente (Para desenvolvimento)

1. Crie um ambiente virtual:
   ```bash
   python -m venv venv
   source venv/bin/activate  # ou venv\Scripts\activate no Windows
   ```
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Execute o Redis localmente (ou via Docker).
4. Inicie a aplicação:
   ```bash
   python app/main.py
   # OU
   uvicorn app.main:app --reload
   ```

## 👤 Acesso Inicial

A aplicação cria automaticamente um administrador padrão na primeira execução:
- **Email**: `admin@admin.com` (ou definido no `.env`)
- **Senha**: `admin123` (ou definido no `.env`)

---

**Desenvolvido como projeto demonstrativo de integração FastAPI + Cloudflare D1.**
