# Quick Start Reference Guide

## Essential Information at a Glance

### Project Summary
- **Name**: 智慧幼教 AI 评估系统 (Kindergarten AI Assessment System)
- **Type**: Full-stack AI web application
- **Backend**: FastAPI (Python 3.10+) - 75+ files, 14,330 lines
- **Frontend**: Vue 3 + TypeScript (Vite) - 15+ components
- **AI Core**: Knowledge graph + RAG + 4 ML models
- **Real Data**: 218 kindergarten children records (3-6 years old)

---

## Directory Quick Navigation

| Path | Purpose | Key Contents |
|------|---------|--------------|
| `/backend/app/` | Application code | API routes, core logic, ML, RAG |
| `/backend/app/api/` | REST endpoints | 8 route modules (60+ endpoints) |
| `/backend/app/core/` | Business logic | Knowledge graph, rule engine, data processing |
| `/backend/app/ml/` | ML models | Predictor, detector, clustering, recommender |
| `/backend/app/rag/` | RAG system | Vectorizer, document processor, retrieval |
| `/backend/app/models/` | Data schemas | SQLModel definitions for ORM |
| `/backend/data/` | Data files | Knowledge graph, real data, vector DB |
| `/frontend/src/` | Frontend code | Vue components, pages, API client |
| `/frontend/src/api/` | HTTP client | axios integration modules |
| `/frontend/src/views/` | Page views | 8+ page-level components |

---

## Critical Files to Know

### Configuration Files
```
/workspace/backend/.env              # Backend environment variables
/workspace/backend/app/core/config.py # Pydantic Settings class
/workspace/frontend/.env.local        # Frontend API endpoint
/workspace/.env                       # Root-level config (if any)
```

### Documentation (Must Read)
```
/workspace/CLAUDE.md                          # Claude Code instructions
/workspace/CODEBASE_STRUCTURE_OVERVIEW.md    # Complete architecture overview
/workspace/DATABASE_DESIGN_MYSQL.md          # 65-table MySQL schema
/workspace/IMPLEMENTATION_SUMMARY.md         # Features & achievements
/workspace/backend/RAG_SYSTEM_DESIGN.md      # RAG pipeline details
```

### Key Implementation Files
```
Backend Core:
  /workspace/backend/app/main.py                    # FastAPI app entry
  /workspace/backend/app/core/knowledge_graph.py   # Policy KG (600+ lines)
  /workspace/backend/app/core/rule_engine.py       # Assessment logic (500+ lines)
  /workspace/backend/app/rag/rag_system.py        # RAG coordinator
  /workspace/backend/app/ml/models/               # 4 trained ML models

Frontend Core:
  /workspace/frontend/src/main.ts                # Vue entry point
  /workspace/frontend/src/App.vue               # Root component
  /workspace/frontend/src/router/index.js       # Route definitions
```

---

## Technology Stack (Simplified)

### Backend
```
FastAPI 0.104.0          # REST framework
Uvicorn 0.24.0           # ASGI server
SQLModel 0.0.14          # ORM with Pydantic
sentence-transformers    # Text embeddings (BAAI/bge-large-zh-v1.5)
ChromaDB 0.4.18          # Vector database
LangChain 0.1.0          # RAG orchestration
scikit-learn 1.3.2       # ML algorithms
XGBoost 2.0.2            # Gradient boosting
```

### Frontend
```
Vue 3.5.22               # Progressive framework
TypeScript 5.9.3         # Type safety
Vite 7.1.7              # Build tool
Vue Router 4.6.3         # Client routing
Pinia 3.0.4             # State management
Tailwind CSS 3.4.18      # Utility CSS
Element Plus 2.11.7      # Component library
```

---

## Running the Application

### Backend (Port 8000)
```bash
cd /workspace/backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
# Or use: ./start.sh
```

### Frontend (Port 5173)
```bash
cd /workspace/frontend
npm install  # if first time
npm run dev
```

### API Access
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **Demo AI Capabilities**: http://localhost:8000/api/v1/demo

