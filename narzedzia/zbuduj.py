#!/usr/bin/env python3
"""Seboklarus 2.0 – buduje gotowe strony HTML (PL i EN) do repo.
Uruchom z katalogu repo: python3 narzedzia/zbuduj.py
Nie rusza: styl.css, prywatnosc.html (poza dopisanymi znacznikami w <head>), app-ads.txt, .nojekyll, img/, ukrytych katalogów."""
import json, os, re, html

ADRES = 'https://seboklarusbiuro.github.io'
WEB3FORMS = '0f99ab1b-418d-46b0-98e8-e5c37fdecfe9'  # klucz publiczny formularza (był już na stronie)
GOOGLE = 'Zcjp9denNKvVPHLe7-bNKr_e3HJ_MmD8IqiPNc3Veao'
PLAY = 'https://play.google.com/store/apps/details?id=com.seboklarus.kwiatpaproci'
ITCH, ITCH_GRA, YT = 'https://seboklarusbiuro.itch.io/', 'https://seboklarusbiuro.itch.io/kwiat-paproci', '0hru9cqCuyE'
KAWA = 'https://buycoffee.to/seboklarus'
OKLADKA = ADRES + '/img/kwiat_okladka.jpg'

# klucz strony: (adres PL, adres EN)
ADRESY = {
    'glowna': ('/', '/en/'), 'kwiat': ('/kwiat-paproci/', '/en/fern-flower/'), 'mgla': ('/za-mgla/', '/en/the-mistvale-tales/'),
    'nowosci': ('/aktualnosci/', '/en/news/'), 'autor': ('/o-tworcy/', '/en/about/'), 'wsparcie': ('/wsparcie/', '/en/support/'),
    'kontakt': ('/kontakt/', '/en/contact/'), 'prywatnosc': ('/prywatnosc.html', '/en/privacy/'),
    'stwory': ('/stwory/', '/en/creatures/'), 'muzyka': ('/muzyka/', '/en/music/'),
    'legendy': ('/legendy/', '/en/legends/'),
}
# artykuły: (plik w dane/artykuly bez .pl/.en.md, adres PL, adres EN, obraz, data publikacji)
ARTYKULY = [('kwiat-paproci-noc-kupaly', 'kwiat-paproci-noc-kupaly', 'fern-flower-kupala-night', '/img/kwiat/noc_kupaly.jpg', '2026-12-01'),
            ('leszy-pan-lasu', 'leszy-pan-lasu', 'leshy-lord-of-the-forest', '/img/kwiat/pan_puszczy_1.webp', '2026-12-01'),
            ('domowik-duchy-domu', 'domowik-duchy-domu', 'domovoi-house-spirits', '/img/stwory/domowik.webp', '2026-12-01'),
            ('kurpie-puszcza-biala', 'kurpie-puszcza-biala', 'kurpie-biala-forest-folklore', '/img/mgla_start.jpg', '2026-12-01')]
for _a in ARTYKULY:
    ADRESY['art_' + _a[0]] = (f'/legendy/{_a[1]}/', f'/en/legends/{_a[2]}/')
STWORY = json.load(open('dane/stwory_za_mgla.json', encoding='utf-8'))  # z klasera gry Za Mgłą (zatwierdzone teksty)
SLUG = {'ogniki': ('bledne-ogniki', 'will-o-the-wisps')}
for _k, _v in STWORY.items():
    _pl, _en = SLUG.get(_k, (_k, re.sub(r'[^a-z]+', '-', _v['nazwa_en'].lower()).strip('-')))
    ADRESY['stwor_' + _k] = (f'/stwory/{_pl}/', f'/en/creatures/{_en}/')
MENU = ['kwiat', 'mgla', 'legendy', 'stwory', 'muzyka', 'nowosci', 'autor', 'wsparcie', 'kontakt']
NAZWY = {
    'pl': {'glowna': 'Start', 'kwiat': 'Kwiat Paproci', 'mgla': 'Za Mgłą', 'nowosci': 'Aktualności', 'autor': 'O twórcy',
           'wsparcie': 'Wsparcie', 'kontakt': 'Kontakt', 'stwory': 'Stwory', 'muzyka': 'Muzyka', 'legendy': 'Legendy', 'prywatnosc': 'Polityka prywatności'},
    'en': {'glowna': 'Home', 'kwiat': 'Fern Flower', 'mgla': 'The Mistvale Tales', 'nowosci': 'News', 'autor': 'About',
           'wsparcie': 'Support', 'kontakt': 'Contact', 'stwory': 'Creatures', 'muzyka': 'Music', 'legendy': 'Legends', 'prywatnosc': 'Privacy policy'},
}
ROZMIARY = {}  # wypełniane z plików, żeby width/height były prawdziwe


def rozmiar(plik):
    if plik not in ROZMIARY:
        from PIL import Image
        ROZMIARY[plik] = Image.open(plik.lstrip('/')).size
    return ROZMIARY[plik]


def lekki(src, szer, fmt='webp'):
    """Zmniejszona kopia obrazu w /img/min/ (oryginał zostaje). Tworzona tylko, gdy jej brak albo oryginał jest nowszy."""
    from PIL import Image
    zrodlo = src.lstrip('/')
    cel = f"img/min/{os.path.splitext(os.path.basename(zrodlo))[0]}_{szer}.{fmt}"
    if not os.path.exists(cel) or os.path.getmtime(cel) < os.path.getmtime(zrodlo):
        os.makedirs('img/min', exist_ok=True)
        im = Image.open(zrodlo)
        im = im.convert('RGBA' if im.mode in ('RGBA', 'P', 'LA') else 'RGB')
        if im.width > szer:
            im = im.resize((szer, round(im.height * szer / im.width)), Image.LANCZOS)
        im.save(cel, 'WEBP', quality=80, method=6) if fmt == 'webp' else im.save(cel, optimize=True)
    return '/' + cel


def obraz(src, alt, lazy=True, klasa='', szer=None):
    if szer:
        src = lekki(src, szer)
    w, h = rozmiar(src)
    return (f'<img src="{src}" alt="{html.escape(alt)}" width="{w}" height="{h}"'
            + (' loading="lazy" decoding="async"' if lazy else '') + (f' class="{klasa}"' if klasa else '') + '>')


def galeria(obrazy, etykieta):
    a = ''.join(f'<a href="{s}">{obraz(s, alt, szer=640)}</a>' for s, alt in obrazy)
    return f'<div class="galeria">{a}</div>'


def film(j):
    tyt = 'Zwiastun gry Kwiat Paproci' if j == 'pl' else 'Fern Flower trailer'
    return (f'<a class="film" href="https://www.youtube.com/watch?v={YT}" data-yt="{YT}" data-tytul="{tyt}">'
            f'{obraz(f"/img/zwiastun_{j}.jpg", tyt + (" – obejrzyj na YouTube" if j == "pl" else " – watch on YouTube"), szer=800)}'
            '<span aria-hidden="true">▶</span></a>')


