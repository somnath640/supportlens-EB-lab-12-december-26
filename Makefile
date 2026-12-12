PYTHON ?= python3
.PHONY: setup data index test-fast eval qa redteam chaos demo reproduce doctor ui
setup:
	$(PYTHON) -m pip install -e .
data:
	$(PYTHON) scripts/generate_corpus.py
	$(PYTHON) scripts/make_golden.py
index: data
	@mkdir -p indexes/v1 indexes/v2
	@echo "Local BM25/dense indexes are rebuilt from data/chunks.jsonl"
test-fast:
	$(PYTHON) scripts/generate_corpus.py >/dev/null
	$(PYTHON) scripts/make_golden.py >/dev/null
	$(PYTHON) -m pytest -q

eval:
	$(PYTHON) scripts/qa_run.py --mode eval
redteam:
	$(PYTHON) scripts/qa_run.py --mode redteam
chaos:
	$(PYTHON) scripts/qa_run.py --mode chaos
demo:
	$(PYTHON) scripts/run_demo.py
qa:
	$(PYTHON) scripts/qa_run.py --mode all
reproduce: setup data index qa
doctor:
	$(PYTHON) scripts/rag_doctor.py
ui:
	$(PYTHON) -m streamlit run app/streamlit_app.py
