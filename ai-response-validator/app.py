from html import escape
import streamlit as st
from validator import db, report as rpt
from validator.models import SUPPORTED, CONTRADICTED, INSUFFICIENT, UNVERIFIABLE
from validator.pipeline import validate

st.set_page_config(page_title="AI Response Validator", page_icon="🛡️", layout="wide")
COLORS = {SUPPORTED: "#00e676", CONTRADICTED: "#ff5252", INSUFFICIENT: "#ffb300", UNVERIFIABLE: "#8b98ad"}
RISK_COLORS = {"Low": "#00e676", "Medium": "#ffb300", "High": "#ff5252", "Unknown": "#8b98ad"}
st.markdown("""<style>
.badge{padding:2px 10px;border-radius:12px;font-weight:600;font-size:.8rem;color:#0b1220}
.card{background:#111c33;border:1px solid #1f2d4d;border-radius:12px;padding:14px 18px}
.big{font-size:2.2rem;font-weight:700}
</style>""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="Loading NLI model (first run downloads it)...")
def get_verifier():
    from validator.nli import NLIVerifier
    v = NLIVerifier(); v._load(); return v


def show(rep):
    c1, c2, c3 = st.columns(3)
    c1.markdown(f"<div class='card'>Factual support<div class='big'>{rep['support_score']}%</div></div>", unsafe_allow_html=True)
    col = RISK_COLORS.get(rep["risk"], "#8b98ad")
    c2.markdown(f"<div class='card'>Hallucination risk<div class='big' style='color:{col}'>{rep['risk']}</div></div>", unsafe_allow_html=True)
    cn = rep["counts"]
    c3.markdown(f"<div class='card'>Claims<div>✔ {cn[SUPPORTED]} &nbsp; ✖ {cn[CONTRADICTED]} &nbsp; ? {cn[INSUFFICIENT]} &nbsp; ~ {cn[UNVERIFIABLE]}</div></div>", unsafe_allow_html=True)
    st.caption("Risk is a heuristic based on Wikipedia evidence and an NLI model, not a guarantee of truth.")
    st.subheader("Claim-by-claim analysis")
    for c in rep["claims"]:
        col = COLORS[c["status"]]
        st.markdown(f"<span class='badge' style='background:{col}'>{c['status']}</span> &nbsp; {escape(c['claim'])}", unsafe_allow_html=True)
        with st.expander("Details & evidence"):
            st.write(c["explanation"])
            if c["suggestion"]:
                st.info(c["suggestion"])
            for ev in c["evidence"]:
                st.markdown(f"**[{ev['title']}]({ev['url']})** — entail {ev['entail']:.0%}, contradict {ev['contradict']:.0%}")
                st.caption(ev["text"])
    d1, d2 = st.columns(2)
    d1.download_button("Download CSV", rpt.to_csv(rep), "validation_report.csv", "text/csv")
    d2.download_button("Download HTML report", rpt.to_html(rep), "validation_report.html", "text/html")


st.title("🛡️ AI Response Validator")
st.caption("Extract claims → retrieve Wikipedia evidence → NLI verification → scored report")
tab_v, tab_h = st.tabs(["Validate", "History"])

with tab_v:
    left, right = st.columns([1, 2])
    with left:
        q = st.text_input("User question", "Who developed the Python programming language?")
        a = st.text_area("AI-generated answer", "Python was developed by James Gosling in 1991.", height=220)
        go = st.button("Validate", type="primary", use_container_width=True)
    with right:
        if go:
            bar = st.progress(0.0, "Starting...")
            try:
                rep = validate(q, a, verifier=get_verifier(), progress=lambda p, t: bar.progress(p, t[:60])).to_dict()
                db.save(rep); st.session_state["report"] = rep
            except ValueError as e:
                st.warning(str(e))
            finally:
                bar.empty()
        if "report" in st.session_state:
            show(st.session_state["report"])

with tab_h:
    rows = db.list_reports()
    if not rows:
        st.info("No validations yet.")
    for rid, ts, question, score, risk in rows:
        if st.button(f"{ts} · {question[:70]} · {score}% · {risk}", key=f"h{rid}"):
            show(db.get(rid))
