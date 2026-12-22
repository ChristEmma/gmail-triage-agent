from gmail_triage_agent.policy import Category, Email, conservative_decision, enforce_safety


def test_security_never_spam():
    decision = conservative_decision(Email("1", "Google <noreply@google.com>", "Security alert: new login"))
    assert decision.category == Category.SECURITY
    assert not enforce_safety(decision).spam_eligible


def test_banking_never_spam():
    decision = conservative_decision(Email("2", "bank@example.com", "Monthly bank statement"))
    assert decision.category == Category.BANKING
    assert not enforce_safety(decision).spam_eligible


def test_promotion_is_labelled_not_auto_spammed():
    decision = conservative_decision(Email("3", "shop@example.com", "50% off this week"))
    assert decision.category == Category.PROMOTION
    assert decision.suggested_label == "Promotions"
    assert not decision.spam_eligible
