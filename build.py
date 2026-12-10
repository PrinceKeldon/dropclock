#!/usr/bin/env python3
"""Static multilingual launch-site generator.

Run:  python3 build.py        ->  writes ./dist  (upload that folder to any static host)

Before deploying, edit the CONFIG block below (SITE_URL, affiliate tags).
When Rockstar announces one official unlock time, set UNLOCK_UTC and rebuild.
"""
import json
import os
import shutil
from html import escape
from urllib.parse import quote_plus

# ----------------------------- CONFIG ---------------------------------------
SITE_URL = "https://dropclock.live"     # your domain, no trailing slash
BRAND = "DropClock"                    # neutral brand, no game trademarks

# One Amazon Associates tracking ID per store. Replace the placeholders.
AFFILIATE_TAGS = {
    "amazon.ae": "YOURTAG-AE",   # needs a UAE/Egypt address, skipped for now
    "amazon.com": "dropclock-21",
    "amazon.co.uk": "dropclock-21",
    "amazon.ca": "dropclock-21",
    "amazon.de": "dropclock-21",
    "amazon.fr": "dropclock-21",
    "amazon.es": "dropclock-21",
    "amazon.it": "dropclock-21",
    "amazon.pl": "dropclock-21",
    "amazon.nl": "dropclock-21",
}

# Optional per-page tracking IDs: {page: {store: tag}}. Create the IDs in Associates, then add them here,
# e.g. {"ssd": {"amazon.de": "dropclock-ssd-21"}}. Any page/store not listed uses AFFILIATE_TAGS.
PAGE_TAGS = {}

# Google Search Console ownership file, served at /<name> (HTML-file verification).
GOOGLE_VERIFICATION_FILE = "googleae33614df66708bc.html"
# -----------------------------------------------------------------------------

# Game data lives in games.json (featured game, release date, unlock time, sources).
with open("games.json", encoding="utf-8") as _f:
    DATA = json.load(_f)
GAME = next(g for g in DATA["games"] if g["slug"] == DATA["featured"])
GAMES = DATA["games"]  # full catalog for multi-game pages
UNLOCK_UTC = GAME["unlock"].get("utc")        # set to e.g. "2026-11-19T05:00:00Z" once one official time exists
TARGET_LOCAL = GAME["unlock"]["local"]
SRC = {}
for _g in GAMES:
    for _x in _g.get("sources", []):
        SRC[_x["key"]] = _x
for _x in DATA.get("sources", []):
    SRC[_x["key"]] = _x
PAGES = ("home", "hw", "size", "help", "ext", "ssd", "releases", "guides", "gear",
         "g-money", "g-miss", "g-perf", "g-pc", "g-next")
GUIDE_PATH = {
    "g-money": "guides/money/",
    "g-miss": "guides/missables/",
    "g-perf": "guides/performance/",
    "g-pc": "guides/pc/",
    "g-next": "guides/next/",
}
SOLO_PAGES = ("kit", "music", "license")
NOINDEX_PAGES = ("music", "license")
with open("music.json", encoding="utf-8") as _m:
    MUSIC = json.load(_m)

LANG_ORDER = ["en", "de", "fr", "es", "it", "pl", "nl", "ar"]
STORE = {
    "en": "amazon.com", "ar": "amazon.ae", "de": "amazon.de", "fr": "amazon.fr",
    "es": "amazon.es", "it": "amazon.it", "pl": "amazon.pl", "nl": "amazon.nl",
}
NATIVE = {
    "en": "English", "de": "Deutsch", "fr": "Français", "es": "Español",
    "it": "Italiano", "pl": "Polski", "nl": "Nederlands", "ar": "العربية",
}
CITY_TZ = ["Europe/Berlin", "Europe/Paris", "Europe/Madrid", "Europe/Rome",
           "Europe/Warsaw", "Europe/Amsterdam", "Asia/Dubai"]


MONTHS = {
    "en": "January February March April May June July August September October November December".split(),
    "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split(),
    "fr": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split(),
    "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split(),
    "it": "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split(),
    "pl": "stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października listopada grudnia".split(),
    "nl": "januari februari maart april mei juni juli augustus september oktober november december".split(),
    "ar": "يناير فبراير مارس أبريل مايو يونيو يوليو أغسطس سبتمبر أكتوبر نوفمبر ديسمبر".split(),
}
DATE_FMT = {
    "en": "{m} {d}, {y}", "de": "{d}. {m} {y}", "fr": "{d} {m} {y}", "es": "{d} de {m} de {y}",
    "it": "{d} {m} {y}", "pl": "{d} {m} {y}", "nl": "{d} {m} {y}", "ar": "{d} {m} {y}",
}


