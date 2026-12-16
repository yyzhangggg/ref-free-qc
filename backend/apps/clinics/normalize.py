"""
Pure helpers that turn free text from seeds, scrapers and forms into values
the search filters can match on.

No Django imports here, so this file can be tested on its own:
    python -m unittest apps.clinics.tests.test_normalize
"""
import re
import unicodedata
from decimal import Decimal


def fold(text) -> str:
    """Lowercase, strip accents and collapse whitespace."""
    decomposed = unicodedata.normalize('NFKD', str(text or ''))
    stripped = ''.join(c for c in decomposed if not unicodedata.combining(c))
    return re.sub(r'\s+', ' ', stripped.replace('’', "'")).strip().lower()


# ── Province ────────────────────────────────────────────────────────────────

_PROVINCE_NAMES = {
    'AB': ['alberta', '阿尔伯塔', '艾伯塔'],
    'BC': ['british columbia', 'colombie-britannique', '不列颠哥伦比亚', '卑诗'],
    'MB': ['manitoba', '曼尼托巴'],
    'NB': ['new brunswick', 'nouveau-brunswick', '新不伦瑞克'],
    'NL': ['newfoundland', 'newfoundland and labrador', 'newfoundland & labrador',
           'terre-neuve-et-labrador', '纽芬兰'],
    'NS': ['nova scotia', 'nouvelle-ecosse', '新斯科舍'],
    'NT': ['northwest territories', 'territoires du nord-ouest', '西北地区'],
    'NU': ['nunavut', '努纳武特'],
    'ON': ['ontario', '安大略'],
    'PE': ['prince edward island', 'ile-du-prince-edouard', 'pei', '爱德华王子岛'],
    'QC': ['quebec', 'pq', '魁北克'],
    'SK': ['saskatchewan', '萨斯喀彻温'],
    'YT': ['yukon', '育空'],
}
_PROVINCE_LOOKUP = {
    fold(name): code
    for code, names in _PROVINCE_NAMES.items()
    for name in [code, *names]
}


def normalize_province(value) -> str:
    """'Alberta' / 'ab' / '阿尔伯塔' -> 'AB'. Unknown values come back trimmed."""
    key = fold(value)
    if key.endswith('省'):
        key = key[:-1]
    return _PROVINCE_LOOKUP.get(key, str(value or '').strip())


# ── City ────────────────────────────────────────────────────────────────────

_ACCENTED_CITIES = [
    'Montréal', 'Québec', 'Lévis', 'Trois-Rivières', 'Saint-Jérôme',
    'Montréal-Nord', 'Montréal-Est', 'Saint-Léonard', 'Salaberry-de-Valleyfield',
]
_CITY_LOOKUP = {fold(city): city for city in _ACCENTED_CITIES}
_CITY_LOOKUP.update({
    '蒙特利尔': 'Montréal', '满地可': 'Montréal',
    'quebec city': 'Québec', 'ville de quebec': 'Québec', '魁北克市': 'Québec',
    '拉瓦尔': 'Laval', '卡尔加里': 'Calgary', '多伦多': 'Toronto',
})


def normalize_city(value) -> str:
    """'montreal' / '蒙特利尔' -> 'Montréal'. Unknown values come back trimmed."""
    return _CITY_LOOKUP.get(fold(value), str(value or '').strip())


# ── Price ───────────────────────────────────────────────────────────────────

_FREE = {'free', 'free of charge', 'gratuit', 'gratuite', 'sans frais', '免费'}
# 1,699.00 | 1 699,00 | 89.99 | 79,99 | 80
_NUMBER = r'(?:\d{1,3}(?:[, ]\d{3})+|\d+)(?:[.,]\d{1,2})?(?!\d)'
_CURRENCY = r'(?:cad|dollars?|加元|加币|刀)'
_PRICE_RE = re.compile(
    rf'\$ ?(?P<before>{_NUMBER})'
    rf'|\bcad ?(?P<code>{_NUMBER})'
    rf'|(?<![\da-z.,])(?P<after>{_NUMBER}) ?(?:\$(?! ?\d)|{_CURRENCY})'
)
_MAX_PRICE = Decimal('999999.99')  # price_cad is max_digits=8, decimal_places=2


def _to_decimal(number: str) -> Decimal:
    number = number.replace(' ', '')
    if re.search(r',\d{1,2}$', number):      # French decimal comma
        number = number[::-1].replace(',', '.', 1)[::-1]
    return Decimal(number.replace(',', ''))


