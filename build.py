"""Generate the static catalogue and individual residence pages."""
import json
from base64 import b64encode
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'dist'
ARCHIVE = ROOT / 'archiwum'
REGIONAL_REPORTS = {
    'lubuskie': ROOT / 'lubuskie.json',
    'ziemie-ksiestwa': ROOT / 'ziemie-ksiestwa.json',
}
TITLE = 'Szlak Rezydencji Wielkopolskich'
AUTHOR = 'dr Paweł Cieliczko'
RECORDS = json.loads((ROOT / 'rezydencje.json').read_text(encoding='utf-8'))
POLISH_ALPHABET = 'aąbcćdeęfghijklłmnńoópqrsśtuvwxyzźż'


def name_order(record):
    return tuple(POLISH_ALPHABET.index(letter) if letter in POLISH_ALPHABET else -1
                 for letter in record['place'].lower())


RECORDS.sort(key=name_order)
BY_SLUG = {record['slug']: record for record in RECORDS}
ICONS = {
    'building': '<path d="M3 9 12 4l9 5M4 10h16M6 11v7m4-7v7m4-7v7m4-7v7M4 19h16M3 21h18"/>',
    'location': '<path d="M19 10c0 5-7 11-7 11S5 15 5 10a7 7 0 1 1 14 0Z"/><circle cx="12" cy="10" r="2.3"/>',
    'time': '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    'locality': '<path d="m2 12 5-4 5 4m-9-.5V20h8v-8.5M11 8l5.5-5 5.5 5m-10-.5V20h9V7.5M6 20v-4h2v4m7 0v-5h3v5"/>',
    'owners': '<circle cx="9" cy="8" r="3"/><path d="M3 19v-2a6 6 0 0 1 12 0v2m1-14a3 3 0 0 1 0 6m5 8v-2a5 5 0 0 0-3-4.5"/>',
    'park': '<path d="M12 21v-6m0 2c-4 0-7-2.7-7-6.2C5 7.7 8.3 5.1 12 2c3.7 3.1 7 5.7 7 8.8 0 3.5-3 6.2-7 6.2Zm0-3-3-3m3 1 3-3M5 21h14"/>',
    'legend': '<path d="M4 5h16v11H9l-5 4V5Zm4 4h8m-8 3h6"/>',
    'visit': '<path d="M5 21h14M7 21V5l10-2v18M13.5 12h.2M3 21h2m14 0h2"/>',
    'book': '<path d="M12 6c-3-2-6-2-9-1v13c3-1 6-1 9 1 3-2 6-2 9-1V5c-3-1-6-1-9 1Zm0 0v13"/>',
    'search': '<circle cx="10.5" cy="10.5" r="5.8"/><path d="m15 15 5 5"/>',
    'image': '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8" cy="9" r="1.5"/><path d="m4 17 4-4 3 3 4-5 5 6"/>',
}


def icon(name):
    return f'<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'


def text(value):
    return escape(str(value), quote=True)


def place_label(record):
    detail = record.get('placeDetail')
    return f"{record['place']} ({detail})" if detail else record['place']


def place_heading(record):
    place = text(record['place'])
    detail = record.get('placeDetail')
    if detail:
        return f'{place}<span class="place-qualifier"> ({text(detail)})</span>'
    return place


def paragraphs(values):
    return ''.join(f'<p>{text(value)}</p>' for value in values)


def illustration_subject(record):
    subjects = {
        'iwno': 'Pałac w Iwnie',
        'miloslaw': 'Dawna Altana i oficyna',
    }
    return record.get('visual', {}).get('subject') or subjects.get(record['slug'], record['name'])


def illustration_label(record):
    subject = illustration_subject(record)
    return f"{record['place']}, {subject[0].lower()}{subject[1:]}"


def pastel_path(record, *, contemporary=False):
    directory = 'dawna-swietnosc/' if record.get('periodPastel') and not contemporary else ''
    return f'assets/{directory}{record["slug"]}.webp'


def art(record, base, *, hero=False, contemporary=False):
    medium = record.get('visual', {}).get('assetKind', 'pastel')
    if medium == 'unillustrated':
        return f'<div class="estate-unillustrated">{icon("book")}<span>Widok w trakcie kwerendy</span></div>'
    quality = 'fetchpriority="high"' if hero else 'loading="lazy" decoding="async"'
    tone = ' class="pastel-original-series"' if record['id'] <= 86 else ''
    suffix = {'pastel': ' na pastelowej ilustracji', 'map': ' na mapie', 'photo': ' na fotografii'}.get(medium, '')
    alt = illustration_label(record) + suffix
    if contemporary:
        alt += ' według późniejszej dokumentacji fotograficznej'
    return f'<img src="{base}{text(pastel_path(record, contemporary=contemporary))}" alt="{text(alt)}"{tone} {quality}>'


