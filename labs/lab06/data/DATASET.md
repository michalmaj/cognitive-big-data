# Dane Lab06: oceny emocjonalne i językowe polskich słów

Średnie ocen 4905 polskich słów i wyrażeń na ośmiu skalach, m.in. jak przyjemne lub nieprzyjemne jest słowo i jak bardzo pobudza. Dane pochodzą ze zbioru ANPW_R (Affective Norms for Polish Words Reloaded), który opracował Kamil K. Imbir z Wydziału Psychologii Uniwersytetu Warszawskiego. Zbiór opublikowano w 2016 r. (Imbir, 2016) i poprawiono erratą z 2021 r. Każdy wiersz tabeli to jedno słowo albo wyrażenie.

**Repozytorium kursu nie zawiera i nie rozpowszechnia kopii tego zbioru**: ani arkusza oryginalnego, ani utworzonej z niego tabeli. Notebook Lab06 pobiera arkusz bezpośrednio z repozytorium wydawcy, gdy osoba uruchamiająca notebook się na to zgodzi, i tworzy z niego tabelę na jej komputerze (sekcje „Warunki korzystania” i „Pobranie i przygotowanie”).

## Pliki

Po przygotowaniu danych w tym katalogu są trzy pliki. W repozytorium jest tylko ten opis. Dwa pozostałe pliki Git pomija dzięki regułom w pliku `.gitignore` w katalogu głównym kursu.

| Plik | Skąd pochodzi | Rozmiar | SHA-256 |
|---|---|---|---|
| `DATASET.md` | ten opis, część repozytorium | — | — |
| `Data_Sheet_1.XLSX` | arkusz oryginalny, pobrany przez notebook z repozytorium Figshare wydawcy (sekcja „Źródło”) | 3 801 150 B | `04d18f0e36fc2fad5fa5322896853a4dca25b53424158b138634a35335f806c9` |
| `words.csv` | tabela używana w notebooku, utworzona z arkusza na komputerze (sekcja „Pobranie i przygotowanie”); kolumny są rozdzielone przecinkami | 282 363 B | `e6dca6727df078b125b822bed85c4b146e0add464c364bd705f9e8740d15a234` |

Arkusz pobrany ręcznie w przeglądarce może mieć inną nazwę. Notebook rozpoznaje go po rozmiarze i sumie kontrolnej. Te same rozmiary i sumy są w manifeście danych [`labs/data-manifest.json`](../../data-manifest.json).

## Źródło

- Autor zbioru: Kamil K. Imbir, Wydział Psychologii, Uniwersytet Warszawski (afiliacja według artykułu).
- Artykuł: Imbir, K. K. (2016). Affective Norms for 4900 Polish Words Reload (ANPW_R): Assessments for Valence, Arousal, Dominance, Origin, Significance, Concreteness, Imageability and, Age of Acquisition. *Frontiers in Psychology*, 7, 1081. <https://doi.org/10.3389/fpsyg.2016.01081>.
- Errata: Imbir, K. K. (2021). Corrigendum: Affective Norms for 4900 Polish Words Reload (ANPW_R): Assessments for Valence, Arousal, Dominance, Origin, Significance, Concreteness, Imageability and, Age of Acquisition. *Frontiers in Psychology*, 12, 707540. <https://doi.org/10.3389/fpsyg.2021.707540>.

Dane bibliograficzne obu publikacji sprawdzone w rejestrze DOI Crossref 25 grudnia 2026 r.

Errata opisuje poprawkę danych, cytat: „Incorrect values were matched with 193 words (out of 4,905), also two phrases were missing from the table […] na zewnatrz (outside) and z powrotem (back). […] The original article has been updated.” Znaczy to, że w pierwszej wersji arkusza 193 słowa z 4905 miały przypisane błędne wartości, a dwóch wyrażeń, „na zewnątrz” i „z powrotem”, brakowało. Errata podaje, że zaktualizowano artykuł. Że poprawiono także dołączony do niego arkusz, potwierdza plik opisany niżej: zawiera oba wyrażenia, a Europe PMC udostępnia go również przy artykule z 2016 r.

