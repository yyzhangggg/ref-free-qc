from dataclasses import dataclass, field
from typing import Optional
from django.utils import timezone


@dataclass
class ScrapedClinic:
    name: str
    address: str
    city: str
    source_url: str
    phone: str = ""
    website: str = ""
    email: str = ""
    postal_code: str = ""
    province: str = "QC"
    description: str = ""
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class BaseClinicScraper:
    source_name: str = "unknown"

    def scrape(self) -> list[ScrapedClinic]:
        raise NotImplementedError

    def save_to_db(self) -> tuple[int, int]:
        from clinics.models import Clinic

        clinics = self.scrape()
        created_count = 0
        skipped_count = 0

        for sc in clinics:
            clinic, created = Clinic.objects.get_or_create(
                source_url=sc.source_url,
                defaults={
                    "name": sc.name,
                    "address": sc.address,
                    "city": sc.city,
                    "phone": sc.phone,
                    "website": sc.website,
                    "email": sc.email,
                    "postal_code": sc.postal_code,
                    "province": sc.province,
                    "description": sc.description,
                    "latitude": sc.latitude,
                    "longitude": sc.longitude,
                    "status": Clinic.STATUS_PENDING,
                    "scraped_at": timezone.now(),
                },
            )
            if created:
                created_count += 1
            else:
                skipped_count += 1

        return created_count, skipped_count
