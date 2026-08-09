from app.routing import classify, detect_intents, extract_ticket_ids


def test_simple_kb_question_stays_on_flash():
    d = classify("What are the API rate limits on the Growth plan?")
    assert d.tier == "flash"
    assert d.intent == "kb"


def test_single_ticket_lookup_stays_on_flash():
    d = classify("What's the status of ticket 401?")
    assert d.tier == "flash"
    assert d.ticket_ids == [401]


def test_two_ticket_ids_route_to_pro():
    d = classify("Compare ticket 402 and ticket 415")
    assert d.tier == "pro"
    assert d.ticket_ids == [402, 415]
    assert any("tickets" in r for r in d.reasons)


def test_multiple_questions_route_to_pro():
    d = classify("How many tickets are open? And what's the CSV export limit?")
    assert d.tier == "pro"


def test_similar_ticket_summary_routes_to_pro():
    d = classify("Look up ticket 482 and summarize the three most similar resolved tickets")
    assert d.tier == "pro"
    assert 482 in d.ticket_ids


def test_ticket_plus_kb_lookup_routes_to_pro():
    d = classify("Ticket 404 mentions 429 errors - what do the docs say about burst limits?")
    assert d.tier == "pro"


def test_extracts_hash_and_word_forms():
    assert extract_ticket_ids("look at #482 please") == [482]
    assert extract_ticket_ids("ticket 401 and Ticket #412") == [401, 412]
    assert extract_ticket_ids("no ids here") == []


def test_duplicate_ids_deduped():
    assert extract_ticket_ids("ticket 482, yes 482 again") == [482]


def test_aggregate_intent():
    intents = detect_intents("how many tickets are open by category?")
    assert "aggregate" in intents


def test_routing_reason_always_present():
    for q in ["hello", "ticket 405 status?", "summarize ticket 482 and similar ones"]:
        d = classify(q)
        assert d.reasons
        assert d.reason_text
