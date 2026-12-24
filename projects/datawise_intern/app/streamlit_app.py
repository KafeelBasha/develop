import asyncio
import os
import time
from datetime import date

import streamlit as st
from agent import CFG, date_window, find_opportunities

# Automatically load Gemini API key from Streamlit secrets if present
if "GEMINI_API_KEY" in st.secrets:
    os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]

st.set_page_config(page_title="DataWise Intern", page_icon="🎓")
st.title("🎓 Internship & Project Finder")

start, end = date_window()
st.caption(
    f"Showing listings from {start:%d %b %Y} to {end:%d %b %Y} · max {CFG['max_duration_months']} months"
)


@st.cache_data(ttl=CFG["limits"]["cache_ttl_seconds"], show_spinner=False)
def cached_search(degree: str, city: str, country: str, day: str):
    # `day` in the key keeps the rolling date window fresh daily
    return [
        o.model_dump(mode="json") for o in asyncio.run(find_opportunities(degree, city, country))
    ]


with st.form("search_form"):
    degree = st.text_input("Degree", placeholder="e.g. B.Tech Computer Science")
    city = st.text_input("City (optional)", placeholder="e.g. Bengaluru")
    country = st.text_input("Country", value=CFG["default_country"])
    submitted = st.form_submit_button("Search")

if submitted:
    degree, city, country = degree.strip(), city.strip(), country.strip() or CFG["default_country"]
    if not degree and not city:
        st.warning("Please enter your degree and/or a city.")
    elif time.time() - st.session_state.get("last_run", 0) < CFG["limits"]["cooldown_seconds"]:
        st.warning("Please wait a few seconds before searching again.")
    else:
        st.session_state["last_run"] = time.time()
        try:
            with st.spinner("Searching..."):
                results = cached_search(
                    degree.lower(), city.lower(), country.lower(), date.today().isoformat()
                )
        except Exception as e:
            if "429" in str(e) or "Resource Exhausted" in str(e):
                st.warning("Rate limit exceeded. Please wait a moment and try again.")
            else:
                st.error("Search service is busy or unavailable. Please try again shortly.")
            results = None
        if results is not None:
            if not results:
                st.info("No matching opportunities found. Try a broader degree or another city.")
            for i, o in enumerate(results, 1):
                st.markdown(f"**{i}. {o['title']}** — {o['organization']}")
                dur = f"{o['duration_months']:g} months" if o["duration_months"] else "Not stated"
                st.markdown(
                    f"- Type: {o['kind'].title()} · Location: {o['location']} · Duration: {dur}\n"
                    f"- Posted: {o['posted_date'] or '—'} · Deadline: {o['deadline'] or '—'}\n"
                    f"- {o['relevance_note']}\n- [Apply / View listing]({o['link']})"
                )
                st.divider()