---

## Database Setup

### MySQL Setup
```bash
# Configure MySQL for remote access
./setup_mysql.sh

# Connection details (after setup):
# Host: localhost (via Cloud Studio port forwarding)
# Port: 3306
# User: root
# Password: kindergarten2024
# Database: kindergarten_ai
```

### Database Configuration
- **Primary**: MySQL (65 tables)
- **Fallback**: SQLite (development)
- **ORM**: SQLModel with Pydantic validation
- **Connection pooling**: 10 base + 20 overflow

---

## API Endpoints Summary

### Authentication
```
POST   /api/auth/login              # User login
POST   /api/auth/token/refresh      # Refresh JWT token
```

### Data Management
```
GET    /api/children                # List children
POST   /api/children                # Create child
GET    /api/children/{id}           # Get child details
PUT    /api/children/{id}           # Update child
DELETE /api/children/{id}           # Delete child

GET    /api/assessments             # List assessments
POST   /api/assessments             # Create assessment
GET    /api/assessments/{id}        # Get assessment
POST   /api/assessments/{id}/analyze # AI analysis
```

### Reports & Analysis
```
GET    /api/reports                 # List reports
POST   /api/reports                 # Generate report
GET    /api/reports/{id}            # Get report
POST   /api/v1/analysis/predict     # Predict development
POST   /api/v1/analysis/detect      # Detect anomalies
```

### Knowledge & Search
```
GET    /api/knowledge-graph/search  # Search KG entities
POST   /api/v1/search/policies      # RAG policy search
```

---

## Knowledge Graph Data

### Key Numbers
- **Entities**: 298
- **Relations**: 819
- **Assessment Items**: 261
- **Policy Standard**: WS/T 580-2017 (0-6 years)
- **Real Data**: 218 children records
- **Validation Accuracy**: 97.4%

### Key Concepts
- **5 Development Domains**: Gross Motor, Fine Motor, Language, Cognition, Social-Emotion
- **DQ Levels**: Superior (DQ>130), Upper Avg (110-129), Average (80-109), Lower Avg (70-79), Inferior (<70)
- **Age Stages**: 3mo-6yo divided into month intervals
- **Assessment Items**: Specific developmental milestones for each age group

---

## ML Models

### Available Models (in `/backend/app/ml/saved_models/`)

| Model | Purpose | Accuracy | Files |
|-------|---------|----------|-------|
| Predictor | Outcome prediction | 83-86% | predictor_v1.0.json |
| Detector | Anomaly detection | >90% | detector_v1.0.json |
| Clustering | Pattern identification | 5 patterns | clustering_v1.0.json |
| Recommender | Personalized suggestions | >75% | recommender_v1.0.json |

### Training Data
- **Synthetic Data**: 1500+ samples generated from policy
- **Real Data**: 218 kindergarten records (3-6 years)
- **Approach**: Transfer learning (pretrain → finetune)

---

## RAG System Performance

### Configuration
- **Embedding Model**: BAAI/bge-large-zh-v1.5 (1024 dimensions)
- **Vector Database**: ChromaDB with Chroma
- **Document Chunks**: 99 chunks from 76-page policy document
- **Storage Location**: `/backend/data/chroma_db/`

### Performance Metrics
- **Query Latency**: 41ms average
- **Relevance Score**: 0.68
- **Throughput**: 24 QPS
- **Model Size**: Optimized for CPU usage

---

## Testing & Validation

### Available Tests
```bash
# Performance testing
python /workspace/test_performance.py

# Children data validation
python /workspace/test_children_data.py

# Export functionality
python /workspace/test_export_complete.py

# RAG system testing
python /workspace/backend/test_modular_rag.py

# ML models testing
python /workspace/backend/test_ml_models.py
```

### Test Coverage
- API endpoints
- Database connectivity
- ML model inference
- RAG document retrieval
- Data validation and accuracy

---

## Environment Variables

