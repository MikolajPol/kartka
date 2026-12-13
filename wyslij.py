#!/usr/bin/env python3
"""
Rozsyła spersonalizowane kartki świąteczne na podstawie pliku CSV.

Kolumny w odbiorcy.csv:
  email    – adres odbiorcy (wymagane)
  imie     – imię (wymagane), np. Łukasz
  wolacz   – forma w wołaczu (opcjonalnie), np. Łukaszu; gdy puste – użyte zostanie imię
  plec     – K albo M (wymagane), decyduje o formach: Drogi/Droga, dostałeś/dostałaś
  zyczenia – numer życzeń 0–4 (opcjonalnie); gdy puste – losowe

Użycie:
  python wyslij.py              # podgląd: nic nie wysyła, zapisuje maile do folderu podglad/
  python wyslij.py --wyslij     # naprawdę wysyła

Konfiguracja (zmienne środowiskowe albo plik .env obok skryptu):
  KARTKA_URL    adres kartki na GitHub Pages, np. https://twojlogin.github.io/kartka-swiateczna/
  OD            podpis nadawcy, np. Mikołaj
  SMTP_HOST     domyślnie smtp.gmail.com
  SMTP_PORT     domyślnie 465
  SMTP_USER     Twój adres e-mail
  SMTP_PASS     hasło aplikacji (Gmail: Konto Google → Bezpieczeństwo → Hasła do aplikacji)
"""
import csv, os, random, smtplib, ssl, sys, time
from email.message import EmailMessage
from email.utils import formataddr
from html import escape
from pathlib import Path
from urllib.parse import urlencode

TU = Path(__file__).resolve().parent
LICZBA_ZYCZEN = 5


def wczytaj_env():
    plik = TU / "kartka.env"
    if plik.exists():
        for linia in plik.read_text(encoding="utf-8").splitlines():
            linia = linia.strip()
            if linia and not linia.startswith("#") and "=" in linia:
                k, v = linia.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def wczytaj_odbiorcow(sciezka):
    odbiorcy, bledy = [], []
    with open(sciezka, encoding="utf-8-sig", newline="") as f:
        dialekt = csv.Sniffer().sniff(f.read(2048), delimiters=",;")
        f.seek(0)
        for nr, w in enumerate(csv.DictReader(f, dialect=dialekt), start=2):
            w = {(k or "").strip().lower(): (v or "").strip() for k, v in w.items()}
            email, imie, plec = w.get("email", ""), w.get("imie", ""), w.get("plec", "").upper()[:1]
            if not email or "@" not in email:
                bledy.append(f"wiersz {nr}: brak poprawnego e-maila"); continue
            if not imie:
                bledy.append(f"wiersz {nr}: brak imienia"); continue
            if plec not in ("K", "M"):
                bledy.append(f"wiersz {nr}: płeć musi być K albo M"); continue
            z = w.get("zyczenia", "")
            z = int(z) if z.isdigit() and int(z) < LICZBA_ZYCZEN else random.randrange(LICZBA_ZYCZEN)
            odbiorcy.append(dict(email=email, imie=imie, wolacz=w.get("wolacz") or imie, plec=plec, z=z))
    return odbiorcy, bledy


def zbuduj(o, url_kartki, od, nadawca):
    k = o["plec"] == "K"
    link = url_kartki + "?" + urlencode(
        {"imie": o["imie"], "wolacz": o["wolacz"], "p": o["plec"].lower(), "od": od, "z": o["z"]})
    powitanie = f"{'Droga' if k else 'Drogi'} {o['wolacz']}!"
    dostal = "dostałaś" if k else "dostałeś"

    tekst = (f"{powitanie}\n\n"
             f"Właśnie {dostal} ode mnie interaktywną kartkę świąteczną.\n"
             f"Otwórz ją tutaj (najlepiej z włączonym dźwiękiem):\n{link}\n\n"
             f"Wesołych Świąt!\n{od}\n")

    html = f"""<!DOCTYPE html><html lang="pl"><body style="margin:0;background:#06102a;padding:24px 12px;font-family:Arial,Helvetica,sans-serif">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td align="center">
<table role="presentation" width="100%" style="max-width:520px;background:#0b1a3a;border:1px solid #6b5a2a;border-radius:18px" cellpadding="0" cellspacing="0">
<tr><td style="background:#c62a3f;border-radius:18px 18px 0 0;padding:28px;text-align:center;color:#fff4d6;font-size:34px;font-family:Georgia,serif">&#9733; Wesołych Świąt &#9733;</td></tr>
<tr><td style="padding:28px;color:#f4f8ff;font-size:16px;line-height:1.6">
<p style="margin:0 0 12px;font-size:20px;color:#ffcf5a">{escape(powitanie)}</p>
<p style="margin:0 0 22px">Właśnie {dostal} ode mnie interaktywną kartkę świąteczną – ze śniegiem, choinką i kolędą. Najlepiej otworzyć ją z włączonym dźwiękiem.</p>
<p style="margin:0 0 24px;text-align:center"><a href="{escape(link)}" style="display:inline-block;background:#ffcf5a;color:#3a1a05;text-decoration:none;font-weight:bold;padding:14px 28px;border-radius:999px">Otwórz kartkę</a></p>
<p style="margin:0;color:#b9c6e6">Wesołych Świąt!<br>{escape(od)}</p>
</td></tr></table>
<p style="color:#6f7fa8;font-size:12px;margin-top:14px">Jeśli przycisk nie działa, skopiuj link: {escape(link)}</p>
</td></tr></table></body></html>"""

    m = EmailMessage()
    m["Subject"] = f"{o['imie']}, {dostal} kartkę świąteczną 🎄"
    m["From"] = formataddr((od, nadawca))
    m["To"] = o["email"]
    m.set_content(tekst)
    m.add_alternative(html, subtype="html")
    return m


