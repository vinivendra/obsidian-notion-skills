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
  "architecture": {
    "title": "Who takes part",
    "help": "Only the services on this path.",
    "start": "worker",
    "nodes": [
      { "id": "queue", "col": 1, "row": 1, "name": "`orders` queue", "sub": "SQS", "text": "Holds the order until the worker finishes." },
      { "id": "worker", "col": 2, "row": 1, "name": "`OrderWorker`", "sub": "Lambda", "change": "changed", "text": "Now tries twice.", "stop": 1 },
      { "id": "provider", "col": 2, "row": 2, "name": "Payment provider", "sub": "external", "text": "Not changed." }
    ],
    "edges": [
      { "from": "queue", "to": "worker", "label": "order" },
      { "from": "worker", "to": "provider", "label": "POST /payments", "both": true }
    ]
  },
  "sequences": [
    {
      "title": "One payment that times out",
      "text": "The new path only.",
      "participants": [{ "id": "w", "name": "OrderWorker", "change": "changed" }, { "id": "p", "name": "Payment provider" }],
      "messages": [
        { "from": "w", "to": "p", "text": "`POST /payments`" },
        { "divider": "5 s pass" },
        { "from": "w", "to": "w", "text": "first attempt?", "change": "new" },
        { "from": "w", "to": "p", "text": "same request, same key", "change": "new" },
        { "from": "p", "to": "w", "text": "201", "reply": true }
      ],
      "evidence": "Tested: \"retries once after a timeout\".",
      "stop": 1
    }
  ],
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
- **`architecture`** (optional): a map of clickable components; the panel under it shows the selected one's `text`. You place each node on a grid with `col` and `row`, counted from 1. Up to three columns fit without scrolling, so grow downwards. The build stops when an arrow would run over another node or a label does not fit: move the node, or shorten the label and put the detail in the node's `text`. Use one edge per pair, with `both` when it goes both ways.
- **`sequences`** (optional): a list of diagrams. Messages are numbered and drawn in order. A message to oneself is a decision or an internal step; `reply` draws a dashed line; a `divider` marks time passing or a new phase. Up to four participants fit without scrolling.
- **`change`**, on nodes, edges, participants and messages: `new`, `changed` or `removed`. Leave it out for what stays the same.
- **A tour stop**'s lines are those of `path` at `commit`; the page copies the code from there. `highlight` lists line numbers in the file. `more` adds links without excerpts. Keep an excerpt under about 20 lines.
- **`review`** (optional, private; when to use it is in SKILL.md): left out of `--public` builds. A page may have only `title`, `lead` and `review`, without a tour or a closing.

```json
"review": {
  "title": "My concerns",
  "lead": "Two concerns. The first could charge a customer twice.",
  "points": [
    { "title": "Does the retry reuse the key?", "kind": "question", "text": [
        "When a payment times out, we do not know whether the provider charged the customer or not: the answer was lost, not necessarily the payment. That is why the provider asks for a key with each request. Two requests with the same key count as one payment.",
        "This PR sends the request a second time, but the key seems to be created inside the function that is repeated, so each attempt would carry a new one. If the first attempt did go through, the provider would see a second, separate payment."
      ], "why": "A customer could be charged twice for one order.", "path": "src/payment/retry.go", "from": 44, "to": 48, "highlight": [45] },
    { "title": "No alarm on the retry queue", "kind": "change request", "text": ["One or two paragraphs, as above."], "where": "outside the diff: `infra/alarms.ts`" }
  ],
  "verified": ["What was confirmed, and how."],
  "unverified": ["What could not be confirmed, and why."]
}
```

  Points are numbered P1, P2... in order. `text` is a list of paragraphs, and the build rejects a point with under 50 words in it. `why` is the consequence in one sentence. Each point has `path` with lines, or `where` in words when it is not in one place in the code.
