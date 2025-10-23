# README.md

## AI Language Tutor (Telegram)

A portfolio-grade AI tutor that runs inside Telegram to teach languages (initially **Spanish** and **Russian**) using **adaptive lessons**, **short‑term memory** (per session), and **long‑term memory** (learner profile + interaction history in a vector store). The system plans lessons, conducts interactive exercises, evaluates performance, and updates the learner model after each session.

---

## Why this project

* **Personal need**: creator is learning Spanish & Russian and wants an always‑available 1:1 tutor in chat form.
* **Pedagogical grounding**: spaced repetition, retrieval practice, comprehensible input, error‑aware feedback, and micro‑goals.
* **Agentic design**: the tutor autonomously chooses the best activity type (drill, dialog, listening/reading comprehension, translation, vocab/grammar spotlight) based on learner performance.

---

## Core capabilities

1. **User model & adaptation**

   * Tracks L1 (native), target language, CEFR level (A1–C2), goals, error patterns, vocab/grammar mastery, pace, and preferences.
   * Lesson planner chooses activity types and difficulty to maintain ~70–85% success rate.
2. **Multi‑memory**

   * **Short‑term**: in‑session working context.
   * **Long‑term**: vector DB with embeddings; structured profile in relational/JSON store.
   * **Knowledge base**: curated didactic snippets, prompts, rubrics.
3. **Lesson lifecycle**

   * (a) Plan → (b) Deliver → (c) Assess → (d) Update learner model → (e) Schedule next.
4. **Telegram delivery**

   * Fully in chat (no LMS needed). Buttons/inline keyboards for options; audio prompts later as optional.
5. **Bilingual support**

   * Initial languages: **Spanish** and **Russian**. Feedback/explanations available in Portuguese and English per user settings.

---

## High‑level architecture

```
telegram-bot ↔ orchestrator (LangGraph/agent) ↔ skills/tools
                                    │
                                    ├─ lesson_planner (policy)
                                    ├─ activity_generators (task types)
                                    ├─ evaluator (rubrics + parsing)
                                    ├─ memory_manager (short + long)
                                    ├─ scheduler (spaced repetition)
                                    └─ telemetry/analytics

persistence:
- relational (Postgres/SQLite): users, sessions, lesson_runs, mastery, scheduler
- vector store (FAISS/PGVector): learner traces, mistakes, custom materials
- object store: audio TTS, images (future)
```

---

## Key workflows

* **New user onboarding** → detect L1/target/level → goals → diagnostic mini‑test → baseline profile.
* **Run lesson** → pick activity → generate prompt → collect answer → evaluate → give feedback & hint → log outcomes.
* **Update memory** → write structured event (correct/incorrect, confusion type, latency) → update mastery & next review.
* **Session summary** → what improved, what to review, suggested homework.

---

## Activities (initial set)

* **Micro‑dialog** (role play) with target structures.
* **Translation** (both directions) with graded difficulty and trap errors (false friends, aspect/case for Russian).
* **Cloze** (fill‑in‑the‑blank) for grammar forms.
* **Vocab drills** with example sentences & collocations.
* **Reading mini‑comprehension** (short paragraphs + questions).
* **Pronunciation text prompts** (TTS optional later).

Each activity emits: `prompt`, `expected`, `rubric`, `parse_fn`, `feedback_fn`, `updates` (to mastery).

---

## Data model (Pydantic/DRF style sketch)

```python
class User(BaseModel):
    id: str
    telegram_id: str
    native_lang: Literal["pt", "en", "es", "ru"]
    target_lang: Literal["es", "ru"]
    cefr: Literal["A1","A2","B1","B2","C1","C2"]
    prefs: dict

class LessonRun(BaseModel):
    id: str
    user_id: str
    started_at: datetime
    ended_at: datetime | None
    plan: dict  # activity list & goals
    summary: dict | None

class Event(BaseModel):
    id: str
    lesson_run_id: str
    type: Literal["prompt","answer","evaluation","hint"]
    payload: dict
    score: float | None

class Mastery(BaseModel):
    user_id: str
    concept_id: str  # vocab or grammar key
    strength: float  # 0..1
    next_review_at: datetime

class MemoryDoc(BaseModel):
    id: str
    user_id: str
    text: str
    embedding: list[float]
    meta: dict
```

---

## Tech stack