def parse_price(raw):
    """
    Price in CAD as a Decimal, or None when the text has no usable price.

    A number only counts when it sits next to a currency marker, or is the
    whole text. "2 tests for $80" is 80, "Contact us" is None, "Free" is 0.
    """
    text = fold(raw)
    if not text:
        return None
    if text.strip('.! ') in _FREE:
        return Decimal('0')
    if re.search(r'\bus ?\$|\$ ?us\b|\busd\b', text):
        return None
    if re.fullmatch(_NUMBER, text):
        price = _to_decimal(text)
    else:
        match = _PRICE_RE.search(text)
        if not match:
            return None
        price = _to_decimal(next(g for g in match.groups() if g))
    return price if price <= _MAX_PRICE else None


# ── Test category ───────────────────────────────────────────────────────────

CATEGORIES = [
    ('blood', 'Blood Tests'),
    ('thyroid', 'Thyroid Panel'),
    ('sti', 'STI / Sexual Health'),
    ('vitamin', 'Vitamins & Minerals'),
    ('cholesterol', 'Cholesterol Panel'),
    ('hormone', 'Hormone Panel'),
    ('heavy', 'Heavy Metals'),
    ('allergy', 'Food Allergy Panel'),
    ('other', 'Other'),
]
CATEGORY_SLUGS = {slug for slug, _ in CATEGORIES}

# First match wins, so specific rules come before generic ones.
_CATEGORY_RULES = [(slug, re.compile(pattern)) for slug, pattern in [
    ('other', r'alzheimer|prenatal|\bnipt\b|folate receptor|covid'),
    ('sti', r'\bstis?\b|\bstds?\b|\bitss\b|depistage its|sexual health|sexually transmitted'
            r'|chlamydia|gonorrh|syphilis|\bhiv\b|\bvih\b|herpes|性病|性传播|艾滋'),
    ('thyroid', r'thyroid|thyroidien|\btsh\b|\bfree t[34]\b|甲状腺|甲功'),
    ('heavy', r'heavy metal|metaux lourds|mercury|arsenic|cadmium|重金属'),
    ('cholesterol', r'cholesterol|lipid|lipoprotein|triglycerid|胆固醇|血脂'),
    ('allergy', r'allerg|food ?screen|food sensitivity|intoleran|过敏'),
    ('vitamin', r'vitamin|\bminerals?\b|mineraux|25-?oh\b|ferritin|\biron\b|\bb12\b|folate'
                r'|magnesium|\bzinc\b|维生素|矿物质'),
    ('hormone', r'hormon|testosteron|estrogen|estradiol|cortisol|\bdhea\b|progesteron'
                r'|prolactin|\bfsh\b|荷尔蒙|激素'),
    ('blood', r'complete blood count|\bcbc\b|metabolic panel|blood (?:panel|test|work)'
              r'|bilan sanguin|(?:analyse|test)s? sanguine?s?|prise de sang|血常规|验血|血液'),
]]
_BRACKET_RE = re.compile(r'\[([^\]]*)\]\s*$')


def _match_category(text: str):
    return next((slug for slug, rule in _CATEGORY_RULES if rule.search(text)), None)


def classify_test(test_type) -> str:
    """
    Best-guess category slug for a free-text test name.

    Seed names look like "Gastrin [Hormones]": the name itself is tried first
    and the bracketed label is only a fallback. This is a starting value that
    an admin can correct, not a final answer.
    """
    text = fold(test_type)
    bracket = _BRACKET_RE.search(text)
    name = _BRACKET_RE.sub('', text)
    return (
        _match_category(name)
        or (_match_category(bracket.group(1)) if bracket else None)
        or 'other'
    )


# ── Referral ────────────────────────────────────────────────────────────────

_REFERRAL_RE = re.compile(
    r'(?:requisition|referral|prescription)(?: is)? (?:required|needed|mandatory)'
    r'|requires? (?:a |an )?(?:(?:physician|doctor)(?:\'s)? )?(?:requisition|referral|prescription)'
    r'|(?:ordonnance|requisition|prescription)(?: medicale)? (?:est )?(?:requise|obligatoire)'
    r'|需要(?:医生)?(?:转诊|开单|处方)'
)
_NEGATION_RE = re.compile(
    r"(?:\b(?:no|not|without|never|sans|aucune?|pas d')\b|\b(?:doesn't|don't)|不|无)[^.;|,—]{0,25}$"
)


def detect_requires_referral(*texts) -> bool:
    """True when any text says a referral or requisition is required."""
    for text in map(fold, texts):
        for match in _REFERRAL_RE.finditer(text):
            if not _NEGATION_RE.search(text[:match.start()]):
                return True
    return False