def main():
    wczytaj_env()
    wyslij = "--wyslij" in sys.argv
    plik = next((a for a in sys.argv[1:] if not a.startswith("--")), str(TU / "odbiorcy.csv"))

    url = os.environ.get("KARTKA_URL", "").strip()
    if not url.startswith("http"):
        sys.exit("Ustaw KARTKA_URL (adres kartki na GitHub Pages) w pliku .env")
    url = url if url.endswith("/") or url.endswith(".html") else url + "/"
    od = os.environ.get("OD", "Mikołaj")
    host = os.environ.get("SMTP_HOST", "smtp.gmail.com")
    port = int(os.environ.get("SMTP_PORT", "465"))
    user, haslo = os.environ.get("SMTP_USER", ""), os.environ.get("SMTP_PASS", "")

    odbiorcy, bledy = wczytaj_odbiorcow(plik)
    for b in bledy:
        print("POMINIĘTO –", b)
    if not odbiorcy:
        sys.exit("Brak poprawnych odbiorców.")

    if not wyslij:
        out = TU / "podglad"; out.mkdir(exist_ok=True)
        for i, o in enumerate(odbiorcy, 1):
            m = zbuduj(o, url, od, user or "ty@example.com")
            (out / f"{i:02d}_{o['email']}.eml").write_bytes(bytes(m))
            print(f"[podgląd] {o['email']:35} {o['plec']}  {m['Subject']}")
        print(f"\nZapisano {len(odbiorcy)} maili w {out}. Aby wysłać: python wyslij.py --wyslij")
        return

    if not user or not haslo:
        sys.exit("Ustaw SMTP_USER i SMTP_PASS w pliku .env")
    print(f"Wysyłam {len(odbiorcy)} maili z {user} przez {host}:{port}…")
    ok = 0
    ctx = ssl.create_default_context()
    try:
        s = smtplib.SMTP_SSL(host, port, context=ctx, timeout=30) if port == 465 else smtplib.SMTP(host, port, timeout=30)
        if port != 465:
            s.starttls(context=ctx)
        s.login(user, haslo)
    except (smtplib.SMTPAuthenticationError, smtplib.SMTPServerDisconnected) as e:
        sys.exit(f"\nNie udało się zalogować do {host} jako {user}.\n"
                 f"Sprawdź, czy:\n"
                 f"  • SMTP_HOST pasuje do Twojej poczty (Gmail: smtp.gmail.com / 465, Outlook/Microsoft 365: smtp.office365.com / 587),\n"
                 f"  • SMTP_PASS to hasło aplikacji (Gmail), a nie zwykłe hasło,\n"
                 f"  • Twoja poczta pozwala na wysyłkę przez SMTP (konta uczelniane często to blokują).\n"
                 f"Szczegóły: {e}")
    except OSError as e:
        sys.exit(f"\nNie mogę połączyć się z {host}:{port} – {e}")
    with s:
        for o in odbiorcy:
            try:
                s.send_message(zbuduj(o, url, od, user))
                ok += 1
                print(f"  ✓ {o['email']}")
            except smtplib.SMTPException as e:
                print(f"  ✗ {o['email']}: {e}")
            time.sleep(2)  # żeby serwer pocztowy nie uznał tego za spam
    print(f"Gotowe: wysłano {ok}/{len(odbiorcy)}.")


if __name__ == "__main__":
    main()
