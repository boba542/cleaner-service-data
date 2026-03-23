from __future__ import annotations

from app.models import Lead


MOCK_LEADS = [
    {
        "business_name": "Sparkle Home Clean",
        "city": "London",
        "country": "UK",
        "website_url": "",
        "email": "hello@sparklehomeclean.co.uk",
        "phone": "+44 20 1111 2222",
        "google_maps_url": "https://maps.google.com/?q=Sparkle+Home+Clean+London",
        "source": "mock_public_listing",
    },
    {
        "business_name": "Birmingham Office Shine",
        "city": "Birmingham",
        "country": "UK",
        "website_url": "http://office-shine-example.com",
        "email": "contact@office-shine-example.com",
        "phone": "+44 12 5555 9191",
        "instagram_url": "https://instagram.com/office.shine",
        "source": "mock_directory",
    },
    {
        "business_name": "Maple Deep Cleaning",
        "city": "Toronto",
        "country": "Canada",
        "website_url": "https://mapledeepcleaning.example.com",
        "email": "info@mapledeepcleaning.example.com",
        "phone": "+1 416 555 1010",
        "source": "mock_public_listing",
    },
]


def load_mock_leads() -> list[Lead]:
    return [Lead(**lead) for lead in MOCK_LEADS]
