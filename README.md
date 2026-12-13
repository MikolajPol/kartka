# Interaktywna kartka świąteczna

Projekt na przedmiot *Projektowanie interfejsów użytkownika*: animowana kartka (śnieg, choinka, kolęda „Cicha noc” syntezowana w Web Audio) oraz skrypt, który rozsyła spersonalizowane maile z linkiem do kartki na GitHub Pages.

## Pliki

| Plik | Co to jest |
|---|---|
| `index.html` | kartka, czyli strona publikowana na GitHub Pages |
| `odbiorcy.csv` | lista odbiorców: `email, imie, wolacz, plec, zyczenia` |
| `wyslij.py` | skrypt rozsyłający maile (tylko biblioteka standardowa Pythona) |
| `.env.example` | wzór konfiguracji, skopiuj go jako `.env` |

## 1. Publikacja kartki na GitHub Pages

```bash
git init && git add index.html README.md wyslij.py .env.example .gitignore
git commit -m "Kartka świąteczna"
git branch -M main
git remote add origin https://github.com/TWOJ-LOGIN/kartka-swiateczna.git
git push -u origin main
```

Na GitHubie wejdź w **Settings → Pages → Source: Deploy from a branch → main / (root)**. Po około minucie kartka będzie pod adresem `https://TWOJ-LOGIN.github.io/kartka-swiateczna/`.

> `odbiorcy.csv` i `.env` są w `.gitignore`, więc adresy znajomych i hasło nie trafią do publicznego repozytorium.

## 2. Lista odbiorców

```csv
email,imie,wolacz,plec,zyczenia
ania.kowalska@example.com,Ania,Aniu,K,0
lukasz.nowak@example.com,Łukasz,Łukaszu,M,1
```

- `plec`: `K` albo `M`. Od tego zależą formy: *Droga/Drogi*, *dostałaś/dostałeś*, *gotowa/gotowy*.
- `wolacz`: opcjonalny. Gdy jest pusty, używane jest samo imię.
- `zyczenia`: numer od 0 do 4. Gdy jest pusty, życzenia są losowane.
- Plik może być zapisany z Excela (separator `;` też działa).

## 3. Wysyłka

1. Skopiuj `.env.example` jako `.env` i uzupełnij dane.
2. Dla Gmaila włącz weryfikację dwuetapową i utwórz **hasło aplikacji** (Konto Google → Bezpieczeństwo → Hasła do aplikacji). Zwykłe hasło nie zadziała.
3. Najpierw uruchom podgląd: `python wyslij.py`. Maile zapisują się w folderze `podglad/` jako pliki `.eml`, które otworzysz w programie pocztowym.
4. Właściwa wysyłka: `python wyslij.py --wyslij`

## Jak działa personalizacja

Każdy odbiorca dostaje własny link, na przykład:

```
https://TWOJ-LOGIN.github.io/kartka-swiateczna/?imie=Łukasz&wolacz=Łukaszu&p=m&od=Mikołaj&z=1
```

Kartka odczytuje te parametry. Na okładce pojawia się „Łukasz, dostałeś kartkę!”, w środku „Drogi Łukaszu!”, a dalej wybrane życzenia i podpis nadawcy.
