from modeltranslation.translator import register, TranslationOptions
from .models import Clinic, TestType


@register(Clinic)
class ClinicTranslationOptions(TranslationOptions):
    fields = ("name", "description")


@register(TestType)
class TestTypeTranslationOptions(TranslationOptions):
    fields = ("name", "description")
