import pandas as pd
import streamlit as st
from magazyn import (
    DOSTEPNE_CIEZARY,
    KATALOG_SPRZETU,
    dopasuj_obraz_sprzetu,
    generuj_towary,
    podsumowanie_magazynu,
    przyjecie,
    uzupelnij_braki,
    wydanie,
    zbuduj_pelna_nazwe,
)

st.set_page_config(page_title="Magazyn Sprzętu do Ćwiczeń", layout="wide")
st.title("Magazyn sprzętu do ćwiczeń")

# Inicjalizacja danych tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Wskaźniki KPI magazynu
kpi = podsumowanie_magazynu(st.session_state["towary"])
col1, col2, col3 = st.columns(3)
col1.metric("Pozycje asortymentowe", kpi["liczba_pozycji"])
col2.metric("Łącznie sztuk", kpi["laczna_liczba_sztuk"])
col3.metric("Braki (stan = 0)", kpi["braki_zerowe"])

st.divider()

# Galeria sprzętu fitnessowego w aplikacji
st.subheader("Przegląd asortymentu fitness")
kolumny_galerii = st.columns(len(KATALOG_SPRZETU))
for idx, pozycja in enumerate(KATALOG_SPRZETU):
    with kolumny_galerii[idx]:
        st.image(pozycja["obraz_url"], caption=pozycja["nazwa"], use_container_width=True)
        st.caption(f"**{pozycja['kategoria']}** — {pozycja
