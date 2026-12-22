from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re


class Category(str, Enum):
    SECURITY = "security"
    BANKING = "banking"
    PERSONAL = "personal"
    EMPLOYMENT = "employment"
    TRAINING = "training"
    SUBSCRIPTION = "subscription"
    PROMOTION = "promotion"
    SOCIAL = "social"
    SPAM = "spam"
    OTHER = "other"


@dataclass(frozen=True)
class Email:
    id: str
    sender: str
    subject: str
    snippet: str = ""


@dataclass(frozen=True)
class Decision:
    category: Category
    confidence: float
    reason: str
    suggested_label: str | None = None
    spam_eligible: bool = False


SENSITIVE = re.compile(
    r"security|alert|login|connexion|sign.?in|password|mot de passe|bank|banque|statement|relevé|payment|paiement|invoice|facture|candidate|candidature|reply|réponse|personal|personnel",
    re.I,
)


def conservative_decision(email: Email) -> Decision:
    text = f"{email.sender} {email.subject} {email.snippet}"
    lower = text.lower()
    if re.search(r"bank|banque|statement|relevé|payment|paiement", lower):
        return Decision(Category.BANKING, .99, "Message financier protégé", "Action requise", False)
    if re.search(r"security|alert|login|connexion|password|mot de passe|google account|did you just log in", lower):
        return Decision(Category.SECURITY, .99, "Alerte de sécurité protégée", "Alertes sécurité", False)
    if re.search(r"candidate|candidature|recruit|emploi|job|hiring|indeed|linkedin", lower):
        return Decision(Category.EMPLOYMENT, .96, "Emploi ou candidature", "Emploi", False)
    if re.search(r"formation|course|cours|certif|learn|apprentissage|training", lower):
        return Decision(Category.TRAINING, .94, "Formation ou apprentissage", "Formation", False)
    if re.search(r"facebook|pinterest|snapchat|social", lower):
        return Decision(Category.SOCIAL, .94, "Notification sociale", "Réseaux sociaux", False)
    if re.search(r"newsletter|unsubscribe|désabonn|subscription|abonnement", lower):
        return Decision(Category.SUBSCRIPTION, .92, "Abonnement ou newsletter", "Abonnements", False)
    if re.search(r"sale|off|promo|promotion|discount|deal|gift|cadeau|soldes|black friday|cyber monday", lower):
        return Decision(Category.PROMOTION, .92, "Campagne commerciale", "Promotions", False)
    # Never infer spam merely from an unknown sender: require an explicit review.
    if SENSITIVE.search(text):
        return Decision(Category.PERSONAL, .80, "Contenu potentiellement sensible", "Action requise", False)
    return Decision(Category.OTHER, .60, "Aucune règle suffisamment certaine", None, False)


def enforce_safety(decision: Decision) -> Decision:
    if decision.category in {Category.SECURITY, Category.BANKING, Category.PERSONAL, Category.EMPLOYMENT}:
        return Decision(decision.category, decision.confidence, decision.reason, decision.suggested_label, False)
    return decision