def shell(title, description, body, base='', page_class=''):
    regional_nav = f'<a href="{base}lubuskie/">Lubuskie</a>' if REGIONAL_REPORTS['lubuskie'].is_file() else ''
    header = f"""<a class="skip" href="#tresc">Przejdź do treści</a>
    <header class="masthead">
      <div class="wrap mast-inner">
        <a class="wordmark" href="{base}./">
          <span class="mark">{icon('building')}</span><span>Szlak Rezydencji<br>Wielkopolskich</span>
        </a>
        <nav class="site-nav" aria-label="Nawigacja główna">
          <a href="{base}#rezydencje">Rezydencje</a>{regional_nav}<a href="{base}#o-kartotece">O Szlaku</a>
        </nav>
      </div>
    </header>"""
    footer = f"""<footer class="footer"><div class="wrap footer-inner">
      <a class="wordmark" href="{base}./"><span class="mark">{icon('building')}</span><span>Szlak Rezydencji<br>Wielkopolskich</span></a>
      <p>Opowieści o dworach, pałacach i zamkach Wielkopolski</p>
      <a href="{base}#rezydencje">Wszystkie rezydencje</a>
    </div></footer>"""
    return f"""<!doctype html>
<html lang="pl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{text(description)}">
  <meta name="theme-color" content="#f5f1e7">
  <title>{text(title)}</title>
  <link rel="icon" href="{base}assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{base}assets/site.css">
  <script defer src="{base}assets/site.js"></script>
</head>
<body class="{page_class}">
{header}
{body}
{footer}
</body>
</html>
"""


def district(record):
    name = record['district']
    return f'Powiat grodzki {name}' if name[:1].isupper() else f'Powiat {name}'


def location_lines(record):
    full_district = district(record)
    district_label = text(full_district)
    if record['district'] == 'czarnkowsko-trzcianecki':
        district_label = (
            f'<span class="sr-only">{district_label}</span>'
            f'<span aria-hidden="true" title="{district_label}">Powiat czarnk.-trzcianecki</span>'
        )
    return f"""<p class="card-location">
          <span class="card-district">{district_label}</span>
          <span class="card-municipality">Gmina {text(record['gmina'])}</span>
        </p>"""


def catalogue_card(record):
    slug = text(record['slug'])
    card_type = text(record['type'])
    place = place_label(record)
    county = district(record)
    municipality = record['gmina']
    search = text(' '.join([place, record['name'], county, f'Gmina {municipality}', record['location'], record['summary'], record['tagline'], record.get('wojewodztwo', '')]))
    return f"""<article class="estate-card" data-type="{card_type}" data-letter="{text(record['place'][0])}" data-search="{search}"
    data-place="{text(place)}" data-municipality="{text(municipality)}" data-district="{text(county)}">
    <a class="estate-link" href="obiekty/{slug}/">
      <div class="estate-image">{art(record, '')}</div>
      <div class="estate-copy">
        {location_lines(record)}
        <h3>{place_heading(record)}</h3>
        <p>{text(record['summary'])}</p>
        <span class="card-action">Otwórz kartę <span aria-hidden="true">+</span></span>
      </div>
    </a>
  </article>"""