def fmt_date(lang, iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return DATE_FMT[lang].format(d=d, m=MONTHS[lang][m - 1], y=y)


T = {
    "en": dict(
        title="{game} unlock time by city - countdown",
        desc="When does {game} unlock where you live? Countdown to {date} on PS5 and Xbox Series X|S.",
        h1="When does {game} unlock for you?",
        sub="Countdown to {date} for PS5 and Xbox Series X|S.",
        official="Official unlock time confirmed by Rockstar.",
        cd=["Days", "Hours", "Min", "Sec"], released="{game} is out!",
        local="Your local time", col_city="City", col_time="Unlock (local time)",
        assumed_cell="00:00", nav_hw="PS5 storage", nav_home="Countdown",
        hw_title="Which SSD for PS5: what to check before you buy",
        hw_desc="Requirements for PS5 storage expansion: M.2 NVMe Gen4, read speed, heatsink and more.",
        hw_h1="More storage for your PS5: what to know before you buy",
        hw_intro="Big games fill the internal SSD fast. These are the requirements for PS5 storage expansion.",
        specs_h="What to check",
        specs=["PCIe Gen4 x4 NVMe SSD in M.2 format (usually 2280)",
               "Recommended read speed: 5,500 MB/s or higher",
               "A heatsink is required, either built in or fitted separately",
               "Capacities from 250 GB to 8 TB are supported",
               "An external USB drive can store PS5 games but not run them"],
        xbox="Xbox Series X|S uses a proprietary expansion card: a regular M.2 SSD will not fit.",
        buy_h="See on Amazon",
        buy=["PS5-compatible M.2 SSDs", "Xbox expansion card", "DualSense controller"],
        queries=["PS5 M.2 SSD heatsink", "Xbox Series expansion card", "DualSense controller"],
        disclosure="As an Amazon Associate we earn from qualifying purchases. The price you pay does not change.",
        footer="Independent fan site. Not affiliated with Rockstar Games or Take-Two Interactive. GTA is a trademark of its respective owners.",
        cities=["Berlin", "Paris", "Madrid", "Rome", "Warsaw", "Amsterdam", "Dubai"],
        tzlabel="Detected time zone",
    ),
    "de": dict(
        title="{game} Freischaltzeit nach Stadt - Countdown",
        desc="Wann startet {game} bei dir? Countdown bis zum {date} für PS5 und Xbox Series X|S.",
        h1="Wann wird {game} für dich freigeschaltet?",
        sub="Countdown bis zum {date} für PS5 und Xbox Series X|S.",
        official="Offizielle Freischaltzeit von Rockstar bestätigt.",
        cd=["Tage", "Std.", "Min.", "Sek."], released="{game} ist da!",
        local="Deine Ortszeit", col_city="Stadt", col_time="Freischaltung (Ortszeit)",
        assumed_cell="00:00", nav_hw="PS5-Speicher", nav_home="Countdown",
        hw_title="Die richtige SSD für die PS5: worauf du achten musst",
        hw_desc="Anforderungen an die PS5-Speichererweiterung: M.2 NVMe Gen4, Lesegeschwindigkeit, Kühlkörper und mehr.",
        hw_h1="Mehr Speicher für die PS5: Das musst du vor dem Kauf wissen",
        hw_intro="Große Spiele füllen die interne SSD schnell. Hier sind die Anforderungen für die PS5-Speichererweiterung.",
        specs_h="Worauf du achten musst",
        specs=["PCIe-Gen4-x4-NVMe-SSD im M.2-Format (meist 2280)",
               "Empfohlene Lesegeschwindigkeit: 5.500 MB/s oder mehr",
               "Ein Kühlkörper ist erforderlich, entweder integriert oder separat montiert",
               "Kapazitäten von 250 GB bis 8 TB werden unterstützt",
               "Externe USB-Laufwerke können PS5-Spiele nur speichern, nicht abspielen"],
        xbox="Die Xbox Series X|S nutzt eine proprietäre Speichererweiterungskarte: normale M.2-SSDs passen nicht.",
        buy_h="Bei Amazon ansehen",
        buy=["PS5-kompatible M.2-SSDs", "Xbox-Speichererweiterung", "DualSense-Controller"],
        queries=["PS5 M.2 SSD Heatsink", "Xbox Series Speichererweiterungskarte", "DualSense Controller"],
        disclosure="Als Amazon-Partner verdiene ich an qualifizierten Verkäufen. Für dich entstehen keine Mehrkosten.",
        footer="Unabhängige Fanseite. Nicht mit Rockstar Games oder Take-Two Interactive verbunden. GTA ist eine Marke der jeweiligen Inhaber.",
        cities=["Berlin", "Paris", "Madrid", "Rom", "Warschau", "Amsterdam", "Dubai"],
        tzlabel="Erkannte Zeitzone",
    ),
    "fr": dict(
        title="Heure de déblocage de {game} par ville - compte à rebours",
        desc="À quelle heure {game} se débloque chez toi ? Compte à rebours jusqu'au {date} sur PS5 et Xbox Series X|S.",
        h1="À quelle heure {game} se débloque-t-il chez toi ?",
        sub="Compte à rebours jusqu'au {date} sur PS5 et Xbox Series X|S.",
        official="Heure de déblocage officielle confirmée par Rockstar.",
        cd=["Jours", "Heures", "Min", "Sec"], released="{game} est disponible !",
        local="Ton heure locale", col_city="Ville", col_time="Déblocage (heure locale)",
        assumed_cell="00:00", nav_hw="Stockage PS5", nav_home="Compte à rebours",
        hw_title="Quel SSD pour la PS5 : ce qu'il faut vérifier avant d'acheter",
        hw_desc="Exigences pour l'extension de stockage de la PS5 : M.2 NVMe Gen4, vitesse de lecture, dissipateur et plus.",
        hw_h1="Plus de stockage pour la PS5 : ce qu'il faut savoir avant d'acheter",
        hw_intro="Les gros jeux remplissent vite le SSD interne. Voici les exigences pour l'extension de stockage de la PS5.",
        specs_h="Ce qu'il faut vérifier",
        specs=["SSD NVMe PCIe Gen4 x4 au format M.2 (souvent 2280)",
               "Vitesse de lecture recommandée : 5 500 Mo/s ou plus",
               "Un dissipateur thermique est obligatoire, intégré ou monté séparément",
               "Capacités prises en charge : de 250 Go à 8 To",
               "Un disque USB externe peut stocker les jeux PS5 mais pas les lancer"],
        xbox="La Xbox Series X|S utilise une carte d'extension propriétaire : un SSD M.2 classique ne convient pas.",
        buy_h="Voir sur Amazon",
        buy=["SSD M.2 compatibles PS5", "Carte d'extension Xbox", "Manette DualSense"],
        queries=["SSD M.2 PS5 dissipateur", "Carte d'extension Xbox Series", "Manette DualSense"],
        disclosure="En tant que Partenaire Amazon, je réalise un bénéfice sur les achats remplissant les conditions requises. Le prix ne change pas pour toi.",
        footer="Site de fans indépendant. Non affilié à Rockstar Games ni à Take-Two Interactive. GTA est une marque de ses propriétaires.",
        cities=["Berlin", "Paris", "Madrid", "Rome", "Varsovie", "Amsterdam", "Dubaï"],
        tzlabel="Fuseau horaire détecté",
    ),
    "es": dict(
        title="Hora de desbloqueo de {game} por ciudad - cuenta atrás",
        desc="¿A qué hora se desbloquea {game} donde vives? Cuenta atrás hasta el {date} en PS5 y Xbox Series X|S.",
        h1="¿Cuándo se desbloquea {game} donde vives?",
        sub="Cuenta atrás hasta el {date} en PS5 y Xbox Series X|S.",
        official="Hora de desbloqueo oficial confirmada por Rockstar.",
        cd=["Días", "Horas", "Min", "Seg"], released="¡{game} ya está aquí!",
        local="Tu hora local", col_city="Ciudad", col_time="Desbloqueo (hora local)",
        assumed_cell="00:00", nav_hw="Almacenamiento PS5", nav_home="Cuenta atrás",
        hw_title="Qué SSD comprar para la PS5: lo que debes comprobar",
        hw_desc="Requisitos para ampliar el almacenamiento de la PS5: M.2 NVMe Gen4, velocidad de lectura, disipador y más.",
        hw_h1="Más almacenamiento para la PS5: lo que debes saber antes de comprar",
        hw_intro="Los juegos grandes llenan rápido el SSD interno. Estos son los requisitos de la ampliación de almacenamiento de la PS5.",
        specs_h="Qué debes comprobar",
        specs=["SSD NVMe PCIe Gen4 x4 en formato M.2 (normalmente 2280)",
               "Velocidad de lectura recomendada: 5.500 MB/s o más",
               "Es obligatorio un disipador de calor, integrado o montado aparte",
               "Se admiten capacidades de 250 GB a 8 TB",
               "Un disco USB externo puede guardar juegos de PS5, pero no ejecutarlos"],
        xbox="La Xbox Series X|S usa una tarjeta de expansión propietaria: un SSD M.2 normal no sirve.",
        buy_h="Ver en Amazon",
        buy=["SSD M.2 compatibles con PS5", "Tarjeta de expansión Xbox", "Mando DualSense"],
        queries=["SSD M.2 PS5 disipador", "Tarjeta de expansión Xbox Series", "Mando DualSense"],
        disclosure="Como afiliado de Amazon, obtengo ingresos por las compras adscritas que cumplen los requisitos aplicables. No pagas nada extra.",
        footer="Sitio de fans independiente. Sin relación con Rockstar Games ni Take-Two Interactive. GTA es marca de sus respectivos propietarios.",
        cities=["Berlín", "París", "Madrid", "Roma", "Varsovia", "Ámsterdam", "Dubái"],
        tzlabel="Zona horaria detectada",
    ),
    "it": dict(
        title="Orario di sblocco di {game} per città - conto alla rovescia",
        desc="A che ora si sblocca {game} da te? Conto alla rovescia fino al {date} su PS5 e Xbox Series X|S.",
        h1="Quando si sblocca {game} da te?",
        sub="Conto alla rovescia fino al {date} su PS5 e Xbox Series X|S.",
        official="Orario di sblocco ufficiale confermato da Rockstar.",
        cd=["Giorni", "Ore", "Min", "Sec"], released="{game} è uscito!",
        local="Il tuo orario locale", col_city="Città", col_time="Sblocco (ora locale)",
        assumed_cell="00:00", nav_hw="Archiviazione PS5", nav_home="Conto alla rovescia",
        hw_title="Quale SSD per PS5: cosa controllare prima di comprare",
        hw_desc="Requisiti per l'espansione di memoria della PS5: M.2 NVMe Gen4, velocità di lettura, dissipatore e altro.",
        hw_h1="Più spazio per la PS5: cosa sapere prima di comprare",
        hw_intro="I giochi grandi riempiono in fretta l'SSD interno. Ecco i requisiti per l'espansione di memoria della PS5.",
        specs_h="Cosa controllare",
        specs=["SSD NVMe PCIe Gen4 x4 in formato M.2 (di solito 2280)",
               "Velocità di lettura consigliata: 5.500 MB/s o più",
               "Serve un dissipatore di calore, integrato o montato separatamente",
               "Sono supportate capacità da 250 GB a 8 TB",
               "Un disco USB esterno può archiviare i giochi PS5 ma non eseguirli"],
        xbox="Xbox Series X|S usa una scheda di espansione proprietaria: un normale SSD M.2 non è compatibile.",
        buy_h="Guarda su Amazon",
        buy=["SSD M.2 compatibili con PS5", "Scheda di espansione Xbox", "Controller DualSense"],
        queries=["SSD M.2 PS5 dissipatore", "Scheda di espansione Xbox Series", "Controller DualSense"],
        disclosure="In qualità di Affiliato Amazon, ricevo un guadagno dagli acquisti idonei. Per te il prezzo non cambia.",
        footer="Sito indipendente di fan. Non affiliato a Rockstar Games né a Take-Two Interactive. GTA è un marchio dei rispettivi proprietari.",
        cities=["Berlino", "Parigi", "Madrid", "Roma", "Varsavia", "Amsterdam", "Dubai"],
        tzlabel="Fuso orario rilevato",
    ),
    "pl": dict(
        title="Godzina odblokowania {game} według miasta - odliczanie",
        desc="O której odblokuje się {game} u Ciebie? Odliczanie do {date} na PS5 i Xbox Series X|S.",
        h1="Kiedy {game} odblokuje się u Ciebie?",
        sub="Odliczanie do {date} na PS5 i Xbox Series X|S.",
        official="Oficjalna godzina odblokowania potwierdzona przez Rockstar.",
        cd=["Dni", "Godz.", "Min", "Sek."], released="{game} już jest!",
        local="Twój czas lokalny", col_city="Miasto", col_time="Odblokowanie (czas lokalny)",
        assumed_cell="00:00", nav_hw="Pamięć PS5", nav_home="Odliczanie",
        hw_title="Jaki dysk SSD do PS5: na co zwrócić uwagę przed zakupem",
        hw_desc="Wymagania dla rozszerzenia pamięci PS5: M.2 NVMe Gen4, prędkość odczytu, radiator i więcej.",
        hw_h1="Więcej miejsca na PS5: co warto wiedzieć przed zakupem",
        hw_intro="Duże gry szybko zapełniają wewnętrzny dysk SSD. Oto wymagania dla rozszerzenia pamięci PS5.",
        specs_h="Na co zwrócić uwagę",
        specs=["Dysk SSD NVMe PCIe Gen4 x4 w formacie M.2 (zwykle 2280)",
               "Zalecana prędkość odczytu: 5500 MB/s lub więcej",
               "Wymagany jest radiator, wbudowany lub montowany osobno",
               "Obsługiwane pojemności: od 250 GB do 8 TB",
               "Zewnętrzny dysk USB może przechowywać gry na PS5, ale nie można ich z niego uruchamiać"],
        xbox="Xbox Series X|S używa własnościowej karty rozszerzenia: zwykły dysk M.2 nie pasuje.",
        buy_h="Zobacz na Amazon",
        buy=["Dyski M.2 zgodne z PS5", "Karta rozszerzenia Xbox", "Kontroler DualSense"],
        queries=["dysk SSD M.2 PS5 radiator", "Karta rozszerzeń Xbox Series", "Kontroler DualSense"],
        disclosure="Jako Partner Amazon zarabiam na kwalifikujących się zakupach. Dla Ciebie cena się nie zmienia.",
        footer="Niezależna strona fanów. Brak powiązań z Rockstar Games ani Take-Two Interactive. GTA jest znakiem towarowym odpowiednich właścicieli.",
        cities=["Berlin", "Paryż", "Madryt", "Rzym", "Warszawa", "Amsterdam", "Dubaj"],
        tzlabel="Wykryta strefa czasowa",
    ),
    "nl": dict(
        title="Ontgrendeltijd van {game} per stad - aftelklok",
        desc="Hoe laat wordt {game} bij jou ontgrendeld? Aftellen naar {date} op PS5 en Xbox Series X|S.",
        h1="Wanneer wordt {game} bij jou ontgrendeld?",
        sub="Aftellen naar {date} op PS5 en Xbox Series X|S.",
        official="Officiële ontgrendeltijd bevestigd door Rockstar.",
        cd=["Dagen", "Uur", "Min", "Sec"], released="{game} is uit!",
        local="Jouw lokale tijd", col_city="Stad", col_time="Ontgrendeling (lokale tijd)",
        assumed_cell="00:00", nav_hw="PS5-opslag", nav_home="Aftellen",
        hw_title="Welke SSD voor de PS5: waar je op moet letten",
        hw_desc="Eisen voor PS5-opslaguitbreiding: M.2 NVMe Gen4, leessnelheid, heatsink en meer.",
        hw_h1="Meer opslag voor de PS5: dit moet je weten voor je koopt",
        hw_intro="Grote games vullen de interne SSD snel. Dit zijn de eisen voor PS5-opslaguitbreiding.",
        specs_h="Waar je op moet letten",
        specs=["PCIe Gen4 x4 NVMe-SSD in M.2-formaat (meestal 2280)",
               "Aanbevolen leessnelheid: 5.500 MB/s of hoger",
               "Een heatsink is verplicht, ingebouwd of apart gemonteerd",
               "Capaciteiten van 250 GB tot 8 TB worden ondersteund",
               "Een externe USB-schijf kan PS5-games opslaan, maar niet afspelen"],
        xbox="De Xbox Series X|S gebruikt een eigen uitbreidingskaart: een gewone M.2-SSD past niet.",
        buy_h="Bekijk op Amazon",
        buy=["PS5-compatibele M.2-SSD's", "Xbox-uitbreidingskaart", "DualSense-controller"],
        queries=["PS5 M.2 SSD heatsink", "Xbox Series uitbreidingskaart", "DualSense controller"],
        disclosure="Als Amazon-partner verdien ik aan kwalificerende aankopen. Voor jou verandert de prijs niet.",
        footer="Onafhankelijke fansite. Niet gelieerd aan Rockstar Games of Take-Two Interactive. GTA is een merk van de betreffende eigenaren.",
        cities=["Berlijn", "Parijs", "Madrid", "Rome", "Warschau", "Amsterdam", "Dubai"],
        tzlabel="Gedetecteerde tijdzone",
    ),
    "ar": dict(
        title="موعد فتح {game} حسب المدينة - العد التنازلي",
        desc="متى تُفتح {game} في مدينتك؟ عدّ تنازلي حتى {date} على PS5 وXbox Series X|S.",
        h1="متى تُفتح {game} في مدينتك؟",
        sub="عدّ تنازلي حتى {date} على PS5 وXbox Series X|S.",
        official="الموعد الرسمي للفتح مؤكَّد من Rockstar.",
        cd=["أيام", "ساعات", "دقائق", "ثوانٍ"], released="{game} متاحة الآن!",
        local="توقيتك المحلي", col_city="المدينة", col_time="الفتح (بالتوقيت المحلي)",
        assumed_cell="00:00", nav_hw="تخزين PS5", nav_home="العد التنازلي",
        hw_title="أي SSD تختار لجهاز PS5: ما يجب التحقق منه قبل الشراء",
        hw_desc="متطلبات توسعة تخزين PS5: M.2 NVMe من الجيل الرابع، سرعة القراءة، المبرّد الحراري وغيرها.",
        hw_h1="مساحة تخزين أكبر لجهاز PS5: ما يجب معرفته قبل الشراء",
        hw_intro="تملأ الألعاب الكبيرة وحدة SSD الداخلية بسرعة. هذه متطلبات توسعة التخزين في PS5.",
        specs_h="ما يجب التحقق منه",
        specs=["وحدة SSD من نوع NVMe بواجهة PCIe Gen4 x4 بحجم M.2 (غالبًا 2280)",
               "سرعة القراءة الموصى بها: 5500 ميغابايت/ثانية أو أكثر",
               "المبرّد الحراري مطلوب، سواء كان مدمجًا أو مثبّتًا بشكل منفصل",
               "السعات المدعومة من 250 غيغابايت إلى 8 تيرابايت",
               "يمكن لقرص USB الخارجي تخزين ألعاب PS5 لكن لا يمكن تشغيلها منه"],
        xbox="يستخدم Xbox Series X|S بطاقة توسعة خاصة: لا تناسبه وحدات M.2 العادية.",
        buy_h="اطّلع على Amazon",
        buy=["وحدات M.2 SSD المتوافقة مع PS5", "بطاقة توسعة Xbox", "يد تحكم DualSense"],
        queries=["PS5 M.2 SSD heatsink", "Xbox Series expansion card", "DualSense controller"],
        disclosure="بصفتنا شركاء Amazon، نحصل على عمولة من عمليات الشراء المؤهلة، دون أي تكلفة إضافية عليك.",
        footer="موقع معجبين مستقل. لا علاقة له بـ Rockstar Games أو Take-Two Interactive. GTA علامة تجارية لأصحابها.",
        cities=["برلين", "باريس", "مدريد", "روما", "وارسو", "أمستردام", "دبي"],
        tzlabel="المنطقة الزمنية المكتشفة",
    ),
}

# Extra copy for the storage-size and download-help pages and the updated launch note.
# Placeholders: {game} {size} {date} (release date) {checked} (facts last checked).
T2 = {
    "en": dict(
        note="PlayStation says the launch rolls out at midnight local time, country by country, on {date}. Check your console's store page for your exact time. Xbox Series X|S timing may differ.",
        src_label="Sources",
        nav_size="{game} size", nav_help="Download help",
        size_title="How much storage does {game} need on PS5 and Xbox?",
        size_desc="Rockstar says {game} needs up to {size} GB of free space. What that means for PS5 and Xbox Series X|S, and what to do if you are short.",
        size_h1="How much storage does {game} need?",
        size_intro="Rockstar says the {game} pre-load needs up to {size} GB of free space, depending on your device.",
        size_points=["Plan for up to {size} GB of free space before you start the download.",
                     "The game is out on PS5 and Xbox Series X|S. Rockstar lists these two platforms.",
                     "Physical copies come as a download code in the box. There is no disc, so a physical copy does not save space.",
                     "Rockstar gives the figure as “up to”, so the exact size on your console can differ."],
        size_next_h="Not enough space?",
        size_next="Delete games you no longer play, or add storage. PS5 supports an M.2 NVMe SSD (requirements are in our storage guide). Xbox Series X|S needs its own expansion card.",
        help_title="{game} won't download? What Rockstar says to check",
        help_desc="A checklist built from Rockstar's official pre-load FAQ for PS5 and Xbox Series X|S.",
        help_h1="{game} won't download? Check these first",
        help_intro="These steps come from Rockstar's official pre-load FAQ. We have no fixes of our own, and we will add more only when official sources confirm them.",
        help_ps5_h="PS5",
        help_ps5=["Turn on auto-downloads.", "Leave the console on, or in Rest Mode.", "Free up to {size} GB of space.",
                  "If you bought a physical copy, redeem the code from the box. There is no disc."],
        help_xbox_h="Xbox Series X|S",
        help_xbox=["Turn on automatic updates.", "Leave the console on, or in Sleep mode.", "Free up to {size} GB of space.",
                   "If you bought a physical copy, redeem the code from the box. There is no disc."],
        help_more_h="Still stuck?",
        help_more="Rockstar's pre-load FAQ links to troubleshooting articles for each console, and its support team takes requests 24/7. Use the links below.",
        checked="Last checked: {checked}",
        src_note="We summarize official pages and may be out of date. Check the sources before you act.",
    ),
    "de": dict(
        note="Laut PlayStation startet das Spiel am {date} um Mitternacht Ortszeit, Land für Land. Prüfe die Store-Seite deiner Konsole für deine genaue Zeit. Auf Xbox Series X|S kann sie abweichen.",
        src_label="Quellen",
        nav_size="{game}-Größe", nav_help="Download-Hilfe",
        size_title="Wie viel Speicher braucht {game} auf PS5 und Xbox?",
        size_desc="Laut Rockstar braucht {game} bis zu {size} GB freien Speicher. Was das für PS5 und Xbox Series X|S bedeutet und was du bei Platzmangel tun kannst.",
        size_h1="Wie viel Speicher braucht {game}?",
        size_intro="Laut Rockstar braucht der Vorab-Download von {game} je nach Gerät bis zu {size} GB freien Speicher.",
        size_points=["Plane vor dem Download bis zu {size} GB freien Speicher ein.",
                     "Das Spiel ist für PS5 und Xbox Series X|S erschienen. Rockstar nennt diese beiden Plattformen.",
                     "Physische Kopien enthalten nur einen Download-Code, keine Disc. Du sparst dadurch also keinen Speicher.",
                     "Rockstar gibt den Wert als „bis zu“ an, die genaue Größe auf deiner Konsole kann daher abweichen."],
        size_next_h="Nicht genug Platz?",
        size_next="Lösche Spiele, die du nicht mehr spielst, oder erweitere den Speicher. Die PS5 unterstützt eine M.2-NVMe-SSD (Anforderungen in unserem Speicher-Ratgeber). Die Xbox Series X|S braucht eine eigene Speichererweiterungskarte.",
        help_title="{game} lädt nicht? Das empfiehlt Rockstar zu prüfen",
        help_desc="Eine Checkliste aus Rockstars offizieller Vorab-Download-FAQ für PS5 und Xbox Series X|S.",
        help_h1="{game} lädt nicht? Prüfe zuerst das",
        help_intro="Diese Schritte stammen aus Rockstars offizieller Vorab-Download-FAQ. Eigene Lösungen haben wir nicht und ergänzen weitere nur, wenn offizielle Quellen sie bestätigen.",
        help_ps5_h="PS5",
        help_ps5=["Aktiviere automatische Downloads.", "Lass die Konsole eingeschaltet oder im Ruhemodus.", "Gib bis zu {size} GB Speicher frei.",
                  "Bei einer physischen Kopie löst du den Code aus der Verpackung ein. Es gibt keine Disc."],
        help_xbox_h="Xbox Series X|S",
        help_xbox=["Aktiviere automatische Updates.", "Lass die Konsole eingeschaltet oder im Energiesparmodus.", "Gib bis zu {size} GB Speicher frei.",
                   "Bei einer physischen Kopie löst du den Code aus der Verpackung ein. Es gibt keine Disc."],
        help_more_h="Immer noch Probleme?",
        help_more="Rockstars Vorab-Download-FAQ verlinkt Fehlerbehebungs-Artikel für jede Konsole, und der Support nimmt Anfragen rund um die Uhr entgegen. Nutze die Links unten.",
        checked="Zuletzt geprüft: {checked}",
        src_note="Wir fassen offizielle Seiten zusammen und können veraltet sein. Prüfe die Quellen, bevor du handelst.",
    ),
    "fr": dict(
        note="Selon PlayStation, le jeu se débloque à minuit, heure locale, pays par pays, le {date}. Consulte la page du store de ta console pour ton heure exacte. Sur Xbox Series X|S, elle peut différer.",
        src_label="Sources",
        nav_size="Taille de {game}", nav_help="Aide au téléchargement",
        size_title="De combien d'espace {game} a-t-il besoin sur PS5 et Xbox ?",
        size_desc="Rockstar indique jusqu'à {size} Go d'espace libre pour {game}. Ce que cela signifie pour PS5 et Xbox Series X|S, et que faire s'il manque de la place.",
        size_h1="De combien d'espace {game} a-t-il besoin ?",
        size_intro="Selon Rockstar, le préchargement de {game} demande jusqu'à {size} Go d'espace libre, selon ton appareil.",
        size_points=["Prévois jusqu'à {size} Go d'espace libre avant de lancer le téléchargement.",
                     "Le jeu est sorti sur PS5 et Xbox Series X|S. Rockstar indique ces deux plateformes.",
                     "Les copies physiques contiennent un code de téléchargement, pas de disque. Elles ne font donc pas gagner d'espace.",
                     "Rockstar donne ce chiffre comme un maximum (« jusqu'à »), la taille exacte sur ta console peut donc différer."],
        size_next_h="Pas assez de place ?",
        size_next="Supprime les jeux auxquels tu ne joues plus ou ajoute du stockage. La PS5 accepte un SSD M.2 NVMe (exigences dans notre guide de stockage). La Xbox Series X|S a besoin de sa propre carte d'extension.",
        help_title="{game} ne se télécharge pas ? Ce que Rockstar conseille de vérifier",
        help_desc="Une liste de vérifications tirée de la FAQ officielle de Rockstar sur le préchargement, pour PS5 et Xbox Series X|S.",
        help_h1="{game} ne se télécharge pas ? Vérifie d'abord ceci",
        help_intro="Ces étapes viennent de la FAQ officielle de Rockstar sur le préchargement. Nous n'avons pas de solutions à nous et n'en ajouterons que si des sources officielles les confirment.",
        help_ps5_h="PS5",
        help_ps5=["Active les téléchargements automatiques.", "Laisse la console allumée ou en mode repos.", "Libère jusqu'à {size} Go d'espace.",
                  "Si tu as une copie physique, active le code fourni dans la boîte. Il n'y a pas de disque."],
        help_xbox_h="Xbox Series X|S",
        help_xbox=["Active les mises à jour automatiques.", "Laisse la console allumée ou en veille.", "Libère jusqu'à {size} Go d'espace.",
                   "Si tu as une copie physique, active le code fourni dans la boîte. Il n'y a pas de disque."],
        help_more_h="Toujours bloqué ?",
        help_more="La FAQ de Rockstar renvoie vers des articles de dépannage pour chaque console, et son support répond aux demandes 24 h/24. Utilise les liens ci-dessous.",
        checked="Dernière vérification : {checked}",
        src_note="Nous résumons des pages officielles et nos informations peuvent être périmées. Vérifie les sources avant d'agir.",
    ),
    "es": dict(
        note="Según PlayStation, el juego se desbloquea a medianoche, hora local, país por país, el {date}. Consulta la página de la tienda de tu consola para saber tu hora exacta. En Xbox Series X|S puede variar.",
        src_label="Fuentes",
        nav_size="Tamaño de {game}", nav_help="Ayuda con la descarga",
        size_title="¿Cuánto espacio necesita {game} en PS5 y Xbox?",
        size_desc="Rockstar indica hasta {size} GB de espacio libre para {game}. Qué significa para PS5 y Xbox Series X|S y qué hacer si te falta espacio.",
        size_h1="¿Cuánto espacio necesita {game}?",
        size_intro="Según Rockstar, la precarga de {game} necesita hasta {size} GB de espacio libre, según tu dispositivo.",
        size_points=["Prepara hasta {size} GB de espacio libre antes de empezar la descarga.",
                     "El juego ya está disponible en PS5 y Xbox Series X|S. Rockstar indica estas dos plataformas.",
                     "Las copias físicas incluyen un código de descarga, no un disco. Por eso no ahorran espacio.",
                     "Rockstar da la cifra como «hasta», así que el tamaño exacto en tu consola puede variar."],
        size_next_h="¿No tienes espacio suficiente?",
        size_next="Borra juegos que ya no uses o amplía el almacenamiento. La PS5 admite un SSD M.2 NVMe (requisitos en nuestra guía de almacenamiento). La Xbox Series X|S necesita su propia tarjeta de expansión.",
        help_title="¿{game} no se descarga? Qué recomienda revisar Rockstar",
        help_desc="Una lista de comprobación basada en las preguntas frecuentes oficiales de Rockstar sobre la precarga, para PS5 y Xbox Series X|S.",
        help_h1="¿{game} no se descarga? Revisa esto primero",
        help_intro="Estos pasos salen de las preguntas frecuentes oficiales de Rockstar sobre la precarga. No tenemos soluciones propias y solo añadiremos más cuando fuentes oficiales las confirmen.",
        help_ps5_h="PS5",
        help_ps5=["Activa las descargas automáticas.", "Deja la consola encendida o en modo reposo.", "Libera hasta {size} GB de espacio.",
                  "Si compraste una copia física, canjea el código de la caja. No hay disco."],
        help_xbox_h="Xbox Series X|S",
        help_xbox=["Activa las actualizaciones automáticas.", "Deja la consola encendida o en modo suspensión.", "Libera hasta {size} GB de espacio.",
                   "Si compraste una copia física, canjea el código de la caja. No hay disco."],
        help_more_h="¿Sigues atascado?",
        help_more="Las preguntas frecuentes de Rockstar enlazan a artículos de solución de problemas para cada consola, y su soporte atiende solicitudes las 24 horas. Usa los enlaces de abajo.",
        checked="Última comprobación: {checked}",
        src_note="Resumimos páginas oficiales y la información puede estar desactualizada. Comprueba las fuentes antes de actuar.",
    ),
    "it": dict(
        note="Secondo PlayStation, il gioco si sblocca a mezzanotte ora locale, paese per paese, il {date}. Controlla la pagina dello store della tua console per l'orario esatto. Su Xbox Series X|S potrebbe essere diverso.",
        src_label="Fonti",
        nav_size="Dimensioni di {game}", nav_help="Aiuto con il download",
        size_title="Quanto spazio serve a {game} su PS5 e Xbox?",
        size_desc="Rockstar indica fino a {size} GB di spazio libero per {game}. Cosa significa per PS5 e Xbox Series X|S e cosa fare se manca spazio.",
        size_h1="Quanto spazio serve a {game}?",
        size_intro="Secondo Rockstar, il pre-caricamento di {game} richiede fino a {size} GB di spazio libero, a seconda del dispositivo.",
        size_points=["Prevedi fino a {size} GB di spazio libero prima di avviare il download.",
                     "Il gioco è uscito su PS5 e Xbox Series X|S. Rockstar indica queste due piattaforme.",
                     "Le copie fisiche contengono un codice di download, non un disco. Quindi non fanno risparmiare spazio.",
                     "Rockstar indica il valore come «fino a», perciò la dimensione esatta sulla tua console può variare."],
        size_next_h="Spazio insufficiente?",
        size_next="Elimina i giochi che non usi più o aggiungi memoria. La PS5 supporta un SSD M.2 NVMe (requisiti nella nostra guida all'archiviazione). La Xbox Series X|S richiede una propria scheda di espansione.",
        help_title="{game} non si scarica? Cosa consiglia di controllare Rockstar",
        help_desc="Una checklist basata sulle FAQ ufficiali di Rockstar sul pre-caricamento, per PS5 e Xbox Series X|S.",
        help_h1="{game} non si scarica? Controlla prima questo",
        help_intro="Questi passaggi vengono dalle FAQ ufficiali di Rockstar sul pre-caricamento. Non abbiamo soluzioni nostre e ne aggiungeremo altre solo se fonti ufficiali le confermano.",
        help_ps5_h="PS5",
        help_ps5=["Attiva i download automatici.", "Lascia la console accesa o in modalità riposo.", "Libera fino a {size} GB di spazio.",
                  "Se hai una copia fisica, riscatta il codice nella confezione. Non c'è il disco."],
        help_xbox_h="Xbox Series X|S",
        help_xbox=["Attiva gli aggiornamenti automatici.", "Lascia la console accesa o in modalità sospensione.", "Libera fino a {size} GB di spazio.",
                   "Se hai una copia fisica, riscatta il codice nella confezione. Non c'è il disco."],
        help_more_h="Sei ancora bloccato?",
        help_more="Le FAQ di Rockstar rimandano ad articoli di risoluzione dei problemi per ogni console e il supporto accetta richieste 24 ore su 24. Usa i link qui sotto.",
        checked="Ultimo controllo: {checked}",
        src_note="Riassumiamo pagine ufficiali e le informazioni potrebbero essere superate. Controlla le fonti prima di agire.",
    ),
    "pl": dict(
        note="Według PlayStation gra odblokowuje się o północy czasu lokalnego, kraj po kraju, {date}. Sprawdź stronę sklepu na swojej konsoli, aby poznać dokładną godzinę. Na Xbox Series X|S może być inaczej.",
        src_label="Źródła",
        nav_size="Rozmiar {game}", nav_help="Pomoc z pobieraniem",
        size_title="Ile miejsca potrzebuje {game} na PS5 i Xbox?",
        size_desc="Rockstar podaje do {size} GB wolnego miejsca dla {game}. Co to oznacza dla PS5 i Xbox Series X|S i co zrobić, gdy brakuje miejsca.",
        size_h1="Ile miejsca potrzebuje {game}?",
        size_intro="Według Rockstar przedpobranie {game} wymaga do {size} GB wolnego miejsca, w zależności od urządzenia.",
        size_points=["Przygotuj do {size} GB wolnego miejsca, zanim zaczniesz pobieranie.",
                     "Gra jest dostępna na PS5 i Xbox Series X|S. Rockstar wymienia te dwie platformy.",
                     "Wersje pudełkowe zawierają kod do pobrania, a nie płytę. Nie oszczędzają więc miejsca.",
                     "Rockstar podaje wartość jako „do”, więc dokładny rozmiar na Twojej konsoli może się różnić."],
        size_next_h="Za mało miejsca?",
        size_next="Usuń gry, w które już nie grasz, lub dodaj pamięć. PS5 obsługuje dysk M.2 NVMe SSD (wymagania w naszym poradniku o pamięci). Xbox Series X|S wymaga własnej karty rozszerzenia.",
        help_title="{game} się nie pobiera? Co radzi sprawdzić Rockstar",
        help_desc="Lista kontrolna oparta na oficjalnym FAQ Rockstar o przedpobraniu, dla PS5 i Xbox Series X|S.",
        help_h1="{game} się nie pobiera? Sprawdź najpierw to",
        help_intro="Te kroki pochodzą z oficjalnego FAQ Rockstar o przedpobraniu. Nie mamy własnych rozwiązań i dodamy kolejne tylko wtedy, gdy potwierdzą je oficjalne źródła.",
        help_ps5_h="PS5",
        help_ps5=["Włącz automatyczne pobieranie.", "Zostaw konsolę włączoną lub w trybie spoczynku.", "Zwolnij do {size} GB miejsca.",
                  "Jeśli masz wersję pudełkową, zrealizuj kod z pudełka. Płyty nie ma."],
        help_xbox_h="Xbox Series X|S",
        help_xbox=["Włącz automatyczne aktualizacje.", "Zostaw konsolę włączoną lub w trybie uśpienia.", "Zwolnij do {size} GB miejsca.",
                   "Jeśli masz wersję pudełkową, zrealizuj kod z pudełka. Płyty nie ma."],
        help_more_h="Nadal nie działa?",
        help_more="FAQ Rockstar odsyła do artykułów z rozwiązywaniem problemów dla każdej konsoli, a pomoc techniczna przyjmuje zgłoszenia całą dobę. Skorzystaj z linków poniżej.",
        checked="Ostatnio sprawdzono: {checked}",
        src_note="Streszczamy oficjalne strony i informacje mogą być nieaktualne. Sprawdź źródła, zanim coś zrobisz.",
    ),
    "nl": dict(
        note="Volgens PlayStation wordt het spel op {date} om middernacht lokale tijd ontgrendeld, land voor land. Bekijk de storepagina van je console voor je exacte tijd. Op Xbox Series X|S kan die afwijken.",
        src_label="Bronnen",
        nav_size="Grootte van {game}", nav_help="Downloadhulp",
        size_title="Hoeveel opslag heeft {game} nodig op PS5 en Xbox?",
        size_desc="Rockstar noemt tot {size} GB vrije ruimte voor {game}. Wat dat betekent voor PS5 en Xbox Series X|S en wat je kunt doen bij te weinig ruimte.",
        size_h1="Hoeveel opslag heeft {game} nodig?",
        size_intro="Volgens Rockstar heeft het vooraf downloaden van {game} tot {size} GB vrije ruimte nodig, afhankelijk van je apparaat.",
        size_points=["Reken op tot {size} GB vrije ruimte voordat je de download start.",
                     "Het spel is uit voor PS5 en Xbox Series X|S. Rockstar noemt deze twee platforms.",
                     "Fysieke exemplaren bevatten een downloadcode, geen disc. Ze besparen dus geen ruimte.",
                     "Rockstar geeft de waarde als “tot”, dus de exacte grootte op jouw console kan verschillen."],
        size_next_h="Te weinig ruimte?",
        size_next="Verwijder games die je niet meer speelt of voeg opslag toe. De PS5 ondersteunt een M.2 NVMe-SSD (eisen in onze opslaggids). De Xbox Series X|S heeft een eigen uitbreidingskaart nodig.",
        help_title="Wil {game} niet downloaden? Dit raadt Rockstar aan te controleren",
        help_desc="Een checklist op basis van Rockstars officiële veelgestelde vragen over vooraf downloaden, voor PS5 en Xbox Series X|S.",
        help_h1="Wil {game} niet downloaden? Controleer eerst dit",
        help_intro="Deze stappen komen uit Rockstars officiële veelgestelde vragen over vooraf downloaden. We hebben geen eigen oplossingen en voegen er alleen meer toe als officiële bronnen ze bevestigen.",
        help_ps5_h="PS5",
        help_ps5=["Zet automatische downloads aan.", "Laat de console aan staan of in rustmodus.", "Maak tot {size} GB ruimte vrij.",
                  "Heb je een fysiek exemplaar? Verzilver dan de code uit de doos. Er zit geen disc in."],
        help_xbox_h="Xbox Series X|S",
        help_xbox=["Zet automatische updates aan.", "Laat de console aan staan of in slaapstand.", "Maak tot {size} GB ruimte vrij.",
                   "Heb je een fysiek exemplaar? Verzilver dan de code uit de doos. Er zit geen disc in."],
        help_more_h="Nog steeds vast?",
        help_more="De veelgestelde vragen van Rockstar verwijzen naar probleemoplossingsartikelen per console, en de support neemt dag en nacht verzoeken aan. Gebruik de links hieronder.",
        checked="Laatst gecontroleerd: {checked}",
        src_note="We vatten officiële pagina's samen en kunnen achterlopen. Controleer de bronnen voordat je iets doet.",
    ),
    "ar": dict(
        note="وفقًا لـ PlayStation، تُفتح اللعبة عند منتصف الليل بالتوقيت المحلي، دولة بعد أخرى، في {date}. راجع صفحة المتجر على جهازك لمعرفة وقتك الدقيق. قد يختلف الوقت على Xbox Series X|S.",
        src_label="المصادر",
        nav_size="حجم {game}", nav_help="مساعدة التنزيل",
        size_title="كم من المساحة تحتاج {game} على PS5 وXbox؟",
        size_desc="تذكر Rockstar أن {game} تحتاج إلى ما يصل إلى {size} غيغابايت من المساحة الحرة. ماذا يعني ذلك لجهازي PS5 وXbox Series X|S وماذا تفعل إذا كانت المساحة غير كافية.",
        size_h1="كم من المساحة تحتاج {game}؟",
        size_intro="تذكر Rockstar أن التحميل المسبق لـ {game} يحتاج إلى ما يصل إلى {size} غيغابايت من المساحة الحرة، حسب جهازك.",
        size_points=["جهّز ما يصل إلى {size} غيغابايت من المساحة الحرة قبل بدء التنزيل.",
                     "اللعبة متاحة على PS5 وXbox Series X|S. هاتان هما المنصتان اللتان تذكرهما Rockstar.",
                     "تحتوي النسخ الفعلية على رمز تنزيل وليس قرصًا، لذلك لا توفر أي مساحة.",
                     "تذكر Rockstar الرقم على أنه «حتى»، لذلك قد يختلف الحجم الدقيق على جهازك."],
        size_next_h="المساحة غير كافية؟",
        size_next="احذف الألعاب التي لم تعد تلعبها أو أضف مساحة تخزين. يدعم PS5 قرص M.2 NVMe SSD (المتطلبات في دليل التخزين لدينا). أما Xbox Series X|S فيحتاج إلى بطاقة توسعة خاصة به.",
        help_title="لا يتم تنزيل {game}؟ ما تنصح Rockstar بالتحقق منه",
        help_desc="قائمة تحقق مبنية على الأسئلة الشائعة الرسمية من Rockstar حول التحميل المسبق، لجهازي PS5 وXbox Series X|S.",
        help_h1="لا يتم تنزيل {game}؟ تحقق من هذا أولًا",
        help_intro="هذه الخطوات مأخوذة من الأسئلة الشائعة الرسمية من Rockstar حول التحميل المسبق. ليست لدينا حلول خاصة بنا، ولن نضيف المزيد إلا إذا أكدته مصادر رسمية.",
        help_ps5_h="PS5",
        help_ps5=["فعّل التنزيلات التلقائية.", "اترك الجهاز قيد التشغيل أو في وضع الراحة (Rest Mode).", "وفّر ما يصل إلى {size} غيغابايت من المساحة.",
                  "إذا اشتريت نسخة فعلية، فعّل الرمز الموجود في العلبة. لا يوجد قرص."],
        help_xbox_h="Xbox Series X|S",
        help_xbox=["فعّل التحديثات التلقائية.", "اترك الجهاز قيد التشغيل أو في وضع السكون (Sleep).", "وفّر ما يصل إلى {size} غيغابايت من المساحة.",
                   "إذا اشتريت نسخة فعلية، فعّل الرمز الموجود في العلبة. لا يوجد قرص."],
        help_more_h="ما زالت المشكلة قائمة؟",
        help_more="تحيل الأسئلة الشائعة من Rockstar إلى مقالات استكشاف الأخطاء لكل جهاز، ويستقبل فريق الدعم الطلبات على مدار الساعة. استخدم الروابط أدناه.",
        checked="آخر تحقق: {checked}",
        src_note="نلخّص صفحات رسمية وقد تكون المعلومات قديمة. تحقق من المصادر قبل التصرف.",
    ),
}



# Copy for the post-launch subtitle and the external-vs-internal PS5 storage guide.
# Every factual line comes from Sony's USB extended storage page and M.2 install page.
T3 = {
    "en": dict(
        released_sub="Check how much space you need, fix download problems, or add storage.",
        ext_btn="External vs internal",
        ext_title="External vs internal PS5 storage: which one do you need?",
        ext_desc="A USB drive can store PS5 games but cannot run them. An M.2 SSD can. What Sony says about each, and which to pick.",
        ext_h1="External vs internal PS5 storage",
        ext_intro="Short answer: PS5 games you want to play have to be on the console's own storage or on an M.2 SSD. A USB drive can store them, not run them.",
        ext_usb_h="USB extended storage",
        ext_usb=["PS5 games can be stored on it, but not played from it. You copy a game back to console storage to play it.",
                 "PS4 games can be played directly from it.",
                 "The drive needs USB 5 Gbps (SuperSpeed) or faster and a capacity from 250 GB to 8 TB.",
                 "It can't go through a USB hub, only one drive works at a time, and Sony says not every device is guaranteed to work."],
        ext_m2_h="Internal M.2 SSD",
        ext_m2=["PS5 games can be installed on it and played from it.",
                "It must be a PCIe Gen4 x4 NVMe SSD (Key M). SATA M.2 drives are not supported.",
                "Capacity from 250 GB to 8 TB. Sony recommends a read speed of 5,500 MB/s or faster.",
                "It needs a heatsink. Don't add one to a drive that already has one built in.",
                "The size limits include the heatsink: up to 25 mm wide and 11.25 mm thick. If the slot cover won't close, the cooler is probably too big."],
        ext_pick_h="Which should you pick?",
        ext_pick=["Want to play more big games without deleting any? Add an M.2 SSD.",
                  "Just want to keep finished games so you don't re-download them? A USB drive does that.",
                  "Playing PS4 games? A USB drive can run them."],
    ),
    "de": dict(
        released_sub="Prüfe, wie viel Speicher du brauchst, behebe Download-Probleme oder erweitere den Speicher.",
        ext_btn="Extern oder intern",
        ext_title="Externer oder interner PS5-Speicher: was brauchst du?",
        ext_desc="Ein USB-Laufwerk kann PS5-Spiele speichern, aber nicht ausführen. Eine M.2-SSD kann beides. Was Sony zu beiden sagt und was du wählen solltest.",
        ext_h1="Externer oder interner PS5-Speicher",
        ext_intro="Kurz gesagt: PS5-Spiele, die du spielen willst, müssen auf dem Speicher der Konsole oder einer M.2-SSD liegen. Ein USB-Laufwerk kann sie speichern, aber nicht ausführen.",
        ext_usb_h="Erweiterter USB-Speicher",
        ext_usb=["PS5-Spiele lassen sich darauf speichern, aber nicht davon spielen. Zum Spielen kopierst du das Spiel zurück auf den Konsolenspeicher.",
                 "PS4-Spiele können direkt davon gespielt werden.",
                 "Das Laufwerk braucht USB mit 5 Gbit/s (SuperSpeed) oder schneller und eine Kapazität von 250 GB bis 8 TB.",
                 "Es darf nicht über einen USB-Hub angeschlossen werden, es funktioniert nur ein Laufwerk gleichzeitig, und laut Sony ist nicht jedes Gerät garantiert kompatibel."],
        ext_m2_h="Interne M.2-SSD",
        ext_m2=["PS5-Spiele lassen sich darauf installieren und davon spielen.",
                "Es muss eine PCIe-Gen4-x4-NVMe-SSD (Key M) sein. M.2-SSDs mit SATA werden nicht unterstützt.",
                "Kapazität von 250 GB bis 8 TB. Sony empfiehlt eine Lesegeschwindigkeit von 5.500 MB/s oder mehr.",
                "Ein Kühlkörper ist nötig. Bringe keinen zusätzlichen an, wenn die SSD bereits einen eingebauten hat.",
                "Die Größenvorgaben gelten inklusive Kühlkörper: bis zu 25 mm breit und 11,25 mm dick. Lässt sich die Abdeckung nicht schließen, ist der Kühler vermutlich zu groß."],
        ext_pick_h="Was solltest du wählen?",
        ext_pick=["Du willst mehr große Spiele spielen, ohne welche zu löschen? Nimm eine M.2-SSD.",
                  "Du willst nur fertige Spiele behalten, damit du sie nicht neu laden musst? Das kann ein USB-Laufwerk.",
                  "Du spielst PS4-Spiele? Ein USB-Laufwerk kann sie ausführen."],
    ),
    "fr": dict(
        released_sub="Vérifie l'espace dont tu as besoin, règle les problèmes de téléchargement ou ajoute du stockage.",
        ext_btn="Externe ou interne",
        ext_title="Stockage PS5 externe ou interne : lequel te faut-il ?",
        ext_desc="Un disque USB peut stocker des jeux PS5 mais pas les lancer. Un SSD M.2 peut faire les deux. Ce que dit Sony de chacun et lequel choisir.",
        ext_h1="Stockage PS5 externe ou interne",
        ext_intro="En bref : les jeux PS5 auxquels tu veux jouer doivent se trouver sur le stockage de la console ou sur un SSD M.2. Un disque USB peut les stocker, pas les exécuter.",
        ext_usb_h="Stockage USB étendu",
        ext_usb=["Les jeux PS5 peuvent y être stockés, mais pas lancés depuis ce disque. Pour y jouer, tu les recopies sur le stockage de la console.",
                 "Les jeux PS4 peuvent être lancés directement depuis ce disque.",
                 "Le disque doit être en USB 5 Gbit/s (SuperSpeed) ou plus rapide, avec une capacité de 250 Go à 8 To.",
                 "Il ne peut pas passer par un hub USB, un seul disque fonctionne à la fois, et Sony précise que tous les appareils ne sont pas garantis."],
        ext_m2_h="SSD M.2 interne",
        ext_m2=["Les jeux PS5 peuvent y être installés et lancés depuis ce SSD.",
                "Il doit s'agir d'un SSD NVMe PCIe Gen4 x4 (Key M). Les SSD M.2 SATA ne sont pas pris en charge.",
                "Capacité de 250 Go à 8 To. Sony recommande une vitesse de lecture de 5 500 Mo/s ou plus.",
                "Un dissipateur thermique est nécessaire. N'en ajoute pas un si le SSD en a déjà un intégré.",
                "Les limites de taille incluent le dissipateur : jusqu'à 25 mm de large et 11,25 mm d'épaisseur. Si le cache de l'emplacement ne se ferme pas, le refroidisseur est probablement trop grand."],
        ext_pick_h="Que choisir ?",
        ext_pick=["Tu veux jouer à plus de gros jeux sans en supprimer ? Prends un SSD M.2.",
                  "Tu veux seulement garder tes jeux terminés pour ne pas les retélécharger ? Un disque USB suffit.",
                  "Tu joues à des jeux PS4 ? Un disque USB peut les lancer."],
    ),
    "es": dict(
        released_sub="Comprueba cuánto espacio necesitas, soluciona problemas de descarga o amplía el almacenamiento.",
        ext_btn="Externo o interno",
        ext_title="Almacenamiento externo o interno en PS5: ¿cuál necesitas?",
        ext_desc="Un disco USB puede guardar juegos de PS5, pero no ejecutarlos. Un SSD M.2 puede hacer ambas cosas. Lo que dice Sony de cada uno y cuál elegir.",
        ext_h1="Almacenamiento externo o interno en PS5",
        ext_intro="En resumen: los juegos de PS5 a los que quieras jugar tienen que estar en el almacenamiento de la consola o en un SSD M.2. Un disco USB puede guardarlos, no ejecutarlos.",
        ext_usb_h="Almacenamiento USB ampliado",
        ext_usb=["Los juegos de PS5 se pueden guardar en él, pero no jugar desde él. Para jugar, los copias de vuelta al almacenamiento de la consola.",
                 "Los juegos de PS4 se pueden jugar directamente desde él.",
                 "El disco necesita USB de 5 Gbps (SuperSpeed) o más rápido y una capacidad de 250 GB a 8 TB.",
                 "No puede conectarse a través de un hub USB, solo funciona un disco a la vez, y Sony indica que no se garantiza que todos los dispositivos funcionen."],
        ext_m2_h="SSD M.2 interno",
        ext_m2=["Los juegos de PS5 se pueden instalar en él y jugar desde él.",
                "Debe ser un SSD NVMe PCIe Gen4 x4 (Key M). Los SSD M.2 SATA no son compatibles.",
                "Capacidad de 250 GB a 8 TB. Sony recomienda una velocidad de lectura de 5.500 MB/s o más.",
                "Necesita un disipador. No añadas otro si el SSD ya lo trae integrado.",
                "Los límites de tamaño incluyen el disipador: hasta 25 mm de ancho y 11,25 mm de grosor. Si la tapa de la ranura no cierra, el disipador probablemente es demasiado grande."],
        ext_pick_h="¿Cuál elegir?",
        ext_pick=["¿Quieres jugar a más juegos grandes sin borrar ninguno? Elige un SSD M.2.",
                  "¿Solo quieres conservar juegos terminados para no volver a descargarlos? Un disco USB sirve.",
                  "¿Juegas a juegos de PS4? Un disco USB puede ejecutarlos."],
    ),
    "it": dict(
        released_sub="Controlla quanto spazio ti serve, risolvi i problemi di download o aggiungi memoria.",
        ext_btn="Esterna o interna",
        ext_title="Memoria PS5 esterna o interna: quale ti serve?",
        ext_desc="Un disco USB può archiviare i giochi PS5 ma non eseguirli. Un SSD M.2 può fare entrambe le cose. Cosa dice Sony di ciascuno e quale scegliere.",
        ext_h1="Memoria PS5 esterna o interna",
        ext_intro="In breve: i giochi PS5 a cui vuoi giocare devono stare nella memoria della console o su un SSD M.2. Un disco USB può archiviarli, non eseguirli.",
        ext_usb_h="Archiviazione USB estesa",
        ext_usb=["I giochi PS5 possono essere archiviati lì, ma non giocati da lì. Per giocare, li copi di nuovo nella memoria della console.",
                 "I giochi PS4 si possono giocare direttamente dal disco.",
                 "Il disco richiede USB da 5 Gbps (SuperSpeed) o più veloce e una capacità da 250 GB a 8 TB.",
                 "Non può essere collegato tramite hub USB, funziona un solo disco alla volta e Sony precisa che non tutti i dispositivi sono garantiti."],
        ext_m2_h="SSD M.2 interno",
        ext_m2=["I giochi PS5 si possono installare e giocare da questo SSD.",
                "Deve essere un SSD NVMe PCIe Gen4 x4 (Key M). Gli SSD M.2 SATA non sono supportati.",
                "Capacità da 250 GB a 8 TB. Sony consiglia una velocità di lettura di 5.500 MB/s o superiore.",
                "Serve un dissipatore. Non aggiungerne uno se l'SSD ne ha già uno integrato.",
                "I limiti di dimensione includono il dissipatore: fino a 25 mm di larghezza e 11,25 mm di spessore. Se il coperchio dello slot non si chiude, il dissipatore è probabilmente troppo grande."],
        ext_pick_h="Cosa scegliere?",
        ext_pick=["Vuoi giocare a più giochi pesanti senza cancellarne nessuno? Scegli un SSD M.2.",
                  "Vuoi solo conservare i giochi finiti per non riscaricarli? Basta un disco USB.",
                  "Giochi a titoli PS4? Un disco USB può eseguirli."],
    ),
    "pl": dict(
        released_sub="Sprawdź, ile miejsca potrzebujesz, napraw problemy z pobieraniem albo dodaj pamięć.",
        ext_btn="Zewnętrzna czy wewnętrzna",
        ext_title="Zewnętrzna czy wewnętrzna pamięć PS5: której potrzebujesz?",
        ext_desc="Dysk USB może przechowywać gry na PS5, ale nie można ich z niego uruchamiać. Dysk M.2 SSD może jedno i drugie. Co mówi Sony o każdym z nich i co wybrać.",
        ext_h1="Zewnętrzna czy wewnętrzna pamięć PS5",
        ext_intro="W skrócie: gry na PS5, w które chcesz grać, muszą być w pamięci konsoli lub na dysku M.2 SSD. Dysk USB może je przechowywać, ale nie uruchamiać.",
        ext_usb_h="Rozszerzona pamięć USB",
        ext_usb=["Gry na PS5 można na nim przechowywać, ale nie można z niego grać. Aby zagrać, kopiujesz grę z powrotem do pamięci konsoli.",
                 "Gry z PS4 można uruchamiać bezpośrednio z dysku.",
                 "Dysk musi mieć USB 5 Gb/s (SuperSpeed) lub szybsze i pojemność od 250 GB do 8 TB.",
                 "Nie można go podłączyć przez hub USB, działa tylko jeden dysk naraz, a Sony zastrzega, że nie każde urządzenie jest gwarantowane."],
        ext_m2_h="Wewnętrzny dysk M.2 SSD",
        ext_m2=["Gry na PS5 można na nim instalować i z niego uruchamiać.",
                "Musi to być dysk NVMe PCIe Gen4 x4 (Key M). Dyski M.2 SATA nie są obsługiwane.",
                "Pojemność od 250 GB do 8 TB. Sony zaleca prędkość odczytu 5500 MB/s lub wyższą.",
                "Potrzebny jest radiator. Nie dodawaj kolejnego, jeśli dysk ma już wbudowany.",
                "Limity rozmiaru obejmują radiator: do 25 mm szerokości i 11,25 mm grubości. Jeśli pokrywa gniazda się nie zamyka, radiator jest prawdopodobnie za duży."],
        ext_pick_h="Co wybrać?",
        ext_pick=["Chcesz grać w więcej dużych gier bez usuwania żadnej? Wybierz dysk M.2 SSD.",
                  "Chcesz tylko zachować ukończone gry, żeby nie pobierać ich ponownie? Wystarczy dysk USB.",
                  "Grasz w gry z PS4? Dysk USB może je uruchamiać."],
    ),
    "nl": dict(
        released_sub="Bekijk hoeveel ruimte je nodig hebt, los downloadproblemen op of voeg opslag toe.",
        ext_btn="Extern of intern",
        ext_title="Externe of interne PS5-opslag: wat heb je nodig?",
        ext_desc="Een USB-schijf kan PS5-games opslaan, maar niet afspelen. Een M.2-SSD kan beide. Wat Sony over elk zegt en wat je kunt kiezen.",
        ext_h1="Externe of interne PS5-opslag",
        ext_intro="Kort gezegd: PS5-games die je wilt spelen moeten op de opslag van de console of op een M.2-SSD staan. Een USB-schijf kan ze opslaan, maar niet draaien.",
        ext_usb_h="USB-uitbreidingsopslag",
        ext_usb=["PS5-games kunnen erop worden opgeslagen, maar je kunt ze er niet vanaf spelen. Om te spelen kopieer je een game terug naar de opslag van de console.",
                 "PS4-games kun je rechtstreeks ervan spelen.",
                 "De schijf heeft USB met 5 Gbps (SuperSpeed) of sneller nodig en een capaciteit van 250 GB tot 8 TB.",
                 "Hij mag niet via een USB-hub worden aangesloten, er werkt maar één schijf tegelijk en Sony zegt dat niet elk apparaat gegarandeerd werkt."],
        ext_m2_h="Interne M.2-SSD",
        ext_m2=["PS5-games kunnen erop worden geïnstalleerd en ervan gespeeld.",
                "Het moet een PCIe Gen4 x4 NVMe-SSD (Key M) zijn. SATA M.2-schijven worden niet ondersteund.",
                "Capaciteit van 250 GB tot 8 TB. Sony adviseert een leessnelheid van 5.500 MB/s of hoger.",
                "Een heatsink is nodig. Voeg er geen toe als de SSD er al een heeft ingebouwd.",
                "De maatlimieten gelden inclusief heatsink: maximaal 25 mm breed en 11,25 mm dik. Sluit het klepje van de sleuf niet, dan is de koeler waarschijnlijk te groot."],
        ext_pick_h="Wat kies je?",
        ext_pick=["Wil je meer grote games spelen zonder er een te verwijderen? Kies een M.2-SSD.",
                  "Wil je alleen uitgespeelde games bewaren zodat je ze niet opnieuw hoeft te downloaden? Dat kan een USB-schijf.",
                  "Speel je PS4-games? Een USB-schijf kan ze draaien."],
    ),
    "ar": dict(
        released_sub="تحقق من المساحة التي تحتاجها، أو أصلح مشكلات التنزيل، أو أضف مساحة تخزين.",
        ext_btn="خارجي أم داخلي",
        ext_title="تخزين PS5 الخارجي أم الداخلي: أيهما تحتاج؟",
        ext_desc="يمكن لقرص USB تخزين ألعاب PS5 لكن لا يمكن تشغيلها منه. أما قرص M.2 SSD فيفعل الاثنين. ما تقوله Sony عن كل منهما وأيهما تختار.",
        ext_h1="تخزين PS5 الخارجي أم الداخلي",
        ext_intro="باختصار: يجب أن تكون ألعاب PS5 التي تريد لعبها على مساحة تخزين الجهاز أو على قرص M.2 SSD. يمكن لقرص USB تخزينها لكن لا يمكنه تشغيلها.",
        ext_usb_h="تخزين USB الموسّع",
        ext_usb=["يمكن تخزين ألعاب PS5 عليه لكن لا يمكن اللعب منه. للعب تنسخ اللعبة إلى مساحة تخزين الجهاز.",
                 "يمكن تشغيل ألعاب PS4 مباشرة منه.",
                 "يحتاج القرص إلى USB بسرعة 5 غيغابت/ثانية (SuperSpeed) أو أسرع وسعة من 250 غيغابايت إلى 8 تيرابايت.",
                 "لا يمكن توصيله عبر موزّع USB، ولا يعمل سوى قرص واحد في كل مرة، وتذكر Sony أن عمل كل الأجهزة غير مضمون."],
        ext_m2_h="قرص M.2 SSD الداخلي",
        ext_m2=["يمكن تثبيت ألعاب PS5 عليه واللعب منه.",
                "يجب أن يكون قرص NVMe بواجهة PCIe Gen4 x4 (Key M). أقراص M.2 من نوع SATA غير مدعومة.",
                "السعة من 250 غيغابايت إلى 8 تيرابايت. توصي Sony بسرعة قراءة 5500 ميغابايت/ثانية أو أكثر.",
                "يلزم وجود مبرّد حراري. لا تضف مبرّدًا آخر إذا كان القرص مزودًا بمبرّد مدمج.",
                "حدود الحجم تشمل المبرّد: بعرض يصل إلى 25 مم وسماكة تصل إلى 11.25 مم. إذا لم يُغلق غطاء الفتحة فالمبرّد على الأرجح كبير جدًا."],
        ext_pick_h="ماذا تختار؟",
        ext_pick=["هل تريد لعب المزيد من الألعاب الكبيرة دون حذف أي منها؟ اختر قرص M.2 SSD.",
                  "هل تريد فقط الاحتفاظ بالألعاب المنتهية لتجنب إعادة تنزيلها؟ يكفي قرص USB.",
                  "هل تلعب ألعاب PS4؟ يمكن لقرص USB تشغيلها."],
    ),
}


for _lang, _extra in T2.items():
    T[_lang].update(_extra)
for _lang, _extra in T3.items():
    T[_lang].update(_extra)
from texts4 import T4, HEAT, CABLE_Q, ROUTER_Q
from texts_landings import COPY, POINTS, DROP, SSD_CMP
for _lang, _extra in T4.items():
    T[_lang].update(_extra)
LAUNCHED = GAME.get("status") == "launched"


def C(lang, key):
    text = COPY[key].get(lang) or COPY[key]["en"]
    size = GAME.get("storage_gb")
    return text.replace("{size}", str(size) if size else "—")


def points(lang, key):
    rows = POINTS[key].get(lang) or POINTS[key]["en"]
    size = str(GAME.get("storage_gb") or "—")
    return [row.replace("{size}", size) for row in rows]


def D(lang, key):
    return DROP[key].get(lang) or DROP[key]["en"]


def ananta_block(lang, linked=True):
    buttons = ""
    if linked:
        buttons = (
            f'<div class="btns"><a class="btn" href="{path_for(lang, "g-next")}">{escape(C(lang, "cta_read"))}</a>'
            f'<a class="btn ghost" href="{path_for(lang, "releases")}">{escape(C(lang, "cta_cal"))}</a></div>'
        )
    return f"""
<span class="pill">{escape(D(lang, "kicker"))}</span>
<h1>{escape(D(lang, "h1"))}</h1>
<p class="sub">{escape(D(lang, "sub"))}</p>
<div class="pair">
<img src="/ananta-night.jpg" alt="">
<div>
<p>{escape(D(lang, "where"))}</p>
<p class="note">{escape(D(lang, "size"))}</p>
</div>
</div>
<p class="small">{escape(D(lang, "night"))}</p>
{buttons}
<p class="small">{escape(D(lang, "art"))}</p>
"""


def _finalize_texts():
    for lang, t in T.items():
        subs = {
            "{game}": GAME["name"],
            "{size}": str(GAME.get("storage_gb", "")),
            "{date}": fmt_date(lang, GAME["release_date"]),
            "{checked}": fmt_date(lang, GAME["facts_checked"]),
        }

        def apply(v):
            for k, val in subs.items():
                v = v.replace(k, val)
            return v

        for k, v in list(t.items()):
            if isinstance(v, str):
                t[k] = apply(v)
            elif isinstance(v, list):
                t[k] = [apply(x) if isinstance(x, str) else x for x in v]


_finalize_texts()

CSS = """
:root{--bg:#07060f;--ink:#f6f1ff;--mut:#c9bddf;--pink:#ff4d8d;--apricot:#ffb35a;--teal:#3ee0c5;--gold:#ffe16b;--line:rgba(255,225,107,.22)}
*{box-sizing:border-box}
[hidden]{display:none!important}
html{color-scheme:dark}
body{margin:0;background:
  radial-gradient(900px 420px at 80% -10%,rgba(255,77,141,.35),transparent 60%),
  radial-gradient(700px 380px at 0% 0%,rgba(62,224,197,.18),transparent 55%),
  linear-gradient(180deg,#14081c 0,#07060f 520px);
  color:var(--ink);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,"Noto Sans Arabic",sans-serif}
.wrap{max-width:960px;margin:0 auto;padding:18px 16px 64px}
:focus-visible{outline:3px solid var(--teal);outline-offset:3px;border-radius:6px}
header{display:flex;flex-wrap:wrap;gap:12px 18px;align-items:center;justify-content:space-between}
.brand{font:900 1.35rem/1 "Arial Black","Helvetica Neue",Arial,sans-serif;letter-spacing:.04em;text-transform:uppercase}
.brand::before{content:"";display:inline-block;width:.85em;height:.85em;margin-inline-end:.45em;border-radius:8px;background:center/cover url("/icon.jpg"),linear-gradient(180deg,var(--gold),var(--pink));vertical-align:-.12em;box-shadow:0 0 18px rgba(255,77,141,.55)}
nav{display:flex;flex-wrap:wrap;gap:6px}
nav a,.langs a{color:var(--mut);text-decoration:none;white-space:nowrap}
nav a{border:1px solid transparent;border-radius:999px;padding:6px 10px}
nav a:hover,.langs a:hover{color:var(--ink)}
nav a.on{color:#14081c;background:linear-gradient(90deg,var(--gold),var(--apricot));font-weight:800}
.langs{display:flex;flex-wrap:wrap;gap:8px 14px;padding:12px 0 0;font-size:.92rem}
.langs a.on{color:var(--gold);font-weight:700}
.hero{position:relative;height:280px;margin:16px 0 0;overflow:hidden;border-radius:22px;box-shadow:0 24px 60px rgba(0,0,0,.45),inset 0 0 0 1px rgba(255,225,107,.35)}
.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 35%,rgba(7,6,15,.78));pointer-events:none}
.hero img,.hero svg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 22%}
.hero.city{height:440px}
.hero.city img{object-position:center 42%}
.hero.city::after{background:linear-gradient(180deg,transparent 55%,rgba(7,6,15,.88))}
.pair{display:grid;grid-template-columns:1fr;gap:14px;margin:16px 0 8px}
@media(min-width:740px){.pair{grid-template-columns:1.15fr .85fr;align-items:center}}
.pair img{width:100%;height:240px;object-fit:cover;object-position:center;border-radius:18px;border:1px solid var(--line)}
.kicker{display:inline-block;margin:22px 0 0;font-size:.72rem;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:var(--gold)}
.pill{display:inline-block;margin:18px 0 0;padding:4px 12px;border-radius:999px;border:1px solid var(--line);color:var(--gold);font-size:.72rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase}
h1{font:900 clamp(2rem,6vw,3.3rem)/1.02 "Arial Black","Helvetica Neue",Arial,sans-serif;letter-spacing:-.03em;margin:8px 0 10px;text-wrap:balance}
h2{font-size:1.2rem;margin:0 0 6px}
html[lang=ar] h1,html[lang=ar] .brand,html[lang=ar] .cd b{font-family:system-ui,"Noto Sans Arabic",sans-serif;letter-spacing:0;text-transform:none}
.sub{color:var(--mut);margin:0 0 8px;max-width:68ch}
.note{border-inline-start:4px solid var(--gold);padding:10px 14px;background:rgba(255,225,107,.08);border-start-end-radius:10px;border-end-end-radius:10px;color:var(--mut);font-size:.95rem;max-width:72ch}
.cards{display:grid;grid-template-columns:1fr;gap:14px;margin:22px 0}
@media(min-width:740px){.cards{grid-template-columns:1fr 1fr}}
.card{background:rgba(255,255,255,.04);border:1px solid var(--line);border-radius:18px;padding:16px;box-shadow:0 12px 32px rgba(0,0,0,.25);transition:transform .15s,border-color .15s}
a.card{display:flex;flex-direction:column;text-decoration:none;color:inherit;min-height:100%}
a.card:hover{border-color:var(--pink);transform:translateY(-2px)}
a.card .kicker,section.card .kicker{margin:0 0 8px}
a.card h2{margin-top:0}
a.card p{flex:1;margin:.35rem 0 .8rem;color:var(--mut)}
.card p{margin:.35rem 0 .8rem;color:var(--mut)}
a.card .btn{align-self:flex-start;margin-top:8px}
a.brand{color:inherit;text-decoration:none}
.cd{display:grid;grid-template-columns:repeat(4,1fr);margin:26px 0;border:1px solid var(--line);border-radius:16px;overflow:hidden;background:rgba(255,255,255,.04)}
.cd div{padding:16px 4px 12px;text-align:center}
.cd div+div{border-inline-start:1px solid var(--line)}
.cd b{display:block;font:900 clamp(2rem,9vw,3.4rem)/1.05 "Arial Black","Helvetica Neue",Arial,sans-serif;font-variant-numeric:tabular-nums;background:linear-gradient(180deg,var(--gold),var(--pink));-webkit-background-clip:text;background-clip:text;color:transparent}
.cd span{color:var(--mut);font-size:.85rem}
table{width:100%;border-collapse:collapse;margin:14px 0 26px}
th,td{padding:11px 8px;border-bottom:1px solid var(--line);text-align:start}
th{color:var(--teal);font-weight:600;font-size:.9rem}
tbody tr:last-child td{border-bottom:0}
ul.specs{padding-inline-start:20px}
ul.specs li{margin:8px 0}
audio{width:100%;max-width:420px;margin:6px 0 10px}
h3{font-size:1.1rem;margin:22px 0 6px}
.kitgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:22px;margin:22px 0}
.kit{margin:0}.kit img{width:100%;height:auto;border-radius:12px;border:1px solid var(--line);display:block}
.kit figcaption{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;margin-top:10px}
.btns{display:flex;flex-wrap:wrap;gap:10px;margin:8px 0 16px}
.btn{display:inline-block;background:linear-gradient(90deg,var(--gold),var(--apricot));color:#1a1020;text-decoration:none;padding:11px 16px;border-radius:999px;font-weight:800;transition:transform .15s,box-shadow .15s}
.btn:hover{transform:translateY(-1px);box-shadow:0 8px 24px rgba(255,77,141,.35)}
.btn.ghost{background:transparent;color:var(--ink);border:1px solid var(--line)}
.small{color:var(--mut);font-size:.85rem}
footer{margin-top:40px;padding-top:16px;border-top:1px solid var(--line)}
@media (prefers-reduced-motion:reduce){.btn{transition:none}}
table.releases{width:100%;border-collapse:collapse;margin:1.5rem 0;font-size:.95rem}
table.releases th,table.releases td{padding:.6rem .5rem;text-align:start;border-bottom:1px solid var(--line)}
table.releases th{font-weight:600;color:var(--teal)}
table.releases .muted{opacity:.6}
"""


def path_for(lang, page, game_slug=None):
    base = "/" if lang == "en" else f"/{lang}/"
    if page == "home":
        return base
    if page == "releases":
        return f"{base}releases/"
    if page == "hw":
        return f"{base}ps5-storage/"
    if page == "kit":
        return "/creator-kit/"
    if page == "music":
        return "/music/"
    if page == "license":
        return "/music/license/"
    if page == "guides":
        return f"{base}guides/"
    if page in GUIDE_PATH:
        return f"{base}{GUIDE_PATH[page]}"
    if page == "gear":
        return f"{base}gear/"
    if page == "ext":
        return f"{base}ps5-storage/external-vs-internal/"
    if page == "ssd":
        return f"{base}ps5-storage/best-ssd/"
    slug = game_slug or GAME["slug"]
    if page == "size":
        return f"{base}{slug}/storage/"
    return f"{base}{slug}/help/"


def tag_for(domain, page=None):
    return PAGE_TAGS.get(page, {}).get(domain, AFFILIATE_TAGS[domain])


def affiliate_url(lang, query, page=None):
    domain = STORE[lang]
    return f"https://www.{domain}/s?k={quote_plus(query)}&tag={tag_for(domain, page)}"


def buy_block(lang, page, heading, items, note="", disclose=True):
    """Affiliate buttons for one page: returns (html, script). items = [(label, query)].
    Hidden when the store has no real tag yet (Arabic)."""
    t = T[lang]
    if AFFILIATE_TAGS[STORE[lang]].startswith("YOURTAG"):
        return "", ""
    btns = "".join(
        f'<a class="btn" rel="sponsored nofollow noopener" target="_blank" data-q="{escape(q)}" href="{escape(affiliate_url(lang, q, page))}">{escape(label)}</a>'
        for label, q in items
    )
    html = (f'<h2>{escape(heading)}</h2><div class="btns">{btns}</div>'
            + (f'<p class="small">{escape(note)}</p>' if note else ""))
    if disclose:
        html += f'<p class="small">{escape(t["disclosure"])}</p>'
    script = ""
    if lang == "en":
        cfg = json.dumps({"tags": {d: tag_for(d, page) for d in ("amazon.com", "amazon.co.uk", "amazon.ca", "amazon.de")}})
        script = "<script>window.__CFG=" + cfg + ";" + STORE_JS + "</script>"
    return html, script


def gear_items(lang, which):
    t = T[lang]
    h = HEAT[lang]
    q = {"ssd": f"WD Black SN850X 2TB {h}", "usb": "Samsung T7 portable SSD 1TB",
         "cable": CABLE_Q[lang], "router": ROUTER_Q[lang]}
    keys = ["ssd", "usb", "cable", "router"]
    return [(t["gear"][keys.index(k)], q[k]) for k in which]


HERO_SVG = '''<svg viewBox="0 0 800 220" preserveAspectRatio="xMidYMax slice"><defs><linearGradient id="hd" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4d52b8"/><stop offset=".45" stop-color="#8b63b9"/><stop offset=".75" stop-color="#e17fae"/><stop offset="1" stop-color="#f8b27c"/></linearGradient><radialGradient id="hg"><stop offset="0" stop-color="#ffe3a3" stop-opacity=".9"/><stop offset="1" stop-color="#ffe3a3" stop-opacity="0"/></radialGradient></defs><rect width="800" height="220" fill="url(#hd)"/><circle cx="560" cy="150" r="130" fill="url(#hg)"/><rect x="420" y="106" width="56" height="70" fill="#f3d9e6"/><rect x="455.84000000000003" y="106" width="20.16" height="70" fill="#d8b3cf"/><rect x="414" y="106" width="68" height="7" fill="#d8b3cf"/><rect x="480" y="72" width="64" height="104" fill="#cfc2f3"/><rect x="520.96" y="72" width="23.04" height="104" fill="#a995e0"/><rect x="474" y="72" width="76" height="7" fill="#a995e0"/><rect x="492" y="94" width="16" height="24" rx="2" fill="#8b63b9" opacity=".7"/><rect x="548" y="94" width="52" height="82" fill="#fbe6c4"/><rect x="581.28" y="94" width="18.72" height="82" fill="#e6bfc4"/><rect x="542" y="94" width="64" height="7" fill="#e6bfc4"/><rect x="560" y="116" width="16" height="24" rx="2" fill="#8b63b9" opacity=".7"/><rect x="600" y="52" width="70" height="124" fill="#e8dcff"/><rect x="644.8" y="52" width="25.2" height="124" fill="#b9a6e8"/><rect x="594" y="52" width="82" height="7" fill="#b9a6e8"/><rect x="612" y="74" width="16" height="24" rx="2" fill="#8b63b9" opacity=".7"/><rect x="612" y="118" width="16" height="24" rx="2" fill="#8b63b9" opacity=".7"/><rect x="676" y="86" width="56" height="90" fill="#fbe6c4"/><rect x="711.84" y="86" width="20.16" height="90" fill="#e2b9c8"/><rect x="670" y="86" width="68" height="7" fill="#e2b9c8"/><rect x="688" y="108" width="16" height="24" rx="2" fill="#8b63b9" opacity=".7"/><g transform="translate(395,186) scale(0.4,0.4)" fill="#8a4a7e"><path d="M-9 0 C -8 -120, 6 -200, 2 -300 L 9 -300 C 14 -200, 8 -110, 12 0Z"/><path d="M0 -300 Q-79.3 -352.2 -147.7 -263.0 Q-83.2 -338.5 0 -300Z"/><path d="M0 -300 Q-75.8 -391.8 -148.4 -319.2 Q-87.5 -381.2 0 -300Z"/><path d="M0 -300 Q-34.4 -402.8 -79.5 -364.2 Q-53.0 -399.1 0 -300Z"/><path d="M0 -300 Q0.6 -399.4 -18.8 -377.0 Q-21.2 -404.3 0 -300Z"/><path d="M0 -300 Q36.0 -402.1 46.4 -379.7 Q15.0 -416.9 0 -300Z"/><path d="M0 -300 Q72.6 -395.7 117.1 -356.6 Q56.2 -418.4 0 -300Z"/><path d="M0 -300 Q81.3 -344.9 141.0 -288.3 Q73.8 -373.6 0 -300Z"/><path d="M0 -300 Q63.8 -301.5 118.8 -232.9 Q66.9 -331.3 0 -300Z"/><path d="M0 -300 Q-63.9 -315.0 -111.1 -221.9 Q-58.2 -301.7 0 -300Z"/><path d="M0 -300 Q53.4 -315.3 93.6 -276.6 Q49.5 -345.0 0 -300Z"/></g><g transform="translate(640,186) scale(0.4666666666666667,0.4666666666666667)" fill="#8a4a7e"><path d="M-9 0 C -8 -120, 6 -200, 2 -300 L 9 -300 C 14 -200, 8 -110, 12 0Z"/><path d="M0 -300 Q-79.3 -352.2 -147.7 -263.0 Q-83.2 -338.5 0 -300Z"/><path d="M0 -300 Q-75.8 -391.8 -148.4 -319.2 Q-87.5 -381.2 0 -300Z"/><path d="M0 -300 Q-34.4 -402.8 -79.5 -364.2 Q-53.0 -399.1 0 -300Z"/><path d="M0 -300 Q0.6 -399.4 -18.8 -377.0 Q-21.2 -404.3 0 -300Z"/><path d="M0 -300 Q36.0 -402.1 46.4 -379.7 Q15.0 -416.9 0 -300Z"/><path d="M0 -300 Q72.6 -395.7 117.1 -356.6 Q56.2 -418.4 0 -300Z"/><path d="M0 -300 Q81.3 -344.9 141.0 -288.3 Q73.8 -373.6 0 -300Z"/><path d="M0 -300 Q63.8 -301.5 118.8 -232.9 Q66.9 -331.3 0 -300Z"/><path d="M0 -300 Q-63.9 -315.0 -111.1 -221.9 Q-58.2 -301.7 0 -300Z"/><path d="M0 -300 Q53.4 -315.3 93.6 -276.6 Q49.5 -345.0 0 -300Z"/></g><g transform="translate(735,186) scale(0.31666666666666665,0.31666666666666665)" fill="#8a4a7e"><path d="M-9 0 C -8 -120, 6 -200, 2 -300 L 9 -300 C 14 -200, 8 -110, 12 0Z"/><path d="M0 -300 Q-79.3 -352.2 -147.7 -263.0 Q-83.2 -338.5 0 -300Z"/><path d="M0 -300 Q-75.8 -391.8 -148.4 -319.2 Q-87.5 -381.2 0 -300Z"/><path d="M0 -300 Q-34.4 -402.8 -79.5 -364.2 Q-53.0 -399.1 0 -300Z"/><path d="M0 -300 Q0.6 -399.4 -18.8 -377.0 Q-21.2 -404.3 0 -300Z"/><path d="M0 -300 Q36.0 -402.1 46.4 -379.7 Q15.0 -416.9 0 -300Z"/><path d="M0 -300 Q72.6 -395.7 117.1 -356.6 Q56.2 -418.4 0 -300Z"/><path d="M0 -300 Q81.3 -344.9 141.0 -288.3 Q73.8 -373.6 0 -300Z"/><path d="M0 -300 Q63.8 -301.5 118.8 -232.9 Q66.9 -331.3 0 -300Z"/><path d="M0 -300 Q-63.9 -315.0 -111.1 -221.9 Q-58.2 -301.7 0 -300Z"/><path d="M0 -300 Q53.4 -315.3 93.6 -276.6 Q49.5 -345.0 0 -300Z"/></g><rect y="176" width="800" height="44" fill="#4a3f94"/><rect y="175" width="800" height="5" fill="#f6cf7a" opacity=".7"/></svg>'''
FAVICON = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
    "%3Cdefs%3E%3ClinearGradient id='g' x1='0' y1='0' x2='0' y2='1'%3E%3Cstop offset='0' stop-color='%23f6cf7a'/%3E"
    "%3Cstop offset='1' stop-color='%23e17fae'/%3E%3C/linearGradient%3E%3C/defs%3E"
    "%3Ccircle cx='16' cy='16' r='14' fill='url(%23g)'/%3E%3C/svg%3E"
)