def strona(klucz, j, tytul, opis, tresc, schema=None, obraz_og=OKLADKA, licznik=False, hero_preload=False, aktywny=None):
    pl_url, en_url = (ADRES + a for a in ADRESY[klucz])
    moj = pl_url if j == 'pl' else en_url
    drugi_j = 'en' if j == 'pl' else 'pl'
    drugi = ADRESY[klucz][1 if j == 'pl' else 0]
    n = NAZWY[j]
    linki = ''.join(
        f'<a href="{ADRESY[k][0 if j == "pl" else 1]}"' + (' aria-current="page"' if k == (aktywny or klucz) else '') + f'>{n[k]}</a>' for k in MENU)
    przelacz = f'<a class="jezyk" href="{drugi}" hreflang="{drugi_j}" lang="{drugi_j}">{drugi_j.upper()}</a>'
    menu = 'Menu' if j == 'pl' else 'Menu'
    schematy = ''.join(f'<script type="application/ld+json">{json.dumps(s, ensure_ascii=False)}</script>\n' for s in (schema or []))
    stopka_linki = [(ADRESY['kontakt'][j == 'en'], n['kontakt']), (ADRESY['prywatnosc'][j == 'en'], n['prywatnosc']),
                    (ADRESY['wsparcie'][j == 'en'], n['wsparcie']), (ITCH, 'itch.io'), (f'https://www.youtube.com/watch?v={YT}', 'YouTube'), (KAWA, '☕ ' + ('Postaw kawę' if j == 'pl' else 'Buy me a coffee'))]
    stopka = ' '.join(f'<a href="{h}">{t}</a>' for h, t in stopka_linki)
    licz = ''
    if licznik:  # hits.sh – ten sam identyfikator co dotąd, tylko na stronie głównej PL/EN
        etyk = 'odwiedziny' if j == 'pl' else 'visits'
        licz = (f'<span class="licznik"><img src="https://hits.sh/seboklarusbiuro.github.io.svg?style=flat-square&amp;color=f3b33d'
                f'&amp;labelColor=3a2e20&amp;label={etyk}" alt="{"Licznik wczytań strony" if j == "pl" else "Page view counter"}" height="20" loading="lazy"></span>')
    return f'''<!DOCTYPE html>
<html lang="{j}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(tytul)}</title>
<meta name="description" content="{html.escape(opis)}">
<meta name="author" content="Seboklarus">
<meta name="google-site-verification" content="{GOOGLE}">
<link rel="canonical" href="{moj}">
<link rel="alternate" hreflang="pl" href="{pl_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{pl_url}">
<link rel="icon" type="image/png" href="/img/min/kwiat_ikona_72.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Seboklarus">
<meta property="og:locale" content="{"pl_PL" if j == "pl" else "en_US"}">
<meta property="og:title" content="{html.escape(tytul)}">
<meta property="og:description" content="{html.escape(opis)}">
<meta property="og:url" content="{moj}">
<meta property="og:image" content="{obraz_og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#141913">
{'<link rel="preload" as="image" href="/img/min/kwiat_tlo_960.webp" media="(max-width: 760px)"><link rel="preload" as="image" href="/img/min/kwiat_tlo_1920.webp" media="(min-width: 761px)">' if hero_preload else ''}
<link rel="stylesheet" href="/seboklarus.css">
{schematy}</head>
<body data-strona="{klucz}-{j}">
<a class="pomin" href="#tresc">{"Przejdź do treści" if j == "pl" else "Skip to content"}</a>
<header class="gora">
  <a class="marka" href="{ADRESY['glowna'][j == 'en']}"><img src="/img/min/kwiat_ikona_72.png" alt="" width="36" height="36">SEBOKLARUS</a>
  <nav class="menu-duze" aria-label="{"Menu główne" if j == "pl" else "Main menu"}">{linki}{przelacz}</nav>
  <details class="menu-tel"><summary>{menu} ☰</summary><nav aria-label="{"Menu główne" if j == "pl" else "Main menu"}">{linki}{przelacz}</nav></details>
</header>
<main id="tresc">
{tresc}
</main>
<footer><div class="stopka-wnetrze"><span>© 2026 Seboklarus</span>{stopka}{licz}</div></footer>
<dialog id="powiekszenie" aria-label="{"Powiększenie" if j == "pl" else "Enlarged image"}"><img alt=""><button type="button" aria-label="{"Zamknij" if j == "pl" else "Close"}">✕</button></dialog>
<script src="/seboklarus.js" defer></script>
<script data-goatcounter="https://seboklarus.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
'''


def u(klucz, j):
    return ADRESY[klucz][j == 'en']


# ---------------- treści (wyłącznie z dotychczasowej strony) ----------------
T = {
 'pl': dict(
  kw_haslo='Słowiańska gra idle. Rąb zaczarowany las, odbuduj osadę, pokonaj Leszego i znajdź kwiat paproci w Noc Kupały.',
  kw_platformy='Android – za darmo w Google Play, bez rejestracji.',
  kw_opis='Jesteś drwalem w starej słowiańskiej puszczy. Stukasz w drzewa, celujesz w złote pole, zatrudniasz drwali, a las powoli zdradza swoje tajemnice. Gra toczy się dalej, nawet gdy ją wyłączysz – wracasz kilka razy dziennie i patrzysz, co urosło.',
  kw_cechy=['🪓 złote ciosy z serią aż do ×6 i drwale pomocnicy', '🏡 osada, która ożywa – ludzie, zwierzęta, Kamienny Gródek',
            '🦊 sroka, wiewiórka, lis, świetliki, burze i cztery pory roku', '🌳 kamieniołom, jagodowa polana i Pradawny Las',
            '👹 bossowie: Leszy, Pradąb Peruna, Strażnik Korzeni', '📜 7 ksiąg opowieści z polskich i słowiańskich legend',
            '🎵 8 utworów muzyki, które zmieniają się z miejscem'],
  kw_swieta=['❄️ 1–28 stycznia: Noworoczna Zamieć – Sople i boss Zamieć', '🌱 15 marca – 10 kwietnia: Topienie Marzanny – przebiśniegi i Marzanna',
             '🌾 15 sierpnia – 10 września: Dożynki – kłosy i Żytnia Baba', '🕯️ 25 października – 15 listopada: Dziady – znicze i Upiór',
             '🔮 20 listopada – 2 grudnia: Andrzejki – wosk i Nocnica', '🎄 6–31 grudnia: Szczodre Gody – pierniki, Lodowe Licho i kalendarz adwentowy'],
  kw_galeria=[('las', 'Kwiat Paproci – złote ciosy w lesie'), ('osada', 'Kwiat Paproci – osada'), ('leszy', 'Kwiat Paproci – walka z Leszym'),
              ('kamien', 'Kwiat Paproci – kamieniołom'), ('pradawny', 'Kwiat Paproci – Pradawny Las i Strażnik Korzeni'), ('grodek', 'Kwiat Paproci – Kamienny Gródek')],
  zm_opis='Wnuk albo wnuczka przyjeżdża autobusem PKS do dziadka Antoniego, do zagrody na wsi Leszydół Porzędny. Dziadek zostawił stare radio, harcerski plecak, skrzynię i klaser ze znaczkami. Nad okolicą stoi dziwna mgła, a w niej obudziły się stwory z dawnych legend. Za dnia prowadzisz gospodarstwo i poznajesz wieś, a z lampą i plecakiem ruszasz w mgłę po łupy, zioła i nowych przyjaciół: stwory zawierają z Tobą przymierza, trafiają do klasera jak znaczki i pomagają w zagrodzie.',
  zm_cechy=['🌾 zagroda dziadka: grządki, studnia, szopa, kurnik, kapliczka przy drodze', '🌫️ wypady w mgłę z lampą i plecakiem: im dłużej, tym gęściej',
            '📔 klaser dziadka: znaczki ze stworami – Domowik, Polewik, Skrzat, Wodnik, Leszy i wielu innych', '🤝 przymierza ze stworami: każdy pomaga na swój sposób w zagrodzie i w mgle',
            '🏚️ wieś, która wraca do życia, z sołtysem Andrzejem Perapowskim', '📻 radio dziadka, jego notatki i kartki z przepisami ukryte w mgle'],
  zm_status='Gra jest testowana w domu i przechodzi wielką przebudowę. Zrzuty poniżej pochodzą z aktualnej wersji testowej 0.9.3 – grafika i teksty mogą się jeszcze zmienić. Obserwuj mnie na itch.io, żeby nie przegapić premiery.',
  zm_galeria=[('ekran_startowy', 'Za Mgłą – ekran startowy'), ('bogaty', 'Za Mgłą – zagroda dziadka za dnia'), ('noc', 'Za Mgłą – noc w zagrodzie, ognisko przy płocie'),
              ('klaser', 'Za Mgłą – klaser dziadka ze znaczkami stworów'), ('kapliczka', 'Za Mgłą – kapliczka i przymierze stworów'), ('szeptucha', 'Za Mgłą – nauka u szeptuchy'),
              ('notatka', 'Za Mgłą – notatka dziadka wciśnięta w korę')],
  wpis_data='17.11.2026 · Kwiat Paproci, wersja 2.6.8', wpis_tytul='Naprawione przeładowywanie gry w przeglądarce',
  wpis_tekst='Jeśli gra w przeglądarce po kilku minutach sama się odświeżała – szczególnie na iPhonie – to był mój błąd: każda zmiana muzyki zajmowała coraz więcej pamięci, aż telefon zamykał kartę. Już naprawione, gra zajmuje mniej niż połowę pamięci co wcześniej. Postęp się zapisywał, więc nic nie przepadło.',
  wpis_dodatki='Do tego: bossowie bez zmęczenia, po Panu Puszczy gra idzie dalej (bez napisów końcowych), Chatka Szeptuchy wyjaśnia, skąd zioła, a Pył Świetlików działa też nocą.',
  autor='Jestem tatą z Polski. Gry robię po godzinach, a moi synowie (13 i 11 lat) są pierwszymi testerami (i najsurowszymi krytykami). Gry powstają w silniku Godot. Grafiki robię z ChatGPT i poprawiam ręcznie, muzykę z Suno, a kod piszę razem z Claude – nie ukrywam, że pomaga mi sztuczna inteligencja. Pomysły, legendy i decyzje są nasze.',
  wsparcie='Gra jest darmowa i taka zostanie. Jeśli Ci się spodoba, możesz dorzucić cegiełkę – każda złotówka idzie na kolejne gry.',
  kontakt='Błąd w grze, pomysł, pytanie albo propozycja współpracy – wiadomość trafi prosto do mnie.',
 ),
 'en': dict(
  kw_haslo='A Slavic idle game. Chop an enchanted forest, rebuild the village, defeat the Leshy and find the legendary fern flower on Kupala Night.',
  kw_platformy='Android – free on Google Play, no sign-up.',
  kw_opis="You are a woodcutter in an old Slavic forest. Tap the trees, aim for the golden zone, hire woodcutters and slowly uncover the secrets of the woods. The game keeps going while you're away – come back a few times a day and see what has grown.",
  kw_cechy=['🪓 golden hits with streaks up to ×6 and helpful woodcutters', '🏡 a village that comes alive – people, animals, a Stone Stronghold',
            '🦊 magpie, squirrel, fox, fireflies, storms and four seasons', '🌳 quarry, berry glade and the Ancient Forest',
            "👹 bosses: the Leshy, Perun's Great Oak, the Root Guardian", '📜 7 books of story from Polish and Slavic folklore',
            '🎵 8 music tracks that change with the place'],
  kw_swieta=['❄️ 1–28 January: New Year Blizzard – Icicles and the Blizzard boss', '🌱 15 March – 10 April: Drowning of Marzanna – snowdrops and Marzanna',
             '🌾 15 August – 10 September: Harvest Festival – wheat ears and the Rye Hag', "🕯️ 25 October – 15 November: Dziady (Forefathers' Eve) – candles and the Upyr",
             "🔮 20 November – 2 December: St. Andrew's Eve – wax and Nocnitsa", '🎄 6–31 December: Winter Gody – gingerbread, the Ice Likho and an Advent calendar'],
  kw_galeria=[('las', 'Fern Flower – golden hits in the forest'), ('osada', 'Fern Flower – the village'), ('leszy', 'Fern Flower – fighting the Leshy'),
              ('kamien', 'Fern Flower – stone quarry'), ('pradawny', 'Fern Flower – Ancient Forest and the Root Guardian'), ('grodek', 'Fern Flower – Stone Stronghold')],
  zm_opis="A grandson or granddaughter arrives by bus at grandpa Antoni's farm in the Polish village of Leszydół Porzędny. Grandpa left behind an old radio, a scout backpack, a chest and a stamp album. A strange mist hangs over the land, and creatures from old legends have woken inside it. By day you run the farm and get to know the village; with a lamp and a backpack you head into the mist for loot, herbs and new friends: the creatures make pacts with you, join your album like stamps and help on the farm.",
  zm_cechy=["🌾 grandpa's farm: garden beds, a well, a shed, a chicken coop, a wayside shrine by the road", '🌫️ trips into the mist with a lamp and a backpack: the longer you stay, the thicker it gets',
            "📔 grandpa's stamp album: stamps with creatures – Domovoi, Polevik, Skrzat, Vodník, the Leshy and many more", '🤝 pacts with creatures: each helps in its own way on the farm and in the mist',
            '🏚️ a village coming back to life, with the mayor Andrzej Perapowski', "📻 grandpa's radio, his notes and recipe cards hidden in the mist"],
  zm_status="The game is being tested at home and is going through a big rebuild. The screenshots below come from the current test version 0.9.3 (in Polish) – art and texts may still change. Follow me on itch.io so you don't miss the release.",
  zm_galeria=[('ekran_startowy', 'The Mistvale Tales – title screen'), ('bogaty', "The Mistvale Tales – grandpa's farm by day"), ('noc', 'The Mistvale Tales – night at the farm, fire by the fence'),
              ('klaser', "The Mistvale Tales – grandpa's stamp album with creature stamps"), ('kapliczka', 'The Mistvale Tales – the wayside shrine and creature pacts'), ('szeptucha', "The Mistvale Tales – learning from the village wise woman"),
              ('notatka', "The Mistvale Tales – grandpa's note tucked into tree bark")],
  wpis_data='17.11.2026 · Fern Flower, version 2.6.8', wpis_tytul='Fixed the game reloading in the browser',
  wpis_tekst="If the browser version reloaded after a few minutes – especially on iPhone – that was my bug: every music change took more and more memory until the phone closed the tab. It's fixed now and the game uses less than half the memory it did. Your progress was saved all along, so nothing was lost.",
  wpis_dodatki="Also: no tiredness in boss fights, the game goes on after the Forest Lord (no early credits), the Wise Woman's Hut explains where herbs come from, and Firefly Dust works at night too.",
  autor="I'm a dad from Poland. I make games after hours, and my sons (aged 13 and 11) are the first testers (and the toughest critics). The games are made in the Godot engine. Art is made with ChatGPT and edited by hand, music with Suno, and the code is written together with Claude – I'm open about using AI. The ideas, legends and decisions are ours.",
  wsparcie='The game is free and will stay free. If you like it, you can chip in – it helps make more games.',
  kontakt='A bug, an idea, a question or a business inquiry – your message goes straight to me.',
 ),
}


