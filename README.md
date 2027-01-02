# Cognitive Big Data

Materiały do laboratoriów z przetwarzania dużych zbiorów danych dla studentów kognitywistyki.

Każde laboratorium zaczyna się od pytania z badań nad poznaniem i odpowiada na nie na rzeczywistych, otwartych danych, najczęściej z badań naukowych. Kurs prowadzi krok po kroku: od pierwszego wczytania małej tabeli do zapytań na milionach wierszy, formatów kolumnowych i języka SQL.

> **Stan:** materiały są w przygotowaniu. Dostępne są Lab00 (przygotowanie komputera i pierwsze kroki w JupyterLab), Lab01 (efekt Stroopa), Lab02 (fałszywe wspomnienia), Lab03 (rotacja umysłowa), Lab04 (mądrość tłumu), Lab05 (słownictwo małych dzieci), Lab06 (emocje w ocenach słów), Lab07 (ruchy oczu przy czytaniu), Lab08 (kierunek rysowania koła) i Lab09 (pewność własnych odpowiedzi w wielu badaniach); kolejne laboratoria powstają.

## Dla kogo

Materiały są pisane dla osób, które nie programowały i nie korzystały z terminala. Każde nowe pojęcie i polecenie oraz każdy fragment kodu są objaśniane przy pierwszym użyciu.

## Czego potrzebujesz

- Komputer z systemem **Windows** albo **Linux** na typowym procesorze PC (x86-64). macOS i Windows na procesorach ARM nie są oficjalnie wspierane.
- Połączenie z internetem przy pierwszym przygotowaniu komputera. Pobierane są wtedy Python i potrzebne pakiety. Później materiały działają bez internetu, z dwoma wyjątkami: przy pierwszym uruchomieniu Lab06 pobiera od wydawcy arkusz z danymi (ok. 3,8 MB), a Lab08 — plik z rysunkami (40,4 MB) z wydania danych kursu na GitHubie.
- Nie trzeba znać Gita ani samodzielnie instalować Pythona. Środowiskiem zarządza narzędzie [uv](https://docs.astral.sh/uv/).

Instrukcja przygotowania komputera krok po kroku: [Lab00 — Przygotowanie komputera i pierwsze uruchomienie](labs/lab00/README.md).

## Zawartość repozytorium

| Ścieżka | Zawartość |
|---|---|
| `labs/` | laboratoria: notebooki i dane (w przygotowaniu) |
| `labs/concepts.ipynb` | indeks pojęć: odsyłacze do miejsc, w których laboratoria wyjaśniają pojęcia |
| `scripts/` | skrypty, którymi autorzy materiałów przygotowują dane do laboratoriów (studenci ich nie uruchamiają) |
| `pyproject.toml`, `uv.lock` | opis środowiska: wersja Pythona i pakietów |
| `tests/` | testy automatyczne materiałów |
| `experiments/` | eksperymenty techniczne autorów materiałów |

## Licencje

- **Kod** (komórki kodu w notebookach, skrypty, testy) — licencja MIT, plik [`LICENSE`](LICENSE).
- **Autorskie materiały dydaktyczne** (teksty, komórki Markdown w notebookach, instrukcje, ilustracje) — licencja Creative Commons Uznanie autorstwa 4.0 Międzynarodowa (CC BY 4.0), plik [`LICENSE-CC-BY-4.0.txt`](LICENSE-CC-BY-4.0.txt). Przy ponownym wykorzystaniu materiałów podaj autora, źródło i link do licencji oraz zaznacz wprowadzone zmiany, np.: „Michał Maj, *Cognitive Big Data*, https://github.com/michalmaj/cognitive-big-data, CC BY 4.0”.
- **Dane z zewnętrznych źródeł** mają własne licencje i warunki użycia, opisane w pliku `DATASET.md` w katalogu danych każdego laboratorium. Licencje MIT i CC BY 4.0 tego repozytorium nie obejmują tych danych. Danych do Lab06 repozytorium nie zawiera: notebook pobiera je bezpośrednio od wydawcy na komputer osoby, która z niego korzysta (opis w pliku [`labs/lab06/data/DATASET.md`](labs/lab06/data/DATASET.md)). Duży plik z danymi do Lab08 nie wchodzi do archiwum z materiałami: leży w wydaniu danych kursu na GitHubie, a notebook pobiera go przy pierwszym uruchomieniu (opis w pliku [`labs/lab08/data/DATASET.md`](labs/lab08/data/DATASET.md)).
