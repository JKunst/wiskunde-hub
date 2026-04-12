"""Wiskunde Hub – Collaborative maths curriculum & task platform."""
import streamlit as st

st.set_page_config(
    page_title="Wiskunde Hub",
    page_icon="W",
    layout="wide",
)

st.title("Wiskunde Hub")
st.markdown(
    """
    Welkom! Gebruik het menu links om te navigeren.

    | Pagina | Doel |
    |---|---|
    | **Curriculum** | Overzicht en volgorde van onderwerpen per stream |
    | **BTC Taken** | Takenbank (Building Thinking Classrooms) |
    | **Toetsen** | Toetsen samenstellen en exporteren naar Word |
    | **Jaarprogramma** | Weekplanning per stream voor 2026-2027 |
    | **Vaardigheden** | I do You do |
	
""")
st.info("Selecteer links een pagina om te beginnen.")