def lista(el):
    return '<ul class="cechy">' + ''.join(f'<li>{html.escape(x)}</li>' for x in el) + '</ul>'


AKTUALNOSCI = json.load(open('dane/aktualnosci.json', encoding='utf-8'))  # najnowsze na górze; dopisywać przy każdej zmianie strony


def wpis(w, j, naglowek='h3'):
    t, d = w[j], w['data']
    return (f'<article class="wpis"><span class="tag">{d[8:10]}.{d[5:7]}.{d[:4]}</span><{naglowek}>{html.escape(t["tytul"])}</{naglowek}>'
            f'<p>{html.escape(t["tekst"])}</p><p><a href="{u(w["link"], j)}">{html.escape(t["link"])} →</a></p></article>')


def osoba():
    return {'@type': 'Person', 'name': 'Seboklarus', 'url': ADRES + '/', 'sameAs': [ITCH]}


def gra_schema(j, klucz, nazwa, alt, opis, obraz, dostepna):
    s = {'@context': 'https://schema.org', '@type': 'VideoGame', 'name': nazwa, 'alternateName': alt, 'url': ADRES + u(klucz, j),
         'image': ADRES + obraz, 'description': opis, 'inLanguage': j, 'author': osoba()}
    if dostepna:
        s.update({'genre': ['Idle', 'Incremental', 'Clicker'], 'gamePlatform': ['Web browser', 'Android', 'Windows', 'Linux'],
                  'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD', 'url': PLAY},
                  'trailer': {'@type': 'VideoObject', 'name': 'Fern Flower – trailer', 'embedUrl': f'https://www.youtube.com/embed/{YT}',
                              'thumbnailUrl': ADRES + f'/img/zwiastun_{j}.jpg', 'uploadDate': '2026-11-15T00:00:00+01:00',
                              'description': T[j]['kw_haslo']}})
    return s


KWIAT_POSTACIE_PL = [('szeptucha', 'Szeptucha', 'zielarka z chatki, zna dawne opowieści i zioła'), ('leszy_1', 'Leszy', 'pierwszy boss – duch lasu'),
                     ('pan_puszczy_1', 'Pan Puszczy', 'najstarszy z Leszych, czeka w sercu puszczy'), ('straznik_portret', 'Strażnik Korzeni', 'boss Pradawnego Lasu'),
                     ('sroka_1', 'Sroka', 'kradnie błyskotki'), ('wiewiorka_1', 'Wiewiórka', 'biega po lesie'), ('lis_ziewa', 'Lis', 'drzemie w osadzie')]
KWIAT_POSTACIE_EN = [('szeptucha', 'The Wise Woman', 'a herbalist who knows old tales and herbs'), ('leszy_1', 'The Leshy', 'the first boss – the forest spirit'),
                     ('pan_puszczy_1', 'The Forest Lord', 'the oldest of the Leshies, waiting in the heart of the forest'), ('straznik_portret', 'The Root Guardian', 'boss of the Ancient Forest'),
                     ('sroka_1', 'The Magpie', 'steals shiny things'), ('wiewiorka_1', 'The Squirrel', 'runs around the forest'), ('lis_ziewa', 'The Fox', 'naps in the village')]
MIESZKANCY_PL = [('soltys_andrzej', 'Sołtys Andrzej Perapowski'), ('robert_kucharz', 'Kucharz Robert „Mordeczka” Kucharski'), ('babcia', 'Babcia Helena Kowalska'), ('szeptucha', 'Szeptucha Jadwiga „Jarzębina”'),
                 ('kowal', 'Kowal Bartłomiej „Baryła”'), ('handlarz', 'Handlarz Seweryn „Sęk”'), ('gospodyni', 'Gospodyni Maryśka Wrona'), ('traktorzysta', 'Traktorzysta Kamil „Korek”')]
MIESZKANCY_EN = [('soltys_andrzej', 'Mayor Andrzej Perapowski'), ('robert_kucharz', 'Robert “Mordeczka” Kucharski, the army cook'), ('babcia', 'Granny Helena Kowalska'), ('szeptucha', 'Jadwiga “Jarzębina”, the village wise woman'),
                 ('kowal', 'Bartłomiej “Baryła”, the blacksmith'), ('handlarz', 'Seweryn “Sęk”, the trader'), ('gospodyni', 'Maryśka Wrona, the housewife'), ('traktorzysta', 'Kamil “Korek”, the tractor driver')]