Plik oryginalny to arkusz „Data Sheet 1” z materiałów uzupełniających erraty. W rejestrze Crossref ma własny DOI, <https://doi.org/10.3389/fpsyg.2021.707540.s001>, oznaczony jako część erraty. Wydawca czasopisma, Frontiers, przechowuje materiały uzupełniające w repozytorium Figshare. Wytyczne czasopisma dla autorów podają, cytat: „All supplementary files are deposited to Figshare for permanent storage and receive a DOI”, czyli że wszystkie pliki uzupełniające trafiają na stałe do repozytorium Figshare i dostają DOI. Arkusz jest tam rekordem 16451367:

| Pole | Wartość |
|---|---|
| Strona rekordu | <https://frontiersin.figshare.com/articles/dataset/Data_Sheet_1_Corrigendum_Affective_Norms_for_4900_Polish_Words_Reload_ANPW_R_Assessments_for_Valence_Arousal_Dominance_Origin_Significance_Concreteness_Imageability_and_Age_of_Acquisition_XLSX/16451367> |
| DOI rekordu | 10.3389/fpsyg.2021.707540.s001 (ten sam co DOI arkusza w Crossref) |
| Wersja | 1, jedyna, opublikowana 26 sierpnia 2021 r. |
| Plik | „Data_Sheet_1_Corrigendum: Affective Norms for 4900 Polish Words Reload (ANPW_R): Assessments for Valence, Arousal, Dominance, Origin, Significance, Co.XLSX”, 3 801 150 B, suma MD5 według Figshare `e116eeafacd9d6e9ca47baf2e608dcf0` |
| Adres pobierania pliku | <https://ndownloader.figshare.com/files/30470925> |
| SHA-256 pliku | `04d18f0e36fc2fad5fa5322896853a4dca25b53424158b138634a35335f806c9` |

Dane rekordu sprawdzone w interfejsie programistycznym (API) Figshare, `https://api.figshare.com/v2/articles/16451367`, 25 grudnia 2026 r. Tego dnia pobrany spod adresu pobierania plik miał podany rozmiar i sumę SHA-256. Ten sam plik, z identyczną sumą SHA-256, udostępnia serwis Europe PMC w materiałach uzupełniających erraty i artykułu z 2016 r. Zawiera oba wyrażenia dodane w erracie, jest więc wersją poprawioną.

Figshare ma też drugi rekord z tym samym DOI (10.3389/fpsyg.2021.707540.s001), również przypisany do erraty: rekord 16420149, opublikowany 24 sierpnia 2021 r., z innym plikiem (5 217 396 B). Brakuje w nim obu wyrażeń dodanych w erracie. Notebook przyjmuje tylko arkusz o rozmiarze i sumie SHA-256 podanych wyżej.

## Warunki korzystania

Dostępne informacje o warunkach korzystania z arkusza nie są jednoznaczne:

- rejestr DOI Crossref (sprawdzone 25 grudnia 2026 r.) podaje licencję <https://creativecommons.org/licenses/by/4.0/>, czyli CC BY 4.0, dla artykułu i dla erraty. Wpisy arkusza (DOI z końcówką `.s001`) nie mają w rejestrze osobnej informacji o licencji;
- rekord 16451367 w repozytorium Figshare wydawcy podaje licencję „CC BY 4.0” (sprawdzone 25 grudnia 2026 r.);
- pełny tekst artykułu w serwisie Europe PMC (<https://www.ebi.ac.uk/europepmc/webservices/rest/PMC4947584/fullTextXML>, pobrany 21 grudnia 2026 r.) podaje: „Copyright © 2016 Imbir.”, a dalej, cytat: „This is an open-access article distributed under the terms of the Creative Commons Attribution License (CC BY). The use, distribution or reproduction in other forums is permitted, provided the original author(s) or licensor are credited and that the original publication in this journal is cited, in accordance with accepted academic practice. No use, distribution or reproduction is permitted which does not comply with these terms.”;
- ten sam artykuł opisuje dostępność zbioru tak, cytat: „The ANPW_R is freely available to the scientific community for noncommercial use as a form of supplemental online material”, czyli że zbiór jest swobodnie dostępny dla społeczności naukowej do użytku niekomercyjnego jako materiał uzupełniający artykułu. Wcześniej, w dyskusji, cytat: „The dataset can be used without restriction by all scientists interested in: (1) searching for word processing mechanisms or (2) wanting to manipulate the affective state of an individual”, czyli że ze zbioru mogą bez ograniczeń korzystać osoby prowadzące badania, które szukają mechanizmów przetwarzania słów albo chcą wpływać na stan emocjonalny osoby badanej.

Licencja CC BY 4.0 pozwala m.in. na użycie komercyjne i dalsze rozpowszechnianie, a artykuł opisuje udostępnienie zbioru społeczności naukowej do użytku niekomercyjnego. Z tych informacji nie wynika jednoznacznie, na jakich warunkach można rozpowszechniać sam zbiór.

Dlatego:

- nie rozstrzygamy tej niejednoznaczności i nie przypisujemy danym żadnej licencji. W manifeście danych pole licencji ma wartość `NOASSERTION`, czyli „bez deklaracji”;
- repozytorium kursu nie zawiera kopii arkusza ani tabeli `words.csv` i nie udostępnia ich także w wydaniach (GitHub Releases);
- notebook pobiera arkusz bezpośrednio z repozytorium wydawcy dopiero wtedy, gdy osoba uruchamiająca notebook się na to zgodzi. Tabela `words.csv` powstaje tylko na jej komputerze;
- kurs korzysta z danych na zajęciach, w celach dydaktycznych, i zawsze podaje ich źródło.

Ten opis nie jest licencją ani zgodą na dalsze rozpowszechnianie arkusza lub tabeli `words.csv`. Osoba, która chce je udostępniać albo wykorzystać w innym celu, powinna sama sprawdzić warunki u źródła. Adres kontaktowy osoby, która opracowała zbiór, podaje artykuł. Licencje kodu i materiałów dydaktycznych tego repozytorium (plik `README.md` w katalogu głównym) nie obejmują tych danych.

## Kolumny

Ta sekcja opisuje tabelę `words.csv`. Każdy wiersz to jedno słowo albo wyrażenie. W pliku jest 4905 wierszy z danymi i pierwszy wiersz z nazwami kolumn (nagłówek). Nazwy kolumn nadaliśmy sami. W żadnej kolumnie nie ma brakujących wartości.

Kolumny od `valence` do `age_of_acquisition` to średnie ocen. W cudzysłowie podajemy polskie nazwy skal z tabeli 1 artykułu, a opis końców skali według jej angielskiego opisu w tej tabeli.

| Kolumna | Znaczenie | Wartości w pliku |
|---|---|---|
| `word_pl` | słowo albo wyrażenie po polsku | 4905 różnych; 234 wyrażenia mają więcej niż jedno słowo |
| `word_en` | tłumaczenie na angielski podane w arkuszu | 4213 różnych; kilka polskich słów może mieć to samo tłumaczenie |
| `valence` | „Znak doznań: Negatywny kontra Pozytywny”; od 1 (osoba wyraźnie przygnębiona) do 9 (osoba wyraźnie uradowana) | od 1,44 do 8,40 |
| `arousal` | „Intensywność doznań: Spokój kontra Ekscytacja”; od 1 (osoba bardzo spokojna, prawie śpiąca) do 9 (osoba skrajnie pobudzona) | od 2,06 do 7,18 |
| `dominance` | „Odczucie dominacji: Bycie pod kontrolą kontra Kontrolowanie”; od 1 (brak kontroli nad sytuacją) do 9 (pełna kontrola nad sytuacją) | od 2,04 do 8,10 |
| `origin` | „Pochodzenie doznań: z Serca kontra Rozumu”; od 1 (doznania z serca: impulsywne, spontaniczne) do 9 (doznania z rozumu: z namysłu i planowania) | od 2,28 do 7,78 |
| `significance` | „Waga doznań: Nieważne kontra Ważne dla człowieka”; od 1 (doznanie nieważne dla celów i planów osoby) do 9 (bardzo ważne) | od 1,86 do 7,02 |
| `concreteness` | „Stopień konkretności lub abstrakcyjności słowa”; od 1 (słowo konkretne) do 9 (słowo abstrakcyjne), kierunek opisuje sekcja „Kierunek skal konkretności i wyobrażalności” | od 1,44 do 7,72 |
| `imageability` | „Na ile łatwo wyobrazić sobie obiekt lub stan opisywany przez słowo”; od 1 (trudno) do 9 (łatwo), kierunek opisuje ta sama sekcja | od 2,53 do 8,48 |
| `age_of_acquisition` | „Wiek w jakim człowiek uczy się danego słowa”: oceniany wiek w latach, w którym według opisu skali „more than half of people (children or adolescents) use this word”, czyli więcej niż połowa dzieci lub nastolatków używa tego słowa; skala od 3 do 18 lat | od 3,62 do 14,06 |

Liczby w pliku mają zawsze dwie cyfry po kropce dziesiętnej, np. `5.10`. Kolejność wierszy to kolejność w arkuszu oryginalnym.

## Kierunek skal konkretności i wyobrażalności

Opis skal konkretności i wyobrażalności w tabeli 1 artykułu nie mówi, który koniec skali oznacza słowa konkretne lub łatwe do wyobrażenia. Wynika to jednak z tego, jak artykuł opisuje korelacje między skalami, cytat: „concreteness correlates positively with arousal (r = 0.378) and subjective significance (r = 0.685), which means that abstract stimuli are more arousing and subjectively significant than concrete ones”. Skoro wyższa wartość `concreteness` idzie w parze z wyższym pobudzeniem, a artykuł opisuje to jako większe pobudzenie przy słowach abstrakcyjnych, to wyższa wartość `concreteness` oznacza słowo bardziej abstrakcyjne. Drugi cytat: „imageability is negatively correlated with concreteness (r = −0.8), thus easier-to-imagine-words stimuli are perceived as more concrete”. Wyższa wartość `imageability` oznacza więc słowo łatwiejsze do wyobrażenia.

Zgadzają się z tym wartości w pliku: słowo „łyżka” ma `concreteness` 1,44 i `imageability` 8,34, a słowo „nadzieja” 7,52 i 4,88. Nazwa kolumny `concreteness` sugeruje, że wyższa wartość oznacza większą konkretność, ale jest odwrotnie. Zostawiamy kierunek skali z arkusza oryginalnego.

## Pomiar

Według artykułu:

- Słowa oceniało 400 osób (200 kobiet) w wieku od 18 do 32 lat (średnio 21,89 roku), studiujących na warszawskich uczelniach: 128 osób nauki przyrodnicze, 144 nauki społeczne (bez psychologii) i humanistyczne, 128 nauki techniczne. Każda osoba oceniała wszystkie słowa na jednej skali, a każdą skalę oceniało 50 osób, 25 kobiet i 25 mężczyzn. Osoby oceniały słowa w domu, w ciągu tygodnia, w 5–7 krótkich sesjach.
- Ocena to liczba od 1 do 9 wpisana przy słowie; przy wieku nabycia słowa — liczba lat od 3 do 18. Osoby badane miały nie oceniać słów, których nie znają, dlatego niektóre średnie opierają się na mniej niż 50 ocenach. W arkuszu oryginalnym liczba ocen słowa na jednej skali wynosi od 10 do 50.
- Lista 4905 słów powstała z dwóch głównych źródeł: 1586 słów pochodzi z wcześniejszego, mniejszego zbioru ANPW (Imbir, 2015), a większość pozostałych to tłumaczenia słów z holenderskiego zbioru Moors i in. (2013). Tłumaczono je najpierw automatycznie (Google Translate), osobno z wersji holenderskiej i angielskiej. Gdy oba tłumaczenia były takie same, przyjmowano je; pozostałe sprawdzała osoba dwujęzyczna specjalizująca się w języku angielskim, a ostatnie 351 słów przetłumaczyła osoba zajmująca się zawodowo tłumaczeniami z angielskiego. Listę uzupełniono m.in. o 5 polskich wulgaryzmów i 44 nazwy państw i narodów.

Średnia traktuje odstępy między kolejnymi punktami skali jako równe, np. różnicę między ocenami 1 i 2 tak samo jak między 5 i 6. Tak zwykle analizuje się takie oceny, ale jest to założenie, a nie właściwość samej skali.

W `words.csv` nie ma ocen poszczególnych osób, tylko średnie dla słów.

## Pobranie i przygotowanie

Arkusz pobiera, a tabelę `words.csv` tworzy kod z pliku [`labs/lab06/words_data.py`](../words_data.py). Uruchamia go komórka z sekcji „Przygotowanie danych” w notebooku Lab06. Arkusz ma jeden wiersz na słowo i 127 kolumn: dla każdej skali liczbę ocen, najniższą i najwyższą ocenę, średnią i odchylenie standardowe, osobno dla wszystkich osób, dla kobiet i dla mężczyzn, a także m.in. część mowy, liczbę liter i częstość słowa w języku.

Komórka:

1. sprawdza, czy w tym katalogu jest już tabela `words.csv` o rozmiarze i sumie SHA-256 podanych w sekcji „Pliki”. Jeśli tak, kończy pracę bez pytań i bez łączenia się z internetem, więc kolejne uruchomienia działają bez sieci;
2. jeśli tabeli nie ma albo jest inna, szuka w tym katalogu arkusza o podanym rozmiarze i sumie SHA-256, pod dowolną nazwą z rozszerzeniem `.xlsx`, np. pobranego ręcznie w przeglądarce. Pliki o innej sumie pomija i o tym informuje;
3. jeśli arkusza też nie ma, pyta o zgodę na pobranie. Pobiera arkusz spod adresu pobierania z sekcji „Źródło” tylko po odpowiedzi „tak”. Zapisuje go najpierw do pliku z końcówką `.part`, sprawdza jego rozmiar i sumę SHA-256 i dopiero wtedy zmienia nazwę na `Data_Sheet_1.XLSX`. Plik niepełny, np. po zerwaniu połączenia, albo o innej sumie usuwa. Przy każdej przeszkodzie, także po odmowie, wyświetla komunikat z dalszymi krokami;
4. czyta arkusz modułami biblioteki standardowej Pythona, bez dodatkowych pakietów, i sprawdza nazwy kolumn oraz to, czy arkusz zawiera 4905 słów, czy żadne słowo polskie się nie powtarza, czy są w nim oba wyrażenia dodane w erracie i czy każda średnia jest liczbą z zakresu swojej skali (od 1 do 9, a dla wieku nabycia od 3 do 18);
5. usuwa spacje na końcu słowa: w arkuszu ma je 8 słów polskich („blef”, „Bośnia”, „cisnąć się”, „ćwiczenie”, „godny podziwu”, „huśtać”, „narkotyczny”, „ustawiony w szyku”);
6. zaokrągla każdą średnią do dwóch miejsc po przecinku (zob. niżej);
7. tworzy tabelę ze słowem polskim, tłumaczeniem angielskim i średnimi ośmiu skal obliczonymi ze wszystkich ocen, w kolejności wierszy arkusza, i zapisuje ją jako `words.csv` tylko wtedy, gdy jej suma SHA-256 zgadza się z podaną w sekcji „Pliki”. Każda osoba dostaje więc identyczny plik.

W `words.csv` nie ma liczby ocen, najniższej i najwyższej oceny, odchyleń standardowych, osobnych średnich dla kobiet i mężczyzn, części mowy, liczby liter ani częstości słów.

Zaokrąglenie ma ujednolicić zapis liczb. Średnia z 50 ocen, które są liczbami całkowitymi, ma najwyżej dwie cyfry po przecinku, bo dzielenie przez 50 to mnożenie przez 2 i dzielenie przez 100. Gdy słowo ma mniej ocen, średnia może mieć wiele cyfr po przecinku, np. suma ocen 246 podzielona przez 49 ocen daje 5,0204… Kod zaokrągla według zapisu dziesiętnego liczby, a połowy w górę (np. 4,625 do 4,63). Zaokrąglenie zmienia 2819 z 39 240 średnich w arkuszu (w jednej kolumnie od 233 do 497 średnich), każdą najwyżej o 0,005. Korelacje między ośmioma kolumnami średnich zmieniają się przez to o mniej niż 0,0001, a żadna z nich zaokrąglona do dwóch miejsc po przecinku się nie zmienia.

Gdy pobieranie w notebooku się nie udaje, np. bo sieć uczelni blokuje połączenia programów, arkusz można pobrać w przeglądarce: otworzyć adres pobierania z sekcji „Źródło”, który od razu pobiera plik, albo stronę rekordu i kliknąć na niej Download. Pobrany plik trzeba przenieść do katalogu `labs/lab06/data`, np. przeciągając go do panelu plików JupyterLab, bez zmiany nazwy, i ponownie uruchomić komórkę.

## Ograniczenia

- Słowa oceniały osoby studiujące w Warszawie, w wieku od 18 do 32 lat. Inne grupy, np. osoby starsze albo z innym wykształceniem, mogą oceniać słowa inaczej.
- Każda wartość to średnia ocen kilkudziesięciu osób. Opisuje słowo w tej grupie, a nie to, jak słowo odbiera każda osoba. Korelacje między kolumnami opisują słowa, a nie osoby: na przykład dodatnia korelacja dwóch skal nie znaczy, że osoba, która ocenia słowo wysoko na jednej skali, ocenia je wysoko także na drugiej, bo każdą skalę oceniały inne osoby.
- Część średnich opiera się na mniej niż 50 ocenach (sekcja „Pomiar”) i jest mniej dokładna.
- Wiek nabycia słowa (`age_of_acquisition`) to szacunek osób dorosłych, a nie zmierzony wiek, w którym dzieci uczą się słowa.
- Kierunek skal `concreteness` i `imageability` ustaliliśmy z opisu korelacji w artykule (sekcja „Kierunek skal konkretności i wyobrażalności”), bo opis tych skal go nie podaje.
- Wiele słów to tłumaczenia słów z holenderskiego zbioru (sekcja „Pomiar”). Tłumaczenie angielskie w kolumnie `word_en` jest pomocnicze: kilka polskich słów może mieć to samo tłumaczenie.
- Lista obejmuje słowa dotyczące trudnych tematów, takich jak choroba, przemoc, śmierć czy seksualność, oraz wulgaryzmy.
- Wyniki obliczone z pierwszej wersji arkusza, sprzed erraty, mogą się nieco różnić od wyników z `words.csv`.
- Dane nie zawierają informacji o osobach badanych. Artykuł podaje, cytat: „No personal data were collected from the participants”, czyli że od osób badanych nie zbierano danych osobowych.
