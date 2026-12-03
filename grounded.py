"""Check support for simple claims in plain-text policy documents."""

import argparse
from dataclasses import dataclass
from pathlib import Path
import re
import sys
from typing import Literal

from examples import EXAMPLES


@dataclass(frozen=True)
class Verdict:
    claim: str
    status: Literal["supported", "unsupported", "contradicted"]
    evidence: str | None


SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+|[\r\n]+")
# Split explicit subject changes after a comma, leaving ordinary lists intact.
CLAUSE_BREAK = re.compile(
    r",\s+and\s+(?=(?:we|you|the team|customers)\b)", re.IGNORECASE
)
MODAL = re.compile(r"\b(?:cannot|can't|can not|can)\b")


def _sentences(text: str) -> list[str]:
    return [part.strip() for part in SENTENCE_BREAK.split(text) if part.strip()]


def _normalize(text: str) -> str:
    text = text.casefold().replace("’", "'")
    text = " ".join(text.split()).removesuffix(".")
    return re.sub(r"\b(?:can't|can not)\b", "cannot", text)


def _opposite(text: str) -> str | None:
    """Flip a single can/cannot while keeping the rest of the claim fixed."""
    matches = list(MODAL.finditer(text))
    if len(matches) != 1 or re.search(r"\bcan\s+(?:only|always|never)\b", text):
        return None
    match = matches[0]
    replacement = "cannot" if match.group() == "can" else "can"
    return text[:match.start()] + replacement + text[match.end():]


def check(reference: str, answer: str) -> list[Verdict]:
    """Return one verdict per detected claim, in answer order.

    Support requires a normalized reference match. Contradiction requires
    a match with the opposite can/cannot wording. Evidence stays verbatim.
    """
    evidence_by_text = {}
    for sentence in _sentences(reference):
        evidence_by_text.setdefault(_normalize(sentence), sentence)

    verdicts = []
    for sentence in _sentences(answer):
        # Keep intact compound claims when the entire sentence is supported.
        evidence = evidence_by_text.get(_normalize(sentence))
        if evidence is not None:
            verdicts.append(Verdict(sentence, "supported", evidence))
            continue
        for claim in CLAUSE_BREAK.split(sentence):
            normalized = _normalize(claim)
            evidence = evidence_by_text.get(normalized)
            if evidence is not None:
                verdicts.append(Verdict(claim, "supported", evidence))
                continue
            conflicting = evidence_by_text.get(_opposite(normalized))
            status = "contradicted" if conflicting is not None else "unsupported"
            verdicts.append(Verdict(claim, status, conflicting))
    return verdicts


def missing_facts(required: str, answer: str) -> list[str]:
    """Return explicitly required statements absent from the answer."""
    stated = set()
    for sentence in _sentences(answer):
        stated.add(_normalize(sentence))
        stated.update(_normalize(clause) for clause in CLAUSE_BREAK.split(sentence))
    return [fact for fact in _sentences(required) if _normalize(fact) not in stated]


def _print_verdicts(reference: str, answer: str, required: str = "") -> None:
    verdicts = check(reference, answer)
    if not verdicts:
        print("No claims detected.")
    for verdict in verdicts:
        print(f"{verdict.status.upper()}  {verdict.claim}")
        if verdict.evidence is not None:
            print(f"           Evidence: {verdict.evidence}")
    for fact in missing_facts(required, answer):
        print(f"MISSING REQUIRED FACT  {fact}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", nargs="?", type=Path, help="UTF-8 policy file")
    parser.add_argument("answer", nargs="?", help="UTF-8 answer file or - to read piped text")
    parser.add_argument("--demo", action="store_true", help="run the built-in examples")
    parser.add_argument("--required", type=Path, help="UTF-8 file with one required fact per line")
    args = parser.parse_args()

    if args.demo:
        if args.reference or args.answer or args.required:
            parser.error("--demo cannot be combined with input files or --required")
        for name, reference, answer, _, required in EXAMPLES:
            print(f"\n{name}")
            _print_verdicts(reference, answer, required)
        return

    if args.reference is None or args.answer is None:
        parser.error("provide a policy file and an answer file or -, or use --demo")
    try:
        reference = args.reference.read_text(encoding="utf-8-sig")
        answer = (
            sys.stdin.read()
            if args.answer == "-"
            else Path(args.answer).read_text(encoding="utf-8-sig")
        )
        required = args.required.read_text(encoding="utf-8-sig") if args.required else ""
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    _print_verdicts(reference, answer, required)


if __name__ == "__main__":
    main()
