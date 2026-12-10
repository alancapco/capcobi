# CapcoBI Build & Development Guide

Complete guide for building and developing all components in the monorepo.

## Prerequisites

### Required Tools
- **Rust** 1.70+ (`rustup` recommended)
- **Python** 3.11+ (via `pyenv` or system)
- **Node.js** 18+ and **Yarn** 4.5.3
- **Go** 1.18+
- **Java** 11+ (for wren-core-legacy)
- **Poetry** (Python dependency management)
- **Just** (command runner: `cargo install just`)
- **Docker** (for containerized services)

### Quick Setup
```bash
# Install Rust
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh

# Install Just (Rust command runner)
cargo install just

# Install Poetry (Python)
curl -sSL https://install.python-poetry.org | python3 -

# Install Yarn
npm install -g yarn
```

---

## 🔧 Component Build Instructions

### 1. wren-core (Rust SQL Engine)

**Location:** `wren-core/`

**Build:**
```bash
cd wren-core
cargo check --all-targets           # Type check
cargo build --release               # Production build
cargo test --lib --tests --bins     # Run tests (set RUST_MIN_STACK=8388608)
cargo fmt --all                     # Format code
cargo clippy --all-targets -- -D warnings  # Lint
```

**Development:**
- Core logic: `core/src/mdl/` (MDL processing)
- Query planning: `core/src/logical_plan/`
- SQL generation: `core/src/sql/`
- Tests: SQL logic tests in `sqllogictest/test_files/`

---

### 2. wren-core-py (Python Bindings)

**Location:** `wren-core-py/`

**Build:**
```bash
cd wren-core-py
just install                        # Poetry install
just develop                        # Build dev wheel with maturin
just test                           # Run tests (Rust + Python)
just format                         # Format code
```

**Key Commands:**
- `just develop` - Builds Rust code and installs Python wheel
- `just test-rs` - Rust tests only
- `just test-py` - Python tests only

---

### 3. ibis-server (FastAPI Query Server)

**Location:** `ibis-server/`

**Build:**
```bash
cd ibis-server
just install                        # Poetry install + build wren-core-py
just dev                            # Dev server on :8000
just run                            # Production server
just test postgres                  # Run connector tests
just lint                           # Check code quality
just format                         # Auto-format
```

**Testing Specific Connectors:**
```bash
just test postgres    # PostgreSQL tests
just test bigquery    # BigQuery tests
just test snowflake   # Snowflake tests
just test clickhouse  # ClickHouse tests
```

**Environment Variables:**
```bash
export QUERY_CACHE_STORAGE_TYPE=local
export WREN_ENGINE_ENDPOINT=http://localhost:8080
export PROFILING_STORE_PATH=file:///tmp/profiling
```

---

### 4. wren-ai-service (AI/LLM Service)

**Location:** `wren-ai-service/`

**Build:**
```bash
cd wren-ai-service
poetry install
just init                           # Create config.yaml and .env.dev
just up                             # Start Docker services (Qdrant, etc.)
just start                          # Run AI service
just test                           # Run tests
just down                           # Stop Docker services
```

**Configuration:**
- Edit `config.yaml` for LLM provider settings
- Edit `.env.dev` for API keys
- See `docs/config_examples/` for provider-specific configs

---

### 5. wren-ui (Next.js Frontend)

**Location:** `wren-ui/`

**Build:**
```bash
cd wren-ui
yarn install
yarn dev                            # Dev server on :3000
yarn build                          # Production build
yarn test                           # Jest tests
yarn test:e2e                       # Playwright E2E
yarn lint                           # TypeScript + ESLint
yarn generate-gql                   # Generate GraphQL types
```

**Environment Variables:**
```bash
export DB_TYPE=sqlite               # or pg for PostgreSQL
export WREN_ENGINE_ENDPOINT=http://localhost:8080
export WREN_AI_ENDPOINT=http://localhost:5556
export IBIS_SERVER_ENDPOINT=http://localhost:8000
```

---

### 6. wren (Python SDK & CLI)

**Location:** `wren/`

**Build:**
```bash
cd wren
just install                        # Build wren-core-py + uv sync
just install-all                    # Install all optional extras
just dev                            # Run wren CLI
just test                           # Run tests
just build                          # Build wheel
```

**Usage:**
```bash
just dev context init               # Initialize Wren project
just dev profile add postgres       # Add connection profile
just dev query "SELECT * FROM users"  # Execute query
```

---

### 7. mcp-server (MCP Server)

**Location:** `mcp-server/`

**Build:**
```bash
cd mcp-server
uv sync                             # Install dependencies
uv run python -m mcp_server         # Run server
```