### Backend (.env)
```
APP_NAME="智慧幼教 AI 评估系统"
DEBUG=True
HOST=0.0.0.0
PORT=8000
DATABASE_URL=sqlite:///./kindergarten.db (or MySQL)
SECRET_KEY=your-secret-key-here
EMBEDDING_MODEL=BAAI/bge-large-zh-v1.5
RAG_FORCE_CPU=True
LOG_LEVEL=INFO
```

### Frontend (.env.local)
```
VITE_API_BASE_URL=https://[cloud-studio-url]:8000
```

---

## Common Development Tasks

### Test Knowledge Graph
```bash
cd /workspace/backend
python -c "from app.core.knowledge_graph import KnowledgeGraph; kg = KnowledgeGraph(); print(kg.get_statistics())"
```

### Test RAG System
```bash
cd /workspace/backend
python -c "from app.rag import create_rag_system; rag = create_rag_system(); print(rag.search('4岁儿童', k=3))"
```

### Generate Mock Data
```bash
python /workspace/backend/app/core/data_generator.py
```

### Process Real Data
```bash
python /workspace/backend/app/core/data_processor.py
```

### Train ML Models
```bash
python /workspace/backend/app/ml/training/trainer.py
```

---

## Important Paths to Remember

```
Data Storage:
  /workspace/backend/data/knowledge_graph/     # KG entities and relations
  /workspace/backend/data/real_data/           # 218 real children records
  /workspace/backend/data/generated/           # Generated training data
  /workspace/backend/data/chroma_db/           # Vector database

Models:
  /workspace/backend/app/ml/saved_models/      # Trained ML models

Reports:
  /workspace/backend/reports/                  # Generated assessment reports

Uploads:
  /workspace/backend/uploads/                  # User uploaded files
```

---

## Troubleshooting Quick Tips

### Backend won't start?
- Check port 8000 is free: `lsof -i :8000`
- Kill old process: `kill $(lsof -t -i:8000)`
- Check Python version: `python --version` (need 3.10+)
- Install dependencies: `pip install -r requirements.txt`

### Frontend won't compile?
- Clear node_modules: `rm -rf node_modules && npm install`
- Check Node version: `node --version` (need 16+)
- Clear build cache: `rm -rf dist && npm run build`

### Database issues?
- Check MySQL status: `sudo service mysql status`
- Verify credentials in .env
- Check connection: `mysql -u root -p`

### RAG not working?
- Ensure vector database exists: `ls /workspace/backend/data/chroma_db/`
- Check model download: Model will auto-download on first use (~600MB)
- Force CPU mode: Set `RAG_FORCE_CPU=True` in .env

---

## Key Architecture Patterns

### API Pattern
```
Request → FastAPI Route → Pydantic Validation → Service → DB/AI → Response (JSON)
```

### Authentication Pattern
```
Login → JWT Token → Stored in LocalStorage → Sent in Authorization Header → Verified by FastAPI
```

### AI Integration Pattern
```
Assessment Data → Rule Engine → Knowledge Graph Lookup → RAG Search → ML Inference → Report
```

### Data Flow
```
Vue Component → axios → FastAPI Endpoint → SQLModel ORM → MySQL/SQLite → JSON Response
```

---

## Development Best Practices

1. **Backend**: Always use type hints with FastAPI
2. **Frontend**: Use TypeScript for type safety
3. **Database**: Use SQLModel for ORM operations
4. **Configuration**: Use environment variables, not hardcoded values
5. **Testing**: Write tests before deployment
6. **Documentation**: Keep CLAUDE.md and README updated
7. **Git**: Use descriptive commit messages

---

## Support & Resources

- **Main Documentation**: See `/workspace/CODEBASE_STRUCTURE_OVERVIEW.md`
- **Claude Instructions**: See `/workspace/CLAUDE.md`
- **Database Design**: See `/workspace/DATABASE_DESIGN_MYSQL.md`
- **API Documentation** (Running): http://localhost:8000/docs
- **Issue Troubleshooting**: Check implementation status at `/workspace/backend/IMPLEMENTATION_STATUS.md`

