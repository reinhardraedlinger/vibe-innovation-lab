# 1. Werkzeugkasten laden
import streamlit as st
import pandas as pd
import numpy as np

# 2. Grundeinstellungen der Webseite
st.set_page_config(page_title="Vibe Innovation Lab", layout="wide")

# 3. Sichtbare Inhalte
st.title("🚀 Vibe Innovation Lab")
st.write("Von der Idee über den Code zur Website oder App.")

# 4. Hinweis-Kasten
st.info("👈 Wähle links ein Tool oder beginne hier zu coden! Test!")

# 5. Arbeitsbereich
# ↓↓↓ Füge unter diesem Kommentar den KI-Code ein ↓↓↓


# 6. MVP: Angebots-Scanner
st.subheader("📄 Angebots-Scanner MVP")

st.write(
    "Lade zwei oder drei Angebotsdateien hoch. "
    "Die App erstellt eine Vergleichstabelle, hebt Auffälligkeiten hervor "
    "und sammelt offene Prüf-Fragen."
)

# 7. Session State initialisieren
if "analysis_done" not in st.session_state:
    st.session_state.analysis_done = False

if "result_table" not in st.session_state:
    st.session_state.result_table = None

if "top_findings" not in st.session_state:
    st.session_state.top_findings = []

if "open_questions" not in st.session_state:
    st.session_state.open_questions = []

if "raw_llm_output" not in st.session_state:
    st.session_state.raw_llm_output = ""

# 8. Hilfsfunktion: Dateiinhalt robust als Text lesen
def read_uploaded_file(uploaded_file):
    """
    Versucht, eine hochgeladene Datei als Text zu lesen.
    Für den MVP behandeln wir PDFs zunächst nicht als echte PDFs,
    sondern lesen nur Textdateien / kopierten Inhalt.
    """
    if uploaded_file is None:
        return ""

    try:
        content = uploaded_file.read()
        return content.decode("utf-8", errors="ignore")
    except Exception:
        return ""

# 9. Hilfsfunktion: Dummy-Analyse für den MVP
def build_demo_analysis(file_names, texts):
    """
    Erstellt eine einfache Demo-Auswertung.
    Diese Version ist absichtlich regelbasiert und ohne API,
    damit die App sofort läuft.
    """
    rows = []
    findings = []
    questions = []

    # Einfache Heuristiken auf Basis typischer Stichworte
    keywords = [
        "Dachstuhl",
        "Aufdachdämmung",
        "Dämmung",
        "Konterlattung",
        "Dachziegel",
        "Dachfenster",
        "Entsorgung",
        "Unterdach",
        "Sondermüll",
        "Baustelleneinrichtung",
        "Regie",
    ]

    # Wir prüfen, ob die Begriffe in den Dateien vorkommen
    for keyword in keywords:
        present = []
        for i, text in enumerate(texts):
            if keyword.lower() in text.lower():
                present.append(file_names[i])

        if len(present) == 0:
            continue
        elif len(present) == 1:
            rows.append(
                {
                    "Position / Thema": keyword,
                    "Datei 1": file_names[0] if len(file_names) > 0 else "",
                    "Datei 2": file_names[1] if len(file_names) > 1 else "",
                    "Datei 3": file_names[2] if len(file_names) > 2 else "",
                    "Status": f"Nur in {present[0]} gefunden",
                    "Risiko": "Mögliche fehlende oder abweichende Leistung",
                }
            )
            findings.append(f"'{keyword}' wurde nur in **{present[0]}** gefunden.")
            questions.append(f"Ist '{keyword}' in allen Angeboten enthalten oder fehlt es teilweise?")
        else:
            rows.append(
                {
                    "Position / Thema": keyword,
                    "Datei 1": file_names[0] if len(file_names) > 0 else "",
                    "Datei 2": file_names[1] if len(file_names) > 1 else "",
                    "Datei 3": file_names[2] if len(file_names) > 2 else "",
                    "Status": f"In {len(present)} Datei(en) gefunden",
                    "Risiko": "Inhalt manuell auf Preis / Umfang prüfen",
                }
            )

    # Falls gar nichts gefunden wurde, trotzdem sinnvollen Fallback liefern
    if len(rows) == 0:
        rows.append(
            {
                "Position / Thema": "Keine Keywords erkannt",
                "Datei 1": file_names[0] if len(file_names) > 0 else "",
                "Datei 2": file_names[1] if len(file_names) > 1 else "",
                "Datei 3": file_names[2] if len(file_names) > 2 else "",
                "Status": "Noch keine automatische Struktur erkannt",
                "Risiko": "Texte evtl. zu unstrukturiert oder PDF-Inhalt nicht extrahiert",
            }
        )
        findings.append("Die Demo hat keine typischen Vergleichs-Begriffe erkannt.")
        questions.append("Sind die Dateien als Text lesbar oder müssten Inhalte manuell eingefügt werden?")

    return pd.DataFrame(rows), findings[:5], questions[:5]

