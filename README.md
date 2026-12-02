# Szlak Rezydencji Wielkopolskich

Kopia opublikowanej wersji 44 z 2 grudnia 2026 r.

## Uruchomienie lokalne w VS Code

1. Rozpakuj ZIP i otwórz folder `Szlak-Rezydencji-Wielkopolskich` w VS Code przez **Plik → Otwórz folder**.
2. Otwórz terminal w VS Code i uruchom na Windowsie:

   ```powershell
   py -3 -m http.server 8000 --bind 127.0.0.1 --directory dist
   ```

   Na macOS i Linuksie użyj `python3` w miejsce `py -3`. Polecenie wymaga zainstalowanego Pythona 3.
3. Otwórz http://127.0.0.1:8000 w przeglądarce. Aby zatrzymać serwer, wciśnij Ctrl+C w terminalu.

## Publikacja

Wgraj **całą zawartość folderu `dist`** do katalogu publicznego swojej domeny, np. `public_html`, albo ustaw `dist` jako katalog publikacji w panelu hostingu statycznego. Plik `index.html` i podfoldery `assets`, `obiekty`, `lubuskie` oraz `ziemie-ksiestwa` muszą zachować układ z paczki. Hosting powinien obsługiwać `index.html` jako stronę domyślną dla katalogów. Strona korzysta z HTML, CSS i JavaScript. Do publikacji wystarczy zwykły hosting statyczny.

## Edycja

- `rezydencje.json` zawiera dane kart, a `lubuskie.json` i `ziemie-ksiestwa.json` dane opracowań regionalnych.
- `build.py` generuje strony HTML. Po edycji danych uruchom `py -3 build.py` w Windows albo `python3 build.py` w macOS i Linuksie. Skrypt korzysta z biblioteki standardowej Pythona.
- `archiwum` zawiera materiały wykorzystywane przez generator. Zachowaj też `dist/assets`, ponieważ zawiera gotowe zasoby używane przez stronę.

Źródło wersji: `c4f9ae84a85ff924fed3a326883eb85b00934a20`.

## Podgląd (GitHub Pages)

Każdy push na gałąź `main` uruchamia workflow `.github/workflows/deploy.yml`: `python build.py` generuje `dist/`, a następnie zawartość `dist/` trafia na gałąź `gh-pages`.

Podgląd: https://kosmasprojects.github.io/rezydencje-wielkopolska/

Opcjonalnie workflow wysyła stronę na serwer przez FTPS, jeśli w ustawieniach repozytorium dodasz sekrety `FTP_SERVER`, `FTP_USERNAME` i `FTP_PASSWORD`.
