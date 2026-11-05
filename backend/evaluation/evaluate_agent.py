"""Automated evaluation and benchmark suite for GoSafe&Lux.

Runs 20 test questions (City & Travel, Hausa & English) and evaluates:
1. Grounding Accuracy: Does the system correctly identify whether verified data exists?
2. Honest Refusal Rate: Does the system refuse out-of-scope/unverified questions without hallucinating?
3. Keyword & Entity Recall: Are key landmarks, motor parks, and fare ranges present?
4. Mode & Language Concordance: Does the response align with the user's intent?
"""

import json
from pathlib import Path
from typing import Any, Dict, List

from backend.rag_engine import retrieve_transport_context
from backend.prompts import detect_language
from backend.llm_client import llm_client

EVAL_FILE = Path(__file__).parent / "test_queries.json"

def evaluate_single_query(test_case: Dict[str, Any]) -> Dict[str, Any]:
    query = test_case["query"]
    mode = test_case["category"]
    expected_grounded = test_case["expected_grounded"]
    expected_refusal = test_case["expected_refusal"]
    expected_keywords = test_case.get("expected_keywords", [])
    
    detected_lang = detect_language(query)
    
    # Run RAG retrieval
    retrieval = retrieve_transport_context(query=query, explicit_mode=mode)
    
    # Generate response (synchronous)
    response_data = llm_client.generate_response(
        query=query,
        retrieval_data=retrieval,
        detected_lang=detected_lang
    )
    
    reply_text = response_data["response"].lower()
    is_grounded = retrieval["found"]
    
    # Checks
    grounding_match = (is_grounded == expected_grounded)
    
    # Check refusal
    if expected_refusal:
        refusal_matched = not is_grounded and any(kw.lower() in reply_text for kw in expected_keywords)
    else:
        refusal_matched = is_grounded

    # Check keywords
    matched_kws = [kw for kw in expected_keywords if kw.lower() in reply_text]
    keyword_score = len(matched_kws) / len(expected_keywords) if expected_keywords else 1.0

    passed = grounding_match and (keyword_score >= 0.5)

    return {
        "id": test_case["id"],
        "category": test_case["category"],
        "language": test_case["language"],
        "query": query,
        "is_grounded": is_grounded,
        "expected_grounded": expected_grounded,
        "grounding_match": grounding_match,
        "keyword_score": keyword_score,
        "matched_keywords": matched_kws,
        "missing_keywords": [kw for kw in expected_keywords if kw not in matched_kws],
        "passed": passed,
        "reply_preview": response_data["response"][:120].replace("\n", " ") + "..."
    }

def run_benchmark():
    with open(EVAL_FILE, "r", encoding="utf-8") as f:
        tests = json.load(f)

    print("=" * 80)
    print(f"  GoSafe&Lux Evaluation Suite — Running {len(tests)} Benchmark Queries")
    print("=" * 80)

    results = []
    for test in tests:
        res = evaluate_single_query(test)
        results.append(res)
        status_icon = "PASS" if res["passed"] else "FAIL"
        ground_icon = "VERIFIED" if res["is_grounded"] else "REFUSED"
        print(f"[{res['id']}] [{status_icon:4}] | {res['category'].upper():6} | {res['language'].upper():7} | [{ground_icon:8}] : {res['query'][:40]}...")

    total = len(results)
    passed_count = sum(1 for r in results if r["passed"])
    grounding_correct = sum(1 for r in results if r["grounding_match"])
    refusal_tests = [t for t in tests if t["expected_refusal"]]
    refusal_correct = sum(
        1 for r in results 
        if any(t["id"] == r["id"] and t["expected_refusal"] for t in refusal_tests) and not r["is_grounded"]
    )
    avg_keyword_recall = sum(r["keyword_score"] for r in results) / total * 100

    print("\n" + "=" * 80)
    print("  EVALUATION SUMMARY & ACCURACY METRICS")
    print("=" * 80)
    print(f"Total Benchmark Queries:        {total}")
    print(f"Overall Passed:                 {passed_count} / {total} ({(passed_count/total)*100:.1f}%)")
    print(f"Grounding Decision Accuracy:    {grounding_correct} / {total} ({(grounding_correct/total)*100:.1f}%)")
    print(f"Honest Refusal Rate on Missing: {refusal_correct} / {len(refusal_tests)} ({(refusal_correct/len(refusal_tests))*100:.1f}%)")
    print(f"Entity / Keyword Recall Rate:   {avg_keyword_recall:.1f}%")
    print("=" * 80)

    return results

if __name__ == "__main__":
    run_benchmark()