def catalogue():
    cards = ''.join(catalogue_card(record) for record in RECORDS)
    hero = BY_SLUG['owinska']
    alphabet = dict.fromkeys(record['place'][0] for record in RECORDS)
    letter_buttons = ''.join(
        f'<button type="button" data-initial="{text(letter)}" aria-pressed="false" aria-label="Miejscowości na literę {text(letter)}">{text(letter)}</button>'
        for letter in alphabet
    )
    count = len(RECORDS)
    if count == 1:
        count_label = '1 rezydencja'
    else:
        plural = 'rezydencje' if 2 <= count % 10 <= 4 and not 12 <= count % 100 <= 14 else 'rezydencji'
        count_label = f'{count} {plural}'
    return shell(TITLE, 'Dwory, pałace i zamki historycznej Wielkopolski w opowieściach Pawła Cieliczki, pastelach i widokach archiwalnych.', f"""
<main id="tresc">
  <section class="wrap hero" aria-labelledby="tytul">
    <div class="hero-copy">
      <h1 id="tytul">Szlak Rezydencji<br><em>Wielkopolskich</em></h1>
      <p>Zapraszam do wielkopolskich dworów, pałaców i zamków. Będziemy oglądać je z dawnych podjazdów, zaglądać do wnętrz i odczytywać ślady ludzi, którzy tu mieszkali.</p>
      <p class="byline">{AUTHOR}</p>
      <a class="button primary" href="#rezydencje">Przeglądaj rezydencje</a>
    </div>
    <figure class="hero-figure">
      <a href="obiekty/owinska/">{art(hero, '', hero=True)}</a>
      <figcaption>{icon('image')} <a href="obiekty/owinska/">{text(illustration_label(hero))}</a><span>Pastel na podstawie widoku archiwalnego</span></figcaption>
    </figure>
  </section>
  <section class="catalogue" id="rezydencje" aria-labelledby="lista">
    <div class="wrap">
      <div class="catalogue-title">
        <h2 id="lista">Rezydencje</h2>
        <form class="search" role="search" novalidate>
          {icon('search')} <label class="sr-only" for="query">Szukaj rezydencji</label>
          <input type="search" id="query" placeholder="Miejscowość, gmina lub powiat" autocomplete="off">
          <label class="sr-only" for="search-field">Szukaj według</label>
          <span class="search-field">
            <select id="search-field">
              <option value="search">Wszystkie pola</option>
              <option value="place">Miejscowość</option>
              <option value="municipality">Gmina</option>
              <option value="district">Powiat</option>
            </select>
          </span>
        </form>
      </div>
      <div class="catalogue-controls">
        <div class="filters" role="group" aria-label="Rodzaj rezydencji">
          <button type="button" aria-pressed="true" data-filter="all">Wszystkie</button>
          <button type="button" aria-pressed="false" data-filter="Pałac">Pałace</button>
          <button type="button" aria-pressed="false" data-filter="Dwór">Dwory</button>
          <button type="button" aria-pressed="false" data-filter="Zamek">Zamki</button>
        </div>
        <p class="result-count" id="result-count" aria-live="polite">{count_label}</p>
      </div>
      <div class="alphabet" role="group" aria-label="Alfabetycznie według miejscowości">
        <button type="button" aria-pressed="true" data-initial="all">A–Z</button>{letter_buttons}
      </div>
      <div class="estate-grid">{cards}</div>
      <p class="empty" id="no-results" hidden>Brak rezydencji pasujących do wyszukiwania. Zmień wpis, rodzaj obiektu lub literę.</p>
    </div>
  </section>
  <section class="wrap about" id="o-kartotece">
    <div class="about-label">{icon('book')} <h2>O Szlaku</h2></div>
    <div>
      <p>Punktem wyjścia są dawne fotografie i ryciny z książki Jana Skuratowicza <em>Dwory i pałace w Wielkim Księstwie Poznańskim</em> (wyd. 2, Międzychód 1992). Podążam tu za geografią historycznego Wielkiego Księstwa, która prowadzi również na Kujawy i Krajnę.</p>
      <p>Kolejne rezydencje wybieram z <a href="https://dipp.info.pl/baza-dipp/wielkopolskie">wielkopolskiego wykazu „Dwory i Pałace Polski”</a>. Dzieje tych miejsc odczytuję także z kart zabytków, opracowań regionalnych, dawnych słowników i cyfrowych zbiorów bibliotek.</p>
      <p>Chcę pokazać te domy w ich najlepszych latach. Pomagają w tym dawne fotografie, ryciny i dokumentacja architektury. Podpis pod ilustracją pozwala rozpoznać, skąd znamy wygląd domu i gdzie zaczyna się interpretacja malarska. Na części kart można też obejrzeć pastel według późniejszej fotografii.</p>
      <p>Interesuje mnie także to, co było poza kadrem. W każdej opowieści przedstawiam dzieje miejscowości i ludzi związanych z rezydencją. Na końcu podaję literaturę, źródła i materiały, po które można sięgnąć, by pójść dalej.</p>
      {regional_links()}
    </div>
  </section>
</main>""", page_class='index-page')


