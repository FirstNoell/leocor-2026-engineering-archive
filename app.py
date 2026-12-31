import streamlit as st
from src.repository import load_archive
from src import ui

st.set_page_config(page_title='LeoCor 2026 | Engineering Archive',page_icon='📘',layout='wide')
try:
    archive=load_archive()
except (OSError,ValueError):
    st.error('Archive data could not be loaded. Run the validation script.')
    st.stop()

st.markdown("""<style>
.archive-hero { background: radial-gradient(ellipse at 85% 15%, #174751 0%, #111c30 60%); border: 1px solid #315064; border-radius: 22px; padding: clamp(20px,4vw,48px); margin-bottom: 20px; }
.archive-hero h1 { font-size: clamp(2rem,5vw,3.8rem); line-height: 1.08; letter-spacing: -0.045em; color: #f4fafc; margin: 12px 0; }
.archive-hero p { font-size: clamp(1rem,2vw,1.25rem); color: #d2e2e9; max-width: 650px; }
.archive-kicker,.archive-author { font-size: .78rem; letter-spacing: .13em; font-weight: 650; color: #8ce5d7; overflow-wrap: anywhere; }
.archive-author { margin-top: 24px; }
</style>""",unsafe_allow_html=True)
st.sidebar.title('LeoCor / 2026')
st.sidebar.caption('A personal engineering archive')
pages={'Overview':ui.overview,'Projects':ui.projects,'Timeline':ui.timeline,'Evidence':ui.evidence_page,'Ask LeoCor AI':ui.ai_page,'2027 roadmap':ui.roadmap}
page=st.sidebar.radio('Explore',list(pages),key='archive_page')
st.sidebar.divider()
st.sidebar.caption('DEV New Year Challenge · Build Your 2026 Archive · Development preview')
pages[page](archive)
st.divider()
st.caption('LeoCor 2026 · Evidence over assumptions · AI-assisted development')
