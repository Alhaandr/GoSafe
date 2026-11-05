"""Unit tests for RAG pipeline, grounding guardrails, and refusal logic."""

import pytest
from backend.rag_engine import retrieve_transport_context, extract_entities_from_query
from backend.prompts import detect_language

def test_language_detection():
    assert detect_language("Nawa ne kudin mota daga Bata zuwa BUK?") == "hausa"
    assert detect_language("Yaya zan je kasuwar Kwari?") == "hausa"
    assert detect_language("Wetin be the price for Keke to market abeg?") == "pidgin"
    assert detect_language("How much is taxi to Kano Airport?") == "english"

def test_entity_extraction_city():
    entities = extract_entities_from_query("from Sabon Gari to BUK New Campus by keke")
    assert entities["origin"] == "sabon gari"
    assert entities["destination"] == "buk new campus"
    assert entities["mode"] == "keke"

def test_entity_extraction_intercity():
    entities = extract_entities_from_query("I want to travel to Abuja with Lux tier")
    assert entities["destination"] == "abuja"
    assert entities["tier"] == "Lux"

def test_rag_known_route_grounded():
    retrieval = retrieve_transport_context("How do I get to BUK New Campus from Sabon Gari?")
    assert retrieval["found"] is True
    assert len(retrieval["routes"]) >= 1
    assert "NGN" in retrieval["context_str"]
    assert ("PLACEHOLDER" in retrieval["context_str"] or "FIELD_VERIFIED" in retrieval["context_str"])

def test_rag_unknown_route_refusal_flag():
    # A completely unknown pair that shouldn't match anything
    retrieval = retrieve_transport_context("How do I get from Panisau village to Zawaciki layout?")
    assert retrieval["found"] is False
    assert "NO_VERIFIED_ROUTES_FOUND" in retrieval["context_str"]

def test_rag_intercity_abuja():
    retrieval = retrieve_transport_context("How much is transport from Kano to Abuja?")
    assert retrieval["found"] is True
    assert retrieval["mode"] == "travel"
    routes = retrieval["routes"]
    assert any(r["service_tier"] == "Safe" for r in routes)
    assert any(r["service_tier"] == "Lux" for r in routes)

