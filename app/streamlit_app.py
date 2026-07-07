import streamlit as st

st.set_page_config(page_title="TradeDataAgent", layout="wide")
st.title("TradeDataAgent")
st.caption("Commerce and supply-chain analytics Data Agent")

uploaded_file = st.file_uploader("Upload CSV or Excel", type=["csv", "xlsx"])
question = st.text_area("Ask a business question", placeholder="最近 12 个月 GMV 和净收入趋势如何？")

if st.button("Run analysis", type="primary"):
    st.info("MVP workflow placeholder. Agent execution will be implemented in v0.1.")
    st.write({"uploaded": uploaded_file.name if uploaded_file else None, "question": question})