def source_link(link):
    label, url = link
    return f'<a href="{text(url)}" target="_blank" rel="noopener noreferrer">{text(label)}<span class="sr-only"> (otwiera się w nowej karcie)</span></a>'


def regional_links(current=None):
    labels = {
        'lubuskie': 'Lubuskie na Szlaku',
        'ziemie-ksiestwa': 'Kujawy, Pałuki i pogranicze Prosny',
    }
    return ''.join(f'<p><a href="{("../" if current else "")}{slug}/">{label}</a></p>'
                   for slug, label in labels.items() if slug != current and REGIONAL_REPORTS[slug].is_file())


def regional_overview(report, slug):
    outline = []
    for county in report['powiaty']:
        listed = []
        for item in county['rezydencje']:
            slug = item.get('slug')
            name = text(item['nazwa'])
            if slug in BY_SLUG:
                name = f'<a href="../obiekty/{text(slug)}/">{name}</a>'
            evidence = source_link(('Źródło', item['url']))
            listed.append(
                f'<tr data-card="{str(slug in BY_SLUG).lower()}"><th scope="row">{name}</th><td>{text(item["gmina"])}</td>'
                f'<td>{text(item["rodzaj"])}</td><td>{text(item["stan"])}</td><td>{evidence}</td></tr>'
            )
        table = (
            '<div class="table-scroll"><table class="inventory-table"><thead><tr><th scope="col">Rezydencja</th>'
            '<th scope="col">Gmina</th><th scope="col">Rodzaj</th><th scope="col">Stan</th>'
            '<th scope="col">Źródło</th></tr></thead><tbody>'
            + ''.join(listed) + '</tbody></table></div>'
        ) if listed else ''
        outline.append(
            f'<section class="reading-section" id="{text(county["slug"])}"><h2>{text(county["nazwa"])}</h2>'
            + paragraphs(county['uwagi']) + table + '</section>'
        )
    methods = ''.join(f'<li>{source_link(link)}</li>' for link in report['zrodla'])
    choices = ''.join(f'<li><a href="#{text(item["slug"])}">{text(item["nazwa"])}</a></li>' for item in report['powiaty'])
    title = report.get('tytul', 'Lubuskie na Szlaku')
    description = report.get('opis', 'Rezydencje w lubuskiej części Wielkiego Księstwa Poznańskiego z lat 40. XIX wieku.')
    tab_label = report.get('skrot', 'Lubuskie')
    article = f"""
<main id="tresc" class="wrap regional-index">
  <nav class="breadcrumb" aria-label="Ścieżka nawigacji"><a href="../#rezydencje">Rezydencje</a><span aria-hidden="true">/</span><span aria-current="page">{text(tab_label)}</span></nav>
  <header class="regional-heading"><h1>{text(title)}</h1>{paragraphs(report['wstep'])}</header>
  <form class="search regional-search" id="regional-search" role="search">
    {icon('search')}<label class="sr-only" for="regional-query">Szukaj w zestawieniu</label>
    <input id="regional-query" type="search" placeholder="Miejscowość, gmina lub powiat" autocomplete="off">
    <label class="sr-only" for="regional-filter">Dostępność karty</label>
    <span class="search-field"><select id="regional-filter">
      <option value="all">Wszystkie pozycje</option><option value="true">Z kartą</option><option value="false">Karta w opracowaniu</option>
    </select></span>
  </form>
  <p class="result-count regional-count" id="regional-count" aria-live="polite"></p>
  <nav class="regional-navigation" aria-label="Powiaty w zestawieniu"><ul>{choices}</ul></nav>
  {''.join(outline)}
  <section class="reading-section sources"><h2>Źródła granic i wykazu</h2><ul>{methods}</ul>{regional_links(slug)}</section>
</main>"""
    return shell(title + ' | ' + TITLE, description, article, '../')


def section_references(links):
    if not links:
        return ''
    items = ''.join(f'<li>{source_link(link)}</li>' for link in links)
    return f'<details class="section-references"><summary>Źródła tej sekcji</summary><ul>{items}</ul></details>'


def detail_section(key, symbol, heading, words, links):
    return (f'<section class="reading-section" id="{key}">'
            f'<h2>{icon(symbol)}{text(heading)}</h2>{paragraphs(words)}'
            f'{section_references(links)}</section>')


