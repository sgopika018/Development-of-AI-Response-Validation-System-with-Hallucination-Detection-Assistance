import csv, io
from html import escape


def to_csv(rep):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["claim", "status", "confidence", "explanation", "suggestion", "source_url"])
    for c in rep["claims"]:
        url = c["evidence"][0]["url"] if c["evidence"] else ""
        w.writerow([c["claim"], c["status"], f'{c["confidence"]:.2f}', c["explanation"], c["suggestion"], url])
    return buf.getvalue()


def to_html(rep):
    rows = "".join(
        f"<tr><td>{escape(c['claim'])}</td><td>{escape(c['status'])}</td><td>{escape(c['explanation'])}</td>"
        f"<td>{escape(c['suggestion'])}</td></tr>" for c in rep["claims"])
    return f"""<!doctype html><meta charset="utf-8"><title>Validation Report</title>
<style>body{{font-family:sans-serif;margin:2rem}}table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #ccc;padding:6px;vertical-align:top}}th{{background:#eee}}</style>
<h1>AI Response Validation Report</h1><p><b>Generated:</b> {escape(rep['created_at'])}</p>
<p><b>Question:</b> {escape(rep['question'])}</p><p><b>Answer:</b> {escape(rep['answer'])}</p>
<p><b>Support score:</b> {rep['support_score']}% &nbsp; <b>Hallucination risk:</b> {escape(rep['risk'])}</p>
<table><tr><th>Claim</th><th>Status</th><th>Explanation</th><th>Evidence / suggestion</th></tr>{rows}</table>
<p><i>Heuristic risk estimate based on Wikipedia evidence; not a guarantee of truth. Print to PDF from your browser.</i></p>"""
