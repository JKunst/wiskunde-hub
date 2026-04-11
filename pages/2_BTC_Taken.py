"""Taken – Building Thinking Classrooms task bank with teacher ratings."""
import streamlit as st
import yaml
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.filters import sidebar_filters, STREAMS

st.set_page_config(page_title="BTC Taken", layout="wide")
st.title("BTC Taken – Thinking Classrooms")

# --- Pepper icons for difficulty ---
PEPPER = '<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 16 16" style="vertical-align:middle;"><path d="M9.5 1.5c.3 0 .6.2.7.5.2.5 0 1-.3 1.3-.1.1-.2.2-.2.4 0 .3.2.5.5.5h.3c.8 0 1.5.7 1.5 1.5 0 .4-.2.8-.4 1.1C10.4 8.5 9 11 7.5 13c-.4.5-.9.8-1.5.8-1.1 0-2-.6-2.5-1.5C2.5 10.5 2 8 2.5 6c.3-1.2 1-2.2 2-2.8.5-.3 1-.5 1.5-.5.3 0 .5-.1.7-.3.3-.3.5-.7.5-1.1 0-.5.3-.8.5-.8z" fill="#cc0000"/><path d="M9.2 2.3c0-.2.1-.3.3-.3s.3.1.3.3c0 .3-.1.5-.2.7-.2.2-.3.5-.3.8 0 .6.4 1 1 1h.3c.5 0 1 .4 1 1 0 .3-.1.5-.3.8" fill="none" stroke="#006600" stroke-width=".8"/></svg>'


def peppers(level):
    n = int(level) if level else 0
    return PEPPER * max(n, 0)

sel = sidebar_filters(key_prefix="tak_")

# --- Paths ---
TAKEN_DIR = Path(__file__).resolve().parent.parent / "data" / "taken"
RATINGS_FILE = Path(__file__).resolve().parent.parent / "data" / "ratings.yaml"


# --- Ratings helpers ---
def load_ratings() -> dict:
    if RATINGS_FILE.exists():
        with open(RATINGS_FILE, encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}


def save_ratings(ratings: dict):
    with open(RATINGS_FILE, "w", encoding="utf-8") as f:
        yaml.dump(ratings, f, allow_unicode=True, sort_keys=False)


def avg_rating(ratings: dict, task_file: str) -> float:
    vals = ratings.get(task_file, [])
    return sum(vals) / len(vals) if vals else 0.0


def rating_count(ratings: dict, task_file: str) -> int:
    return len(ratings.get(task_file, []))


def rating_to_color(avg: float) -> str:
    """Map 0-5 rating to white→green gradient."""
    if avg <= 0:
        return "#ffffff"
    # Interpolate from light gray to strong green
    t = min(avg / 5.0, 1.0)
    r = int(255 - t * 135)  # 255 → 120
    g = int(255 - t * 55)   # 255 → 200
    b = int(255 - t * 155)  # 255 → 100
    return f"#{r:02x}{g:02x}{b:02x}"


# --- Load tasks ---
tasks = []
if TAKEN_DIR.exists():
    for f in sorted(TAKEN_DIR.glob("*.yaml")):
        with open(f, encoding="utf-8") as fh:
            task = yaml.safe_load(fh)
            if task:
                task["_file"] = f.name
                tasks.append(task)

ratings = load_ratings()

# Filter tasks matching current stream
matching = [t for t in tasks if sel.code in t.get("streams", [])]

# --- Chapter filter ---
onderwerpen = sorted(set(t.get("onderwerp", "Overig") for t in matching))
if onderwerpen:
    gekozen = st.multiselect(
        "Filter op hoofdstuk",
        onderwerpen,
        default=onderwerpen,
    )
    matching = [t for t in matching if t.get("onderwerp", "Overig") in gekozen]

# Sort by average rating (highest first)
matching.sort(key=lambda t: avg_rating(ratings, t["_file"]), reverse=True)

st.subheader(f"Taken voor {sel.label}")
st.caption(f"{len(matching)} taken gevonden (van {len(tasks)} totaal)")

if not matching:
    st.info("Nog geen taken voor deze stream. Voeg YAML-bestanden toe in `data/taken/`.")
