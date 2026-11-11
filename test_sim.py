#!/usr/bin/env python3
"""Sim tests for delayed-payment-interest-calculator (no server, no LLM).

Run: python3 test_sim.py
Acceptance: Rs 1,00,000 at 18% for 41 days (1 Oct -> 11 Nov 2026)
= 100000*0.18*41/365 = 2021.92.
"""
import sys

import interest_engine

PASSED = 0
FAILED = []


def check(name, cond, extra=""):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILED.append("%s %s" % (name, extra))


def main():
    r = interest_engine.build(interest_engine.parse_inputs({
        "amount": 100000, "rate_percent": 18,
        "due_date": "2026-10-01", "as_of_date": "2026-11-11"}))
    check("days 41", r["days_overdue"] == 41, str(r["days_overdue"]))
    check("interest 2021.92", abs(r["interest"] - 2021.92) < 0.01,
          str(r["interest"]))
    check("total 102021.92", abs(r["total_due"] - 102021.92) < 0.01,
          str(r["total_due"]))
    # same day -> 0 interest
    r = interest_engine.build(interest_engine.parse_inputs({
        "amount": 100000, "rate_percent": 18,
        "due_date": "2026-10-01", "as_of_date": "2026-10-01"}))
    check("same day 0", r["days_overdue"] == 0 and r["interest"] == 0)
    # custom rate 12%: 50000*0.12*30/365 = 493.15
    r = interest_engine.build(interest_engine.parse_inputs({
        "amount": 50000, "rate_percent": 12,
        "due_date": "2026-10-01", "as_of_date": "2026-10-31"}))
    check("12% 30 days 493.15", abs(r["interest"] - 493.15) < 0.01,
          str(r["interest"]))
    # rate omitted -> default 18
    r = interest_engine.build(interest_engine.parse_inputs({
        "amount": 100000, "due_date": "2026-10-01",
        "as_of_date": "2026-11-11"}))
    check("default rate 18", r["inputs"]["rate_percent"] == 18.0
          and abs(r["interest"] - 2021.92) < 0.01)
    # rate 0 -> 0 interest
    r = interest_engine.build(interest_engine.parse_inputs({
        "amount": 100000, "rate_percent": 0,
        "due_date": "2026-10-01", "as_of_date": "2026-11-11"}))
    check("rate 0 -> 0 interest", r["interest"] == 0)
    # validation
    for bad, why in [
            ({"amount": 0, "rate_percent": 18, "due_date": "2026-10-01",
              "as_of_date": "2026-11-11"}, "amount 0"),
            ({"amount": -5, "rate_percent": 18, "due_date": "2026-10-01",
              "as_of_date": "2026-11-11"}, "amount -ve"),
            ({"amount": 100, "rate_percent": 101, "due_date": "2026-10-01",
              "as_of_date": "2026-11-11"}, "rate 101"),
            ({"amount": 100, "rate_percent": 18, "due_date": "2026-10-01",
              "as_of_date": "2026-09-30"}, "as_of before due"),
            ({"amount": 100, "rate_percent": 18, "due_date": "01-10-2026",
              "as_of_date": "2026-11-11"}, "bad date format"),
            ("not a dict", "non-dict payload"),
    ]:
        try:
            interest_engine.parse_inputs(bad)
            check("reject: " + why, False, "no ValueError")
        except ValueError:
            check("reject: " + why, True)
    # export renders + rate-is-user-input footnote present
    r = interest_engine.build(interest_engine.parse_inputs({
        "amount": 100000, "rate_percent": 18,
        "due_date": "2026-10-01", "as_of_date": "2026-11-11"}))
    md = interest_engine.export_text(r, "md")
    check("export md has 2,021.92", "2,021.92" in md, md[:200])
    check("footnote: rate is your input", "YOUR input" in md)
    txt = interest_engine.export_text(r, "txt")
    check("export txt has total", "102,021.92" in txt)
    print("%d passed, %d failed" % (PASSED, len(FAILED)))
    for f in FAILED:
        print("FAIL:", f)
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