def zbuduj(j):
    t, n, pl = T[j], NAZWY[j], j == 'pl'
    play = f'{PLAY}&amp;referrer=utm_source%3Dstrona%26utm_campaign%3Dstrona_{j}'  # Play Console → Pozyskiwanie; reklama podmienia znaczek w seboklarus.js
    kw, zm = n['kwiat'], n['mgla']
    pliki = {}

    # ---- strona główna ----
    tresc = f'''<section class="hero" aria-labelledby="h1"><div>
<span class="tag">{"Niezależne gry z Polski" if pl else "Independent games from Poland"}</span>
<h1 id="h1">{"Gry z duszą słowiańską" if pl else "Games with a Slavic soul"}</h1>
<p>{"Dawne wierzenia, tajemnicze światy i własne historie – gry robione po godzinach przez tatę z Polski." if pl else "Old beliefs, mysterious worlds and our own stories – games made after hours by a dad from Poland."}</p>
<div class="przyciski"><a class="btn" href="#gry">{"Odkryj gry" if pl else "Discover the games"}</a><a class="btn drugi" href="{KAWA}">☕ {"Wesprzyj twórcę" if pl else "Support the creator"}</a></div></div></section>
<section class="sekcja" id="gry"><h2>{"Nasze gry" if pl else "Our games"}</h2><div class="karty">
<article class="karta" id="kwiat">{obraz("/img/kwiat_okladka.jpg", kw, szer=800)}<div><span class="tag">{"Dostępna · idle" if pl else "Available · idle"}</span>
<h3>{kw}</h3><p>{html.escape(t["kw_haslo"])}</p><p class="male">{"Teraz także w Google Play!" if pl else "Now also on Google Play!"}</p><div class="przyciski"><a class="btn" href="{play}" data-play>▶ {"Pobierz z Google Play" if pl else "Get it on Google Play"}</a><a class="btn drugi" href="{u("kwiat", j)}">{"Poznaj grę" if pl else "About the game"}</a></div>
<p class="male">{"Też na <a href=\"" + ITCH_GRA + "\">itch.io</a>: w przeglądarce (też na iPhonie), Windows, Linux i plik APK." if pl else "Also on <a href=\"" + ITCH_GRA + "\">itch.io</a>: in the browser (iPhone too), Windows, Linux and an APK file."}</p></div></article>
<article class="karta" id="mgla">{obraz("/img/mgla_start.jpg", zm + (" – zagroda dziadka we mgle, ekran startowy gry" if pl else " – grandpa's farm in the mist, the game's title screen"), szer=800)}<div><span class="tag">{"W produkcji · zagroda i wypady w mgłę" if pl else "In development · farm and trips into the mist"}</span>
<h3>{zm}</h3><p>{"Zagroda dziadka Antoniego, dziwna mgła i stwory z dawnych legend, które zawierają z Tobą przymierza." if pl else "Grandpa Antoni's farm, a strange mist and creatures from old legends who make pacts with you."}</p>
<div class="przyciski"><a class="btn" href="{u("mgla", j)}">{"Zapowiedź gry" if pl else "Game preview"}</a><a class="btn drugi" href="{ITCH}">{"Obserwuj na itch.io" if pl else "Follow on itch.io"}</a></div></div></article>
</div></section>
<section class="sekcja" id="aktualnosci"><h2>{"Ostatnie aktualności" if pl else "Latest news"}</h2><div class="wpisy">{"".join(wpis(w, j) for w in AKTUALNOSCI[:2])}</div><p><a href="{u("nowosci", j)}">{"Wszystkie aktualności" if pl else "All news"} →</a></p></section>
<section class="sekcja" id="autor"><h2>{"Kto to robi?" if pl else "Who makes these?"}</h2><p style="max-width:860px">{html.escape(t["autor"])}</p><p><a href="{u("autor", j)}">{n["autor"]} →</a></p></section>
<section class="sekcja" id="kontakt"><div class="karty">
<div class="karta tekst" id="wsparcie"><h2>{"Wesprzyj twórcę" if pl else "Support the creator"}</h2><p>{html.escape(t["wsparcie"])}</p><a class="btn" href="{u("wsparcie", j)}">{n["wsparcie"]}</a></div>
<div class="karta tekst"><h2>{"Napisz do mnie" if pl else "Contact me"}</h2><p>{html.escape(t["kontakt"])}</p><a class="btn" href="{u("kontakt", j)}">{n["kontakt"]}</a></div>
</div></section>'''
    sch = [{'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'Seboklarus', 'url': ADRES + u('glowna', j), 'inLanguage': j},
           dict({'@context': 'https://schema.org'}, **osoba())]
    pliki[u('glowna', j)] = strona('glowna', j,
        'Seboklarus – niezależne gry ze słowiańską duszą' if pl else 'Seboklarus – independent games with a Slavic soul',
        'Seboklarus – gry robione po godzinach przez tatę z Polski: darmowa słowiańska gra idle Kwiat Paproci i zapowiedź gry Za Mgłą.' if pl else
        'Seboklarus – games made after hours by a dad from Poland: the free Slavic idle game Fern Flower and the upcoming The Mistvale Tales.',
        tresc, sch, licznik=True, hero_preload=True)

    # ---- Kwiat Paproci ----
    logo = obraz(f'/img/kwiat_logo_{j}.webp', '', lazy=False, klasa='logo')
    tresc = f'''<section class="hero" aria-labelledby="h1"><div>{logo}
<h1 id="h1">{kw}{"" if pl else " <small>(Kwiat Paproci)</small>"}</h1><p>{html.escape(t["kw_haslo"])}</p>
<a class="btn" href="{play}" data-play>▶ {"Pobierz za darmo z Google Play" if pl else "Get it free on Google Play"}</a>
<p class="male">{html.escape(t["kw_platformy"])}</p></div></section>
<section class="sekcja pas"><div>{film(j)}<p class="male">{"Zwiastun uruchomi się dopiero po kliknięciu." if pl else "The trailer loads only after you click it."}</p></div>
<div><h2>{"O co chodzi?" if pl else "What is it?"}</h2><p>{html.escape(t["kw_opis"])}</p></div></section>
<section class="sekcja"><h2>{"Co jest w grze" if pl else "What's in the game"}</h2>{lista(t["kw_cechy"])}</section>
<section class="sekcja" id="swieta"><h2>{"Święta w grze" if pl else "Festivals in the game"}</h2><p style="max-width:860px">{"Kilka razy w roku las zmienia się na święto – większość pochodzi z dawnych słowiańskich i polskich zwyczajów. Włącza się samo według daty. Zbierasz wtedy świąteczne skarby z drzew, głazów i krzaków, walczysz z bossem święta i wymieniasz skarby na nagrody w świątecznym sklepie." if pl else "A few times a year the forest changes for a festival – most of them come from old Slavic and Polish customs. It starts by itself, based on the date. You collect festive treasures from trees, boulders and bushes, fight the festival boss and trade the treasures for rewards in the festival shop."}</p>{lista(t["kw_swieta"])}
<p class="male">{"Noworoczna Zamieć i kalendarz adwentowy są na razie tylko w wersji z Google Play. Na itch.io Szczodre Gody trwają do 6 stycznia." if pl else "The New Year Blizzard and the Advent calendar are only in the Google Play version for now. On itch.io, Winter Gody lasts until 6 January."}</p>
{galeria([("/img/kw_zamiec.jpg", "Kwiat Paproci – Noworoczna Zamieć, zimowy las i fajerwerki" if pl else "Fern Flower – New Year Blizzard, winter forest and fireworks")] + ([("/img/kw_zamiec_okno_pl.jpg", "Kwiat Paproci – okno Noworocznej Zamieci ze sklepem za Sople")] if pl else []), "")}</section>
<section class="sekcja"><h2>{"Platformy" if pl else "Platforms"}</h2><p>{html.escape(t["kw_platformy"])}</p><p>{"Gra jest też w katalogu" if pl else "The game is also listed on"} <a href="https://yeoulgame.com/about/ub2dda14c">Yeoul Games</a> {"(koreański portal z grami niezależnymi; przycisk „Graj” prowadzi na itch.io)." if pl else "(a Korean indie games portal; its Play button leads to itch.io)."}</p>
<p><strong><a href="{play}" data-play>{"Kwiat Paproci w Google Play" if pl else "Fern Flower on Google Play"}</a></strong> {"– wersja na Androida, darmowa; dobrowolne reklamy z nagrodą." if pl else "– the free Android version, with optional rewarded ads."}</p>
<p class="male">{"Gra jest też na <a href=\"" + ITCH_GRA + "\">itch.io</a> – w przeglądarce (też na iPhonie), na Windows i Linux oraz jako plik APK." if pl else "The game is also on <a href=\"" + ITCH_GRA + "\">itch.io</a> – in the browser (iPhone too), for Windows and Linux, and as an APK file."}</p></section>
<section class="sekcja"><h2>{"Postacie i bossowie" if pl else "Characters and bosses"}</h2><div class="karty stwory">{"".join(f'<div class="karta stwor">{obraz(f"/img/kwiat/{k}.webp", o)}<div><h3>{o}</h3><p class="male">{d}</p></div></div>' for k, o, d in (KWIAT_POSTACIE_PL if pl else KWIAT_POSTACIE_EN))}</div>
<p>{"Skąd się wzięła legenda o kwiecie paproci? " if pl else "Where does the fern flower legend come from? "}<a href="{u("art_kwiat-paproci-noc-kupaly", j)}">{"Kwiat paproci i Noc Kupały – legenda" if pl else "The fern flower and Kupala Night – the legend"}</a>.</p>
<p>{"Leszy to prawdziwy stwór ze słowiańskich wierzeń – " if pl else "The Leshy is a real creature from Slavic folklore – "}<a href="{u("stwor_leszy", j)}">{"przeczytaj jego podanie" if pl else "read his legend"}</a>.</p></section>
<section class="sekcja"><h2>{"Muzyka" if pl else "Music"}</h2><p>{"Posłuchaj wszystkich 8 utworów z gry" if pl else "Listen to all 8 tracks from the game"} – <a href="{u("muzyka", j)}">{"muzyka z gier" if pl else "music from the games"}</a>.</p></section>
<section class="sekcja"><h2>{"Ilustracje z gry" if pl else "Illustrations from the game"}</h2>{galeria([("/img/kwiat/noc_kupaly.jpg", "Kwiat Paproci – Noc Kupały" if pl else "Fern Flower – Kupala Night"), ("/img/kwiat/biesiada.jpg", "Kwiat Paproci – biesiada w osadzie" if pl else "Fern Flower – a feast in the village")], "")}</section>
<section class="sekcja"><h2>{"Zrzuty z gry" if pl else "Screenshots"}</h2>{galeria([(f"/img/kw_{s}_{j}.jpg", a) for s, a in t["kw_galeria"]], "Zrzuty z gry" if pl else "Screenshots")}</section>
<section class="sekcja"><h2>{"Zagraj" if pl else "Play"}</h2><p>{html.escape(t["wsparcie"])}</p><div class="przyciski">
<a class="btn" href="{play}" data-play>▶ {"Pobierz z Google Play" if pl else "Get it on Google Play"}</a><a class="btn drugi" href="{u("wsparcie", j)}">♥ {n["wsparcie"]}</a></div></section>'''
    pliki[u('kwiat', j)] = strona('kwiat', j,
        'Kwiat Paproci – darmowa słowiańska gra idle | Seboklarus' if pl else 'Fern Flower – free Slavic idle game | Seboklarus',
        'Kwiat Paproci – darmowa słowiańska gra idle w przeglądarce, na Androida, Windows i Linux. Rąb zaczarowany las, odbuduj osadę, pokonaj Leszego i znajdź kwiat paproci.' if pl else
        'Fern Flower – a free Slavic idle game for the browser, Android, Windows and Linux. Chop an enchanted forest, rebuild the village, defeat the Leshy and find the fern flower.',
        tresc, [gra_schema(j, 'kwiat', 'Kwiat Paproci', 'Fern Flower', t['kw_haslo'], '/img/kwiat_okladka.jpg', True)], hero_preload=True)

    # ---- Za Mgłą ----
    tresc = f'''<section class="hero hero-mgla" aria-labelledby="h1"><div>{obraz(f"/img/mgla_logo_{j}.webp", "", lazy=False, klasa="logo")}
<span class="tag">{"Zapowiedź · w produkcji" if pl else "Coming soon · in development"}</span>
<h1 id="h1">{zm}{"" if pl else " <small>(Za Mgłą)</small>"}</h1>
<p>{"Zagroda dziadka, dziwna mgła i stwory z dawnych legend." if pl else "Grandpa's farm, a strange mist and creatures from old legends."}</p>
<a class="btn" href="{ITCH}">{"Obserwuj na itch.io" if pl else "Follow on itch.io"}</a></div></section>
<section class="sekcja"><h2>{"Fabuła" if pl else "Story"}</h2><p style="max-width:860px">{html.escape(t["zm_opis"])}</p></section>
<section class="sekcja"><h2>{"Co będzie w grze" if pl else "What the game is about"}</h2>{lista(t["zm_cechy"])}</section>
<section class="sekcja"><h2>{"Styl i inspiracje" if pl else "Style and inspirations"}</h2><p style="max-width:860px">{"Grafika łączy kreskówkowy styl dawnych dobranocek z motywami kurpiowskimi – ciepłymi kolorami i zdobieniami jak z wycinanek. Świat gry luźno inspirują Kurpie i okolice Puszczy Białej: tutejsze podania, krajobraz i dawne mapy. Wieś w grze jest wymyślona." if pl else "The art mixes the cartoon style of old Polish bedtime cartoons with Kurpie folk motifs – warm colours and ornaments like paper cut-outs. The game world is loosely inspired by the Kurpie region and the Biała Forest (Puszcza Biała) in Poland: local legends, landscape and old maps. The village in the game is fictional."}</p></section>
<section class="sekcja"><h2>{"Stwory z gry" if pl else "Creatures in the game"}</h2><p>{"Każdy stwór pochodzi z prawdziwych słowiańskich podań. Poznaj ich legendy:" if pl else "Every creature comes from real Slavic folk tales. Read their legends:"}</p>
<div class="karty stwory">{"".join(f'<a class="karta stwor" href="{u("stwor_" + k, j)}">{obraz(f"/img/stwory/{k}.webp", STWORY[k]["nazwa" if pl else "nazwa_en"])}<div><h3>{STWORY[k]["nazwa" if pl else "nazwa_en"]}</h3></div></a>' for k in ["domowik", "leszy", "klobuk", "licho", "wodnik", "ogniki"])}</div>
<p><a class="btn drugi" href="{u("stwory", j)}">{"Wszystkie stwory (15)" if pl else "All creatures (15)"}</a></p></section>
<section class="sekcja"><h2>{"Muzyka i piosenki" if pl else "Music and songs"}</h2><p>{"Posłuchaj muzyki i piosenek z gry, m.in. „Siema, tu sołtys” i „Leszydół pamięta”" if pl else "Listen to the music and songs from the game, e.g. “Hi, it's the mayor” and “Leszydół remembers”"} – <a href="{u("muzyka", j)}">{"muzyka z gier" if pl else "music from the games"}</a>.</p></section>
<section class="sekcja"><h2>{"Mieszkańcy wsi" if pl else "Villagers"}</h2><div class="karty stwory">{"".join(f'<div class="karta stwor">{obraz(f"/img/postacie/{k}.webp", o)}<div><h3>{o}</h3></div></div>' for k, o in (MIESZKANCY_PL if pl else MIESZKANCY_EN))}</div></section>
<section class="sekcja"><h2>{"Status produkcji" if pl else "Development status"}</h2><p style="max-width:860px">{html.escape(t["zm_status"])}</p></section>
<section class="sekcja"><h2>{"Zrzuty z aktualnej wersji testowej" if pl else "Screenshots from the current test version"}</h2>
{galeria([(f"/img/mgla_093/{s}.jpg", a) for s, a in t["zm_galeria"]], "")}
<div class="przyciski"><a class="btn" href="{ITCH}">{"Obserwuj na itch.io" if pl else "Follow on itch.io"}</a><a class="btn drugi" href="{KAWA}">☕ {"Wesprzyj powstawanie gry" if pl else "Support the game's development"}</a></div></section>'''
    pliki[u('mgla', j)] = strona('mgla', j,
        'Za Mgłą – zapowiedź słowiańskiej gry o zagrodzie i mgle | Seboklarus' if pl else 'The Mistvale Tales – upcoming Slavic farm and mist adventure | Seboklarus',
        'Za Mgłą – gra w produkcji: zagroda dziadka na wsi, wypady w mgłę z lampą i plecakiem, stwory z dawnych legend i klaser ze znaczkami.' if pl else
        "The Mistvale Tales – a game in development: grandpa's farm in a Polish village, trips into the mist with a lamp and a backpack, creatures from old legends and a stamp album.",
        tresc, [gra_schema(j, 'mgla', 'Za Mgłą', 'The Mistvale Tales', t['zm_opis'][:300], '/img/mgla_start.jpg', False)],
        obraz_og=ADRES + '/img/mgla_start.jpg')

    # ---- Aktualności ----
    tresc = f'''<section class="naglowek"><h1>{n["nowosci"]}</h1><p>{"Nowości z produkcji gier Seboklarusa." if pl else "News from Seboklarus game development."}</p></section>
<section class="sekcja wpisy">{"".join(wpis(w, j, "h2") for w in AKTUALNOSCI)}</section>'''
    pliki[u('nowosci', j)] = strona('nowosci', j, 'Aktualności – Seboklarus' if pl else 'News – Seboklarus',
        'Aktualności z produkcji gier Kwiat Paproci i Za Mgłą: nowe wersje i poprawki.' if pl else 'News about Fern Flower and The Mistvale Tales: new versions and fixes.', tresc)

    # ---- O twórcy ----
    tresc = f'''<section class="naglowek"><h1>{"O twórcy" if pl else "About the creator"}</h1></section>
<section class="sekcja"><h2>{"Kto to robi?" if pl else "Who makes these?"}</h2><p style="max-width:860px">{html.escape(t["autor"])}</p>
<p><a href="{ITCH}">itch.io</a> · <a href="https://www.youtube.com/watch?v={YT}">YouTube</a> · <a href="{KAWA}">☕ {"Postaw kawę" if pl else "Buy me a coffee"}</a></p></section>'''
    pliki[u('autor', j)] = strona('autor', j, 'O twórcy – Seboklarus' if pl else 'About – Seboklarus',
        'Seboklarus – tata z Polski, który po godzinach robi gry w Godot razem z synami. Otwarcie o pomocy sztucznej inteligencji.' if pl else
        'Seboklarus – a dad from Poland making games in Godot after hours with his sons. Open about using AI.', tresc,
        [dict({'@context': 'https://schema.org'}, **osoba())])

    # ---- Wsparcie ----
    tresc = f'''<section class="naglowek"><h1>{"Wesprzyj twórcę" if pl else "Support the creator"}</h1><p>{html.escape(t["wsparcie"])}</p></section>
<section class="sekcja"><div class="karty">
<div class="karta tekst"><h2>itch.io</h2><p>{"Dobrowolna wpłata przy grze Kwiat Paproci." if pl else "An optional payment for Fern Flower."}</p><a class="btn" href="{ITCH_GRA}/purchase">♥ {"Wesprzyj na itch.io" if pl else "Support on itch.io"}</a></div>
<div class="karta tekst"><h2>BuyCoffee</h2><p>{"Postaw kawę twórcy." if pl else "Buy the creator a coffee."}</p><a class="btn" href="{KAWA}">☕ {"Postaw kawę" if pl else "Buy me a coffee"}</a></div>
</div></section>'''
    pliki[u('wsparcie', j)] = strona('wsparcie', j, 'Wsparcie – Seboklarus' if pl else 'Support – Seboklarus',
        'Gry Seboklarusa są darmowe. Możesz wesprzeć twórcę na itch.io albo przez BuyCoffee.' if pl else
        "Seboklarus's games are free. You can support the creator on itch.io or via BuyCoffee.", tresc)

    # ---- Kontakt ----
    pole = lambda nazwa, etyk, typ, attr: f'<label>{etyk}<input type="{typ}" name="{nazwa}" {attr}></label>'
    tresc = f'''<section class="naglowek"><h1>{"Napisz do mnie" if pl else "Contact me"}</h1><p>{html.escape(t["kontakt"])}</p></section>
<section class="sekcja"><form id="formularz" action="https://api.web3forms.com/submit" method="POST">
<input type="hidden" name="access_key" value="{WEB3FORMS}">
<input type="hidden" name="subject" value="Wiadomość ze strony seboklarusbiuro.github.io">
<input type="hidden" name="from_name" value="Strona Seboklarus">
<input type="checkbox" name="botcheck" class="ukryty" tabindex="-1" autocomplete="off" aria-hidden="true">
{pole("name", "Imię lub nick" if pl else "Name or nickname", "text", 'maxlength="80" autocomplete="name"')}
{pole("email", "Twój e-mail (jeśli chcesz odpowiedź)" if pl else "Your e-mail (if you want a reply)", "email", 'maxlength="120" autocomplete="email"')}
<label>{"Wiadomość" if pl else "Message"}<textarea name="message" rows="6" maxlength="4000" required></textarea></label>
<div><button type="submit" class="btn">{"Wyślij" if pl else "Send"}</button></div>
<p id="wynik" class="male" role="status" aria-live="polite"></p>
</form></section>'''
    pliki[u('kontakt', j)] = strona('kontakt', j, 'Kontakt – Seboklarus' if pl else 'Contact – Seboklarus',
        'Napisz do Seboklarusa: błąd w grze, pomysł, pytanie albo propozycja współpracy.' if pl else
        'Contact Seboklarus: a bug, an idea, a question or a business inquiry.', tresc)
    return pliki


def polityka_en():
    src = open('prywatnosc.html', encoding='utf-8').read()
    sekcja = re.search(r'<section id="en" lang="en">(.*?)</section>', src, re.S).group(1)
    sekcja = sekcja.replace('<h2>Privacy Policy</h2>', '<h1>Privacy Policy – Kwiat Paproci (Fern Flower)</h1>', 1)
    tresc = f'<section class="sekcja polityka">{sekcja}</section>'
    return strona('prywatnosc', 'en', 'Privacy Policy – Kwiat Paproci (Fern Flower) | Seboklarus',
                  'Privacy policy of the game Kwiat Paproci (Fern Flower) by Seboklarus: what happens to data in the browser and Android versions.', tresc)


def prywatnosc_head():
    """Dopisuje do starej polityki tylko znaczniki SEO w <head> – treść i deklaracje bez zmian."""
    src = open('prywatnosc.html', encoding='utf-8').read()
    src = re.sub(r'\n<!-- seo-2\.0 -->.*?<!-- /seo-2\.0 -->', '', src, flags=re.S)
    dodatek = ('\n<!-- seo-2.0 -->\n<meta name="description" content="Polityka prywatności gry Kwiat Paproci (Seboklarus): co dzieje się z danymi w wersji przeglądarkowej i na Androida.">\n'
               f'<link rel="canonical" href="{ADRES}/prywatnosc.html">\n<link rel="alternate" hreflang="pl" href="{ADRES}/prywatnosc.html">\n'
               f'<link rel="alternate" hreflang="en" href="{ADRES}/en/privacy/">\n<link rel="alternate" hreflang="x-default" href="{ADRES}/prywatnosc.html">\n<style>a {{ overflow-wrap: anywhere; }}</style>\n<!-- /seo-2.0 -->')
    src = src.replace('</title>', '</title>' + dodatek, 1)
    open('prywatnosc.html', 'w', encoding='utf-8').write(src)


def okruszki(j, ogniwa):
    """Widoczna ścieżka + BreadcrumbList (zgodne ze sobą)."""
    li = ' › '.join(f'<a href="{h}">{t}</a>' if h else f'<span aria-current="page">{t}</span>' for t, h in ogniwa)
    sch = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        dict({'@type': 'ListItem', 'position': i + 1, 'name': t}, **({'item': ADRES + h} if h else {})) for i, (t, h) in enumerate(ogniwa)]}
    return f'<nav class="okruszki" aria-label="{"Ścieżka" if j == "pl" else "Breadcrumb"}">{li}</nav>', sch


