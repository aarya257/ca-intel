"""Deterministic routing for cleaned client queries."""
import re
from typing import Literal, NamedTuple


class Classification(NamedTuple):
    category: Literal["notice", "itr", "tds", "other"]
    notice_type: str | None = None


# Match whole phrases so negating a subtype also negates its trailing "notice".
_NOTICE = re.compile(
    r"\b(?:"
    r"(?P<show_cause>show[- ]cause(?: notice)?)|"
    r"(?P<defective_return>defective return(?: notice)?)|"
    r"(?P<demand_notice>demand notice|notice of demand)|"
    r"(?P<scrutiny>scrutiny notice|notice for scrutiny)|"
    r"(?P<reassessment>re[- ]?assessment notice)|"
    r"(?P<penalty>penalty notice|notice of penalty)|"
    r"(?P<intimation>intimation(?: letter| notice)?)|"
    r"(?P<summons>summons)|"
    r"(?P<notice>notices?(?! (?:period|board|pay|from (?:my |the )?landlord)\b))"
    r")\b"
)
_NEGATED = re.compile(
    r"\b(?:no|without|never|not|didn't|haven't|hasn't|hadn't)"
    r"(?: (?:yet )?(?:get|got|received?|issued?|been issued))?"
    r"(?: (?:a|an|any|the))?(?: (?:income tax|tds|tax|itr))? $"
)
_NOT_RECEIVED = re.compile(
    r" (?:(?:was|is|has been) not|has not been|wasn't|isn't|not) (?:yet )?(?:received|issued)\b"
)
_TDS = re.compile(
    r"\b(?:tds|tax (?:deducted|deduction) at source|tax deducted from salary|"
    r"form[ -]?(?:16a|24q|26q|27q)|withholding tax)\b"
)
_ITR = re.compile(r"\b(?:itr|income[- ]tax returns?|tax return filing)\b")
_GENERIC_RETURN = re.compile(r"\b(?:revised|belated|filed(?: my| our| a| the)?) returns?\b")
_OTHER_RETURN = re.compile(r"\b(?:gst|vat|gstr)\b")
_FILING = re.compile(
    r"\b(?:e[- ]?)?(?:file|filing|revise|revising|submit|submitting)"
    r" (?:my |our |an? |the )?(?:itr|(?:(?:income[- ])?tax )?returns?)\b"
)


def classify_query(text: str) -> Classification:
    """Prefer a specific document, then explicit filing intent, then topic."""
    text = " ".join(text.casefold().replace("\u2019", "'").split())
    generic_notice = False
    for match in _NOTICE.finditer(text):
        if _NEGATED.search(text[:match.start()]) or _NOT_RECEIVED.match(text, match.end()):
            continue
        if match.lastgroup == "notice":
            generic_notice = True
        elif match.lastgroup:
            return Classification("notice", match.lastgroup.replace("_", " "))
    if generic_notice:
        return Classification("notice", "notice")
    # A generic "return" may refer to TDS or GST. Require explicit ITR
    # wording to prioritize filing over those topics.
    filing = _FILING.search(text)
    if filing and _ITR.search(filing.group()):
        return Classification("itr")
    if _TDS.search(text):
        return Classification("tds")
    if _ITR.search(text) or ((filing or _GENERIC_RETURN.search(text)) and not _OTHER_RETURN.search(text)):
        return Classification("itr")
    return Classification("other")


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Classify a query or run a sample.")
    parser.add_argument("query", nargs="?", help="Query text in quotes")
    query = parser.parse_args().query
    if query is None:
        query = "I received a scrutiny notice after filing my ITR."
        print("Sample query:", query)
    print(json.dumps(classify_query(query)._asdict(), indent=2))
