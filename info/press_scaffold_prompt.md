# Press — Project Scaffold Prompt

Paste this into Claude Code.

---

Scaffold a production-ready monorepo for a word-coining platform called **press**. This is a social platform where users coin new English words (inspired by German compound words), submit them with meaning and motivation, and track their adoption across the internet over time.

## Stack

- **Backend:** FastAPI (Python)
- **Frontend:** Next.js 14 (TypeScript, App Router)
- **Vector DB:** ChromaDB (semantic overlap checking)
- **Primary DB:** PostgreSQL via SQLAlchemy async
- **Queue:** Redis + ARQ (background jobs for adoption tracking)
- **ML inference:** Torch (steno phonotactic encoder, loaded as a standalone module)

## Monorepo Structure

```
press/
├── src/
│   ├── app/
│   │   ├── main.py                  # FastAPI app entrypoint
│   │   ├── config.py                # Settings via pydantic-settings
│   │   ├── database.py              # Async SQLAlchemy engine + session
│   │   ├── models/
│   │   │   ├── word.py              # Word, Definition, Tag ORM models
│   │   │   └── user.py              # User ORM model (optional auth)
│   │   ├── schemas/
│   │   │   ├── word.py              # Pydantic request/response schemas
│   │   │   └── user.py
│   │   ├── routers/
│   │   │   ├── words.py             # POST /words, GET /words, GET /words/{id}
│   │   │   ├── discovery.py         # GET /discover, GET /trending
│   │   │   └── adoption.py          # GET /words/{id}/adoption
│   │   ├── services/
│   │   │   ├── phonotactic.py       # Steno encoder inference wrapper (STUB)
│   │   │   ├── semantic.py          # ChromaDB overlap checker (STUB)
│   │   │   └── adoption.py          # Adoption tracking service (STUB)
│   │   └── workers/
│   │       └── adoption_worker.py   # ARQ background job (STUB)
│   ├── ml/
│   │   └── steno_encoder/
│   │       ├── model.py             # StenoEncoder class (copy from notebook)
│   │       ├── scorer.py            # PhoneticScorer with kNN reference set
│   │       └── __init__.py
│   ├── tests/
│   │   └── test_words.py            # Pytest stubs
│   ├── requirements.txt
│   └── Dockerfile
├── web/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx                 # Landing / discovery page
│   │   ├── submit/
│   │   │   └── page.tsx             # Word submission flow
│   │   └── word/
│   │       └── [id]/
│   │           └── page.tsx         # Word detail + adoption chart
│   ├── components/
│   │   ├── SubmissionFlow.tsx       # Multi-step form (meaning → word → validation)
│   │   ├── WordCard.tsx             # Discovery page card
│   │   ├── AdoptionChart.tsx        # Usage over time (recharts stub)
│   │   └── SemanticWarning.tsx      # Overlap warning with redefine/proceed options
│   ├── lib/
│   │   └── api.ts                   # Typed API client
│   └── package.json
├── docker-compose.yml               # postgres + redis + backend + frontend
└── README.md
```

## Key Implementation Notes

### Stubs vs Real Implementation
- `phonotactic.py` service: stub that returns a hardcoded score of 0.85 and empty steno keys. Real implementation loads `ml/steno_encoder/` — leave a clear TODO comment with the exact interface expected.
- `semantic.py` service: stub that returns empty overlap list. Real implementation uses ChromaDB with `all-MiniLM-L6-v2` embeddings on word descriptions.
- `adoption.py` worker: stub that returns mock time-series data. Real implementation scrapes Reddit API + news crawlers.

### Word Submission Flow (important)
The submission is multi-step, not a single form POST:
1. User submits: `meaning` + `motivation` + `attempted_word` (optional)
2. Backend calls phonotactic scorer → returns `validity_score` + `suggested_corrections`
3. Backend calls semantic checker → returns `overlapping_words` if any
4. User sees warnings, can redefine or proceed anyway
5. Final submission stores the word

Model this as a stateful flow in the API — either a session-based draft endpoint or a multi-step POST chain. Don't collapse it into one endpoint.

### Word Model (PostgreSQL)
```
Word:
  id: UUID
  word: str                    # the coined word (just a label, not embedded)
  meaning: str                 # user's description
  motivation: str              # why this word is needed
  validity_score: float        # from phonotactic encoder
  description_embedding_id: str  # ChromaDB reference (embedding of meaning+motivation)
  status: enum(draft, published, rejected)
  anonymous: bool
  fingerprint: str             # for rate limiting anonymous submissions
  created_at: datetime
  
AdoptionDataPoint:
  word_id: UUID
  source: str                  # reddit, news, twitter_proxy, etc
  count: int
  recorded_at: datetime
```

### Fingerprint Rate Limiting
Anonymous submissions use a browser fingerprint hash stored in the `fingerprint` field. Backend checks submission count per fingerprint per 24h window via Redis before accepting. Implement as a FastAPI dependency.

### Frontend Submission Flow
`SubmissionFlow.tsx` should be a step-based component (not a Google Form). Steps:
1. **Intent capture** — meaning + motivation, conversational tone, minimal fields
2. **Word input** — user types their word, live phonotactic score shown as they type (debounced API call)
3. **Validation** — show validity score, semantic overlaps if any, user chooses to redefine or proceed
4. **Confirm** — final review and submit

## What to Actually Implement vs Stub

**Implement properly:**
- All FastAPI routes with correct request/response schemas
- SQLAlchemy models and async session setup
- docker-compose with postgres + redis
- Next.js routing and page structure
- Typed API client in `lib/api.ts`
- Fingerprint rate limiting dependency

**Stub with clear TODOs:**
- ML inference (phonotactic + semantic)
- Adoption tracking worker
- AdoptionChart data (return mock time series)
- Auth (leave hooks but don't implement)

## Do Not
- Use React class components
- Use `any` in TypeScript
- Put business logic in route handlers — services layer handles that
- Implement auth beyond the stub hooks