* **Backend**: Python 3.14, FastAPI for API endpoints
* **Package Management**: UV for fast dependency management
* **Orchestration**: LangGraph for deterministic lesson flow
* **LLM**: OpenAI API with function-style tools
* **Database**: PostgreSQL with pgvector extension (Supabase or local)
* **Vector Store**: pgvector for embeddings and similarity search
* **Telegram**: python-telegram-bot for bot integration
* **Deployment**: Vercel (serverless) or Docker
* **CI/CD**: GitHub Actions with automated testing and deployment
* **Code Quality**: Ruff (linting), Black (formatting), pytest (testing)
* **Observability**: structured logs with structlog

---

## Configuration

* **Environment Variables**: See `.env.example` for all required configuration
* **Database**: PostgreSQL with pgvector (local via Docker or Supabase cloud)
* **Feature Flags**: `TTS_ENABLED`, `RU_ENABLED`, `ES_ENABLED`, `SRS_ENABLED`
* **API Keys**: OpenAI API key, Telegram bot token, Supabase credentials

---

## Local setup

### Prerequisites

1. **Supabase Account**: Create a free account at [supabase.com](https://supabase.com)
2. **Python 3.14+**: Install Python 3.14 or later
3. **UV Package Manager**: Install UV for fast dependency management

### Quick Start

```bash
# Clone and setup
git clone <repository-url>
cd ai-language-teacher

# Install dependencies
make install

# Setup environment
make setup  # Copies .env.example to .env

# Configure Supabase (see Supabase Setup below)
# Edit .env with your Supabase credentials

# Run locally
make run
```

### Database Setup

You have **two options** for the database:

#### Option 1: Local PostgreSQL (Docker Compose)

```bash
# Start local PostgreSQL with pgvector
make up

# Your app will use: postgresql://postgres:password@localhost:5432/ai_language_tutor
```

#### Option 2: Supabase (Cloud PostgreSQL)

1. **Create a new project** in your [Supabase dashboard](https://app.supabase.com)

2. **Get your credentials**:
   - Go to Settings → API
   - Copy your Project URL and anon/public key
   - Copy your service_role key (for admin operations)

3. **Configure environment**:
   ```bash
   # Edit .env file - comment out DATABASE_URL and uncomment Supabase vars
   # DATABASE_URL=postgresql://postgres:password@localhost:5432/ai_language_tutor
   SUPABASE_URL=https://your-project-id.supabase.co
   SUPABASE_KEY=your_supabase_anon_key_here
   SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key_here
   ```

4. **Enable pgvector extension** (for vector embeddings):
   - Go to Database → Extensions in your Supabase dashboard
   - Enable the `vector` extension

5. **Create database tables** (optional - will be created automatically):
   ```sql
   -- Users table
   CREATE TABLE users (
     id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
     telegram_id BIGINT UNIQUE NOT NULL,
     username TEXT,
     first_name TEXT,
     last_name TEXT,
     native_language TEXT DEFAULT 'en',
     target_language TEXT DEFAULT 'es',
     cefr_level TEXT DEFAULT 'A1',
     created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
     updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );

   -- Lessons table
   CREATE TABLE lessons (
     id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
     user_id UUID REFERENCES users(id),
     title TEXT NOT NULL,
     content JSONB NOT NULL,
     difficulty TEXT DEFAULT 'beginner',
     created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );

   -- User progress table
   CREATE TABLE user_progress (
     id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
     user_id UUID REFERENCES users(id),
     lesson_id UUID REFERENCES lessons(id),
     score INTEGER DEFAULT 0,
     completed_at TIMESTAMP WITH TIME ZONE,
     created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
     UNIQUE(user_id, lesson_id)
   );

   -- Vector embeddings table
   CREATE TABLE embeddings (
     id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
     content TEXT NOT NULL,
     embedding VECTOR(1536),  -- OpenAI embeddings dimension
     metadata JSONB,
     created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
   );
   ```

### Development

```bash
# Run with hot reload
make run

# Run tests
make test

# Format code
make format

# Lint code
make lint

# Run validation script
./validate_m0.sh
```

### Switching Between Database Options

**To use Local PostgreSQL:**
```bash
# In .env file
DATABASE_URL=postgresql://postgres:password@localhost:5432/ai_language_tutor
# Comment out or remove SUPABASE_* variables

# Start services
make up
```

**To use Supabase:**
```bash
# In .env file
# Comment out DATABASE_URL
# DATABASE_URL=postgresql://postgres:password@localhost:5432/ai_language_tutor

# Uncomment and configure Supabase variables
SUPABASE_URL=https://your-project-id.supabase.co
SUPABASE_KEY=your_supabase_anon_key_here
SUPABASE_SERVICE_ROLE_KEY=your_supabase_service_role_key_here

# Run app (no need for Docker Compose)
make run
```

### CI/CD Pipeline

The project includes comprehensive CI/CD with GitHub Actions:

* **Automated Testing**: Python tests, linting, formatting, security checks
* **Docker Build**: Production container build and validation
* **Vercel Deployment**: Automatic deployment to Vercel on main branch
* **Health Checks**: Automated testing of deployed endpoints

**Deployment is fully automated** - just push to the `main` branch and the CI pipeline will:
1. Run all tests and checks
2. Build the Docker image
3. Deploy to Vercel automatically
4. Run health checks on the deployed app

See `.github/workflows/ci.yml` for the complete CI/CD configuration.

---

## Deployment

### Automatic Deployment (Recommended)

**No manual steps required!** The project is configured for automatic deployment:

1. **Push to main branch** - CI automatically deploys to Vercel
2. **Set environment variables** in Vercel dashboard:
   - `OPENAI_API_KEY`
   - `TELEGRAM_BOT_TOKEN`
   - `SUPABASE_URL`
   - `SUPABASE_KEY`
   - `SUPABASE_SERVICE_ROLE_KEY`

### Manual Vercel Deployment (Optional)

If you need manual deployment:

1. **Install Vercel CLI**:
   ```bash
   npm i -g vercel
   ```

2. **Deploy**:
   ```bash
   vercel
   ```

See [VERCEL_DEPLOYMENT.md](VERCEL_DEPLOYMENT.md) for detailed deployment instructions.

### Docker

```bash
# Production
make build
make up

# View logs
make logs

# Stop services
make down
```

---

## Project Structure

```
ai-language-teacher/
├── app/                          # Application code
│   ├── __init__.py
│   ├── adapters/                 # External service adapters
│   │   ├── __init__.py
│   │   ├── telegram_bot.py       # Telegram bot integration
│   │   └── supabase_client.py    # Supabase client
│   ├── config.py                 # Configuration management
│   └── main.py                   # FastAPI application
├── scripts/                      # Database and utility scripts
│   └── init_db.sql              # PostgreSQL initialization
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── test_main.py             # FastAPI tests
│   └── test_config.py           # Configuration tests
├── .github/workflows/            # CI/CD pipelines
│   ├── ci.yml                   # Main CI pipeline
│   └── vercel-deploy.yml        # Vercel deployment
├── docker-compose.yml           # Docker services
├── Dockerfile                   # Production container
├── Makefile                     # Development commands
├── pyproject.toml              # Project configuration & dependencies
├── README.md                   # This file
├── plan.md                     # Development roadmap
├── vercel.json                 # Vercel deployment config
├── VERCEL_DEPLOYMENT.md        # Deployment guide
├── M0_VALIDATION_PLAN.md       # M0 validation plan
├── validate_m0.sh              # Validation script
└── .env.example                # Environment variables template
```

---

## Evaluation & QA

* **Didactics**: accuracy vs. target, error taxonomy coverage, time‑to‑hint, retention (review success rate).
* **UX**: response latency, drop‑off per step, satisfaction prompts.
* **Model**: hallucination checks with templates + adversarial inputs.
* **Offline tests**: golden prompts & expected rubric grades; unit tests for `parse_fn` and scoring.

---

## Development Status

### ✅ Milestone M0 - Project Scaffolding (COMPLETE)
- [x] Project structure and Python package setup
- [x] FastAPI application with health endpoints
- [x] Telegram bot adapter with basic functionality
- [x] Configuration management with environment variables
- [x] Docker containerization and Docker Compose
- [x] CI/CD pipeline with automated testing and deployment
- [x] Vercel deployment configuration
- [x] Comprehensive test suite and validation

### 🚧 Next Milestones
- **M1**: Data models and database layer (PostgreSQL + pgvector)
- **M2**: Orchestrator and activity interfaces
- **M3**: Lesson planner and adaptation
- **M4**: Telegram integration v1
- **M5**: Evaluation and feedback engine

See [plan.md](plan.md) for detailed milestone breakdown.

### Validation

To validate the current M0 implementation:

```bash
# Run comprehensive validation
./validate_m0.sh

# Or run individual checks
make test
make lint
make build
```

See [M0_VALIDATION_PLAN.md](M0_VALIDATION_PLAN.md) for detailed validation procedures.

---

## License

MIT (for portfolio/learning; change later if needed).

---