def hero(page):
    if page in ("home", "g-next"):
        src, kind = "/ananta-day.jpg", " city"
    elif page in ("gear", "ssd", "hw", "ext", "g-perf"):
        src, kind = "/gear.jpg", ""
    elif page in ("guides", "g-money", "g-miss"):
        src, kind = "/guides.jpg", ""
    else:
        src, kind = "/hero.jpg", ""
    small = "" if page in ("home", "guides", "gear", "releases", "g-next") else " small"
    return f'<div class="hero{kind}{small}" aria-hidden="true"><img src="{src}" alt=""></div>'


def layout(lang, page, title, desc, body, script=""):
    t = T[lang]
    direction = "rtl" if lang == "ar" else "ltr"
    page_langs = ["en"] if page in SOLO_PAGES else LANG_ORDER
    alts = "".join(
        f'<link rel="alternate" hreflang="{l}" href="{SITE_URL}{path_for(l, page)}">'
        for l in page_langs
    )
    alts += f'<link rel="alternate" hreflang="x-default" href="{SITE_URL}{path_for("en", page)}">'
    langs = "" if page in SOLO_PAGES else "".join(
        f'<a href="{path_for(l, page)}" hreflang="{l}"{" class=on" if l == lang else ""}>{NATIVE[l]}</a>'
        for l in LANG_ORDER
    )
    nav = (
        f'<a href="{path_for(lang, "home")}"{" class=on" if page == "home" else ""}>{escape(t["nav_home"])}</a>'
        f'<a href="{path_for(lang, "guides")}"{" class=on" if page == "guides" or page.startswith("g-") else ""}>{escape(C(lang, "nav_guides"))}</a>'
        f'<a href="{path_for(lang, "gear")}"{" class=on" if page == "gear" else ""}>{escape(C(lang, "nav_gear"))}</a>'
        f'<a href="{path_for(lang, "releases")}"{" class=on" if page == "releases" else ""}>{escape(t.get("nav_releases", "Releases"))}</a>'
        f'<a href="{path_for(lang, "size")}"{" class=on" if page == "size" else ""}>{escape(t["nav_size"])}</a>'
    )
    og = "/creator-kit/dusk-boulevard-preview.png" if page == "kit" else (
        "/gear.jpg" if page in ("gear", "ssd", "hw", "ext") else "/hero.jpg"
    )
    canonical = f'{SITE_URL}{path_for(lang, page)}'
    return f"""<!doctype html>
<html lang="{lang}" dir="{direction}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} | {BRAND}</title>
<meta name="description" content="{escape(desc)}">
{'<meta name="robots" content="noindex,nofollow">' if page in NOINDEX_PAGES else ""}
<link rel="canonical" href="{canonical}">
<link rel="icon" href="/icon.jpg">
<meta name="theme-color" content="#07060f">
{alts}
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:image" content="{SITE_URL}{"/ananta-day.jpg" if page in ("home", "g-next") else "/og.png"}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<style>{CSS}</style>
<!-- Privacy-respecting analytics placeholder. Uncomment and set your domain when ready.
<script defer data-domain="yourdomain.com" src="https://plausible.io/js/script.js"></script>
-->
</head>
<body>
<div class="wrap">
<header><a class="brand" href="{path_for(lang, "home")}">{BRAND}</a><nav>{nav}</nav></header>
<div class="langs">{langs}</div>
{hero(page)}
{body}
<footer class="small">{escape(t["footer"])}</footer>
</div>
{script}
</body>
</html>
"""


