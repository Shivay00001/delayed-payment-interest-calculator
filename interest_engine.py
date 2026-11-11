#!/usr/bin/env python3
"""Delayed Payment Interest Calculator — 270 item #179.

Interest on overdue receivables: amount x rate x days / 365.
The rate is a USER INPUT (default 18% p.a. shown in the UI as a
common commercial assumption, clearly labelled user-changeable).
18% is NOT presented as a legal rule: the lawful rate depends on
the contract / MSME Samadhaan / court order, and this tool makes
no claim about it. Days = as-of date minus due date; a payment
on or before the due date earns no interest.
"""
import datetime

DEFAULT_RATE = 18.0


def _parse_date(value, field):
    if not isinstance(value, str):
        raise ValueError("%s must be a YYYY-MM-DD date string" % field)
    try:
        return datetime.date.fromisoformat(value.strip())
    except ValueError:
        raise ValueError("%s must be a valid YYYY-MM-DD date" % field)


def _num(value, field, minimum=None, maximum=None):
    try:
        n = float(value)
    except (TypeError, ValueError):
        raise ValueError("%s must be a number" % field)
    if n != n or n in (float("inf"), float("-inf")):
        raise ValueError("%s must be a finite number" % field)
    if minimum is not None and n < minimum:
        raise ValueError("%s must be >= %s" % (field, minimum))
    if maximum is not None and n > maximum:
        raise ValueError("%s must be <= %s" % (field, maximum))
    return n


def parse_inputs(payload):
    if not isinstance(payload, dict):
        raise ValueError("payload must be an object")
    amount = _num(payload.get("amount"), "amount", minimum=0)
    if amount <= 0:
        raise ValueError("amount must be > 0")
    rate = payload.get("rate_percent")
    rate = DEFAULT_RATE if rate in (None, "") else _num(
        rate, "rate_percent", minimum=0, maximum=100)
    due = _parse_date(payload.get("due_date"), "due_date")
    as_of_raw = payload.get("as_of_date")
    as_of = _parse_date(as_of_raw, "as_of_date") if as_of_raw else \
        datetime.date.today()
    if as_of < due:
        raise ValueError("as_of_date is before due_date — nothing is overdue")
    return {"amount": amount, "rate_percent": rate, "due_date": due,
            "as_of_date": as_of}


def build(inp):
    amount = inp["amount"]
    rate = inp["rate_percent"]
    days = (inp["as_of_date"] - inp["due_date"]).days
    interest = round(amount * rate / 100.0 * days / 365.0, 2) if days > 0 else 0.0
    total = round(amount + interest, 2)
    return {
        "title": "Delayed payment interest — Rs %s on Rs %s, %d day(s) "
                 "overdue at %g%% p.a." % (_inr(interest), _inr(amount),
                                           days, rate),
        "inputs": {
            "amount": amount,
            "rate_percent": rate,
            "due_date": inp["due_date"].isoformat(),
            "as_of_date": inp["as_of_date"].isoformat(),
        },
        "days_overdue": days,
        "interest": interest,
        "total_due": total,
        "formula": "Rs %s x %g%% x %d/365" % (_inr(amount), rate, days),
        "breakdown": [
            "Overdue amount (principal): Rs %s" % _inr(amount),
            "Rate: %g%% p.a. (YOUR input — see note below)" % rate,
            "Days overdue: %d (due %s to %s)"
            % (days, inp["due_date"].isoformat(),
               inp["as_of_date"].isoformat()),
            "Interest: Rs %s" % _inr(interest),
            "Total due (principal + interest): Rs %s" % _inr(total),
        ],
        "footnotes": [
            "The rate is YOUR input. 18% p.a. is shown only as a common "
            "commercial assumption — it is NOT a legal rule.",
            "The lawful rate depends on your contract, the MSME "
            "Samadhaan scheme (if applicable) or a court/arbitration "
            "order. Check the contract before claiming interest.",
            "Simple interest, 365-day year. Estimate only — not legal "
            "advice.",
        ],
    }


def _inr(n):
    return "{:,.2f}".format(n)


def export_text(result, fmt):
    lines = []
    if fmt == "md":
        lines.append("# " + result["title"])
        lines.append("")
        lines.append("**Formula:** %s" % result["formula"])
        lines.append("**Interest:** Rs %s" % _inr(result["interest"]))
        lines.append("**Total due:** Rs %s" % _inr(result["total_due"]))
        lines.append("")
        lines.append("## Breakdown")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        lines.append("## Notes")
        for f in result["footnotes"]:
            lines.append("- " + f)
    else:
        lines.append(result["title"])
        lines.append("Formula: %s" % result["formula"])
        lines.append("Interest: Rs %s" % _inr(result["interest"]))
        lines.append("Total due: Rs %s" % _inr(result["total_due"]))
        lines.append("")
        for b in result["breakdown"]:
            lines.append("- " + b)
        lines.append("")
        for f in result["footnotes"]:
            lines.append("- " + f)
    return "\n".join(lines) + "\n"
