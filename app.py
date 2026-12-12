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
        st.image(pozycja["obraz_url"], caption=pozycja["nazwa"], width="stretch")
        st.caption(f"**{pozycja['kategoria']}** — {pozycja['opis']}")

st.divider()

# Lewa kolumna: operacje i dostawy | Prawa kolumna: wykresy stanu magazynu
lewa_kol, prawa_kol = st.columns([1, 1.2])

with lewa_kol:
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

with prawa_kol:
    st.subheader("Wykresy stanu magazynu")
    df_wykres = st.session_state["towary"].copy()

    # Wykres 1: Liczba sztuk na każdą pozycję w magazynie
    st.caption("Stan ilościowy według pozycji asortymentowej (szt.)")
    st.bar_chart(
        df_wykres.set_index("nazwa")["liczba"],
        color="#2E86C1",
        horizontal=True,
    )

    # Wykres 2: Struktura dostępności zapasów (Brak / Niski stan <= 5 / Optymalny > 5)
    def klasyfikuj_stan(sztuki: int) -> str:
        if sztuki == 0:
            return "Brak (0 szt.)"
        if sztuki <= 5:
            return "Niski stan (1-5 szt.)"
        return "Optymalny (> 5 szt.)"

    statusy = df_wykres["liczba"].apply(klasyfikuj_stan).value_counts()
    df_statusy = pd.DataFrame(
        {
            "Status zapasu": ["Brak (0 szt.)", "Niski stan (1-5 szt.)", "Optymalny (> 5 szt.)"],
            "Liczba pozycji": [
                int(statusy.get("Brak (0 szt.)", 0)),
                int(statusy.get("Niski stan (1-5 szt.)", 0)),
                int(statusy.get("Optymalny (> 5 szt.)", 0)),
            ],
        }
    ).set_index("Status zapasu")

    st.caption("Liczba pozycji według statusu dostępności")
    st.bar_chart(df_statusy, color="#28B463")

st.divider()

# Tabela z miniaturami obrazków, paskiem postępu stanu oraz filtrem braków
st.subheader("Tabela stanu magazynu")
tylko_zerowe = st.checkbox("Pokaż tylko towary ze stanem 0 (braki)")

df_widok = st.session_state["towary"].copy()
if tylko_zerowe:
    df_widok = df_widok[df_widok["liczba"] == 0]

# Dodajemy kolumny wizualne wyłącznie do wyświetlania (w session_state zostają czyste kolumny)
df_widok["podglad"] = df_widok["nazwa"].apply(dopasuj_obraz_sprzetu)
df_widok["poziom_zapasu"] = df_widok["liczba"]

maks_stan = max(int(st.session_state["towary"]["liczba"].max()), 25)

st.dataframe(
    df_widok[["podglad", "nazwa", "liczba", "poziom_zapasu"]],
    column_config={
        "podglad": st.column_config.ImageColumn("Zdjęcie", width="small"),
        "nazwa": st.column_config.TextColumn("Towar (z ciężarem)"),
        "liczba": st.column_config.NumberColumn("Stan (szt.)", format="%d szt."),
        "poziom_zapasu": st.column_config.ProgressColumn(
            "Wizualizacja zapasu",
            min_value=0,
            max_value=maks_stan,
            format="%d",
        ),
    },
    width="stretch",
    hide_index=True,
)
