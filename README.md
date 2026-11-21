# Delayed Payment Interest Calculator

Built by [VisionQuantech](https://visionquantech.com) — AI agents, apps & tools for small businesses.

Interest on overdue receivables: amount x rate x days / 365.

## Run

```bash
python3 app.py            # http://localhost:8000
PORT=9001 python3 app.py  # custom port
```

Stdlib only. No keys, no sign-in, nothing uploaded.

## Tests

```bash
python3 test_sim.py    # engine tests, no server
python3 test_live.py   # live-server HTTP tests
```

## Rules

- Interest = overdue amount x rate x days overdue / 365 (simple interest, 365-day year). Days = as-of date minus due date; on or before the due date the interest is zero.
- **The rate is a USER INPUT (default 18% p.a.).** 18% is shown only as a common commercial assumption — it is **NOT** a legal rule.
- The lawful rate depends on the contract, the MSME Samadhaan scheme (if applicable) or a court/arbitration order. Check the contract before claiming interest.
- Estimate only — not legal advice.