def sources_block(lang, keys):
    t = T[lang]
    items = "".join(
        f'<li><a href="{escape(SRC[k]["url"])}" rel="noopener" target="_blank">{escape(SRC[k]["title"])}</a></li>'
        for k in keys
    )
    return (
        f'<h2>{escape(t["src_label"])}</h2><ul class="specs">{items}</ul>'
        f'<p class="small">{escape(t["checked"])}. {escape(t["src_note"])}</p>'
    )


def calc_widget(lang):
    t = T[lang]
    html = (f'<h2>{escape(t["calc_h"])}</h2><p>{escape(t["calc_intro"])}</p>'
            f'<p><label for="free">{escape(t["calc_label"])}</label> '
            f'<input id="free" type="number" min="0" step="1" inputmode="numeric" style="font:inherit;padding:.4em .6em;border-radius:8px;border:1px solid var(--mut);background:var(--bg);color:var(--ink);width:8em"></p>'
            f'<p id="calcout" aria-live="polite" class="note">{escape(t["calc_empty"])}</p>')
    cfg = json.dumps({"need": GAME.get("storage_gb", 0), "ok": t["calc_ok"], "short": t["calc_short"], "empty": t["calc_empty"]}, ensure_ascii=False)
    js = ("<script>(function(){var C=" + cfg + ";var i=document.getElementById('free'),o=document.getElementById('calcout');"
          "function u(){var v=parseFloat(i.value);if(isNaN(v)||v<0){o.textContent=C.empty;return;}"
          "var s=v>=C.need?C.ok:C.short;var n=v>=C.need?v:Math.ceil(C.need-v);o.textContent=s.replace('{n}',n);}"
          "i.addEventListener('input',u);})();</script>")
    return html, js


