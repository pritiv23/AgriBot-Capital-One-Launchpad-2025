"""Streamlit chat UI.  Run:  streamlit run app.py"""
import streamlit as st

from agent import AgriBot

st.set_page_config(page_title="AgriBot", page_icon="🌾")
st.title("🌾 AgriBot")
st.caption("Ask in English, हिंदी or తెలుగు — weather, mandi prices, crop advice, government schemes")


@st.cache_resource
def load_bot():
    return AgriBot()


bot = load_bot()
if "history" not in st.session_state:
    st.session_state.history = []

for m in st.session_state.history:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if query := st.chat_input("e.g. Will it rain in Guntur tomorrow? / गेहूं का भाव इंदौर में?"):
    with st.chat_message("user"):
        st.markdown(query)
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            r = bot.answer(query, st.session_state.history)
        st.markdown(r["answer"])
        with st.expander("How I answered"):
            st.json({"language": r["lang"], "intent": r["intent"],
                     "entities": r["entities"], "tools_used": r["trace"]})
    st.session_state.history += [{"role": "user", "content": query},
                                 {"role": "assistant", "content": r["answer"]}]
