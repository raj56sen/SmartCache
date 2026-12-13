import streamlit as st
import pandas as pd
from src.semantic_cache import SemanticCache
from src.config import settings

st.set_page_config(page_title="SmartCache AI", page_icon="⚡", layout="wide")
st.title("⚡ SmartCache AI")
st.caption("Semantic caching for LLM applications — reduce repeated generation calls.")

@st.cache_resource
def get_cache():
    return SemanticCache()

cache = get_cache()

with st.sidebar:
    st.header("Cache settings")
    threshold = st.slider("Similarity threshold", 0.50, 0.99, float(settings.similarity_threshold), 0.01)
    cache.threshold = threshold
    st.caption("Higher threshold = stricter matching.")
    st.divider()
    st.write("Model:", settings.gemini_model)
    st.write("Embeddings:", settings.embedding_model)

question = st.text_area("Ask a question", placeholder="For example: Explain machine learning.", height=100)
if st.button("Submit question", type="primary", disabled=not question.strip()):
    with st.spinner("Checking cache / generating answer..."):
        try:
            result = cache.ask(question.strip())
            st.session_state["last_result"] = result
        except Exception as exc:
            st.error(str(exc))

if "last_result" in st.session_state:
    result = st.session_state["last_result"]
    st.subheader("Answer")
    st.markdown(result["answer"])
    col1, col2, col3 = st.columns(3)
    col1.metric("Cache status", "HIT" if result["cache_hit"] else "MISS")
    col2.metric("Similarity", f'{result["similarity"]:.3f}' if result["similarity"] is not None else "—")
    col3.metric("Response time", f'{result["latency_ms"]:.1f} ms')
    if result["cache_hit"]:
        st.success("Reused a semantically similar cached answer. No Gemini generation call was made.")
    else:
        st.info("Cache miss: generated a new answer and saved it.")

st.divider()
st.subheader("Performance overview")
metrics = cache.metrics.summary()
a, b, c, d = st.columns(4)
a.metric("Requests", metrics["total_requests"])
b.metric("Cache hits", metrics["cache_hits"])
c.metric("Hit rate", f'{metrics["hit_rate_pct"]:.1f}%')
d.metric("Estimated net savings", f'${metrics["net_savings_usd"]:.6f}')

e, f, g = st.columns(3)
e.metric("Avg hit latency", f'{metrics["avg_hit_latency_ms"]:.1f} ms')
f.metric("Avg miss latency", f'{metrics["avg_miss_latency_ms"]:.1f} ms')
g.metric("Estimated avoided generation cost", f'${metrics["avoided_generation_cost_usd"]:.6f}')

history = cache.metrics.history()
if history:
    df = pd.DataFrame(history)
    st.subheader("Request history")
    st.dataframe(df.tail(100), use_container_width=True)
    if "latency_ms" in df and "cache_status" in df:
        chart_df = df[["latency_ms", "cache_status"]].copy()
        st.subheader("Latency by request")
        st.bar_chart(chart_df.set_index(chart_df.index)["latency_ms"])
else:
    st.info("Ask a few questions to populate the dashboard.")

if st.button("Clear cache and metrics"):
    cache.clear()
    st.session_state.pop("last_result", None)
    st.success("Cache and metrics cleared. Refresh the page to see the empty dashboard.")