def size_page(lang):
    t = T[lang]
    pts = "".join(f"<li>{escape(x)}</li>" for x in t["size_points"])
    calc_html, calc_js = calc_widget(lang)
    buy_html, buy_js = buy_block(lang, "size", t["gear_h"], gear_items(lang, ["ssd", "usb"]), t["gear_note"])
    body = f"""
<h1>{escape(t["size_h1"])}</h1>
<p class="sub">{escape(t["size_intro"])}</p>
<ul class="specs">{pts}</ul>
{calc_html}
<h2>{escape(t["size_next_h"])}</h2>
<p>{escape(t["size_next"])}</p>
<div class="btns"><a class="btn" href="{path_for(lang, "ssd")}">{escape(t["ssd_btn"])}</a> <a class="btn" href="{path_for(lang, "ext")}">{escape(t["ext_btn"])}</a></div>
{buy_html}
{sources_block(lang, ["rockstar_preload", "rockstar_platforms"])}
"""
    return layout(lang, "size", t["size_title"], t["size_desc"], body, buy_js + calc_js)


def ext_page(lang):
    t = T[lang]
    buy_html, buy_js = buy_block(lang, "ext", t["gear_h"], gear_items(lang, ["ssd", "usb"]), t["gear_note"])
    li = lambda k: "".join(f"<li>{escape(x)}</li>" for x in t[k])
    body = f"""
<h1>{escape(t["ext_h1"])}</h1>
<p class="sub">{escape(t["ext_intro"])}</p>
<h2>{escape(t["ext_usb_h"])}</h2>
<ul class="specs">{li("ext_usb")}</ul>
<h2>{escape(t["ext_m2_h"])}</h2>
<ul class="specs">{li("ext_m2")}</ul>
<h2>{escape(t["ext_pick_h"])}</h2>
<ul class="specs">{li("ext_pick")}</ul>
<div class="btns"><a class="btn" href="{path_for(lang, "ssd")}">{escape(t["ssd_btn"])}</a> <a class="btn" href="{path_for(lang, "hw")}">{escape(t["nav_hw"])}</a></div>
{buy_html}
{sources_block(lang, ["sony_usb", "sony_m2"])}
"""
    return layout(lang, "ext", t["ext_title"], t["ext_desc"], body, buy_js)


