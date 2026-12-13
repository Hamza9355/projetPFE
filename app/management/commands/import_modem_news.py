import re
import unicodedata
import xml.etree.ElementTree as ET
from datetime import datetime
from email.utils import parsedate_to_datetime
from html import unescape
from urllib.parse import urlparse

import requests
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from app.models import NewsItem


DEFAULT_FEEDS = [
    ("Medias24", "https://medias24.com/feed/"),
    ("Challenge", "https://www.challenge.ma/feed/"),
]

ECONOMIC_TERMS = {
    "economie", "economique", "pme", "entreprise", "entreprises",
    "entrepreneur", "business", "finance", "banque", "bancaire", "credit",
    "cryptomonnaie", "bitcoin", "blockchain", "bourse", "investissement",
    "investit", "investisseurs", "industrie", "industriel", "export",
    "exportation", "commerce", "croissance", "emploi", "recrutement",
    "salaire", "retraite", "retraites", "pension", "pensions", "cnss",
    "securite sociale", "fiscal", "impot", "startup", "innovation",
    "agriculture", "immobilier", "tourisme", "assurance",
    "logistique", "transport", "mines", "production", "energie",
    "carburant", "decarbonation", "artisanat", "dirham",
}


def local_name(tag):
    return tag.rsplit("}", 1)[-1].lower()


def child_text(element, names):
    for child in element.iter():
        if local_name(child.tag) in names:
            value = "".join(child.itertext()).strip()
            if value:
                return value
            href = child.attrib.get("href", "").strip()
            if href:
                return href
    return ""


def clean_excerpt(value):
    value = unescape(value or "")
    value = re.sub(r"<[^>]*>", " ", value)
    return re.sub(r"\s+", " ", value).strip()[:500]


def is_economic_news(title, summary, categories):
    text = unicodedata.normalize("NFKD", f"{title} {summary} {' '.join(categories)}")
    text = "".join(character for character in text if not unicodedata.combining(character)).lower()
    return any(term in text for term in ECONOMIC_TERMS)


def published_date(value):
    if not value:
        return None
    try:
        result = parsedate_to_datetime(value)
    except (TypeError, ValueError, OverflowError):
        try:
            result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
    if timezone.is_naive(result):
        return timezone.make_aware(result)
    return result


def feed_items(root):
    for element in root.iter():
        if local_name(element.tag) in {"item", "entry"}:
            yield element


def parse_item(element, feed_url):
    title = clean_excerpt(child_text(element, {"title"}))
    link = child_text(element, {"link"})
    description = child_text(element, {"description", "summary", "encoded", "content"})
    date_text = child_text(element, {"pubdate", "published", "updated", "date"})
    categories = [
        (child.text or child.attrib.get("term", "")).strip()
        for child in element
        if local_name(child.tag) == "category"
        and (child.text or child.attrib.get("term", "")).strip()
    ]
    if link and not urlparse(link).scheme:
        from urllib.parse import urljoin
        link = urljoin(feed_url, link)
    if not title or not link or urlparse(link).scheme not in {"http", "https"}:
        return None
    return {
        "title": title[:300],
        "url": link,
        "summary": clean_excerpt(description),
        "published_at": published_date(date_text),
        "is_relevant": is_economic_news(title, description, categories),
    }


def configured_feeds():
    import os

    setting = os.environ.get("MODEM_NEWS_FEEDS", "").strip()
    if not setting:
        return DEFAULT_FEEDS
    feeds = []
    for item in setting.split(","):
        try:
            name, url = item.strip().split("|", 1)
        except ValueError as error:
            raise CommandError(
                "MODEM_NEWS_FEEDS doit respecter le format « Média|URL,Média|URL »."
            ) from error
        if not name.strip() or urlparse(url.strip()).scheme not in {"http", "https"}:
            raise CommandError(f"Flux MODEM invalide : {item.strip()}")
        feeds.append((name.strip(), url.strip()))
    return feeds


class Command(BaseCommand):
    help = "Importe et publie les dernières actualités des flux RSS économiques configurés."

    def handle(self, *args, **options):
        imported = 0
        successful_feeds = 0
        for source, url in configured_feeds():
            try:
                response = requests.get(
                    url,
                    timeout=15,
                    headers={"User-Agent": "MODEM Maroc news reader/1.0"},
                )
                response.raise_for_status()
                root = ET.fromstring(response.content)
            except (requests.RequestException, ET.ParseError) as error:
                self.stderr.write(self.style.WARNING(f"{source} : flux ignoré ({error})."))
                continue

            successful_feeds += 1
            for element in feed_items(root):
                item = parse_item(element, url)
                if item is None:
                    continue
                _, created = NewsItem.objects.update_or_create(
                    url=item["url"],
                    defaults={
                        "title": item["title"],
                        "source": source,
                        "summary": item["summary"],
                        "published_at": item["published_at"],
                        "is_published": True,
                        "is_relevant": item["is_relevant"],
                    },
                )
                imported += int(created)
        if not successful_feeds:
            raise CommandError("Aucun flux RSS n’a pu être lu. Vérifiez les URL et le réseau.")
        self.stdout.write(self.style.SUCCESS(
            f"{imported} nouvel(aux) article(s) importé(s) depuis {successful_feeds} flux."
        ))
