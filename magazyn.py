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

# Katalog przykładowych sprzętów fitness wraz z opisem i linkiem do zdjęcia poglądowego
KATALOG_SPRZETU = [
    {
        "nazwa": "Kettlebell",
        "kategoria": "Wolne ciężary",
        "opis": "Odważnik żeliwny do treningu siłowego i kondycyjnego.",
        "obraz_url": "https://images.unsplash.com/photo-1517963879433-6ad2b056d712?w=600",
    },
    {
        "nazwa": "Gryf olimpijski",
        "kategoria": "Wolne ciężary",
        "opis": "Stalowy gryf 220 cm o średnicy tulei 50 mm.",
        "obraz_url": "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=600",
    },
    {
        "nazwa": "Hantla regulowana",
        "kategoria": "Wolne ciężary",
        "opis": "Kompaktowa hantla z systemem szybkiej zmiany obciążenia.",
        "obraz_url": "https://images.unsplash.com/photo-1583454110551-21f2fa2afe61?w=600",
    },
    {
        "nazwa": "Mata treningowa NBR",
        "kategoria": "Fitness i stretching",
        "opis": "Antypoślizgowa mata amortyzująca do ćwiczeń na podłodze.",
        "obraz_url": "https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?w=600",
    },
]


def dopasuj_obraz_sprzetu(nazwa: str) -> str:
    """Dopasowuje URL zdjęcia poglądowego na podstawie słów kluczowych w nazwie towaru."""
    nazwa_mala = nazwa.lower()
    if "kettlebell" in nazwa_mala:
        return "https://images.unsplash.com/photo-1517963879433-6ad2b056d712?w=300"
    if "gryf" in nazwa_mala or "talerz" in nazwa_mala:
        return "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=300"
    if "hantl" in nazwa_mala:
        return "https://images.unsplash.com/photo-1583454110551-21f2fa2afe61?w=300"
    return "https://images.unsplash.com/photo-1601925260368-ae2f83cf8b7f?w=300"


def zbuduj_pelna_nazwe(nazwa: str, ciezar: str) -> str:
    """Łączy nazwę bazową sprzętu z wybranym ciężarem w jednolitą nazwę pozycji."""
    nazwa_czysta = nazwa.strip()
    if not nazwa_czysta:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if ciezar and ciezar != "Bez ciężaru":
        return f"{nazwa_czysta} ({ciezar})"
    return nazwa_czysta


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje początkowy stan magazynu sprzętu do ćwiczeń z kolumnami 'nazwa' i 'liczba'."""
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
    """Automatyczna dostawa dla wszystkich pozycji ze stanem 0."""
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