ART_STWORA = {'leszy': 'leszy-pan-lasu', 'borowy': 'leszy-pan-lasu', 'domowik': 'domowik-duchy-domu', 'uboze': 'domowik-duchy-domu', 'skrzat': 'domowik-duchy-domu', 'kikimora': 'domowik-duchy-domu'}


def zbuduj_stwory(j):
    pl, n = j == 'pl', NAZWY[j]
    e = '' if pl else '_en'
    nazwa = lambda v: v['nazwa'] if pl else v['nazwa_en']
    zm = n['mgla']
    pliki, karty = {}, ''
    klucze = list(STWORY)
    for i, k in enumerate(klucze):
        v = STWORY[k]
        karty += (f'<a class="karta stwor" href="{u("stwor_" + k, j)}">{obraz(f"/img/stwory/{k}.webp", nazwa(v))}'
                  f'<div><h3>{nazwa(v)}</h3><p class="male">{html.escape(v["skad" + e])}</p></div></a>')
        poprz, nast = klucze[i - 1], klucze[(i + 1) % len(klucze)]
        nav, sch = okruszki(j, [(n['stwory'], u('stwory', j)), (nazwa(v), None)])
        tresc = f"""<section class="naglowek">{nav}<div class="stwor-glowa">{obraz(f"/img/stwory/{k}.webp", nazwa(v), lazy=False)}<div>
<span class="tag">{"Stwór ze słowiańskich wierzeń · gra Za Mgłą" if pl else "A creature from Slavic folklore · The Mistvale Tales"}</span>
<h1>{nazwa(v)}{"" if pl or v["nazwa"] == v["nazwa_en"] else f' ({v["nazwa"]})'} <small>{"– podanie i pochodzenie" if pl else "– legend and origin"}</small></h1>
<p>{"Skąd to wierzenie" if pl else "Where the belief comes from"}: {html.escape(v["skad" + e])}</p></div></div></section>
<section class="sekcja"><h2>{"Podanie" if pl else "The legend"}</h2><p style="max-width:860px">{html.escape(v["podanie" + e])}</p>
<p class="male">{"Podanie opowiedziane własnymi słowami, w łagodnej wersji odpowiedniej dla dzieci. Wersje wierzeń różnią się w zależności od regionu." if pl else "The legend retold in our own words, in a gentle version suitable for children. Versions of the belief differ from region to region."}</p></section>
<section class="sekcja"><h2>{"W grze " + zm if pl else "In " + zm}</h2><p class="male">{"To już fikcja gry, nie część wierzenia." if pl else "This part is game fiction, not part of the folk belief."}</p>
<ul class="cechy"><li>🏡 {"W zagrodzie" if pl else "On the farm"}: {html.escape(v["zagroda" + e].replace("**", ""))}</li><li>🌫️ {"Na wypadzie w mgłę" if pl else "On trips into the mist"}: {html.escape(v["wypad" + e])}</li>
<li>📻 {"Słówko dziadka" if pl else "Grandpa's note"}: <em>{html.escape(v["slowko" + e])}</em></li></ul>
{f'<p>📜 {"Więcej w artykule" if pl else "More in the article"}: <a href="{u("art_" + ART_STWORA[k], j)}">{("Leszy – pan lasu" if pl else "The Leshy – lord of the forest") if ART_STWORA[k] == "leszy-pan-lasu" else ("Domowik i duchy domu" if pl else "The Domovoi and house spirits")}</a></p>' if k in ART_STWORA else ""}
<div class="przyciski"><a class="btn" href="{u("mgla", j)}">{"O grze " + zm if pl else "About " + zm}</a><a class="btn drugi" href="{u("stwory", j)}">{"Wszystkie stwory" if pl else "All creatures"}</a></div>
<p class="male">{"Podoba Ci się ten projekt? Możesz" if pl else "Enjoying this project? You can"} <a href="{KAWA}">{"postawić mi kawę ☕" if pl else "buy me a coffee ☕"}</a>.</p>
<p>← <a href="{u("stwor_" + poprz, j)}">{nazwa(STWORY[poprz])}</a> · <a href="{u("stwor_" + nast, j)}">{nazwa(STWORY[nast])}</a> →</p></section>"""
        tyt = (f'{v["nazwa"]} – stwór ze słowiańskich wierzeń, podanie i pochodzenie | Seboklarus' if pl
               else f'{v["nazwa_en"]} – a creature from Slavic folklore: legend and origin | Seboklarus')
        opis = (v['podanie'] if pl else v['podanie_en'])[:150].rsplit(' ', 1)[0] + '…'
        pliki[u('stwor_' + k, j)] = strona('stwor_' + k, j, tyt, opis, tresc, [sch], obraz_og=ADRES + f'/img/stwory/{k}.webp', aktywny='stwory')
    nav, sch = okruszki(j, [(n['stwory'], None)])
    tresc = f"""<section class="naglowek">{nav}<h1>{"Stwory ze słowiańskich wierzeń" if pl else "Creatures from Slavic folklore"}</h1>
<p>{"Domowik, Leszy, Kłobuk, Licho i inni – stwory z polskich i słowiańskich podań, które spotkasz w grze " + zm + ". Przy każdym: prawdziwe podanie opowiedziane własnymi słowami, skąd pochodzi wierzenie i jak stwór pomaga w grze." if pl else "Domovoi, Leshy, Klobuk, Likho and others – creatures from Polish and Slavic folk tales that you meet in " + zm + ". For each: the real legend retold in our own words, where the belief comes from and how the creature helps in the game."}</p></section>
<section class="sekcja"><div class="karty stwory">{karty}</div></section>
<section class="sekcja"><h2>{"Do poczytania" if pl else "Further reading"}</h2><p class="male">{"Jeśli chcesz poznać te wierzenia dokładniej, sięgnij po opracowania etnografów i historyków, np. „Mitologia Słowian” Aleksandra Gieysztora, „Lud” Oskara Kolberga czy „Wielka księga demonów polskich” Barbary i Adama Podgórskich." if pl else "To learn more about these beliefs, look for works by ethnographers and historians, e.g. Aleksander Gieysztor's “Mitologia Słowian”, Oskar Kolberg's “Lud” or Barbara and Adam Podgórski's “Wielka księga demonów polskich”."}</p></section>"""
    pliki[u('stwory', j)] = strona('stwory', j,
        'Stwory ze słowiańskich wierzeń – Domowik, Leszy, Kłobuk i inni | Seboklarus' if pl else 'Creatures from Slavic folklore – Domovoi, Leshy, Klobuk and more | Seboklarus',
        'Słowiańskie stwory i demony z polskich podań: Domowik, Leszy, Kłobuk, Licho, Skrzat, Błędne ogniki i inni – podania, pochodzenie i rola w grze Za Mgłą.' if pl else
        'Slavic creatures and spirits from folk tales: Domovoi, Leshy, Klobuk, Likho, Skrzat, will-o-the-wisps and more – legends, origins and their role in The Mistvale Tales.',
        tresc, [sch], obraz_og=ADRES + '/img/stwory/leszy.webp')
    return pliki


