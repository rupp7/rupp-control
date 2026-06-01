from __future__ import annotations

from .models import RealDataSettings, RealDataSettingsPatch
from .storage import SQLiteStore
from .utils import now_iso


def ensure_real_data_settings(store: SQLiteStore) -> RealDataSettings:
    current = store.get_real_data_settings()
    if current is not None:
        return current
    return store.save_real_data_settings(RealDataSettings(updatedAt=now_iso()))


def update_real_data_settings(store: SQLiteStore, patch: RealDataSettingsPatch) -> RealDataSettings:
    return store.update_real_data_settings(patch)


def placeholder_allowed(settings: RealDataSettings, category: str) -> bool:
    if settings.mode == "no_placeholder":
        return False
    if settings.mode == "real_only_when_configured":
        return False
    if category == "lead":
        return settings.allowPlaceholderLeads
    if category == "ecommerce":
        return settings.allowPlaceholderEcommerceIdeas
    if category == "mail":
        return settings.allowSampleMail
    return settings.allowSampleData
