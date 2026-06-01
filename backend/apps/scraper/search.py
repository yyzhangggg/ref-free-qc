import requests
from django.conf import settings

QUERIES = [
    'STI clinic no referral needed Canada',
    'STD testing walk-in no doctor referral Canada',
    'sexual health clinic no referral letter required USA',
    'HIV test no referral walk-in clinic Canada US',
    'STI testing self-refer clinic site:.ca OR site:.org',
]

# Known seed URLs — always scraped regardless of Serper results
SEED_URLS = [
    'https://bloodtestscanada.com/collections/private-blood-tests-in-quebec-canada',
]


def search_clinic_urls() -> list[str]:
    urls = list(SEED_URLS)
    for query in QUERIES:
        resp = requests.post(
            'https://google.serper.dev/search',
            headers={'X-API-KEY': settings.SERPER_API_KEY},
            json={'q': query, 'num': 10, 'gl': 'ca'},
            timeout=15,
        )
        resp.raise_for_status()
        results = resp.json().get('organic', [])
        urls += [r['link'] for r in results if 'link' in r]
    return list(set(urls))
