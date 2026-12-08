# AI Response Validator (Hallucination Detection)

Pipeline: **claim extraction → Wikipedia retrieval (passage-ranked) → NLI verification → scoring → explanations → Streamlit dashboard** with SQLite history and CSV/HTML export.

## Run
**Dashboard UI (AI Eval Sentinel) with real validation:**
```bash
pip install -r requirements.txt
uvicorn api:app --reload      # open http://127.0.0.1:8000
```
If the backend is not running, the page falls back to a small demo knowledge base.

**Streamlit version:**
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # optional
streamlit run app.py
python -m pytest -q         # unit tests (use fakes, no model/network needed)
```
First run downloads the NLI model (~1.6 GB for bart-large-mnli). Set `NLI_MODEL=typeform/distilbert-base-uncased-mnli` in `.env` for a lighter one.

## Design notes
- Verdict compares **max entailment vs max contradiction** across passages with a margin, so one weak snippet can't override a strong contradiction.
- Wiki pages are chunked into ~90-word passages (NLI has a ~512-token limit); top passages are verified.
- Compound sentences are split; leading pronouns are resolved from context.
- **Insufficient Evidence** = searched, nothing conclusive. **Unverifiable** = opinion; excluded from the score.
- Corrections are evidence quotes, not auto-rewrites. Risk level is a heuristic.
- Limitation: Wikipedia-only retrieval, so facts outside its coverage return Insufficient Evidence. Swap in a search API in `validator/retrieval.py` (keep keys in `.env`).
- PDF: open the HTML report and print to PDF.

## Layout
`app.py` UI · `validator/` claims, retrieval, nli, scoring, explain, pipeline, db, report · `tests/`