UTWORY_KWIAT = [('muzyka_menu', 'Kwiat Paproci', 'The Fern Flower'), ('muzyka_las', 'Las za dnia', 'Forest by Day'), ('muzyka_noc', 'Noc świetlików', 'Firefly Night'),
                ('muzyka_osada', 'Jarmark w osadzie', 'Village Fair'), ('muzyka_boss', 'Walka ze strażnikiem lasu', 'Forest Guardian Battle'), ('muzyka_kupala', 'Noc Kupały', 'Kupala Night'),
                ('muzyka_pradawny', 'Pradawny Las', 'Ancient Forest'), ('muzyka', 'Pierwszy motyw', 'First Theme')]
UTWORY_MGLA = [('muzyka_menu', 'Za Mgłą (menu)', 'The Mistvale Tales (menu)'), ('muzyka_zagroda', 'Zagroda dziadka', "Grandpa's homestead"), ('muzyka_wies', 'Wieś się budzi', 'The village wakes'),
               ('muzyka_wypad', 'W mgłę', 'Into the fog'), ('muzyka_noc', 'Ognisko przy płocie (noc)', 'Fire by the fence (night)'), ('muzyka_leszy', 'Leszy, strażnik starego lasu', 'Leshy, guardian of the old forest'),
               ('muzyka_mgla_menu', 'Mgła – menu', 'Fog – menu'), ('muzyka_mgla_wies', 'Mgła – wieś', 'Fog – village'),
               ('muzyka_leszydol_pamieta', 'Leszydół pamięta (piosenka)', 'Leszydół remembers (song)'), ('muzyka_za_mgla_w_leszydole', 'Za mgłą, w Leszydole', 'Beyond the fog, in Leszydół'),
               ('muzyka_sobota', 'Sobota w Leszydole', 'Saturday in Leszydół'), ('muzyka_list', 'List do tych, co wyjechali', 'A letter to those who left'),
               ('muzyka_mgla_nie_wrog', 'Mgła to nie wróg', 'Fog is not the enemy'), ('muzyka_tablica', 'Tablica ogłoszeń', 'Notice board'),
               ('muzyka_ziolka', 'Ziółka sołtysa', "The mayor's herbs"), ('muzyka_siema', 'Siema, tu sołtys', "Hi, it's the mayor")]