# 10. Eingabebereich
left_col, right_col = st.columns([1, 1])

with left_col:
    st.markdown("### Upload")
    uploaded_files = st.file_uploader(
        "Angebote hochladen (2 bis 3 Dateien)",
        type=["txt", "md", "csv", "pdf"],
        accept_multiple_files=True,
    )

    st.markdown("### Optional: Ausschreibung / Soll-Struktur")
    reference_text = st.text_area(
        "Hier könnt ihr die Ausschreibung oder Soll-Positionen einfügen",
        height=180,
        placeholder="z. B. Pos. 1 Dachstuhl, Pos. 2 Dämmung, Pos. 3 Dachziegel ...",
    )

    run_analysis = st.button("🔍 Analyse starten", type="primary", use_container_width=True)

with right_col:
    st.markdown("### Prompt / Logik")
    st.caption(
        "Diese MVP-Version läuft absichtlich ohne externe KI-API. "
        "Sie zeigt bereits den Nutzerfluss und eine erste Vergleichslogik."
    )

    st.text_area(
        "Verwendete Analyse-Idee",
        value=(
            "1. Dokumente einlesen\n"
            "2. Nach typischen Leistungsbegriffen suchen\n"
            "3. Unterschiede / fehlende Themen markieren\n"
            "4. Top-Auffälligkeiten und Prüf-Fragen ausgeben\n"
        ),
        height=180,
        disabled=True,
    )

# 11. Analyse ausführen
if run_analysis:
    if not uploaded_files or len(uploaded_files) < 2:
        st.error("Bitte lade mindestens 2 Dateien hoch.")
    else:
        file_names = [f.name for f in uploaded_files[:3]]
        texts = [read_uploaded_file(f) for f in uploaded_files[:3]]

        # Referenztext an alle Texte anhängen, damit die Demo mehr Kontext hat
        if reference_text.strip():
            texts = [t + "\n\nSOLL-STRUKTUR:\n" + reference_text for t in texts]

        result_df, findings, questions = build_demo_analysis(file_names, texts)

        st.session_state.result_table = result_df
        st.session_state.top_findings = findings
        st.session_state.open_questions = questions
        st.session_state.raw_llm_output = "\n".join(findings + questions)
        st.session_state.analysis_done = True

# 12. Ergebnisse anzeigen
st.divider()
st.markdown("## Ergebnisse")

if st.session_state.analysis_done and st.session_state.result_table is not None:
    result_col_1, result_col_2 = st.columns([2, 1])

    with result_col_1:
        st.markdown("### Vergleichstabelle")
        st.dataframe(st.session_state.result_table, use_container_width=True)

    with result_col_2:
        st.markdown("### Top Auffälligkeiten")
        if st.session_state.top_findings:
            for item in st.session_state.top_findings:
                st.warning(item)
        else:
            st.info("Noch keine Auffälligkeiten erkannt.")

    st.markdown("### Offene Fragen für die menschliche Prüfung")
    if st.session_state.open_questions:
        for question in st.session_state.open_questions:
            st.write(f"- {question}")
    else:
        st.info("Noch keine offenen Fragen erkannt.")

    st.markdown("### Roh-Ausgabe / Debug")
    st.text_area(
        "Interne Ausgabe",
        value=st.session_state.raw_llm_output,
        height=180,
    )

else:
    st.info("Noch keine Analyse durchgeführt. Lade 2 bis 3 Dateien hoch und klicke auf 'Analyse starten'.")
