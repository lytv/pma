# PM Agent - AI-Powered Product Management Assistant

PM Agent is an AI-powered Product Management Assistant designed to automate routine PM tasks and provide data-driven insights. The system uses a multi-agent architecture combined with RAG (Retrieval-Augmented Generation) to help Product Managers with user story generation, feature prioritization, PRD creation, competitive research, and stakeholder communication.

## 🏗️ Architecture

This is a **monorepo** containing:

- **Backend**: FastAPI (Python 3.11+)
- **Frontend**: Next.js 14 with TypeScript
- **Containerization**: Docker & Docker Compose

### Technology Stack

- **AI/ML**: LangChain, CrewAI, FAISS/Qdrant, Claude API, GPT-4o
- **Backend**: FastAPI, Pydantic, Uvicorn
- **Frontend**: Next.js 14, React 18, TypeScript, TailwindCSS
- **Database**: PostgreSQL (production), Redis (caching)
- **DevOps**: Docker, Docker Compose

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- npm or pnpm

### Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd pm-agent
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Start with Docker Compose** (Recommended)
   ```bash
   docker-compose up -d
   ```

4. **Or run services separately:**

   **Backend:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   python -m uvicorn app.main:app --reload
   ```

   **Frontend:**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/api/docs

## 📁 Project Structure

```
pm-agent/
├── backend/                 # FastAPI backend application
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Core configuration
│   │   ├── models/         # Pydantic models
│   │   └── services/       # Business logic
│   ├── tests/              # Pytest tests
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile          # Backend Docker image
│
├── frontend/               # Next.js frontend application
│   ├── src/
│   │   ├── app/           # Next.js app directory
│   │   ├── components/    # React components
│   │   ├── lib/           # Utilities
│   │   └── types/         # TypeScript types
│   ├── package.json       # Node dependencies
│   └── Dockerfile         # Frontend Docker image
│
├── docker-compose.yml      # Docker Compose configuration
├── .env.example            # Environment variables template
└── README.md              # This file
```

## 🛠️ Development

### Backend Development

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest -v

# Run with auto-reload
uvicorn app.main:app --reload

# Check code quality
black .
isort .
mypy .
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev

# Run tests
npm test

# Build for production
npm run build

# Lint code
npm run lint
```

## 🐳 Docker

### Build and Run

```bash
# Build all services
docker-compose build

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down
```

### Individual Services

```bash
# Build and run backend only
cd backend
docker build -t pm-agent-backend .
docker run -p 8000:8000 pm-agent-backend

# Build and run frontend only
cd frontend
docker build -t pm-agent-frontend .
docker run -p 3000:3000 pm-agent-frontend
```

## 📚 API Documentation

The backend API is documented using OpenAPI/Swagger. Access it at:

- Development: http://localhost:8000/api/docs
- Production: https://api.pm-agent.com/api/docs

### Key Endpoints

- `GET /api/v1/health` - Health check
- `GET /api/v1/version` - Version information
- `POST /api/v1/stories/generate` - Generate user stories
- `POST /api/v1/features/prioritize` - Prioritize features
- `GET /api/v1/features/frameworks` - Get available frameworks

## 🧪 Testing

### Backend Tests

```bash
cd backend
pytest -v --cov=app
```

### Frontend Tests

```bash
cd frontend
npm test
npm run test:coverage
```

### Playwright Tests

```bash
# Install Playwright browsers
npx playwright install

# Run Playwright tests
npx playwright test
```

## 🔧 Configuration

### Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
# API Keys (Required)
ANTHROPIC_API_KEY=your_key
OPENAI_API_KEY=your_key

# Application Settings
ENVIRONMENT=development
DEBUG=true

# Database (Production)
DATABASE_URL=postgresql://...

# Vector Database
FAISS_INDEX_PATH=./data/faiss_index
QDRANT_URL=http://localhost:6333
```

## 📦 Deployment

### Production Build

```bash
# Build frontend
cd frontend
npm run build

# Build with Docker
docker-compose -f docker-compose.yml -f docker-compose.prod.yml build
```

### Production Deployment

```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- [LangChain](https://langchain.ai/) - AI application framework
- [CrewAI](https://crewai.io/) - Multi-agent framework
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [Next.js](https://nextjs.org/) - React framework
- [TailwindCSS](https://tailwindcss.com/) - Utility-first CSS framework
