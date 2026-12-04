# Management AU Agent

Autonomous meeting intelligence agent for real-time audio ingestion, transcription, diarization, action-item extraction, persistent memory, and external integrations (GitHub, Calendar).

## Project Structure

```text
management-au-agent/
├── static/                  # Web UI (HTML, CSS, JS)
├── src/management_au_agent/
│   ├── api/                 # FastAPI & WebSocket endpoints
│   ├── audio/               # Ingestion, processing, VAD, Whisper transcription, diarization
│   ├── intelligence/        # Ollama client, extraction, summarization
│   ├── memory/              # Memory manager & repository
│   ├── database/            # SQLAlchemy async connection & ORM models
│   ├── schemas/             # Pydantic schemas (audio, meeting, actions)
│   ├── integrations/        # GitHub & Calendar clients
│   ├── actions/             # Action dispatcher
│   ├── monitoring/          # OpenTelemetry setup
│   └── core/                # Config & structured logging
├── data/                    # Local storage (meetings, transcripts, database)
└── tests/                   # Unit tests
```

## Quick Start

```bash
# Run the FastAPI server
uv run uvicorn management_au_agent.main:app --reload

# Or run via package script
uv run management-au-agent

# Run tests
.venv/Scripts/python.exe -m unittest discover -s tests -v
```