KIT_ITEMS = [
    ("dusk-boulevard", "Challenge", "Can I survive 24 hours?"),
    ("postcard", "Reaction", "Honest first look"),
    ("rooftop-night", "Secrets", "Every secret location"),
    ("spotlight", "News", "Update: what we know"),
]


def kit_page():
    cards = "".join(
        f'<figure class="kit"><img src="/creator-kit/{k}-preview.png" width="1280" height="720" loading="lazy" '
        f'alt="Thumbnail preview: {escape(title)}"><figcaption><b>{escape(cat)}</b> '
        f'<a class="btn" href="/creator-kit/{k}.png" download>Download text-free background</a></figcaption></figure>'
        for k, cat, title in KIT_ITEMS
    )
    body = f"""
<h1>Free thumbnail backgrounds for open-world crime game creators</h1>
<p class="sub">Four original 1280x720 backgrounds in a Florida-dusk style, with room for your title. Free to use on your own videos, streams and posts.</p>
<div class="kitgrid">{cards}</div>
<h2>Terms</h2>
<ul class="specs">
<li>Use them in thumbnails and channel art for your own content, including monetised videos.</li>
<li>Don't resell, redistribute or re-upload the files as a pack.</li>
<li>They are original artwork. They contain no game artwork, logos or characters, and they are not affiliated with or endorsed by Rockstar Games or any game publisher.</li>
</ul>
<h2>The full kit</h2>
<p>A larger pack is in the works: more thumbnail templates, channel banners, stream screens and Shorts templates in the same style. It isn't on sale yet.</p>
<p class="small">The sample images show placeholder titles. The downloads have no text, so add your own in any editor.</p>
"""
    return layout("en", "kit", "Free thumbnail backgrounds for crime game creators", "Four free Florida-dusk thumbnail backgrounds, 1280x720, for open-world crime game videos and streams. Original artwork.", body)


def music_page():
    stations = "".join(f"<li><b>{escape(x['name'])}</b>: {escape(x['mood'])}</li>" for x in MUSIC["stations"])
    packs = ""
    for pk in MUSIC["packs"]:
        tr = "".join(
            f'<li><b>{escape(x["title"])}</b> <span class="small">{escape(x.get("mood", ""))}</span>'
            + (f'<br><audio controls preload="none" src="{escape(x["preview"])}"></audio>' if x.get("preview") else "")
            + "</li>"
            for x in pk["tracks"]
        )
        buy = (f'<p><a class="btn" href="{escape(pk["buy_url"])}" rel="noopener">Get the pack</a></p>' if pk.get("buy_url") else "")
        packs += f"<h3>{escape(pk['name'])}</h3><p>{escape(pk['description'])}</p><ul class=\"specs\">{tr}</ul>{buy}"
    if not packs:
        packs = "<p>The first pack isn't on sale yet.</p>"
    body = f"""
<div class="note">Draft page. Not linked from the site and hidden from search engines until the first pack is ready.</div>
<h1>Instrumental music for game creators</h1>
<p class="sub">Original instrumental tracks for videos, streams and game projects, licensed so you can monetise your content without claims.</p>
<h2>What each pack includes</h2>
<ul class="specs">
<li>Full tracks as MP3 and WAV.</li>
<li>15, 30 and 60-second cutdowns for intros and Shorts.</li>
<li>A version without bass, so your voice sits clearly on top.</li>
<li>Short stings for transitions and reveals.</li>
</ul>
<h2>The stations</h2>
<ul class="specs">{stations}</ul>
<h2>How it's made</h2>
<p>The tracks are made with AI-assisted tools, then arranged, edited and mastered by a human producer. Every pack says so in its credits.</p>
<h2>Licensing</h2>
<p>Buy a pack and use the music in monetised videos and streams on any platform. The full terms are in the <a href="{path_for("en", "license")}">license</a>.</p>
<h2>Packs</h2>
{packs}
"""
    return layout("en", "music", "Instrumental music for game creators", "Original instrumental tracks for videos, streams and game projects, with a simple creator license.", body)


