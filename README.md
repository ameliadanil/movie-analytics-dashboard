# Movie Analytics Dashboard

Aplikacja analityczna wykonana w Streamlit. Dashboard analizuje popularność, oceny i wyniki finansowe wybranych filmów na podstawie lokalnego pliku CSV.

## Co pokazuje aplikacja?

- liczbę filmów po zastosowaniu filtrów,
- średnią ocenę widzów,
- średni przychód globalny,
- średni zysk,
- trendy ocen w czasie,
- porównanie ocen krytyków i widzów,
- ranking gatunków i studiów,
- rozkład ocen i przychodów,
- korelacje między zmiennymi liczbowymi.

## Źródło danych

Dane znajdują się w pliku:

`data/movies.csv`

Plik zawiera realne informacje o filmach: tytuł, rok, gatunek, studio, oceny widzów i krytyków, czas trwania, budżet, przychód globalny oraz liczbę głosów. Dane zostały przygotowane jako lokalny dataset CSV do celów edukacyjnych i analitycznych.

## Czyszczenie danych

W aplikacji wykonano m.in.:

- usuwanie duplikatów,
- konwersję typów liczbowych,
- obsługę brakujących wartości,
- utworzenie kolumn pochodnych: zysk, ROI, dekada, różnica ocen, grupy ocen i przychodów.

## Wykorzystane technologie

- Python
- Streamlit
- pandas
- Plotly
- NumPy

## Uruchomienie lokalne

```bash
pip install -r requirements.txt
python -m streamlit run app.py
```

## Struktura projektu

```text
movie-analytics-dashboard/
├── app.py
├── requirements.txt
├── README.md
└── data/
    └── movies.csv
```

## Deployment

Aplikację można wdrożyć przez Streamlit Community Cloud:

1. Utwórz publiczne repozytorium na GitHubie.
2. Wrzuć pliki projektu.
3. Wejdź na Streamlit Cloud.
4. Wybierz repozytorium i plik główny `app.py`.
5. Kliknij Deploy.