def zbuduj_muzyka(j):
    pl, n = j == 'pl', NAZWY[j]
    lista = lambda gra, utw: '<ol class="utwory">' + ''.join(
        f'<li><span>{html.escape(t_pl if pl else t_en)}</span><audio controls controlslist="nodownload noplaybackrate" preload="none" src="/audio/{gra}_{plik}.mp3"></audio></li>'
        for plik, t_pl, t_en in utw) + '</ol>'
    tresc = f"""<section class="naglowek"><h1>{"Muzyka z gier" if pl else "Music from the games"}</h1>
<p>{"Posłuchaj muzyki z gier Kwiat Paproci i Za Mgłą – słowiańskie, folkowe klimaty: las, noc świetlików, jarmark, Noc Kupały, mglista wieś i piosenki sołtysa." if pl else "Listen to the music from Fern Flower and The Mistvale Tales – Slavic folk moods: the forest, firefly nights, a village fair, Kupala Night, a misty village and the mayor's songs."}</p>
<p class="male"><strong>{"Uczciwie:" if pl else "To be honest:"}</strong> {"muzyka powstała przy pomocy sztucznej inteligencji – w programie Suno. Pomysły, nastrój i teksty piosenek przygotowuję sam, razem z czatami AI (ChatGPT, Claude), a potem wybieram utwory i dopasowuję je do miejsc w grze. Tu można ich tylko posłuchać (w lżejszej jakości niż w grze)." if pl else "the music was made with the help of AI – in Suno. I come up with the ideas, the mood and the song lyrics myself, together with AI chats (ChatGPT, Claude), then pick the tracks and fit them to places in the game. Here you can only listen to them (in lighter quality than in the game)."}</p></section>
<section class="sekcja"><h2><a href="{u("kwiat", j)}">{n["kwiat"]}</a></h2><p class="male">{"W grze muzyka sama zmienia się z miejscem." if pl else "In the game the music changes with the place."}</p>{lista("kwiat", UTWORY_KWIAT)}</section>
<section class="sekcja"><h2><a href="{u("mgla", j)}">{n["mgla"]}</a></h2><p class="male">{"Gra jest w produkcji – utwory mogą się jeszcze zmienić. Piosenki są po polsku, śpiewane m.in. w imieniu sołtysa Leszydołu." if pl else "The game is in development – tracks may still change. The songs are in Polish, some sung on behalf of the village mayor."}</p>{lista("mgla", UTWORY_MGLA)}</section>
<section class="sekcja"><p class="male">{"Podoba Ci się? Możesz" if pl else "Like it? You can"} <a href="{KAWA}">{"postawić mi kawę ☕" if pl else "buy me a coffee ☕"}</a>.</p></section>"""
    return {u('muzyka', j): strona('muzyka', j, 'Muzyka z gier Kwiat Paproci i Za Mgłą – słowiański folk | Seboklarus' if pl else 'Music from Fern Flower and The Mistvale Tales – Slavic folk | Seboklarus',
        'Posłuchaj muzyki z gier Seboklarusa: słowiańskie, folkowe utwory z Kwiatu Paproci i piosenki z Za Mgłą. Muzyka powstała z pomocą AI (Suno).' if pl else
        "Listen to the music from Seboklarus's games: Slavic folk tracks from Fern Flower and songs from The Mistvale Tales. Made with the help of AI (Suno).", tresc)}


