from __future__ import annotations

import json
import os
from openai import OpenAI

from .policy import Category, Decision, Email, conservative_decision, enforce_safety

SCHEMA = {
    "type": "object",
    "properties": {
        "category": {"type": "string", "enum": [x.value for x in Category]},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
        "reason": {"type": "string"},
        "spam_eligible": {"type": "boolean"},
    },
    "required": ["category", "confidence", "reason", "spam_eligible"],
    "additionalProperties": False,
}


class Classifier:
    def __init__(self):
        self.model = os.getenv("OPENAI_MODEL", "").strip()
        if self.model and os.getenv("OPENAI_API_KEY"):
            kwargs = {"api_key": os.environ["OPENAI_API_KEY"]}
            if os.getenv("OPENAI_BASE_URL"):
                kwargs["base_url"] = os.environ["OPENAI_BASE_URL"]
            self.client = OpenAI(**kwargs)
        else:
            self.client = None

    def classify(self, email: Email) -> Decision:
        baseline = conservative_decision(email)
        if not self.client:
            return baseline
        prompt = ("Classify this email conservatively. Never call security, banking, employment, personal, or account messages spam. "
                  "Only spam_eligible=true for unmistakable bulk abuse or irrelevant commercial mail.\n" + json.dumps(email.__dict__, ensure_ascii=False))
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a safety-first Gmail triage classifier. Output JSON only."},
                {"role": "user", "content": prompt},
            ],
            response_format={"type": "json_schema", "json_schema": {"name": "triage", "strict": True, "schema": SCHEMA}},
            temperature=0,
        )
        data = json.loads(response.choices[0].message.content)
        decision = Decision(Category(data["category"]), float(data["confidence"]), data["reason"], baseline.suggested_label, bool(data["spam_eligible"]))
        return enforce_safety(decision)