def license_page():
    body = """
<div class="note">DRAFT. This is not legal advice and has not been reviewed by a lawyer. Fill in the bracketed parts and have a lawyer check it before you sell anything.</div>
<h1>Music license</h1>
<p class="sub">Plain-language terms for tracks bought or downloaded from [BRAND NAME]. Last updated: [DATE].</p>
<h2>1. Who grants this license</h2>
<p>[YOUR LEGAL NAME OR COMPANY], [ADDRESS], [CONTACT EMAIL] ("we"). You are the person or company that bought or downloaded the track ("you").</p>
<h2>2. What you can do</h2>
<ul class="specs">
<li>Use the tracks in videos, live streams, podcasts and social posts you publish on any platform, including monetised ones.</li>
<li>Edit, shorten, loop and mix the tracks into your own content.</li>
<li>Keep using the tracks in content you have already published, even if this license ends.</li>
<li>The standard license covers one creator or one company. A game, app or commercial advertising campaign needs the developer license: [LINK OR PRICE].</li>
</ul>
<h2>3. What you can't do</h2>
<ul class="specs">
<li>Sell, share or upload the tracks on their own, in a pack or as a sample library.</li>
<li>Register the tracks, or content that is mainly the tracks, with Content ID or any similar claiming or fingerprinting system.</li>
<li>Claim you wrote or own the music.</li>
<li>Use the tracks to train an AI model or to make a competing music library.</li>
<li>Use the tracks in content that is unlawful, or that falsely suggests an artist or brand endorses it.</li>
</ul>
<h2>4. Claims on your videos</h2>
<p>If a platform flags a video that uses a track you are licensed to use, email [CONTACT EMAIL] with the video link and your receipt. We will help clear it. [DECIDE: add the service that handles whitelisting, if any.]</p>
<h2>5. Free tracks</h2>
<p>Free tracks use the same terms. In return, put this in the video description: "Music: [BRAND NAME] ([URL])".</p>
<h2>6. How the music is made</h2>
<p>The tracks are made with AI-assisted tools and finished by a human producer. Copyright in works made partly with AI can be limited, so we don't promise exclusive rights, and other people may make similar music.</p>
<h2>7. No warranty and limits</h2>
<p>The tracks are provided as they are. We do not promise they suit your purpose or that nobody else will make a claim. To the extent the law allows, our liability is limited to the price you paid. [LAWYER: check this clause for German and EU consumer law.]</p>
<h2>8. Ending this license</h2>
<p>If you break these terms we can end your license. The rights in section 2 for already-published content stay in place unless the breach was serious.</p>
<h2>9. Law and disputes</h2>
<p>[LAWYER: choose governing law and courts.]</p>
"""
    return layout("en", "license", "Music license (draft)", "Draft creator license for DropClock instrumental music packs.", body)


def help_page(lang):
    t = T[lang]
    ps5 = "".join(f"<li>{escape(x)}</li>" for x in t["help_ps5"])
    xbox = "".join(f"<li>{escape(x)}</li>" for x in t["help_xbox"])
    slow = "".join(f"<li>{escape(x)}</li>" for x in t["slow"])
    buy_html, buy_js = buy_block(lang, "help", t["slow_gear_h"], gear_items(lang, ["cable", "router"]))
    body = f"""
<h1>{escape(t["help_h1"])}</h1>
<p class="sub">{escape(t["help_intro"])}</p>
<h2>{escape(t["help_ps5_h"])}</h2>
<ul class="specs">{ps5}</ul>
<h2>{escape(t["help_xbox_h"])}</h2>
<ul class="specs">{xbox}</ul>
<h2>{escape(t["help_more_h"])}</h2>
<p>{escape(t["help_more"])}</p>
<h2>{escape(t["slow_h"])}</h2>
<p>{escape(t["slow_intro"])}</p>
<ul class="specs">{slow}</ul>
{buy_html}
{sources_block(lang, ["rockstar_preload", "rockstar_platforms", "androidcentral"])}
"""
    return layout(lang, "help", t["help_title"], t["help_desc"], body, buy_js)


def hub_page(lang):
    t = T[lang]
    cards = "".join(
        f'<a class="card" href="{href}">'
        f'<span class="kicker">{escape(C(lang, k))}</span>'
        f'<h2>{escape(C(lang, h))}</h2>'
        f'<p>{escape(C(lang, p))}</p>'
        f'<span class="btn">{escape(C(lang, lbl))}</span></a>'
        for k, h, p, href, lbl in (
            ("hub_space_k", "hub_space_h", "hub_space_p", path_for(lang, "size"), "cta_check"),
            ("hub_guides_k", "hub_guides_h", "hub_guides_p", path_for(lang, "guides"), "cta_read"),
            ("hub_gear_k", "hub_gear_h", "hub_gear_p", path_for(lang, "gear"), "cta_gear"),
            ("hub_next_k", "hub_next_h", "hub_next_p", path_for(lang, "g-next"), "cta_read"),
        )
    )
    buy_html, buy_js = buy_block(lang, "home", t["gear_h"], gear_items(lang, ["ssd", "usb", "cable", "router"]), t["gear_note"])
    body = f"""
{ananta_block(lang)}
<p class="kicker">{escape(D(lang, "also"))}</p>
<h2>{escape(t["hub_h1"])}</h2>
<p class="sub">{escape(t["hub_sub"])}</p>
<div class="cards">{cards}</div>
{buy_html}
{sources_block(lang, ["ananta_psblog", "ananta_date", "rockstar_preload"])}
"""
    return layout(lang, "home", D(lang, "title"), D(lang, "desc"), body, buy_js)


def guide_landing(lang, page, point_key, cta_page, cta_key, sources, gear=None):
    kicker = {"money": "g_money_k", "miss": "g_miss_k", "perf": "g_perf_k", "pc": "g_pc_k", "next": "g_next_k"}[point_key]
    heading = kicker.replace("_k", "_h")
    blurb = kicker.replace("_k", "_p")
    bullets = "".join(f"<li>{escape(x)}</li>" for x in points(lang, point_key))
    buy_html, buy_js = ("", "")
    if gear:
        buy_html, buy_js = buy_block(lang, page, T[lang]["buy_h"], gear_items(lang, gear), T[lang]["gear_note"])
    if point_key == "next":
        lead = ananta_block(lang, linked=False)
    else:
        lead = f"""
<span class="pill">{escape(C(lang, "live"))}</span>
<p class="kicker">{escape(C(lang, kicker))}</p>
<h1>{escape(C(lang, heading))}</h1>
<p class="sub">{escape(C(lang, blurb))}</p>
"""
    body = f"""
{lead}
<ul class="specs">{bullets}</ul>
<div class="btns"><a class="btn" href="{path_for(lang, cta_page)}">{escape(C(lang, cta_key))}</a>
<a class="btn ghost" href="{path_for(lang, "guides")}">{escape(C(lang, "nav_guides"))}</a></div>
{buy_html}
{sources_block(lang, sources)}
"""
    title = D(lang, "title") if point_key == "next" else C(lang, heading)
    desc = D(lang, "desc") if point_key == "next" else C(lang, blurb)
    return layout(lang, page, title, desc, body, buy_js)


def guides_page(lang):
    sections = []
    for kicker, heading, body_key, href, label in (
        ("g_money_k", "g_money_h", "g_money_p", path_for(lang, "g-money"), "cta_read"),
        ("g_miss_k", "g_miss_h", "g_miss_p", path_for(lang, "g-miss"), "cta_read"),
        ("g_perf_k", "g_perf_h", "g_perf_p", path_for(lang, "g-perf"), "cta_read"),
        ("g_pc_k", "g_pc_h", "g_pc_p", path_for(lang, "g-pc"), "cta_read"),
        ("g_next_k", "g_next_h", "g_next_p", path_for(lang, "g-next"), "cta_read"),
    ):
        link = T[lang]["nav_help"] if label == "nav_help" else C(lang, label)
        sections.append(
            f'<a class="card" href="{href}">'
            f'<span class="kicker">{escape(C(lang, kicker))}</span>'
            f'<h2>{escape(C(lang, heading))}</h2>'
            f'<p>{escape(C(lang, body_key))}</p>'
            f'<span class="btn">{escape(link)}</span>'
            f'</a>'
        )
    body = f"""
<span class="pill">{escape(C(lang, "live"))}</span>
<h1>{escape(C(lang, "guides_h1"))}</h1>
<p class="sub">{escape(C(lang, "guides_sub"))}</p>
<div class="cards">{"".join(sections)}</div>
"""
    return layout(lang, "guides", C(lang, "guides_title"), C(lang, "guides_desc"), body)


def gear_page(lang):
    t = T[lang]
    blocks = []
    for heading, text in (
        ("gear_ssd_h", "gear_ssd_p"),
        ("gear_usb_h", "gear_usb_p"),
        ("gear_head_h", "gear_head_p"),
        ("gear_net_h", "gear_net_p"),
        ("gear_pc_h", "gear_pc_p"),
    ):
        blocks.append(
            f'<section class="card"><h2>{escape(C(lang, heading))}</h2>'
            f'<p>{escape(C(lang, text))}</p></section>'
        )
    items = gear_items(lang, ["ssd", "usb", "cable", "router"]) + [
        (C(lang, "hs_label"), C(lang, "hs_q")),
        (C(lang, "cap_label"), C(lang, "cap_q")),
    ]
    buy_html, buy_js = buy_block(lang, "gear", t["buy_h"], items, C(lang, "gear_price"))
    body = f"""
<span class="pill">{escape(C(lang, "live"))}</span>
<h1>{escape(C(lang, "gear_h1"))}</h1>
<p class="sub">{escape(C(lang, "gear_sub"))}</p>
<div class="cards">{"".join(blocks)}</div>
<p class="note">{escape(C(lang, "rel_ananta"))}</p>
{buy_html}
<div class="btns"><a class="btn" href="{path_for(lang, "size")}">{escape(C(lang, "open_calc"))}</a>
<a class="btn ghost" href="{path_for(lang, "ssd")}">{escape(t["ssd_btn"])}</a></div>
{sources_block(lang, ["sony_m2", "sony_usb", "sony_remote", "tomshardware"])}
"""
    return layout(lang, "gear", C(lang, "gear_title"), C(lang, "gear_desc"), body, buy_js)


def S(lang, key):
    val = SSD_CMP[key].get(lang) or SSD_CMP[key]["en"]
    if isinstance(val, str):
        return val.replace("{size}", str(GAME.get("storage_gb") or "—"))
    return val


def ssd_page(lang):
    t = T[lang]
    li = lambda k: "".join(f"<li>{escape(x)}</li>" for x in t[k])
    cols = S(lang, "col")
    rows = "".join(
        "<tr><th>" + escape(r[0]) + "</th><td>" + escape(r[1]) + "</td><td><b>" + escape(r[2]) + "</b></td></tr>"
        for r in S(lang, "rows")
    )
    picks = S(lang, "picks")
    cards = "".join(
        f'<article class="card"><p class="kicker">{escape(name)}</p><p>{escape(blurb)}</p>'
        f'<a class="btn" rel="sponsored nofollow noopener" target="_blank" data-q="{escape(q)}" href="{escape(affiliate_url(lang, q, "ssd"))}">{escape(t["buy_h"])}</a></article>'
        for name, blurb, q in picks
    )
    buy_js = ""
    if lang == "en" and not AFFILIATE_TAGS[STORE[lang]].startswith("YOURTAG"):
        cfg = json.dumps({"tags": {d: tag_for(d, "ssd") for d in ("amazon.com", "amazon.co.uk", "amazon.ca", "amazon.de")}})
        buy_js = "<script>window.__CFG=" + cfg + ";" + STORE_JS + "</script>"
    body = f"""
<span class="pill">2TB</span>
<h1>{escape(t["ssd_h1"])}</h1>
<p class="sub">{escape(S(lang, "lead"))}</p>
<h2>{escape(S(lang, "cmp_h"))}</h2>
<table>
<thead><tr><th>{escape(cols[0])}</th><th>{escape(cols[1])}</th><th>{escape(cols[2])}</th></tr></thead>
<tbody>{rows}</tbody>
</table>
<h2>{escape(S(lang, "heat_h"))}</h2>
<p>{escape(S(lang, "heat_p"))}</p>
<h2>{escape(S(lang, "picks_h"))}</h2>
<div class="cards">{cards}</div>
<p class="small">{escape(t["ssd_note"])}</p>
<p class="small">{escape(t["disclosure"])}</p>
<h2>{escape(t["ssd_req_h"])}</h2>
<ul class="specs">{li("ssd_req")}</ul>
<h2>{escape(t["ssd_avoid_h"])}</h2>
<ul class="specs">{li("ssd_avoid")}</ul>
<div class="btns"><a class="btn" href="{path_for(lang, "size")}">{escape(t["nav_size"])}</a>
<a class="btn ghost" href="{path_for(lang, "ext")}">{escape(t["ext_btn"])}</a></div>
{sources_block(lang, ["sony_m2", "tomshardware", "rockstar_preload"])}
"""
    return layout(lang, "ssd", t["ssd_title"], t["ssd_desc"], body, buy_js)


def home_page(lang):
    if LAUNCHED:
        return hub_page(lang)
    t = T[lang]
    status = t["official"] if UNLOCK_UTC else t["note"]
    cd = "".join(f'<div><b id="cd{i}">--</b><span>{escape(label)}</span></div>' for i, label in enumerate(t["cd"]))
    rows = "".join(
        f'<tr><td>{escape(name)}</td><td data-tz="{tz}">{escape(t["assumed_cell"])}</td></tr>'
        for name, tz in zip(t["cities"], CITY_TZ)
    )
    body = f"""
<h1 id="h1">{escape(t["h1"])}</h1>
<p class="sub" id="sub">{escape(t["sub"])}</p>
<div class="note">{escape(status)}</div>
<div class="cd" id="cd" hidden>{cd}</div>
<div class="btns">
<a class="btn" href="{path_for(lang, "size")}">{escape(t["nav_size"])}</a>
<a class="btn" href="{path_for(lang, "help")}">{escape(t["nav_help"])}</a>
<a class="btn" href="{path_for(lang, "hw")}">{escape(t["nav_hw"])}</a>
</div>
<p class="small" id="mytz" hidden>{escape(t["local"])}: <b id="mine">{escape(t["assumed_cell"])}</b> &middot; {escape(t["tzlabel"])}: <span id="tz">-</span></p>
<table>
<thead><tr><th>{escape(t["col_city"])}</th><th>{escape(t["col_time"])}</th></tr></thead>
<tbody>{rows}</tbody>
</table>
{sources_block(lang, ["playstation_blog"])}
"""
    cfg = json.dumps({
        "unlock_utc": UNLOCK_UTC,
        "target_local": TARGET_LOCAL,
        "locale": lang,
        "released": t["released"],
        "released_sub": t["released_sub"],
    })
    script = "<script>window.__CFG=" + cfg + ";" + COUNTDOWN_JS + "</script>"
    return layout(lang, "home", t["title"], t["desc"], body, script)


