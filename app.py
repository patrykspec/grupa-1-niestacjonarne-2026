import streamlit as st
from magazyn import (
    DOSTEPNE_CIEZARY,
    generuj_towary,
    przyjecie,
    uzupelnij_braki,
    wydanie,
    zbuduj_pelna_nazwe,
    podsumowanie_magazynu,
)

st.set_page_config(page_title="Magazyn Sprzętu do Ćwiczeń", layout="centered")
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

st.subheader("Operacja magazynowa")

with st.form("formularz_operacji", clear_on_submit=True):
    col_nazwa, col_ciezar = st.columns([2, 1])
    with col_nazwa:
        towar_bazowy = st.text_input("Towar", placeholder="np. Kettlebell")
    with col_ciezar:
        ciezar = st.selectbox("Ciężar", options=DOSTEPNE_CIEZARY, index=0)

    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.radio("Operacja", ["Przyjęcie", "Wydanie"], horizontal=True)
    zatwierdz = st.form_submit_button("Wykonaj operację")

if zatwierdz:
    try:
        pelna_nazwa = zbuduj_pelna_nazwe(towar_bazowy, ciezar)
        if operacja == "Przyjęcie":
            st.session_state["towary"] = przyjecie(
                st.session_state["towary"], pelna_nazwa, int(ilosc)
            )
            st.success(f"Przyjęto {int(ilosc)} szt. towaru: {pelna_nazwa}.")
        else:
            st.session_state["towary"] = wydanie(
                st.session_state["towary"], pelna_nazwa, int(ilosc)
            )
            st.success(f"Wydano {int(ilosc)} szt. towaru: {pelna_nazwa}.")
        st.rerun()
    except ValueError as blad:
        st.error(str(blad))

# Sekcja dostawy towarów brakujących w magazynie (stan = 0)
st.subheader("Dostawa towarów brakujących")
braki_df = st.session_state["towary"][st.session_state["towary"]["liczba"] == 0]

if braki_df.empty:
    st.info("Wszystkie pozycje są aktualnie dostępne (brak towarów ze stanem 0).")
else:
    st.warning(f"Liczba pozycji oczekujących na dostawę: {len(braki_df)}")
    with st.form("formularz_dostawy_brakow"):
        ilosc_uzupelnienia = st.number_input(
            "Liczba sztuk w dostawie dla każdego brakującego towaru",
            min_value=1,
            step=1,
            value=10,
        )
        wyslij_dostawe = st.form_submit_button("Uzupełnij wszystkie braki")

    if wyslij_dostawe:
        try:
            nowy_df, ile_pozycji = uzupelnij_braki(
                st.session_state["towary"], int(ilosc_uzupelnienia)
            )
            st.session_state["towary"] = nowy_df
            st.success(
                f"Zrealizowano dostawę: uzupełniono {ile_pozycji} brakujących pozycji "
                f"(po {int(ilosc_uzupelnienia)} szt.)."
            )
            st.rerun()
        except ValueError as blad:
            st.error(str(blad))

st.subheader("Aktualny stan magazynu")
tylko_zerowe = st.checkbox("Pokaż tylko towary ze stanem 0 (braki)")

df_do_wyswietlenia = st.session_state["towary"]
if tylko_zerowe:
    df_do_wyswietlenia = df_do_wyswietlenia[df_do_wyswietlenia["liczba"] == 0]

st.dataframe(df_do_wyswietlenia, width="stretch", hide_index=True)
