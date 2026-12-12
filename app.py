import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie, podsumowanie_magazynu

st.set_page_config(page_title="Magazyn Sprzętu do Ćwiczeń", layout="centered")
st.title("Magazyn sprzętu do ćwiczeń")

# Inicjalizacja danych tylko raz na sesję użytkownika
if "towary" not in st.session_state:
    st.session_state["towary"] = generuj_towary(seed=42)

# Dodatkowa funkcja: wskaźniki KPI magazynu
kpi = podsumowanie_magazynu(st.session_state["towary"])
col1, col2, col3 = st.columns(3)
col1.metric("Pozycje asortymentowe", kpi["liczba_pozycji"])
col2.metric("Łącznie sztuk", kpi["laczna_liczba_sztuk"])
col3.metric("Pozycje ze stanem 0", kpi["braki_zerowe"])

st.subheader("Operacja magazynowa")

with st.form("formularz_operacji", clear_on_submit=True):
    towar = st.text_input("Towar", placeholder="np. Kettlebell 16 kg")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.radio("Operacja", ["Przyjęcie", "Wydanie"], horizontal=True)
    zatwierdz = st.form_submit_button("Wykonaj operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Przyjęto {int(ilosc)} szt. towaru: {towar.strip()}.")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], towar, int(ilosc)
            )
            st.success(f"Wydano {int(ilosc)} szt. towaru: {towar.strip()}.")
        st.rerun()
    except ValueError as blad:
        st.error(str(blad))

st.subheader("Aktualny stan magazynu")
tylko_zerowe = st.checkbox("Pokaż tylko towary ze stanem 0 (braki)")

df_do_wyswietlenia = st.session_state["towary"]
if tylko_zerowe:
    df_do_wyswietlenia = df_do_wyswietlenia[df_do_wyswietlenia["liczba"] == 0]

st.dataframe(df_do_wyswietlenia, width="stretch", hide_index=True)
