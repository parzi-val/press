# press.

**press.** is a social platform for coining new English words, inspired by the morphological flexibility of languages like German but tailored for the phonetic soul of English. It provides a structured pipeline for users to propose, validate, and track the adoption of new vocabulary.

At its core, the platform uses a **Steno Phonotactic Encoder** to ensure that every coined word "feels" English. This Transformer-based model learns the underlying structure of English phonology by mapping phoneme sequences to stenotype key layouts. By projecting proposed words into a high-dimensional phonetic embedding space, the system calculates a validity score based on a word's proximity to the "neighborhood" of existing English sounds. This allows **press.** to algorithmically distinguish between plausible new coinages and phonotactic noise, ensuring that every new word is as pronounceable as it is meaningful.

## Tech Stack

- **Backend**: FastAPI (Python 3.12), SQLAlchemy (Async), PostgreSQL, Redis, ARQ.
- **Frontend**: Next.js 14, React Flow, Vanilla CSS.
- **ML**: PyTorch, Transformer Encoders, ChromaDB (Semantic Search).
- **Orchestration**: Docker Compose.

## Getting Started

1. **Environment**:
   - Ensure `steno_encoder_finetuned.pt` and `reference_embeddings.pt` are in the root directory.
   
2. **Launch**:
   ```bash
   docker-compose up --build
   ```

3. **Access**:
   - Web: `http://localhost:3000`
   - API Docs: `http://localhost:8000/docs`

### Manual Development

**Backend:**
1. `cd src`
2. `pip install -r requirements.txt`
3. `uvicorn app.main:app --reload`

**Frontend:**
1. `cd web`
2. `npm install`
3. `npm run dev`

## Key Features

- **Multi-step Coining Flow**: 
  1. Intent Capture (Meaning + Motivation)
  2. Phonotactic Validation (Using Steno Encoder)
  3. Semantic Overlap Check (ChromaDB)
  4. Final Submission
- **Adoption Tracking**: Background jobs scrape usage of coined words over time.
- **Minimalist Aesthetic**: Pure Black & White design focused on the text.
