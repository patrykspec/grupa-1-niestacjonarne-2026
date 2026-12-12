import random
import pandas as pd

# Słownik dostępnych ciężarów (wariantów wagowych) dla sprzętu
DOSTEPNE_CIEZARY = [
    "Bez ciężaru",
    "2 kg",
    "4 kg",
    "8 kg",
    "10 kg",
    "12 kg",
    "16 kg",
    "20 kg",
    "24 kg",
    "32 kg",
]


def zbuduj_pelna_nazwe(nazwa: str, ciezar: str) -> str:
    """Łączy nazwę bazową sprzętu z wybranym ciężarem w jednolitą nazwę pozycji."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if ciezar and ciezar != "Bez ciężaru":
        return f"{nazwa_czysta} ({ciezar})"
    return nazwa_czysta


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje początkowy stan magazynu sprzętu do ćwiczeń z przypisanym ciężarem."""
    rng = random.Random(seed)
    poczatkowy_asortyment = [
        ("Gryf olimpijski", "20 kg"),
        ("Talerz żeliwny", "10 kg"),
        ("Talerz żeliwny", "20 kg"),
        ("Hantla regulowana", "24 kg"),
        ("Kettlebell", "16 kg"),
        ("Piłka lekarska", "8 kg"),
        ("Mata treningowa NBR", "Bez ciężaru"),
        ("Skakanka stalowa łożyskowana", "Bez ciężaru"),
    ]
    dane = [
        {
            "nazwa": zbuduj_pelna_nazwe(nazwa, ciezar),
            "liczba": rng.randint(2, 25),
        }
        for nazwa, ciezar in poczatkowy_asortyment
    ]
    df = pd.DataFrame(dane)
    df["nazwa"] = df["nazwa"].astype("string")
    df["liczba"] = df["liczba"].astype("int64")
    return df


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Przyjmuje n sztuk towaru do magazynu (dodaje nowy wiersz, jeśli towaru nie ma)."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Liczba sztuk do przyjęcia musi wynosić co najmniej 1.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if maska.any():
        indeks = nowy_df.index[maska][0]
        nowy_df.loc[indeks, "liczba"] = int(nowy_df.loc[indeks, "liczba"]) + int(n)
    else:
        nowy_wiersz = pd.DataFrame({"nazwa": [nazwa_czysta], "liczba": [int(n)]})
        nowy_wiersz["nazwa"] = nowy_wiersz["nazwa"].astype("string")
        nowy_wiersz["liczba"] = nowy_wiersz["liczba"].astype("int64")
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Wydaje n sztuk towaru z magazynu. Zgłasza ValueError przy braku lub za małym stanie."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n < 1:
        raise ValueError("Liczba sztuk do wydania musi wynosić co najmniej 1.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"].str.lower() == nazwa_czysta.lower()

    if not maska.any():
        raise ValueError(f"Towaru '{nazwa_czysta}' nie ma w magazynie.")

    indeks = nowy_df.index[maska][0]
    aktualny_stan = int(nowy_df.loc[indeks, "liczba"])

    if aktualny_stan < n:
        raise ValueError(
            f"Za mały stan towaru '{nowy_df.loc[indeks, 'nazwa']}'. "
            f"Dostępne: {aktualny_stan} szt., próba wydania: {n} szt."
        )

    nowy_df.loc[indeks, "liczba"] = aktualny_stan - int(n)
    return nowy_df


def uzupelnij_braki(df: pd.DataFrame, ilosc_dostawy: int = 10) -> tuple[pd.DataFrame, int]:
    """
    Dodatkowa funkcja: automatyczna dostawa dla wszystkich pozycji ze stanem 0.
    Zwraca zaktualizowany DataFrame oraz liczbę uzupełnionych pozycji.
    """
    if ilosc_dostawy < 1:
        raise ValueError("Ilość w dostawie uzupełniającej musi wynosić co najmniej 1.")

    nowy_df = df.copy()
    maska_brakow = nowy_df["liczba"] == 0
    liczba_brakow = int(maska_brakow.sum())

    if liczba_brakow == 0:
        raise ValueError("Brak towarów ze stanem 0 – magazyn nie wymaga pilnej dostawy.")

    nowy_df.loc[maska_brakow, "liczba"] = int(ilosc_dostawy)
    return nowy_df, liczba_brakow


def podsumowanie_magazynu(df: pd.DataFrame) -> dict:
    """Zwraca podstawowe wskaźniki stanu magazynu (KPI)."""
    return {
        "liczba_pozycji": int(len(df)),
        "laczna_liczba_sztuk": int(df["liczba"].sum()),
        "braki_zerowe": int((df["liczba"] == 0).sum()),
    }
