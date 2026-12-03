"""Synthetic project-package generator for the participatory-budgeting demo.

Generated proposals are illustrative examples, not municipal cost estimates.
"""
from __future__ import annotations

import random
from typing import Iterable

# category, project title, description, minimum cost, maximum cost, size class
_TEMPLATES = (
    ("education", "Digitale Endgeräte für Schulen", "Tablets, Präsentationstechnik und WLAN für den Unterricht", 30000, 140000, "medium"),
    ("education", "Modernisierung eines Fachraums", "Flexible Lernmöbel, Laborausstattung und sichere Anschlüsse", 45000, 180000, "medium"),
    ("education", "Energetische Schulsanierung", "Dämmung, Beleuchtung und effiziente Gebäudetechnik", 250000, 900000, "large"),
    ("education", "Schulhof als Lern- und Bewegungsraum", "Schatten, Sitzbereiche, Spiel- und Lernstationen", 25000, 160000, "medium"),
    ("mobility", "Sichere Radverbindung", "Lückenschluss, Markierung und sichere Querungen im Radwegenetz", 80000, 500000, "large"),
    ("mobility", "Barrierefreie Bushaltestelle", "Hochbord, taktile Leitelemente und Wetterschutz", 25000, 110000, "medium"),
    ("mobility", "Überdachte Fahrradabstellanlage", "Beleuchtete und diebstahlgeschützte Fahrradstellplätze", 10000, 65000, "small"),
    ("mobility", "Verkehrsberuhigter Straßenraum", "Querungshilfen, sichere Wege und Aufenthaltsqualität", 50000, 260000, "large"),
    ("social", "Offener Jugendtreff", "Ausstattung, barrierearme Räume und niedrigschwellige Angebote", 60000, 300000, "large"),
    ("social", "Mobile Sozialberatung", "Beratung vor Ort mit flexiblen Sprechstunden und Ausstattung", 20000, 95000, "medium"),
    ("social", "Mehrgenerationen-Begegnungsraum", "Gemeinschaftsraum mit Küche, Mobiliar und Veranstaltungstechnik", 35000, 180000, "medium"),
    ("social", "Unterstützung für pflegende Angehörige", "Beratung, Entlastungsangebote und lokale Vernetzung", 15000, 80000, "small"),
    ("environment", "Entsiegelung und Begrünung", "Regenwasserversickerung, Bäume und klimaangepasste Pflanzen", 20000, 180000, "medium"),
    ("environment", "Repair- und Leihwerkstatt", "Werkzeuge, Werkbänke und ein offenes Reparaturangebot", 12000, 70000, "small"),
    ("environment", "Photovoltaik auf kommunalen Dächern", "Planung und Installation einer kommunalen Solaranlage", 90000, 450000, "large"),
    ("environment", "Regenwasserspeicher für Grünflächen", "Zisternen und Bewässerung mit gespeichertem Regenwasser", 18000, 120000, "medium"),
    ("culture", "Kultur- und Veranstaltungsreihe", "Lokale Kulturveranstaltungen und barrierearme Bühnenangebote", 10000, 65000, "small"),
    ("culture", "Proberaum für lokale Initiativen", "Schallisolierung, Instrumentenlager und gemeinschaftliche Nutzung", 25000, 130000, "medium"),
    ("culture", "Bibliothek als Lern- und Kulturort", "Flexible Arbeitsplätze, Medien und offene Veranstaltungsflächen", 45000, 220000, "large"),
    ("health", "Bewegungsparcours im Freien", "Niedrigschwellige Bewegungsstationen für verschiedene Altersgruppen", 15000, 85000, "small"),
    ("health", "Präventions- und Gesundheitsangebote", "Kurse, Beratung und aufsuchende Gesundheitsinformation", 12000, 75000, "small"),
    ("health", "Barrierearme öffentliche Toiletten", "Sanitäranlagen mit barrierearmem Zugang und Wickelmöglichkeit", 45000, 190000, "large"),
    ("housing", "Beratung zu energetischer Sanierung", "Neutrale Erstberatung und Informationsangebote für Eigentümer", 10000, 55000, "small"),
    ("housing", "Gemeinschaftliche Nachbarschaftshöfe", "Begrünte Innenhöfe mit gemeinschaftlich nutzbaren Flächen", 30000, 170000, "medium"),
    ("digital", "Öffentliches WLAN", "Sichere WLAN-Zugänge an kommunalen Aufenthaltsorten", 12000, 80000, "small"),
    ("digital", "Digitale Verwaltungs-Selbstbedienung", "Barrierearme Terminals und verständliche Informationsangebote", 25000, 140000, "medium"),
    ("public_space", "Stadtplatz mit Aufenthaltsqualität", "Sitzgelegenheiten, Beleuchtung, Begrünung und Trinkwasser", 45000, 240000, "large"),
    ("public_space", "Trinkbrunnen im Quartier", "Öffentlicher Trinkwasserbrunnen mit frostsicherem Anschluss", 8000, 45000, "small"),
    ("public_space", "Spielplatz barrierearm aufwerten", "Inklusive Spielgeräte, Fallschutz und schattige Sitzplätze", 30000, 160000, "medium"),
    ("other", "Bürgerwerkstatt für lokale Ideen", "Moderierte Workshops und Material für gemeinschaftliche Vorhaben", 8000, 50000, "small"),
)

_DISTRICTS = (
    "Nord", "Süd", "Ost", "West", "Innenstadt", "Altstadt", "Westend",
    "Bahnhofsviertel", "Am Park", "Flussufer", "Schulcampus", "Rathausquartier",
    "Höhenweg", "Gewerbegebiet", "Siedlung", "Waldseite", "Marktplatz", "Sportpark",
)


def generate_project_suggestions(
    count: int,
    seed: int,
    existing_titles: Iterable[str] = (),
) -> list[dict]:
    """Build unique, reproducible demo proposals without writing to the database."""
    rng = random.Random(seed)
    existing = {title.strip().casefold() for title in existing_titles}
    candidates = [
        (template, district)
        for template in _TEMPLATES
        for district in _DISTRICTS
        if f"{template[1]} – {district}".casefold() not in existing
    ]
    if count > len(candidates):
        raise ValueError(f"Only {len(candidates)} unique generated titles remain in this process.")
    rng.shuffle(candidates)
    suggestions = []
    for template, district in candidates[:count]:
        category, title, description, low, high, size_class = template
        cost = rng.randrange(low, high + 1000, 1000)
        suggestions.append({
            "title": f"{title} – {district}",
            "description": f"{description}. Modellvorschlag für {district}; Umfang und Kosten sind vor einer Verwendung fachlich zu prüfen.",
            "cost": cost,
            "category": category,
            "size_class": size_class,
        })
    return suggestions
