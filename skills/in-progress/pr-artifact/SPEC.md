# Spec format

One JSON file per page. Text fields accept `` `code` `` and `[text](https://...)`; everything else is escaped. The example is made up.

```json
{
  "lang": "en",
  "repo": "acme/order-service",
  "pr": 18,
  "commit": "<full 40-character SHA of the PR head>",
  "date": "2026-12-22",
  "title": "A timed-out payment is now retried once",
  "lead": "Two or three sentences: the problem, what the PR does, what stays the same.",
  "contrast": {
    "before": ["Payment times out", "Order fails"],
    "after": ["Payment times out", { "text": "First attempt?", "small": "No: the order fails", "key": true }, "Yes: try again"]
  },
  "simulator": {
    "title": "Step through a payment",
    "help": "\"Calls\" are requests to the payment provider.",
    "layout": "flow",
    "groups": ["Main cases", "Edge cases"],
    "start": "timeout",
    "cases": [
      {
        "id": "timeout",
        "group": 0,
        "name": "Provider times out",
        "intro": "The case this PR exists for.",
        "steps": [
          {
            "title": "The provider does not answer",
            "text": "The request passes the 5 s limit.",
            "before": {
              "flag": "Order lost",
              "cards": [
                { "name": "`OrderWorker`", "sub": "Gives up", "state": "bad" },
                { "name": "Payment provider", "sub": "No answer", "state": "wait", "badge": "external" }
              ],
              "facts": { "Order": "`FAILED`", "Calls": ["`POST /payments`"] },
              "note": "The customer has to order again."
            },
            "after": {
              "cards": [{ "name": "`OrderWorker`", "sub": "Tries again", "state": "load" }],
              "facts": { "Order": "`PENDING`", "Calls": ["`POST /payments`", "`POST /payments`"] }
            },
            "evidence": "Tested: \"retries once after a timeout\".",
            "stop": 1
          }
        ]
      }
    ]
  },
  "tour": {
    "title": "Code tour in one stop",
    "help": "Skip the generated mocks.",
    "stops": [
      {
        "title": "One retry, then give up",
        "text": "Why the code is this way, in one to three sentences.",
        "path": "src/payment/retry.go",
        "from": 40,
        "to": 52,
        "highlight": [44],
        "more": [{ "path": "src/payment/config.go", "from": 8, "to": 9 }]
      }
    ]
  },
  "closing": { "title": "Before it ships", "text": ["Merge it after [PR 17](https://github.com/acme/order-service/pull/17)."] }
}
```

- **`lang`**: `en` or `pt`. Sets the buttons and labels; you write the rest in the same language.
- **`contrast`** (optional): the change in one strip, two to four short items a side. `key` marks the item that is new.
- **`simulator`** (optional): `layout` is `stack` (cards lie on top of each other, first on top: screens, layers) or `flow` (cards linked by arrows, in order: services, stages). `groups` is optional; a case's `group` is its index there. `start` is the case shown first, normally the one the PR exists for.
- **A step** has either `same`, or both `before` and `after`. Each side takes `cards`, `facts`, `flag` (a two or three word label) and `note`, all optional. Keep the same facts, in the same order, in every step, so the eye catches what moved; an empty list shows as "None". `evidence` is required. `stop` links to a code stop by number.
- **A card's `state`** draws its icon: `wait` (not started), `load` (working), `ok`, `bad`. Without one it is a plain card. Always put the state in words in `sub` too.
- **A tour stop**'s lines are those of `path` at `commit`; the page copies the code from there. `highlight` lists line numbers in the file. `more` adds links without excerpts. Keep an excerpt under about 20 lines.
