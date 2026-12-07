# G10 Favelas — Gestão e Rastreabilidade de Demandas (MVP)

Aplicação web responsiva (*mobile-first* / PWA) desenvolvida para coordenadores de projetos e analistas de atendimento comunitário do **G10 Favelas (Paraisópolis, São Paulo)**, alinhada ao **ODS 8 (Meta 8.3)** da ONU.

O sistema substitui planilhas isoladas e anotações informais por uma base relacional única que centraliza o cadastro de microempreendedores locais, garante unicidade por WhatsApp/CPF-CNPJ, rastreia demandas de apoio (`Capacitação`, `Microcrédito`, `Mentoria` e `Regularização`) com linha do tempo imutável e calcula indicadores operacionais em tempo real.

---

## Arquitetura e Estrutura de Pastas

Arquitetura **Cliente-Servidor com Back-end Monolítico em Camadas** (Apresentação, Controle, Serviços e Persistência):

```text
g10-favelas-demandas-mvp/
├── backend/
│   ├── app/
│   │   ├── api/            # Camada de Controle (rotas REST FastAPI, auth/RBAC)
│   │   ├── core/           # Configurações, Bcrypt, PyJWT, rate limit, handlers e headers
│   │   ├── db/             # Sessão SQLAlchemy, Base declarativa e seed.py idempotente
│   │   ├── models/         # Entidades ORM (Usuario, Empreendedor, Demanda, HistoricoStatus)
│   │   ├── repositories/   # Camada de Persistência (consultas parametrizadas e agregações)
│   │   ├── schemas/        # Camada de Validação (Pydantic v2 + anti-XSS)
│   │   ├── services/       # Camada de Serviços (regras de negócio, SLA e histórico imutável)
│   │   └── main.py         # Inicialização FastAPI, CORS restrito, GZip e middlewares
│   ├── alembic/            # Migrações versionadas do banco de dados
│   ├── alembic.ini
│   ├── tests/              # Testes automatizados com Pytest + HTTPX TestClient
│   └── requirements.txt
├── frontend/
│   ├── public/             # Ícones PWA
│   ├── src/
│   │   ├── components/     # Componentes acessíveis WCAG AA (StatusBadge, AlertBanner, Header...)
│   │   ├── contexts/       # AuthContext (JWT, sessão e logout)
│   │   ├── pages/          # LoginPage, DashboardPage, NovaDemandaPage, PerfilResultadosPage
│   │   ├── services/       # Cliente HTTP + retenção offline de formulário (localStorage)
│   │   ├── utils/          # Máscaras e formatadores pt-BR
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js      # Configurado com vite-plugin-pwa
├── .env.example
├── .gitignore
└── README.md
```

---

## Pilha Tecnológica

- **Back-end:** Python 3.12, FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2.0+, Alembic, PyJWT, Passlib (`bcrypt` 12 rodadas), `psycopg[binary]`, Pytest, HTTPX.
- **Banco de Dados:** PostgreSQL 16 (compatível com Supabase via `DATABASE_URL`) com fallback automático para SQLite local (`sqlite:///./g10_favelas.db`) quando `DATABASE_URL` não estiver definida.
- **Front-end:** React 18, Vite 5, Tailwind CSS 3.4, `lucide-react` e `vite-plugin-pwa`.

---

## Execução Local

### 1. Variáveis de Ambiente

Copie `.env.example` para `.env` na raiz do projeto (ou dentro de `backend/`):

```bash
cp .env.example .env
```

> Em desenvolvimento local, deixe `DATABASE_URL=` vazio para utilizar automaticamente o banco SQLite local (`g10_favelas.db`).

### 2. Back-end (FastAPI + Alembic + Seed)

No Windows PowerShell:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Aplicar migrações no banco de dados
alembic upgrade head

# Popular dados iniciais (idempotente)
python -m app.db.seed

# Iniciar servidor de desenvolvimento
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

No Linux/macOS:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Front-end (React + Vite PWA)

Em outro terminal:

```bash
cd frontend
npm install
npm run dev
```

Acesse `http://localhost:5173`.

---

## Credenciais de Acesso (Seed Inicial)

