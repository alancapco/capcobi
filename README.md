# Capco Bank BI Platform

Business Intelligence platform built on WrenAI with PostgreSQL backend.

## Quick Start

```bash
cd docker
docker-compose -f docker-compose-agentic.yaml up -d
```

Access: **http://localhost:3000**

## Features

### Home Page
- Natural language to SQL query generation
- Real-time query execution on PostgreSQL
- Interactive data visualization
- Result tables with sorting and filtering

### Modeling
- Visual data model editor
- Relationship management
- Semantic layer configuration

### Database
- **PostgreSQL** with Capco Bank sample data
- 50,000+ customer records
- Accounts, cards, loans, transactions, merchants, branches

## Architecture

```
Next.js UI (Port 3000)
    ↓
WrenAI Service (Port 5555)
    ↓
PostgreSQL (Port 5432)
```

## Services

- **wren-ui**: Frontend (Next.js)
- **wren-ai-service**: AI backend (Python)
- **wren-engine**: Query engine
- **postgres**: Database (Capco Bank)
- **qdrant**: Vector store
- **ibis-server**: Data abstraction

## Development

### Stop Services
```bash
docker-compose -f docker-compose-agentic.yaml down
```

### View Logs
```bash
docker-compose -f docker-compose-agentic.yaml logs -f [service-name]
```

### Rebuild UI
```bash
cd wren-ui
docker build -t capco-bi-ui:latest .
docker-compose -f ../docker/docker-compose-agentic.yaml restart wren-ui
```

## Configuration

Database connection: `docker/docker-compose-agentic.yaml`

Default credentials:
- Host: `postgres`
- Port: `5432`
- Database: `banking`
- User: `capco`

## Customization

### Add Data Sources
1. Go to Settings → Data Source Settings
2. Configure connection details
3. Deploy model

### Modify UI
- UI code: `wren-ui/src/`
- Components: `wren-ui/src/components/`
- Pages: `wren-ui/src/pages/`

### Extend Backend
- AI service: `wren-ai-service/src/`
- Pipelines: `wren-ai-service/src/pipelines/`
- APIs: `wren-ai-service/src/web/`

## Support

For issues or questions, check the logs:
```bash
docker-compose -f docker-compose-agentic.yaml logs
```

## License

See individual component licenses in respective directories.