def hw_page(lang):
    t = T[lang]
    specs = "".join(f"<li>{escape(s)}</li>" for s in t["specs"])
    btns = "".join(
        f'<a class="btn" rel="sponsored nofollow noopener" target="_blank" data-q="{escape(q)}" href="{escape(affiliate_url(lang, q))}">{escape(label)}</a>'
        for label, q in zip(t["buy"], t["queries"])
    )
    tag = AFFILIATE_TAGS[STORE[lang]]
    if tag.startswith("YOURTAG"):
        buy_block = ""  # no working affiliate tag for this store yet: hide links
    else:
        buy_block = (
            f'<h2>{escape(t["buy_h"])}</h2>'
            f'<div class="btns">{btns}</div>'
            f'<p class="small">{escape(t["disclosure"])}</p>'
        )
    body = f"""
<h1>{escape(t["hw_h1"])}</h1>
<p class="sub">{escape(t["hw_intro"])}</p>
<h2>{escape(t["specs_h"])}</h2>
<ul class="specs">{specs}</ul>
<p>{escape(t["xbox"])}</p>
<div class="btns"><a class="btn" href="{path_for(lang, "ssd")}">{escape(t["ssd_btn"])}</a> <a class="btn" href="{path_for(lang, "ext")}">{escape(t["ext_btn"])}</a></div>
{buy_block}
{sources_block(lang, ["sony_usb", "sony_m2"])}
"""
    script = ""
    if lang == "en" and buy_block:
        cfg = json.dumps({"tags": {d: AFFILIATE_TAGS[d] for d in ("amazon.com", "amazon.co.uk", "amazon.ca", "amazon.de")}})
        script = "<script>window.__CFG=" + cfg + ";" + STORE_JS + "</script>"
    return layout(lang, "hw", t["hw_title"], t["hw_desc"], body, script)


STORE_JS = """
(function(){
var C=window.__CFG,tz="";
try{tz=Intl.DateTimeFormat().resolvedOptions().timeZone||"";}catch(e){}
var d="amazon.com";
if(/^Europe\\/(London|Belfast|Jersey|Guernsey|Isle_of_Man)$/.test(tz)){d="amazon.co.uk";}
else if(/^America\\/(Toronto|Vancouver|Edmonton|Winnipeg|Halifax|St_Johns|Regina|Montreal|Moncton|Glace_Bay|Iqaluit|Whitehorse|Yellowknife|Swift_Current|Goose_Bay|Dawson|Dawson_Creek|Fort_Nelson|Cambridge_Bay|Inuvik|Rankin_Inlet|Resolute|Atikokan|Blanc-Sablon)$/.test(tz)){d="amazon.ca";}
else if(/^(Europe\\/(Berlin|Busingen|Paris|Madrid|Rome|Amsterdam|Brussels|Luxembourg|Vienna|Warsaw|Prague|Bratislava|Budapest|Ljubljana|Zagreb|Lisbon|Dublin|Athens|Nicosia|Sofia|Bucharest|Helsinki|Stockholm|Copenhagen|Tallinn|Riga|Vilnius|Malta)|Atlantic\\/(Canary|Madeira|Azores))$/.test(tz)){d="amazon.de";}
var links=document.querySelectorAll("a[data-q]");
for(var i=0;i<links.length;i++){
  var q=links[i].getAttribute("data-q");
  links[i].setAttribute("href","https://www."+d+"/s?k="+encodeURIComponent(q).replace(/%20/g,"+")+"&tag="+C.tags[d]);
}
})();
"""

COUNTDOWN_JS = """
(function(){
var C=window.__CFG;
var target=C.unlock_utc?Date.parse(C.unlock_utc):new Date(C.target_local).getTime();
function p(n){return n<10?"0"+n:""+n;}
function $(id){return document.getElementById(id);}
try{$("tz").textContent=Intl.DateTimeFormat().resolvedOptions().timeZone;$("mytz").hidden=false;}catch(e){}
function fmt(tz){
  try{
    var o={dateStyle:"medium",timeStyle:"short"};
    if(tz){o.timeZone=tz;}
    return new Intl.DateTimeFormat(C.locale,o).format(new Date(target));
  }catch(e){return "";}
}
if(C.unlock_utc){
  var cells=document.querySelectorAll("td[data-tz]");
  for(var i=0;i<cells.length;i++){var s=fmt(cells[i].getAttribute("data-tz"));if(s){cells[i].textContent=s;}}
  var m=fmt();if(m){$("mine").textContent=m;}
}
function tick(){
  var d=target-Date.now();
  if(d<=0){$("h1").textContent=C.released;$("sub").textContent=C.released_sub;$("cd").hidden=true;return;}
  $("cd").hidden=false;
  var s=Math.floor(d/1000);
  var days=Math.floor(s/86400);s-=days*86400;
  var h=Math.floor(s/3600);s-=h*3600;
  var mi=Math.floor(s/60);s-=mi*60;
  $("cd0").textContent=days;$("cd1").textContent=p(h);$("cd2").textContent=p(mi);$("cd3").textContent=p(s);
  setTimeout(tick,1000);
}
tick();
})();
"""


def write(path, content):
    full = os.path.join("dist", path.lstrip("/"))
    if full.endswith("/"):
        full += "index.html"
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)


def sitemap():
    urls = []
    for page in PAGES:
        for lang in LANG_ORDER:
            alts = "".join(
                f'<xhtml:link rel="alternate" hreflang="{l}" href="{SITE_URL}{path_for(l, page)}"/>'
                for l in LANG_ORDER
            )
            urls.append(f"<url><loc>{SITE_URL}{path_for(lang, page)}</loc>{alts}</url>")
    urls.append(f"<url><loc>{SITE_URL}/creator-kit/</loc></url>")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'
        + "".join(urls) + "</urlset>"
    )



def releases_page(lang):
    """Multi-game catalog / release calendar page. Foundation for multi-game support."""
    t = T[lang]
    rows = []
    for g in GAMES:
        status = g.get("status", "upcoming")
        status_label = {
            "launched": t.get("status_launched", "Launched"),
            "upcoming": t.get("status_upcoming", "Upcoming"),
            "early_access": t.get("status_ea", "Early Access"),
        }.get(status, status)
        date_str = fmt_date(lang, g["release_date"]) if g.get("release_date") else "—"
        platforms = ", ".join(g.get("platforms", []))
        size = g.get("storage_gb")
        size_str = f"{size} GB" if size else "—"
        # Link to deep pages only for the featured game for now (others can be expanded later)
        if g["slug"] == GAME["slug"]:
            links = (
                f'<a href="{path_for(lang, "size", g["slug"])}">{escape(t.get("nav_size", "Storage"))}</a> · '
                f'<a href="{path_for(lang, "help", g["slug"])}">{escape(t.get("nav_help", "Download help"))}</a>'
            )
        else:
            links = f'<span class="muted">{escape(t.get("more_soon", "More pages soon"))}</span>'
        rows.append(
            f'<tr>'
            f'<td><strong>{escape(g["name"])}</strong><br><span class="small">{escape(platforms)}</span></td>'
            f'<td>{escape(date_str)}</td>'
            f'<td>{escape(status_label)}</td>'
            f'<td>{escape(size_str)}</td>'
            f'<td>{links}</td>'
            f'</tr>'
        )
    table = (
        '<table class="releases">'
        f'<thead><tr>'
        f'<th>{escape(t.get("col_game", "Game"))}</th>'
        f'<th>{escape(t.get("col_date", "Release"))}</th>'
        f'<th>{escape(t.get("col_status", "Status"))}</th>'
        f'<th>{escape(t.get("col_size", "Storage"))}</th>'
        f'<th>{escape(t.get("col_tools", "Tools"))}</th>'
        f'</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table>'
    )
    body = f"""
<h1>{escape(t.get("releases_h1", "Game releases & prep tools"))}</h1>
<p class="sub">{escape(t.get("releases_sub", "Upcoming and recent titles with storage sizes, unlock info and preparation tools. Every claim is sourced."))}</p>
{table}
<p class="small">{escape(t.get("releases_note", "Deep pages (storage calculator, download help, SSD guide) are currently available for the featured title. More games will get the same treatment as data is verified."))}</p>
"""
    title = t.get("releases_title", "Game releases calendar & storage tools")
    desc = t.get("releases_desc", "Track upcoming game releases, storage requirements and launch preparation tools across platforms.")
    return layout(lang, "releases", title, desc, body)


def main():
    shutil.rmtree("dist", ignore_errors=True)
    for lang in LANG_ORDER:
        write(path_for(lang, "home"), home_page(lang))
        write(path_for(lang, "releases"), releases_page(lang))
        write(path_for(lang, "hw"), hw_page(lang))
        write(path_for(lang, "size"), size_page(lang))
        write(path_for(lang, "help"), help_page(lang))
        write(path_for(lang, "ext"), ext_page(lang))
        write(path_for(lang, "ssd"), ssd_page(lang))
        write(path_for(lang, "guides"), guides_page(lang))
        write(path_for(lang, "gear"), gear_page(lang))
        write(path_for(lang, "g-money"), guide_landing(lang, "g-money", "money", "size", "open_calc", ["rockstar_preload"]))
        write(path_for(lang, "g-miss"), guide_landing(lang, "g-miss", "miss", "guides", "cta_read", ["rockstar_platforms"]))
        write(path_for(lang, "g-perf"), guide_landing(lang, "g-perf", "perf", "help", "open_help", ["rockstar_preload", "androidcentral"], ["cable", "router"]))
        write(path_for(lang, "g-pc"), guide_landing(lang, "g-pc", "pc", "releases", "cta_cal", ["rockstar_platforms"]))
        write(path_for(lang, "g-next"), guide_landing(lang, "g-next", "next", "releases", "cta_cal", ["ananta_psblog", "ananta_date"]))
    write(path_for("en", "kit"), kit_page())
    write(path_for("en", "music"), music_page())
    write(path_for("en", "license"), license_page())
    write("/sitemap.xml", sitemap())
    write("/robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    if os.path.isdir("static"):
        shutil.copytree("static", "dist", dirs_exist_ok=True)
    if GOOGLE_VERIFICATION_FILE:
        write("/" + GOOGLE_VERIFICATION_FILE, "google-site-verification: " + GOOGLE_VERIFICATION_FILE)
    pages = len(LANG_ORDER) * len(PAGES) + 3
    print(f"Built {pages} pages in ./dist")
    if "example.com" in SITE_URL:
        print("WARNING: SITE_URL is still example.com - set your domain before deploying.")
    if any(v.startswith("YOURTAG") for v in AFFILIATE_TAGS.values()):
        print("NOTE: stores with placeholder tags (YOURTAG-*) show no buy links until you set a real tag.")




# --- Multi-game / releases page strings (minimal, expand with full translations later) ---
for _lang in LANG_ORDER:
    T.setdefault(_lang, {})
    T[_lang].setdefault("nav_releases", {
        "en": "Releases", "de": "Releases", "fr": "Sorties", "es": "Lanzamientos",
        "it": "Uscite", "pl": "Premiera", "nl": "Releases", "ar": "الإصدارات"
    }.get(_lang, "Releases"))
    T[_lang].setdefault("releases_h1", {
        "en": "Game releases & prep tools", "de": "Spielveröffentlichungen & Vorbereitung",
        "fr": "Sorties de jeux & outils de préparation", "es": "Lanzamientos y herramientas de preparación",
        "it": "Uscite e strumenti di preparazione", "pl": "Premiera gier i narzędzia",
        "nl": "Game releases & voorbereiding", "ar": "إصدارات الألعاب وأدوات التحضير"
    }.get(_lang, "Game releases & prep tools"))
    T[_lang].setdefault("releases_sub", {
        "en": "Upcoming and recent titles with storage sizes, unlock info and preparation tools. Every claim is sourced.",
        "de": "Kommende und aktuelle Titel mit Speichergrößen, Freischaltzeiten und Vorbereitungswerkzeugen. Jede Angabe ist belegt.",
        "fr": "Titres à venir et récents avec tailles de stockage, horaires de déblocage et outils de préparation. Chaque affirmation est sourcée.",
        "es": "Títulos próximos y recientes con tamaños de almacenamiento, horarios de desbloqueo y herramientas. Cada dato tiene fuente.",
        "it": "Titoli in uscita e recenti con dimensioni di storage, orari di sblocco e strumenti. Ogni affermazione è documentata.",
        "pl": "Nadchodzące i niedawne tytuły z rozmiarami, czasem odblokowania i narzędziami. Każda informacja ma źródło.",
        "nl": "Aankomende en recente titels met opslaggroottes, unlock-tijden en voorbereidingstools. Elke claim is bronvermeld.",
        "ar": "عناوين قادمة وحديثة مع أحجام التخزين وأوقات الفتح وأدوات التحضير. كل معلومة موثقة."
    }.get(_lang, "Upcoming and recent titles with storage sizes, unlock info and preparation tools. Every claim is sourced."))
    T[_lang].setdefault("releases_title", "Game releases calendar & storage tools")
    T[_lang].setdefault("releases_desc", "Track upcoming game releases, storage requirements and launch preparation tools across platforms.")
    T[_lang].setdefault("col_game", {"en": "Game", "de": "Spiel", "fr": "Jeu", "es": "Juego", "it": "Gioco", "pl": "Gra", "nl": "Game", "ar": "اللعبة"}.get(_lang, "Game"))
    T[_lang].setdefault("col_date", {"en": "Release", "de": "Release", "fr": "Sortie", "es": "Fecha", "it": "Data", "pl": "Data", "nl": "Release", "ar": "الإصدار"}.get(_lang, "Release"))
    T[_lang].setdefault("col_status", {"en": "Status", "de": "Status", "fr": "Statut", "es": "Estado", "it": "Stato", "pl": "Status", "nl": "Status", "ar": "الحالة"}.get(_lang, "Status"))
    T[_lang].setdefault("col_size", {"en": "Storage", "de": "Speicher", "fr": "Stockage", "es": "Almacenamiento", "it": "Spazio", "pl": "Pojemność", "nl": "Opslag", "ar": "التخزين"}.get(_lang, "Storage"))
    T[_lang].setdefault("col_tools", {"en": "Tools", "de": "Tools", "fr": "Outils", "es": "Herramientas", "it": "Strumenti", "pl": "Narzędzia", "nl": "Tools", "ar": "أدوات"}.get(_lang, "Tools"))
    T[_lang].setdefault("status_launched", {"en": "Launched", "de": "Erschienen", "fr": "Sorti", "es": "Lanzado", "it": "Uscito", "pl": "Wydana", "nl": "Uitgebracht", "ar": "تم الإصدار"}.get(_lang, "Launched"))
    T[_lang].setdefault("status_upcoming", {"en": "Upcoming", "de": "Demnächst", "fr": "À venir", "es": "Próximamente", "it": "In arrivo", "pl": "Nadchodząca", "nl": "Binnenkort", "ar": "قادم"}.get(_lang, "Upcoming"))
    T[_lang].setdefault("more_soon", {"en": "More pages soon", "de": "Weitere Seiten bald", "fr": "Plus de pages bientôt", "es": "Más páginas pronto", "it": "Altre pagine a breve", "pl": "Więcej stron wkrótce", "nl": "Meer pagina's binnenkort", "ar": "المزيد قريباً"}.get(_lang, "More pages soon"))
    T[_lang].setdefault("releases_note", {
        "en": "Deep pages (storage calculator, download help, SSD guide) are currently available for the featured title. More games will get the same treatment as data is verified.",
        "de": "Ausführliche Seiten (Speicherrechner, Download-Hilfe, SSD-Guide) gibt es derzeit für den hervorgehobenen Titel. Weitere Spiele folgen, sobald die Daten geprüft sind.",
        "fr": "Les pages détaillées (calculateur de stockage, aide au téléchargement, guide SSD) sont disponibles pour le titre mis en avant. D'autres jeux suivront une fois les données vérifiées.",
        "es": "Las páginas detalladas (calculadora de almacenamiento, ayuda de descarga, guía SSD) están disponibles para el título destacado. Más juegos se añadirán cuando se verifiquen los datos.",
        "it": "Le pagine approfondite (calcolatore di spazio, aiuto download, guida SSD) sono disponibili per il titolo in evidenza. Altri giochi arriveranno man mano che i dati vengono verificati.",
        "pl": "Szczegółowe strony (kalkulator pamięci, pomoc przy pobieraniu, przewodnik SSD) są dostępne dla wyróżnionego tytułu. Kolejne gry pojawią się po weryfikacji danych.",
        "nl": "Uitgebreide pagina's (opslagcalculator, downloadhulp, SSD-gids) zijn beschikbaar voor de uitgelichte titel. Meer games volgen zodra de data is geverifieerd.",
        "ar": "الصفحات التفصيلية (حاسبة التخزين، مساعدة التحميل، دليل SSD) متاحة حالياً للعنوان المميز. ستُضاف ألعاب أخرى بعد التحقق من البيانات."
    }.get(_lang, "Deep pages are currently available for the featured title. More games will get the same treatment as data is verified."))

if __name__ == "__main__":
    main()