def md_html(tekst):
    """Prosty Markdown artykułów: #, ##, listy „- ”, **pogrubienie**, gołe adresy → linki. Zwraca (tytuł, html)."""
    def linia(t):
        t = html.escape(t, quote=False)
        t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
        t = re.sub(r'\[([^\]]+)\]\((/[^)\s]*)\)', r'<a href="\2">\1</a>', t)
        return re.sub(r'(?<!href=")(https?://[^\s<]+)', r'<a href="\1">\1</a>', t)
    tytul, out, lista = '', [], False
    for blok in tekst.strip().split('\n\n'):
        b = blok.strip()
        if b.startswith('# '):
            tytul = b[2:].strip(); continue
        if b.startswith('## '):
            out.append(f'<h2>{linia(b[3:])}</h2>')
        elif b.startswith('- '):
            out.append('<ul class="zrodla">' + ''.join(f'<li>{linia(x[2:])}</li>' for x in b.split('\n') if x.startswith('- ')) + '</ul>')
        else:
            out.append(f'<p>{linia(" ".join(b.split()))}</p>')
    return tytul, '\n'.join(out)


def zbuduj_legendy(j):
    pl, n = j == 'pl', NAZWY[j]
    pliki, karty = {}, ''
    for plik, _, _, obr, data in ARTYKULY:
        tytul, tresc_art = md_html(open(f'dane/artykuly/{plik}.{j}.md', encoding='utf-8').read())
        klucz = 'art_' + plik
        krotki = tytul.split(' – ')[0]
        opis = re.sub('<[^>]+>', '', tresc_art.split('</p>')[0])[:155].rsplit(' ', 1)[0].rstrip('.,;:–') + '…'
        nav, sch = okruszki(j, [(n['legendy'], u('legendy', j)), (krotki, None)])
        art = {'@context': 'https://schema.org', '@type': 'Article', 'headline': tytul, 'image': ADRES + obr, 'datePublished': data,
               'inLanguage': j, 'author': osoba(), 'mainEntityOfPage': ADRES + u(klucz, j)}
        tresc = f"""<section class="naglowek">{nav}<h1>{html.escape(tytul)}</h1><p class="male">{"Opublikowano" if pl else "Published"}: {data[8:10]}.{data[5:7]}.{data[:4]} · Seboklarus</p></section>
<section class="sekcja artykul">{obraz(obr, krotki, lazy=False, szer=800)}
{tresc_art}
<p class="male">{"Tekst przygotowany z pomocą AI (ChatGPT i Claude) na podstawie podanych źródeł; źródła sprawdziliśmy." if pl else "Text prepared with the help of AI (ChatGPT and Claude) based on the sources listed; we checked the sources."}</p>
<div class="przyciski"><a class="btn" href="{u("kwiat", j)}">{n["kwiat"]}</a><a class="btn drugi" href="{u("stwory", j)}">{"Stwory ze słowiańskich wierzeń" if pl else "Creatures from Slavic folklore"}</a></div>
<p class="male">{"Podobają Ci się takie teksty? Możesz" if pl else "Enjoy articles like this? You can"} <a href="{KAWA}">{"postawić mi kawę ☕" if pl else "buy me a coffee ☕"}</a>.</p></section>"""
        pliki[u(klucz, j)] = strona(klucz, j, f'{tytul} | Seboklarus', opis, tresc, [sch, art], obraz_og=ADRES + obr, aktywny='legendy')
        karty += f'<a class="karta stwor legenda" href="{u(klucz, j)}">{obraz(obr, krotki, szer=640)}<div><h3>{html.escape(krotki)}</h3><p class="male">{html.escape(opis)}</p></div></a>'
    nav, sch = okruszki(j, [(n['legendy'], None)])
    tresc = f"""<section class="naglowek">{nav}<h1>{"Słowiańskie legendy, baśnie i wierzenia" if pl else "Slavic legends, folk tales and beliefs"}</h1>
<p>{"Dawne podania, które zainspirowały nasze gry – opowiedziane własnymi słowami, ze źródłami. Zawsze oddzielamy to, co mówi legenda, od tego, co wymyśliliśmy w grze." if pl else "Old folk tales that inspired our games – retold in our own words, with sources. We always keep what the legend says separate from what we made up for the game."}</p></section>
<section class="sekcja"><div class="karty">{karty}</div></section>
<section class="sekcja"><h2>{"Stwory ze słowiańskich wierzeń" if pl else "Creatures from Slavic folklore"}</h2><p>{"Domowik, Leszy, Kłobuk, Licho i inni – 15 stworów z podaniami:" if pl else "Domovoi, Leshy, Klobuk, Likho and others – 15 creatures with their legends:"} <a href="{u("stwory", j)}">{n["stwory"]}</a>.</p></section>"""
    pliki[u('legendy', j)] = strona('legendy', j, 'Słowiańskie legendy, baśnie i wierzenia | Seboklarus' if pl else 'Slavic legends, folk tales and beliefs | Seboklarus',
        'Słowiańskie legendy i wierzenia, które zainspirowały gry Kwiat Paproci i Za Mgłą: kwiat paproci, Noc Kupały i stwory z podań – własnymi słowami, ze źródłami.' if pl else
        'Slavic legends and beliefs that inspired Fern Flower and The Mistvale Tales: the fern flower, Kupala Night and folk creatures – in our own words, with sources.', tresc, [sch])
    return pliki


def strona_404():
    return f'''<!DOCTYPE html>
<html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nie ma takiej strony / Page not found – Seboklarus</title><meta name="robots" content="noindex">
<link rel="icon" type="image/png" href="/img/min/kwiat_ikona_72.png"><link rel="stylesheet" href="/seboklarus.css"></head>
<body><header class="gora"><a class="marka" href="/"><img src="/img/min/kwiat_ikona_72.png" alt="" width="36" height="36">SEBOKLARUS</a></header>
<main id="tresc"><section class="naglowek"><h1>Nie ma takiej strony</h1><p>Ten adres nie istnieje albo został przeniesiony.</p>
<div class="przyciski"><a class="btn" href="/">Strona główna</a><a class="btn drugi" href="/kwiat-paproci/">Kwiat Paproci</a><a class="btn drugi" href="/za-mgla/">Za Mgłą</a></div></section>
<section class="naglowek" lang="en"><h2>Page not found</h2><p>This address does not exist or has moved.</p>
<div class="przyciski"><a class="btn" href="/en/">Home</a><a class="btn drugi" href="/en/fern-flower/">Fern Flower</a><a class="btn drugi" href="/en/the-mistvale-tales/">The Mistvale Tales</a></div></section></main>
<script data-goatcounter="https://seboklarus.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body></html>
'''


def main():
    # kopie używane wprost w HTML/CSS (ikona, tła hero)
    lekki('/img/kwiat_ikona.png', 72, 'png')
    for plik in ('/img/kwiat_tlo.jpg', '/img/mgla_start.jpg'):
        lekki(plik, 960); lekki(plik, 1920)
    pliki = {**zbuduj('pl'), **zbuduj('en'), **zbuduj_stwory('pl'), **zbuduj_stwory('en'), **zbuduj_muzyka('pl'), **zbuduj_muzyka('en'), **zbuduj_legendy('pl'), **zbuduj_legendy('en'), '/en/privacy/': polityka_en(), '/404.html': strona_404()}
    for adres, tresc in pliki.items():
        sciezka = adres.lstrip('/') + ('index.html' if adres.endswith('/') else '')
        os.makedirs(os.path.dirname(sciezka) or '.', exist_ok=True)
        open(sciezka, 'w', encoding='utf-8').write(tresc)
    prywatnosc_head()
    urls = [ADRES + a for para in ADRESY.values() for a in para]
    open('sitemap.xml', 'w', encoding='utf-8').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                                      + ''.join(f'  <url><loc>{x}</loc></url>\n' for x in urls) + '</urlset>\n')
    print(len(pliki), 'stron +', 'sitemap', len(urls), 'adresów')


if __name__ == '__main__':
    main()