def illustration_source(record, archive_path):
    visual = record.get('visual', {})
    historical = visual.get('historical', True)
    if historical:
        view_label = 'Widok archiwalny'
    else:
        view_label = 'Fotografia źródłowa'
    if visual.get('viewLabel'):
        view_label = visual['viewLabel']

    caption = visual.get('credit') or record['caption']
    link = visual.get('link')
    source = source_link(('Zobacz materiał źródłowy', link)) if link else (
        source_link(record['archiveLink']) if record.get('archiveLink') else '')
    if archive_path.is_file():
        archive_image = 'data:image/webp;base64,' + b64encode(archive_path.read_bytes()).decode('ascii')
        figure = (f'<figure id="archiwum" hidden><img src="{archive_image}" alt="{text(caption)}" '
                  f'loading="lazy"><figcaption>{text(caption)} {source}</figcaption></figure>')
    else:
        figure = (f'<figure id="archiwum" hidden><figcaption class="source-caption">'
                  f'<p>{text(caption)}</p>{source}</figcaption></figure>')
    return view_label, figure


def additional_pastel(record, base, extra, pane_id):
    asset = text(extra['asset'])
    subject = text(extra['subject'])
    credit = text(extra['credit'])
    tone = ' class="pastel-original-series"' if record['id'] <= 86 else ''
    source = source_link(('Zobacz materiał źródłowy', extra['link'])) if extra.get('link') else ''
    archive_path = ARCHIVE / f"{extra['asset']}.webp"
    archive = ''
    if archive_path.is_file():
        archive_image = 'data:image/webp;base64,' + b64encode(archive_path.read_bytes()).decode('ascii')
        archive = f'<p><img src="{archive_image}" alt="{credit}" loading="lazy" decoding="async"></p>'
    context = (f'<details class="pastel-context"><summary>Podstawa ilustracji</summary>'
               f'{archive}<p>{credit}</p>{source}</details>')
    button = (f'\n        <button type="button" aria-pressed="false" aria-controls="{pane_id}" '
              f'data-show="{pane_id}">{icon("image")} {text(extra["label"])}</button>')
    figure = (f'\n      <figure id="{pane_id}" hidden><img src="{base}assets/{asset}.webp" '
              f'alt="{subject} na pastelowej ilustracji"{tone} loading="lazy" decoding="async">'
              f'<figcaption>{subject}. {text(extra["caption"])} '
              f'<a href="{base}assets/{asset}.webp" download="{asset}.webp">Pobierz pastel</a>'
              f'{context}</figcaption></figure>')
    return button, figure


