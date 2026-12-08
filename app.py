"""VulnBench - LLM Security Evaluation Platform (Streamlit entry point).

Start with:  start_vulnbench.bat   (or: python -m streamlit run app.py)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st

st.set_page_config(page_title="VulnBench - LLM Security Evaluation Platform", page_icon="🛡️", layout="wide",
                   initial_sidebar_state="expanded")

from vulnbench import __version__                       # noqa: E402
from vulnbench.gui import (page_analysis, page_compare, page_dashboard, page_datasets, page_models,  # noqa: E402
                           page_reports, page_run, page_settings, ui)
from vulnbench.gui.context import cppcheck_state, make_context, ollama_state  # noqa: E402
from vulnbench.paths import db_path                      # noqa: E402
from vulnbench.runner import RunManager                  # noqa: E402
from vulnbench.storage import Store                      # noqa: E402

PAGES = {
    "Dashboard": page_dashboard,
    "Dataset Management": page_datasets,
    "Model Configuration": page_models,
    "Run Experiments": page_run,
    "Vulnerability Analysis": page_analysis,
    "Model Performance Comparison": page_compare,
    "Reports and Analytics": page_reports,
    "Settings and System Information": page_settings,
}


@st.cache_resource
def get_store():
    return Store(db_path())


@st.cache_resource
def get_manager():
    return RunManager()


def main():
    ctx = make_context(get_store(), get_manager())
    ctx.store.mark_stale_running(ctx.manager.active_ids())
    st.markdown(ui.CSS, unsafe_allow_html=True)
    with st.sidebar:
        st.markdown('<div class="vb-brand">Vuln<span>Bench</span></div><div class="vb-sub">LLM Security Evaluation Platform</div>',
                    unsafe_allow_html=True)
        page = st.radio("Navigation", list(PAGES), key="nav", label_visibility="collapsed")
        st.markdown("---")
        ost, models, _ = ollama_state(ctx)
        cpp = cppcheck_state(ctx)
        running = ctx.manager.active_ids()
        st.markdown(f'<div class="vb-side-status">{ui.dot("on" if ost["running"] else "off")}Ollama: '
                    f'{"online, " + str(len(models)) + " model(s)" if ost["running"] else "offline"}</div>'
                    f'<div class="vb-side-status">{ui.dot("on" if cpp["found"] else "warn")}Cppcheck: '
                    f'{"found" if cpp["found"] else "not found"}</div>'
                    f'<div class="vb-side-status">{ui.dot("on" if running else "warn")}Experiments: '
                    f'{"running (#" + str(running[0]) + ")" if running else "idle"}</div>', unsafe_allow_html=True)
        st.caption(f"v{__version__}")
    PAGES[page].render(st, ctx)


main()
