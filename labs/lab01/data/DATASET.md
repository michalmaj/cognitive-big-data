# Dane Lab01: zadanie Stroopa

Wyniki zadania Stroopa wykonanego przez studentów kursu wprowadzenia do psychologii. Dane udostępnił Daniel Lakens.

## Pliki

| Plik | Opis |
|---|---|
| `stroop.csv` | Plik używany w notebooku Lab01. Kolumny są rozdzielone przecinkami. |
| `raw/stroop.csv` | Oryginalny plik z repozytorium autora. Mimo rozszerzenia `.csv` kolumny są rozdzielone spacjami. |
| `LICENSE` | Licencja danych (MIT) z repozytorium autora. |

Rozmiary i sumy kontrolne SHA-256 obu plików z danymi są w pliku [`labs/data-manifest.json`](../../data-manifest.json).

## Źródło

- Repozytorium: <https://github.com/Lakens/Stroop>, commit [`41e6d1c`](https://github.com/Lakens/Stroop/tree/41e6d1c32177435a0f753a934f621c8d46ee1e3c) z 18 czerwca 2018 r., plik `stroop.csv`.
- Autor: Daniel Lakens.
- Strona z zadaniem, podana przez autora: <http://faculty.washington.edu/chudler/java/ready.html>.
- Dane nie mają osobnej publikacji ani identyfikatora DOI.
- Pobrano i sprawdzono: 21 grudnia 2026 r.

Opis badania z pliku README autora (cytat):

> Students in an introduction to psychology course completed an online Stroop task (http://faculty.washington.edu/chudler/java/ready.html) and named the colors in congruent trials (e.g., the word 'red' written in a red font) and incongruent trials (e.g., the word 'red' written in a green font). The time they took to name all words was self-reported in seconds (e.g., 21.3 seconds) for both the congruent and incongruent blocks.

Tłumaczenie: Studenci kursu wprowadzenia do psychologii wykonali internetową wersję zadania Stroopa. Nazywali kolory liter w próbach zgodnych (np. słowo „czerwony” napisane czerwonymi literami) i niezgodnych (np. słowo „czerwony” napisane zielonymi literami). Czas potrzebny na nazwanie wszystkich słów uczestnicy podali sami, w sekundach (np. 21,3 s), osobno dla bloku zgodnego i niezgodnego.

## Licencja

Licencja MIT, Copyright (c) 2018 Daniel Lakens. Pełny tekst jest w pliku [`LICENSE`](LICENSE) w tym katalogu i obejmuje oba pliki z danymi. Licencja pozwala używać, zmieniać i rozpowszechniać dane pod warunkiem dołączenia informacji o prawach autorskich i tekstu licencji.

## Kolumny

Każdy wiersz to jedna osoba badana: jej numer, oba czasy i rok badania. W pliku jest 131 wierszy z danymi (osoby od 1 do 131, w kolejności numerów) i pierwszy wiersz z nazwami kolumn (nagłówek). Nazwy kolumn są takie jak w oryginale.

| Kolumna | Znaczenie | Jednostka | Wartości w pliku |
|---|---|---|---|
| `PPNR` | numer osoby badanej (skrót z języka niderlandzkiego: *proefpersoonnummer*). To identyfikator, a nie wielkość: średnia czy różnica numerów nic nie znaczy. | — | liczby całkowite od 1 do 131, każda jeden raz |
| `Congruent` | łączny czas nazwania kolorów wszystkich słów w bloku zgodnym | sekundy | od 6,636 do 31,669 |
| `Incongruent` | łączny czas nazwania kolorów wszystkich słów w bloku niezgodnym | sekundy | od 10,396 do 35,135 |
| `Year` | rok zebrania danych | rok | 2013 (83 osoby) albo 2014 (48 osób) |

W danych nie ma brakujących wartości ani wartości specjalnych, np. kodów `-1` czy `999` oznaczających brak pomiaru. W pliku część dziesiętną liczby oddziela kropka (`21.3`), tak jak w Pythonie; w tym opisie — przecinek, jak w języku polskim. W zapisie czasów jest od 0 do 3 miejsc po przecinku. To cecha zapisu liczb, a nie dokładność pomiaru: z jaką dokładnością strona mierzyła czas, nie wiadomo.

## Przygotowanie

Plik `stroop.csv` powstał z `raw/stroop.csv` skryptem [`scripts/prepare_lab01_stroop.py`](../../../scripts/prepare_lab01_stroop.py). Skrypt zamienia tylko separator kolumn ze spacji na przecinek. Nazwy kolumn, wartości i kolejność wierszy są takie same jak w oryginale.

## Ograniczenia

- Czas mierzyła strona z zadaniem: od wczytania strony z listą słów do kliknięcia przycisku *Finish*. Pomiar obejmuje więc także czas potrzebny na kliknięcie. Uczestnicy sami przepisali wyświetlony wynik, więc mogli się pomylić. Ten opis pochodzi z obecnej wersji strony (sprawdzono 21 grudnia 2026 r.). Nie wiadomo, czy w latach 2013–2014 strona działała tak samo.
- Każda liczba to łączny czas całego bloku, a nie czasy reakcji na pojedyncze słowa.
- Obecna wersja strony wyświetla wynik z co najwyżej 3 miejscami po przecinku, a część czasów w pliku ma ich mniej. Możliwe, że część osób zaokrągliła wynik przy przepisywaniu. Liczba miejsc po przecinku na ekranie nie mówi, z jaką dokładnością strona mierzy czas.
- Nie wiadomo, ile słów było w bloku ani w jakiej kolejności uczestnicy wykonywali bloki.
- Brak informacji o błędach w nazywaniu kolorów oraz o wieku, języku ojczystym i innych cechach uczestników.
- Uczestnikami byli studenci jednego kursu, którzy akurat wzięli udział w zajęciach (tzw. próba wygodna). Wyników nie można bez zastrzeżeń uogólniać na inne grupy.
- Dane nie identyfikują osób: zawierają tylko numer porządkowy i rok.
