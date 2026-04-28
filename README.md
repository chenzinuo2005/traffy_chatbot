# Traffy

AI Chatbot based on LangChain/LangGraph, powered by DeepSeek.

## Features

- 🤖 **AI Chatbot** - Conversational AI agent powered by DeepSeek
- 🔍 **Web Search** - Integrated Tavily search for real-time information
- 💾 **Conversation Memory** - SQLite-based checkpoint storage for persistent sessions
- 📚 **RAG Knowledge Base** - Retrieval-augmented generation from internal knowledge base
- 🖼️ **Multi-modal** - Supports both text and image input
- 🌐 **Web Frontend** - Vue.js + TypeScript frontend

## Tech Stack

- **Backend**: Python, LangChain, LangGraph, FastAPI
- **Frontend**: Vue.js 3, TypeScript, Vite
- **Database**: SQLite
- **AI Model**: DeepSeek (via DashScope API)
- **Search**: Tavily

## Setup

1. **Clone the repository**

2. **Install dependencies**
```bash
uv sync
```

3. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env with your API keys
```

4. **Run the application**
```bash
# Backend (LangGraph API)
langgraph dev

# Frontend (separate terminal)
cd frontend && npm install && npm run dev
```

## Environment Variables

| Variable | Description |
|----------|-------------|
| `DEEPSEEK_API_KEY` | DeepSeek API key |
| `DEEPSEEK_BASE_URL` | DeepSeek API endpoint |
| `DASHSCOPE_API_KEY` | Alibaba DashScope API key |
| `TAVILY_API_KEY` | Tavily search API key |
| `OSS_ACCESS_KEY_ID` | Aliyun OSS access key |
| `OSS_ACCESS_KEY_SECRET` | Aliyun OSS secret key |

## Project Structure

```
traffy/
├── app/
│   ├── agents/          # AI agent definitions
│   ├── api/             # FastAPI endpoints
│   ├── common/          # Utilities (logger, etc.)
│   ├── models/           # Data models
│   └── static/           # Static assets
├── frontend/            # Vue.js web interface
├── resources/
│   └── chroma_db/       # RAG vector database
└── langgraph.json       # LangGraph CLI configuration
```

## License

MIT
