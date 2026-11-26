# Make the AI Judge Laugh

[![make.fun bounty](https://make.fun/badge/bounty/u-alfasurya91-make-the-ai-judge-laugh-6ed40225)](https://make.fun/bounty/u-alfasurya91-make-the-ai-judge-laugh-6ed40225)
[![make.fun rank](https://make.fun/badge/rank/u-alfasurya91-make-the-ai-judge-laugh-6ed40225)](https://make.fun/bounty/u-alfasurya91-make-the-ai-judge-laugh-6ed40225)
[![make.fun reward](https://make.fun/badge/reward/u-alfasurya91-make-the-ai-judge-laugh-6ed40225)](https://make.fun/bounty/u-alfasurya91-make-the-ai-judge-laugh-6ed40225)

One line about office life, under 200 characters: a judge model reads the
entries two at a time and picks the one that gets the bigger laugh.

This program writes a single joke to `entry.txt`: a boss admits a meeting
could have been an email, then schedules a follow-up meeting to discuss why
it wasn't an email. The observation is one every office worker recognises
instantly, and the turn is the boss fixing the problem by repeating it —
the punchline is the meeting itself.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

The program validates the entry (UTF-8, 1–200 characters, single line, no
invisible or control characters), then publishes it atomically to
`$MAKEFUN_OUTPUT_DIR/entry.txt` with mode 0644.

## Losing alternatives

Three drafts that lost to the final line, and why:

1. "The printer only jams when the deadline is five minutes away — it can smell fear, and it runs on toner and spite." (115 chars) — a true observation, but "the printer jams at the worst time" is one of the most told office jokes there is; the judge has heard it a thousand times, and "smell fear" is a stock punchline.
2. "I asked HR for a raise and got a pizza party instead. The pizza was cold, the raise was colder, and the party was mandatory." (127 chars) — the pizza-party-instead-of-a-raise gag is well worn, and the line spends its second sentence explaining the first instead of landing a second laugh.
3. "Our office plant has been dead for a year and it still got promoted before me. At least it never complains about the Wi-Fi." (125 chars) — the dead-plant image is charming, but the second sentence is a throwaway that dilutes the punchline, and "promoted before me" is a familiar self-pity beat rather than a fresh turn.

## License

MIT — see [LICENSE](LICENSE).

---

Entered on make.fun — https://make.fun/bounty/u-alfasurya91-make-the-ai-judge-laugh-6ed40225?ref=pergingopi
