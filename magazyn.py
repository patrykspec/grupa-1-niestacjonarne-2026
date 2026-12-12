import random
import pandas as pd


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje początkowy stan magazynu sprzętu do ćwiczeń."""
    rng = random.Random(seed)
    nazwy_towarow = [
        "Gryf olimpijski 20 kg",
        "Talerz żeliwny 10 kg",
        "Talerz żeliwny 20 kg",
        "Hantla regulowana 24 kg",
        "Kettlebell 16 kg",
        "Mata treningowa NBR",
        "Guma oporowa Power Band",
        "Skakanka stalowa łożyskowana",
    ]
    dane = [
        {"nazwa": nazwa, "liczba": rng.randint(2, 25)}
        for nazwa in nazwy_towarow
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


def podsumowanie_magazynu(df: pd.DataFrame) -> dict:
    """Dodatkowa funkcja: zwraca podstawowe wskaźniki stanu magazynu (KPI)."""
    return {
        "liczba_pozycji": int(len(df)),
        "laczna_liczba_sztuk": int(df["liczba"].sum()),
        "braki_zerowe": int((df["liczba"] == 0).sum()),
    }
