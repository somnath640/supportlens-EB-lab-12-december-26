import json
import sys
from pathlib import Path
import streamlit as st

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from supportlens.app import make_answer, activate, set_chaos

st.set_page_config(page_title="SupportLens",layout="wide")
st.title("SupportLens — L1/L2 Knowledge Assistant")
col1,col2=st.columns([3,1])
with col2:
    tier=st.selectbox("Simulated role",["public","L1","L2","security"])
    version=st.selectbox("Pipeline",["v2","v1"])
    if st.button("Activate v1"): activate("v1","streamlit")
    if st.button("Activate v2"): activate("v2","streamlit")
with col1:
    question=st.text_area("Support question", "Router shows E-4017 after firmware update")
    if st.button("Ask",type="primary"):
        result=make_answer(question,tier,version)
        st.subheader(result["status"].upper())
        st.markdown(result["answer_markdown"])
        st.caption(f"Confidence: {result['confidence']} · Pipeline: {result['pipeline_version']}")
        if result["conflicts"]:
            st.warning(json.dumps(result["conflicts"],indent=2))
        st.subheader("Citations")
        for citation in result["citations"]:
            st.markdown(f"- `{citation['id']}` — {citation['title']} ({citation['tier']})")
        st.subheader("Trace")
        st.json(result["trace"])