else:
    for task in matching:
        task_file = task["_file"]
        avg = avg_rating(ratings, task_file)
        count = rating_count(ratings, task_file)
        bg_color = rating_to_color(avg)

        # Card with colored background
        st.markdown(
            f"""<div style="
                background-color: {bg_color};
                border: 1px solid #ddd;
                border-radius: 8px;
                padding: 4px 12px;
                margin-bottom: 4px;
            ">
                <strong>{task.get('titel', 'Naamloos')}</strong>
                &nbsp;|&nbsp; {task.get('onderwerp', '–')}
                &nbsp;|&nbsp; {peppers(task.get('moeilijkheid', 0))}
                &nbsp;|&nbsp; Beoordeling: {avg:.1f}/5 ({count}x)
            </div>""",
            unsafe_allow_html=True,
        )

        with st.expander(f"Details: {task.get('titel', 'Naamloos')}"):
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown(task.get("beschrijving", "*Geen beschrijving*"))
                if task.get("opgave"):
                    st.markdown("**Opgave:**")
                    st.markdown(task["opgave"])
            with col2:
                st.markdown("**Meta**")
                st.write(f"Type: {task.get('type', '–')}")
                st.markdown(f"Moeilijkheid: {peppers(task.get('moeilijkheid', 0))}", unsafe_allow_html=True)
                st.write(f"Onderwerp: {task.get('onderwerp', '–')}")
                streams = ", ".join(task.get("streams", []))
                st.write(f"Streams: {streams}")

            if task.get("hints"):
                st.markdown("**Hints:**")
                for hint in task["hints"]:
                    st.markdown(f"- {hint}")

            # --- PDF export ---
            if st.button("Exporteer naar PDF", key=f"pdf_{task_file}"):
                try:
                    from utils.export_pdf import export_task_pdf
                    pdf_bytes = export_task_pdf(task)
                    st.download_button(
                        "Download PDF",
                        data=pdf_bytes,
                        file_name=f"{task_file.replace('.yaml', '')}.pdf",
                        mime="application/pdf",
                        key=f"dl_pdf_{task_file}",
                    )
                except Exception as e:
                    st.error(f"Fout bij PDF export: {e}")

            # --- Rating widget ---
            st.markdown("---")
            st.markdown("**Beoordeel deze taak:**")
            rating_col1, rating_col2 = st.columns([2, 3])
            with rating_col1:
                score = st.select_slider(
                    "Score",
                    options=[1, 2, 3, 4, 5],
                    value=3,
                    key=f"rate_{task_file}",
                    label_visibility="collapsed",
                )
            with rating_col2:
                if st.button("Beoordeling opslaan", key=f"save_rate_{task_file}"):
                    if task_file not in ratings:
                        ratings[task_file] = []
                    ratings[task_file].append(score)
                    save_ratings(ratings)
                    st.success(f"Beoordeling ({score}/5) opgeslagen!")
                    st.rerun()

            if count > 0:
                st.caption(
                    f"Huidige beoordelingen: {ratings.get(task_file, [])} "
                    f"(gem. {avg:.1f})"
                )

# --- Quick-add form ---
st.markdown("---")
with st.expander("+ Nieuwe taak toevoegen"):
    st.caption("Vult een nieuw YAML-bestand in `data/taken/`")
    with st.form("new_task"):
        titel = st.text_input("Titel")
        onderwerp = st.text_input("Onderwerp")
        beschrijving = st.text_area("Beschrijving")
        opgave = st.text_area("Opgave (gebruik $...$ voor formules, bv. $f(x) = x^2 + 3$)")
        type_keuze = st.selectbox("Type", [
            "denktaak", "oefening", "onderzoek", "modelleren", "bewijs",
        ])
        moeilijkheid = st.select_slider(
            "Moeilijkheid", options=[1, 2, 3], value=2
        )
        gekozen_streams = st.multiselect("Streams", STREAMS, default=[sel.code])
        hints = st.text_area("Hints (een per regel)")
        submitted = st.form_submit_button("Opslaan")

        if submitted and titel:
            slug = titel.lower().replace(" ", "_")[:40]
            new_task = {
                "titel": titel,
                "onderwerp": onderwerp,
                "beschrijving": beschrijving,
                "opgave": opgave,
                "type": type_keuze,
                "moeilijkheid": moeilijkheid,
                "streams": gekozen_streams,
                "hints": [h.strip() for h in hints.split("\n") if h.strip()],
            }
            out_path = TAKEN_DIR / f"{slug}.yaml"
            with open(out_path, "w", encoding="utf-8") as fh:
                yaml.dump(new_task, fh, allow_unicode=True, sort_keys=False)
            st.success(f"Taak opgeslagen: `{out_path.name}`")
            st.rerun()
        elif submitted:
            st.error("Titel is verplicht.")
