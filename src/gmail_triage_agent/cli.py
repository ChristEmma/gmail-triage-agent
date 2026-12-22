from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from dotenv import load_dotenv

from .classifier import Classifier
from .gmail_client import GmailClient
from .policy import Email, Category

LABELS = {
    "security": "Alertes sécurité", "employment": "Emploi", "training": "Formation",
    "subscription": "Abonnements", "promotion": "Promotions", "social": "Réseaux sociaux",
    "banking": "Action requise", "personal": "Action requise",
}


def client() -> GmailClient:
    load_dotenv()
    return GmailClient(os.getenv("GOOGLE_CREDENTIALS_FILE", "credentials.json"), os.getenv("GOOGLE_TOKEN_FILE", "token.json"), os.getenv("GMAIL_USER", "me"))


def scan(args: argparse.Namespace) -> None:
    gmail = client(); classifier = Classifier(); out = Path(args.output)
    rows = []
    for raw in gmail.search_unread(args.query, args.limit):
        email = Email(raw["id"], raw["sender"], raw["subject"], raw["snippet"])
        decision = classifier.classify(email)
        rows.append({**raw, "category": decision.category.value, "confidence": decision.confidence, "reason": decision.reason, "suggested_label": decision.suggested_label or LABELS.get(decision.category.value), "spam_eligible": decision.spam_eligible, "approved": False})
    out.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in rows) + "\n", encoding="utf-8")
    print(f"{len(rows)} messages analysés. Revue à compléter dans {out} ; aucune modification Gmail effectuée.")


def apply(args: argparse.Namespace) -> None:
    load_dotenv(); gmail = client(); rows = [json.loads(line) for line in Path(args.review).read_text(encoding="utf-8").splitlines() if line.strip()]
    approved = [r for r in rows if r.get("approved") is True]
    if not approved:
        raise SystemExit("Aucun message approuvé. Modifiez approved=true dans le fichier de revue après contrôle humain.")
    if not args.yes:
        print(f"Actions prêtes pour {len(approved)} messages. Tapez APPLY pour confirmer : ", end="", flush=True)
        if input().strip() != "APPLY": raise SystemExit("Opération annulée.")
    prefix = os.getenv("TRIAGE_LABEL_PREFIX", "Tri agent")
    grouped = {}
    spam = []
    for row in approved:
        category = row.get("category", "other")
        if category in {Category.SECURITY.value, Category.BANKING.value, Category.PERSONAL.value, Category.EMPLOYMENT.value}:
            row["spam_eligible"] = False
        label = row.get("suggested_label")
        if label and category != Category.SPAM.value: grouped.setdefault(f"{prefix}/{label}", []).append(row["id"])
        if row.get("spam_eligible") and float(row.get("confidence", 0)) >= float(os.getenv("TRIAGE_MIN_CONFIDENCE", "0.90")) and os.getenv("TRIAGE_ALLOW_SPAM", "false").lower() == "true": spam.append(row["id"])
    for label, ids in grouped.items(): gmail.batch_add_label(ids, gmail.ensure_label(label))
    if spam: gmail.move_to_spam(spam)
    Path(args.audit).write_text(json.dumps({"approved": len(approved), "labelled": sum(map(len, grouped.values())), "spammed": len(spam)}, indent=2), encoding="utf-8")
    print(f"Terminé : {sum(map(len, grouped.values()))} libellages, {len(spam)} Spam, audit={args.audit}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Gmail triage agent — human-in-the-loop")
    sub = parser.add_subparsers(dest="command", required=True)
    s = sub.add_parser("scan"); s.add_argument("--query", default="is:unread"); s.add_argument("--limit", type=int, default=50); s.add_argument("--output", default="review.jsonl"); s.set_defaults(func=scan)
    a = sub.add_parser("apply"); a.add_argument("--review", default="review.jsonl"); a.add_argument("--audit", default="audit.json"); a.add_argument("--yes", action="store_true"); a.set_defaults(func=apply)
    args = parser.parse_args(); args.func(args)

if __name__ == "__main__": main()
