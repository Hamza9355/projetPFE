import json
from datetime import timedelta
from xml.etree import ElementTree

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .management.commands.import_modem_news import parse_item
from .models import Appointment, Listing, MemberProfile, NewsItem

User = get_user_model()


class ModemWebsiteTests(TestCase):
    def test_homepage_uses_modem_identity_and_mobile_presentation_video(self):
        response = self.client.get(reverse("modem_home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Mouvement des Entreprises du Maroc")
        self.assertContains(response, "modem/presentation.mp4")
        self.assertContains(response, "manifest.webmanifest")

    def test_membership_registration_creates_account_and_optional_appointment(self):
        appointment_date = timezone.localdate() + timedelta(days=2)
        response = self.client.post(reverse("membership"), {
            "first_name": "Salma",
            "last_name": "Amrani",
            "email": "salma@example.ma",
            "company": "Atlas PME",
            "phone": "+212600000000",
            "city": "Casablanca",
            "sector": "Conseil",
            "password": "MODEM-UneCle-2026!",
            "password_confirmation": "MODEM-UneCle-2026!",
            "appointment_date": appointment_date.isoformat(),
            "appointment_slot": "09:00",
        })

        self.assertRedirects(response, reverse("member_area"))
        user = User.objects.get(email="salma@example.ma")
        self.assertTrue(user.check_password("MODEM-UneCle-2026!"))
        self.assertEqual(user.modem_membership.company, "Atlas PME")
        self.assertEqual(Appointment.objects.get(user=user).date, appointment_date)
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_contact_cannot_book_a_slot_that_is_already_taken(self):
        appointment_date = timezone.localdate() + timedelta(days=3)
        Appointment.objects.create(
            name="Déjà réservé", email="first@example.ma", phone="0600000000",
            date=appointment_date, slot="09:00",
        )

        response = self.client.post(reverse("modem_contact"), {
            "name": "Nouvelle demande",
            "email": "second@example.ma",
            "phone": "0611111111",
            "company": "Entreprise",
            "subject": "Rendez-vous",
            "message": "Parlons de mon projet.",
            "date": appointment_date.isoformat(),
            "slot": "09:00",
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "déjà réservé")
        self.assertEqual(Appointment.objects.count(), 1)

    def test_available_slots_endpoint_hides_reserved_times(self):
        appointment_date = timezone.localdate() + timedelta(days=4)
        Appointment.objects.create(
            name="Déjà réservé", email="first@example.ma", phone="0600000000",
            date=appointment_date, slot="09:00",
        )

        response = self.client.get(reverse("available_slots"), {
            "date": appointment_date.isoformat(),
        })

        self.assertEqual(response.status_code, 200)
        values = {slot["value"] for slot in json.loads(response.content)["slots"]}
        self.assertNotIn("09:00", values)
        self.assertIn("09:30", values)

    def test_b2b_posts_require_a_paid_member_and_wait_for_moderation(self):
        user = User.objects.create_user(
            username="membre@example.ma",
            email="membre@example.ma",
            password="MODEM-UneCle-2026!",
        )
        profile = MemberProfile.objects.create(
            user=user, company="Atlas PME", phone="0600000000",
            city="Rabat", sector="Industrie",
            payment_status=MemberProfile.PaymentStatus.PAID,
        )
        self.client.force_login(user)

        response = self.client.post(reverse("create_listing"), {
            "category": Listing.Category.TENDER,
            "title": "Appel d’offres test",
            "description": "Recherche de fournisseurs.",
            "city": "Rabat",
            "contact_email": "contact@example.ma",
        })

        self.assertRedirects(response, reverse("member_area"))
        listing = Listing.objects.get(member=profile)
        self.assertFalse(listing.is_published)

    def test_rss_import_extracts_atom_links_and_dates(self):
        entry = ElementTree.fromstring(
            '<entry xmlns="http://www.w3.org/2005/Atom">'
            '<title>Actualité PME</title>'
            '<link href="/economie/pme"/>'
            '<summary>Un <b>extrait</b> économique.</summary>'
            '<updated>2026-12-01T10:00:00Z</updated>'
            '</entry>'
        )

        article = parse_item(entry, "https://medias24.com/feed/")

        self.assertEqual(article["title"], "Actualité PME")
        self.assertEqual(article["url"], "https://medias24.com/economie/pme")
        self.assertEqual(article["summary"], "Un extrait économique.")
        self.assertTrue(article["is_relevant"])
        self.assertIsNotNone(article["published_at"])

    def test_rss_import_filters_unrelated_headlines(self):
        entry = ElementTree.fromstring(
            '<entry xmlns="http://www.w3.org/2005/Atom">'
            '<title>La politique française et une élection à venir</title>'
            '<link href="https://example.ma/actualite"/>'
            '<category term="International"/>'
            '<summary>Une information politique internationale.</summary>'
            '</entry>'
        )

        article = parse_item(entry, "https://example.ma/feed/")

        self.assertFalse(article["is_relevant"])

    def test_rss_import_does_not_mistake_market_or_price_mentions_for_economy_news(self):
        examples = [
            (
                "Un produit de santé retiré du marché",
                "L’autorité retire un kit de dépistage du marché.",
            ),
            (
                "Une exposition artistique à prix fixe",
                "La galerie propose une vente à prix fixe.",
            ),
        ]
        for index, (title, summary) in enumerate(examples):
            with self.subTest(title=title):
                entry = ElementTree.fromstring(
                    f'<entry xmlns="http://www.w3.org/2005/Atom">'
                    f"<title>{title}</title>"
                    f'<link href="https://example.ma/article-{index}"/>'
                    f"<summary>{summary}</summary>"
                    f"</entry>"
                )
                article = parse_item(entry, "https://example.ma/feed/")
                self.assertFalse(article["is_relevant"])

    def test_news_pages_only_show_relevant_economic_articles(self):
        NewsItem.objects.create(
            title="Une PME marocaine lève des fonds",
            url="https://example.ma/pme",
            source="Medias24",
            is_relevant=True,
        )
        NewsItem.objects.create(
            title="Une actualité de politique internationale",
            url="https://example.ma/politique",
            source="Challenge",
            is_relevant=False,
        )

        response = self.client.get(reverse("modem_news"))

        self.assertContains(response, "Une PME marocaine lève des fonds")
        self.assertNotContains(response, "Une actualité de politique internationale")