def pastel_gallery(record, base, view_label, source_figure):
    if record.get('visual', {}).get('assetKind') == 'unillustrated':
        return (f'<div class="detail-gallery"><figure id="pastel">{art(record, base, hero=True)}'
                f'<figcaption>{text(record["imageCaption"])}</figcaption></figure></div>')
    slug = text(record['slug'])
    label = text(illustration_label(record))
    period = record.get('periodPastel')
    visual = record.get('visual', {})
    earlier_caption = visual.get('pastelCaption', 'Pastel na podstawie widoku archiwalnego.')
    open_label = visual.get('pastelLabel') or ('Pastel — dawna świetność' if period or visual.get('note') else 'Pastel')
    download_text = 'Pobierz pastel'
    download_name = f'{slug}-pastel.webp'
    format_labels = {
        'map': ('Mapa', 'Zapisz mapę'),
        'photo': ('Fotografia', 'Zapisz fotografię'),
    }
    if visual.get('assetKind') in format_labels:
        open_label, download_text = format_labels[visual['assetKind']]
        open_label = text(visual.get('pastelLabel') or open_label)
        download_name = f'{slug}.webp'
    source_button = (
        f'<button type="button" aria-pressed="false" aria-controls="archiwum" data-show="archiwum">{icon("book")} {text(view_label)}</button>'
        if visual.get('assetKind') not in format_labels else ''
    )
    contemporary_button = ''
    contemporary_figure = ''
    period_details = ''
    caption = earlier_caption
    illustration = period or visual
    note = illustration.get('note')
    if visual.get('assetKind') in format_labels and visual.get('credit'):
        note = ' '.join(filter(None, (visual['credit'], note)))
    if note:
        links = illustration.get('links', [])
        period_details = (f'<details class="pastel-context"><summary>Podstawa ilustracji</summary>'
                          f'<p>{text(note)}</p>')
        if links:
            items = ''.join(f'<li>{source_link(link)}</li>' for link in links)
            period_details += f'<ul>{items}</ul>'
        period_details += '</details>'
    if period:
        caption = period['caption']
        contemporary_button = (f'\n        <button type="button" aria-pressed="false" aria-controls="wspolczesny" '
                               f'data-show="wspolczesny">{icon("image")} Pastel — widok współczesny</button>')
        contemporary_figure = (f'\n      <figure id="wspolczesny" hidden>{art(record, base, contemporary=True)}'
                               f'<figcaption>{label}. {text(earlier_caption)} '
                               f'<a href="{base}{text(pastel_path(record, contemporary=True))}" '
                               f'download="{slug}-pastel-wspolczesny.webp">Pobierz pastel</a></figcaption></figure>')
    alternatives = list(record.get('additionalPastels', []))
    if record.get('additionalPastel'):
        alternatives.insert(0, record['additionalPastel'])
    additional_buttons = []
    additional_figures = []
    for number, extra in enumerate(alternatives, 1):
        pane_id = 'dodatkowy-pastel' if number == 1 else f'dodatkowy-pastel-{number}'
        button, figure = additional_pastel(record, base, extra, pane_id)
        additional_buttons.append(button)
        additional_figures.append(figure)
    additional_button = ''.join(additional_buttons)
    additional_figure = ''.join(additional_figures)
    location_map = record.get('locationMap')
    map_button = ''
    map_figure = ''
    if location_map:
        map_asset = text(location_map['asset'])
        map_source = source_link(('Zobacz źródło mapy', location_map['link']))
        map_button = (f'\n        <button type="button" aria-pressed="false" aria-controls="mapa-polozenia" '
                      f'data-show="mapa-polozenia">{icon("location")} Mapa położenia</button>')
        map_figure = (f'\n      <figure id="mapa-polozenia" hidden><img src="{base}assets/{map_asset}.webp" '
                      f'alt="{text(place_label(record))}, mapa położenia rezydencji" loading="lazy" decoding="async">'
                      f'<figcaption>{text(location_map["caption"])} {text(location_map["credit"])} '
                      f'{map_source}</figcaption></figure>')
    return f"""    <div class="detail-gallery" data-gallery>
      <div class="views" role="group" aria-label="Widok rezydencji">
        <button type="button" aria-pressed="true" aria-controls="pastel" data-show="pastel">{icon('image')} {open_label}</button>{contemporary_button}{additional_button}
        {source_button}{map_button}
      </div>
      <figure id="pastel">{art(record, base, hero=True)}<figcaption>{label}. {text(caption)} <a href="{base}{text(pastel_path(record))}" download="{download_name}">{download_text}</a>{period_details}</figcaption></figure>{contemporary_figure}{additional_figure}{map_figure}
      {source_figure if source_button else ''}
    </div>"""