| Nome | E-mail | Senha | Perfil |
| --- | --- | --- | --- |
| Carla Mendes | `carla@g10favelas.org` | `G10Senha2026` | Analista |
| Lucas Lima | `lucas@g10favelas.org` | `G10Admin2026` | Coordenador |

---

## Testes Automatizados (Pytest)

Os testes cobrem autenticação JWT, RBAC (`analista` vs `coordenador`), rate limit após 5 falhas (`429`), hash Bcrypt no banco, unicidade e bloqueio de duplicidade (`409`) com e sem máscara, transições de status com histórico imutável e `concluido_em`, cálculo matemático de indicadores (`RF05`), proteção contra XSS (`<script>`) e resistência a SQL Injection:

```bash
cd backend
pytest -v
```

---

## Principais Endpoints da API REST

| Método | Rota | Descrição | Acesso |
| --- | --- | --- | --- |
| `POST` | `/auth/login` | Login com e-mail/senha (JWT 60 min + rate limit 5 falhas) | Público |
| `GET` | `/auth/me` | Dados do usuário autenticado | Autenticado |
| `GET` | `/usuarios` | Lista usuários paginados | Coordenador |
| `POST` | `/usuarios` | Cria usuário (Bcrypt 12 rodadas) | Coordenador |
| `PATCH` | `/usuarios/{id}/ativo` | Ativa/desativa logicamente um usuário | Coordenador |
| `POST` | `/empreendedores` | Cadastra empreendedor único (`409` se duplicado) | Autenticado |
| `GET` | `/empreendedores?q=` | Busca por nome ou WhatsApp (ignora formatação) | Autenticado |
| `GET` | `/empreendedores/{id}` | Perfil consolidado, demandas e linha do tempo ordenada | Autenticado |
| `POST` | `/demandas` | Registra demanda para empreendedor existente | Autenticado |
| `POST` | `/demandas/completa` | Cadastro atômico de empreendedor + demanda | Autenticado |
| `GET` | `/demandas` | Listagem paginada com filtros (`status`, `categoria`, `q`) | Autenticado |
| `PATCH` | `/demandas/{id}/status` | Atualiza status e grava evento imutável em `historico_status` | Autenticado |
| `GET` | `/indicadores?mes=YYYY-MM` | Contagem por status/categoria, taxa de conclusão e triagem média | Autenticado |
| `GET` | `/health` | Verificação de saúde da API | Público |

---

## Guia de Deploy em Produção (Supabase + Render + Vercel)

### 1. Banco de Dados no Supabase (PostgreSQL 16)
1. Crie um projeto no **Supabase**.
2. Em **Project Settings → Database → Connection string**, copie a URI do PostgreSQL e ajuste o driver para `postgresql+psycopg://`:
   ```text
   postgresql+psycopg://postgres:[SUA_SENHA]@db.[SEU_PROJETO].supabase.co:5432/postgres?sslmode=require
   ```

### 2. Back-end no Render
1. Crie um **Web Service** apontando para o diretório `backend/` do repositório.
2. **Build Command:** `pip install -r requirements.txt`
3. **Pre-Deploy Command (Release):** `alembic upgrade head`
4. **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. **Variáveis de Ambiente no Render:**
   - `APP_ENV=production`
   - `DATABASE_URL=<URL do Supabase com postgresql+psycopg://>`
   - `JWT_SECRET_KEY=<segredo criptográfico forte>`
   - `ACCESS_TOKEN_EXPIRE_MINUTES=60`
   - `CORS_ORIGINS=https://seu-app.vercel.app`
6. Opcionalmente, execute `python -m app.db.seed` uma única vez via Shell do Render para criar os usuários iniciais.

### 3. Front-end PWA na Vercel
1. Importe o repositório na **Vercel** configurando **Root Directory** como `frontend`.
2. **Framework Preset:** `Vite` | **Build Command:** `npm run build` | **Output Directory:** `dist`.
3. **Variável de Ambiente:**
   - `VITE_API_URL=https://sua-api.onrender.com`
4. Adicione um arquivo `vercel.json` em `frontend/` caso queira garantir fallback de rotas SPA:
   ```json
   {
     "rewrites": [{ "source": "/(.*)", "destination": "/index.html" }]
   }
   ```
