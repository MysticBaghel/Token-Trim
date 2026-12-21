"""Recover explicit billing facts without asking the model to estimate money."""

import re
from decimal import Decimal

_NUMBER = r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?"
_USD = re.compile(
    rf"(?:US\$|(?<![\w])\$|\bUSD\s*\$?)\s*({_NUMBER})(?!\w|[.,]\d)"
    rf"|\b({_NUMBER})\s*(?:USD|US dollars?|dollars?)\b",
    re.I,
)
_MONTH = re.compile(r"\bmonthly\b|(?:\bper|\beach|\bevery|\ba|/)\s*(?:month|mo)\b", re.I)
_SPEND = re.compile(
    r"\b(?:spend|spending|spent|expenditure|costs?|bills?|pay|paid|paying|charges?)\b", re.I
)
_EXCLUDE = re.compile(
    r"\b(?:budget|target|limit|cap|goal|saving[s]?|save|could|would|estimated?|"
    r"projected|annual(?:ly)?|yearly|per (?:million|token|request|year)|instead)\b",
    re.I,
)
_CACHE = re.compile(
    r"(?:cache(?:d input| hit)?(?: rate| ratio| share)?|caching|input tokens? (?:are )?cached)"
    r"\s*(?:is|of|at|=|:)?\s*(\d+(?:\.\d+)?)\s*%"
    r"|(\d+(?:\.\d+)?)\s*%\s+(?:(?:of )?(?:(?:our|the|my) )?(?:input )?tokens? "
    r"(?:(?:are|is) )?(?:served from )?|of (?:the )?input (?:is )?)?cache(?:d| hits?)?\b",
    re.I,
)


def enrich(result, text):
    """Never spread an overall invoice across multiple independent lines."""
    lines = result["lines"]
    amounts = set()
    for clause in re.split(r"(?<!\d)\.|\.(?!\d)|[;!?\n]", text):
        if _EXCLUDE.search(clause) or not _MONTH.search(clause):
            continue
        if not _SPEND.search(clause) and not re.search(r"\$[\d,.]+\s*/mo", clause, re.I):
            continue
        for match in _USD.finditer(clause):
            amount = Decimal((match[1] or match[2]).replace(",", ""))
            if amount <= 10**12:
                amounts.add(amount)
    if len(lines) != 1:
        if amounts:
            lines[0]["warnings"].append("Use individual bills for separate workloads.")
        return result
    draft = lines[0]
    fields, sources = draft["fields"], draft["provenance"]
    if len(amounts) == 1:
        fields["monthly_spend"] = float(amounts.pop())
        sources["monthly_spend"] = "explicit"
    elif len(amounts) > 1:
        draft["warnings"].append("Multiple monthly amounts found. Enter your bill manually.")
    hits = {Decimal(m[1] or m[2]) for m in _CACHE.finditer(text)}
    if len(hits) == 1 and max(hits) <= 100:
        fields["cache_hit_share"] = float(hits.pop() / 100)
        sources["cache_hit_share"] = "explicit"
        # A percentage of all input already includes the cacheable fraction.
        if re.search(
            r"%\s+of (?:our |my |the )?input|cached input|input tokens are cached", text, re.I
        ):
            fields["repeated_prefix_share"] = 1
    elif hits:
        fields.pop("cache_hit_share", None)
        sources.pop("cache_hit_share", None)
        draft["warnings"].append("Check the cache percentage and enter it manually.")
    if "cache_hit_share" in fields:
        fields.setdefault("repeated_prefix_share", 1)
        fields["currently_cached"] = fields["cache_hit_share"] > 0
    return result