def details(record, index):
    base = '../../'
    archive_path = ARCHIVE / f'{record["slug"]}.webp'
    view_label, source_figure = illustration_source(record, archive_path)
    gallery = pastel_gallery(record, base, view_label, source_figure)
    history_title, park_title = {
        'Pałac': ('Historia pałacu', 'Park przypałacowy'),
        'Dwór': ('Historia dworu', 'Park dworski'),
        'Zamek': ('Historia zamku', 'Park i otoczenie zamku'),
    }[record['type']]
    sources = record['sources']
    legend = record['legend'] or ['W sprawdzonych źródłach nie znaleziono poświadczonej legendy o rezydencji ani o miejscowości.']
    sections = [
        ('polozenie', 'location', 'Położenie', [record['location']], sources.get('location', [])),
        ('miejscowosc', 'locality', 'Historia miejscowości', record['locality'], sources['locality']),
        ('historia', 'time', history_title, record['history'], sources['history']),
        ('wlasciciele', 'owners', 'Właściciele', record['owners'], sources['owners']),
        ('architektura', 'building', 'Architektura', record['architecture'], sources['architecture']),
        ('park', 'park', park_title, record['park'], sources['park']),
        ('wizyta', 'visit', 'Rezydencja dziś', [record['visit'], *record.get('visitDetails', [])], sources.get('visit', [])),
        ('legenda', 'legend', 'Legenda', legend, sources['legend']),
    ]
    nav_items = [(key, symbol, heading) for key, symbol, heading, _, _ in sections]
    nav_items.append(('zrodla', 'book', 'Źródła i kwerenda'))
    navigation = ''.join(f'<a href="#{key}">{icon(symbol)}{text(heading)}</a>' for key, symbol, heading in nav_items)
    reading = '\n      '.join(detail_section(*section) for section in sections)
    bib = ''.join(f'<li>{text(item)}</li>' for item in record['bibliography'])
    web_links = {url: label for label, url in record['web']}
    for links in sources.values():
        for label, url in links:
            web_links.setdefault(url, label)
    for illustration in (record.get('visual', {}), record.get('periodPastel', {})):
        for label, url in illustration.get('links', []):
            web_links.setdefault(url, label)
    if record.get('researchLink'):
        label, url = record['researchLink']
        web_links.setdefault(url, label)
    web = ''.join(f'<li>{source_link((label, url))}</li>' for url, label in web_links.items())
    research_paragraph = f'<p>{text(record["research"])}</p>' if record.get('research') else ''
    related = ''.join(f'<li><a href="../{text(other)}/">{text(place_label(BY_SLUG[other]))}</a></li>' for other in record['related'])
    related_section = f'\n      <section class="related"><h2>Powiązane miejsca</h2><ul>{related}</ul></section>' if related else ''
    prev = RECORDS[index - 1] if index > 0 else None
    following = RECORDS[index + 1] if index < len(RECORDS) - 1 else None
    pagers = []
    for label, item, align in [('Poprzednia karta', prev, 'prev'), ('Następna karta', following, 'next')]:
        if item:
            pagers.append(f'<a class="{align}" href="../{text(item["slug"])}/"><span>{label}</span><strong>{place_heading(item)}</strong></a>')
    return shell(f'{place_label(record)} | {TITLE}', record['summary'], f"""
<main id="tresc" class="wrap detail">
  <nav class="breadcrumb" aria-label="Ścieżka nawigacji"><a href="../../#rezydencje">Rezydencje</a><span aria-hidden="true">/</span><span aria-current="page">{text(place_label(record))}</span></nav>
  <section class="detail-hero" aria-labelledby="tytul">
    <div class="detail-titles">
      {location_lines(record)}
      <h1 id="tytul">{place_heading(record)}</h1>
      <p class="tagline">{text(record['tagline'])}</p>
      <p class="detail-lead">{text(record['lead'])}</p>
      <p class="byline">{AUTHOR}</p>
    </div>
{gallery}
  </section>
  <div class="detail-reading">
    <aside><nav class="section-nav" aria-label="Na tej karcie">{navigation}</nav></aside>
    <div class="story">
      {reading}
      <section class="reading-section sources" id="zrodla">
        <h2>{icon('book')}Źródła i kwerenda</h2>
        <h3>Bibliografia</h3><ul>{bib}</ul>
        <h3>Netografia</h3><ul>{web}</ul>
        {research_paragraph}
      </section>{related_section}
    </div>
  </div>
  <nav class="card-pagination" aria-label="Kolejne karty">{''.join(pagers)}</nav>
</main>""", base, page_class='detail-page')


OUT.mkdir(exist_ok=True)
for region_slug, path in REGIONAL_REPORTS.items():
    if path.is_file():
        regional_folder = OUT / region_slug
        regional_folder.mkdir(exist_ok=True)
        report = json.loads(path.read_text(encoding="utf-8"))
        (regional_folder / 'index.html').write_text(regional_overview(report, region_slug), encoding="utf-8")
(OUT / 'index.html').write_text(catalogue(), encoding='utf-8')
for index, record in enumerate(RECORDS):
    folder = OUT / 'obiekty' / record['slug']
    folder.mkdir(parents=True, exist_ok=True)
    (folder / 'index.html').write_text(details(record, index), encoding='utf-8')

if 'pakoslaw' not in BY_SLUG and 'pakoslaw-lwowek' in BY_SLUG:
    old_page = OUT / 'obiekty' / 'pakoslaw'
    old_page.mkdir(parents=True, exist_ok=True)
    (old_page / 'index.html').write_text("""<!doctype html>
<html lang="pl">
<head>
  <meta charset="utf-8">
  <meta name="robots" content="noindex">
  <link rel="canonical" href="../pakoslaw-lwowek/">
  <meta http-equiv="refresh" content="0; url=../pakoslaw-lwowek/">
  <title>Pakosław (pod Lwówkiem) | Szlak Rezydencji Wielkopolskich</title>
</head>
<body><a href="../pakoslaw-lwowek/">Przejdź do karty Pakosławia pod Lwówkiem</a></body>
</html>
""", encoding='utf-8')