---

### 8. wren-launcher (Go Deployment CLI)

**Location:** `wren-launcher/`

**Build:**
```bash
cd wren-launcher
make build                          # Cross-compile binaries
make test                           # Run tests
make check                          # Lint + vet
```

---

## 🐳 Docker Development

### Run Full Stack
```bash
cd docker
cp .env.example .env.local
cp config.example.yaml config.yaml
# Edit .env.local with your LLM API keys
docker compose --env-file .env.local up -d
```

### Build Custom Images
```bash
# Build ibis-server image
cd ibis-server
just docker-build                   # Current platform
just docker-build linux/amd64       # Specific platform
```

---

## 🔄 Development Workflow

### Typical Development Loop

**1. Work on AI Service (Python):**
```bash
cd wren-ai-service
# Edit files in src/pipelines/generation/
just start                          # Restart service
just test tests/pytest/pipelines/generation/  # Test your changes
```

**2. Work on Core Engine (Rust):**
```bash
cd wren-core
# Edit files in core/src/
cargo test                          # Run tests
cd ../wren-core-py
just develop                        # Rebuild Python bindings
cd ../ibis-server
just dev                            # Restart server with new engine
```

**3. Work on UI (TypeScript):**
```bash
cd wren-ui
# Edit files in src/
# Hot reload automatically updates
yarn test                           # Run tests
```

### Testing End-to-End

**Start all services:**
```bash
# Terminal 1: AI Service
cd wren-ai-service && just up && just start

# Terminal 2: Ibis Server
cd ibis-server && just dev

# Terminal 3: UI
cd wren-ui && yarn dev

# Access: http://localhost:3000
```

---

## 📝 Commit Convention

```bash
feat(component): description        # New feature
fix(component): description         # Bug fix
chore(component): description       # Maintenance
refactor(component): description    # Code refactoring
test(component): description        # Test changes
docs(component): description        # Documentation

# Examples:
git commit -m "feat(wren-core): add support for window functions"
git commit -m "fix(ibis-server): handle null values in BigQuery connector"
git commit -m "chore(wren-ai-service): upgrade litellm to 1.83.7"
```

---

## 🧪 Running Tests

### All Components
```bash
# Rust
cd wren-core && cargo test

# Python (wren-core-py)
cd wren-core-py && just test

# Python (ibis-server)
cd ibis-server && just test

# Python (AI service)
cd wren-ai-service && just test

# TypeScript (UI)
cd wren-ui && yarn test && yarn test:e2e

# Go (launcher)
cd wren-launcher && make test
```

---

## 🔍 Debugging

### Enable Debug Logging

**AI Service:**
```yaml
# wren-ai-service/config.yaml
settings:
  logging:
    level: DEBUG
```

**Ibis Server:**
```bash
export LOG_LEVEL=DEBUG
cd ibis-server && just dev
```

**UI:**
```bash
export DEBUG=* 
cd wren-ui && yarn dev
```

---

## 📚 Key Resources

- **WrenAI Docs:** https://docs.getwren.ai
- **DataFusion Docs:** https://datafusion.apache.org (wren-core uses this)
- **Ibis Docs:** https://ibis-project.org
- **FastAPI Docs:** https://fastapi.tiangolo.com
- **Next.js Docs:** https://nextjs.org/docs

---

## 🎯 Component Dependencies

```
wren-ui
  └─> wren-ai-service
        └─> ibis-server
              └─> wren-core-py
                    └─> wren-core
                          └─> wren-core-base
```

**Key Points:**
- **wren-core-base** is the foundation (MDL types)
- **wren-core** depends on wren-core-base
- **wren-core-py** wraps wren-core for Python
- **ibis-server** uses wren-core-py
- **wren-ai-service** calls ibis-server
- **wren-ui** orchestrates everything

---

## ⚠️ Common Issues

### macOS: psycopg2 build fails
```bash
LDFLAGS="-L$(brew --prefix openssl)/lib" \
CPPFLAGS="-I$(brew --prefix openssl)/include" \
poetry install
```

### Rust compilation slow
```bash
# Use faster linker (mold on Linux, zld on macOS)
cargo install zld
export RUSTFLAGS="-C link-arg=-fuse-ld=zld"
```

### Python version conflicts
```bash
# Use pyenv to manage Python versions
pyenv install 3.11.9
pyenv local 3.11.9
```

---

## 🚀 Next Steps

1. **Pick a component to modify** (start with wren-ai-service or wren-ui)
2. **Make your changes**
3. **Test locally** with the full stack running
4. **Commit and push** to your fork
5. **Consider contributing back** to upstream if it's a general improvement

Happy coding! 🎉
