# Grounded or not

A small deterministic checker for plain-text support policies. It prints a verdict
for each detected claim and quotes the reference for support or contradiction.
It can also flag required facts that the answer leaves out.

## Quick start

Run these commands from the repository root with Python 3.10 or newer.
The project uses only the Python standard library.

```sh
python grounded.py --demo
```

The demo includes supported, unsupported, mixed, contradicted, and off-topic
answers. The mixed case shows a correct 30-day return window, an invented
promise to send a prepaid label, and an omitted fact about who pays for shipping.

## Check an answer

The included text files reproduce the mixed case:

```sh
python grounded.py policy.txt answer.txt
python grounded.py policy.txt answer.txt --required required.txt
```

To check your own UTF-8 text files, pass their paths in the same order. The
optional `--required` file lists the facts that must appear for the specific
question, one per line. The reviewer chooses those facts because a policy can
contain many rules unrelated to the question. The second command adds
`MISSING REQUIRED FACT  Customers pay return shipping.` to the two claim
verdicts.

Use `-` as the answer argument to read from standard input. For example, in
PowerShell:

```powershell
'Customers pay return shipping.' | python grounded.py policy.txt -
```

That command prints `SUPPORTED` and quotes the matching policy sentence.
Run `python grounded.py --help` for the command-line options.

## Results

| Output | Meaning |
| --- | --- |
| `SUPPORTED` | The claim matches a normalized policy sentence. The output quotes the original sentence. |
| `CONTRADICTED` | A limited `can`/`cannot` reversal matches a policy sentence. The output quotes the conflicting sentence. |
| `UNSUPPORTED` | The checker found no evidence under either rule. The off-topic example receives this verdict. |
| `MISSING REQUIRED FACT` | A supplied required statement has no match in the answer. This is a separate completeness check. |

In Python, import `check(reference, answer)` from `grounded` and pass two
strings. It returns a list of `Verdict` objects in answer order, each with
`claim`, `status`, and `evidence` fields. Evidence is `None` for unsupported
claims. Use `missing_facts(required, answer)` to get the omitted statements.

## How it works

The checker splits on sentence endings and line breaks. It also splits a narrow
form of compound sentence, such as “X, and we'll do Y,” when the full sentence
has no match. Each claim must match a whole reference sentence after normalizing
case, whitespace, apostrophes, the final period, and variants of “cannot.”
A single `can`/`cannot` flip can produce a contradiction when the remaining
wording matches. The omission check looks for each required statement among the
same sentence and clause units in the answer.

## Verify

```sh
python -m unittest -v
```

Expect three passing tests. They cover the five demo cases, changes to the
return window and conditions, and present versus negated required facts. For a
manual check in PowerShell, change the start of the return window:

```powershell
'Unopened items can be returned within 30 days of purchase.' | python grounded.py policy.txt -
```

Expect `UNSUPPORTED`. The policy starts the window at delivery.

## Limitations

The checker can flag “Buyers cover the cost of return
shipping” as missing even if it conveys “Customers pay return shipping.” It can
also mark a 60-day answer unsupported for a 30-day policy because contradiction
detection only covers explicit modal negation. Sentence splitting can misread
abbreviations, and the checker cannot track conditions across sentences.

With more time, I'd build a labeled set of paraphrases and near misses before
adding matching rules. That would show whether each rule recovers valid claims
while still rejecting changes to the policy.
