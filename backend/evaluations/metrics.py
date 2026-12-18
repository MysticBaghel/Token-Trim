"""Paired metrics. Human reviewers label claim and key-point counts."""

from collections import Counter


def ratio(n, d):
    return n / d if d else 0.0


def macro(rows, side, labels):
    def f1(label):
        tp = sum(r[side] == r["gold"] == label for r in rows)
        return ratio(2 * tp, sum(int(r[side] == label) + int(r["gold"] == label) for r in rows))

    return sum(map(f1, labels)) / len(labels)


def fields(rows, side):
    tp = predicted = gold = 0
    for row in rows:
        answer = row[side]
        target = row["gold"]
        gold += len(target)
        if isinstance(answer, dict):
            predicted += len(answer)
            tp += sum(k in target and target[k] == v for k, v in answer.items())
    return ratio(2 * tp, gold + predicted)


def average(rows, fn):
    return sum(map(fn, rows)) / len(rows)


def metrics(task, rows, side, labels, critical):
    exact = average(rows, lambda r: r[side] == r["gold"])
    if task == "classification":
        positives = [r for r in rows if r["gold"] == critical]
        return dict(
            macro_f1=macro(rows, side, labels),
            recall=average(positives, lambda r: r[side] == critical),
        )
    if task == "extraction":

        def schema(r):
            a = r[side]
            return (
                isinstance(a, dict)
                and a.keys() == r["gold"].keys()
                and all(type(a[k]) is type(v) for k, v in r["gold"].items())
            )

        return dict(field_f1=fields(rows, side), exact=exact, schema=average(rows, schema))
    if task == "summarisation":

        def score(r, key):
            a = r[side]
            if key == "brevity":
                return a["words"] <= r["gold"]["limit"] and a["words"] > 0
            n, d = (
                (a["supported"], a["claims"])
                if key == "faithfulness"
                else (a["covered"], r["gold"]["points"])
            )
            if not 0 <= n <= d:
                raise ValueError("Invalid annotation counts")
            return ratio(n, d)

        return {
            k: average(rows, lambda r: score(r, k)) for k in ("faithfulness", "coverage", "brevity")
        }
    return dict(exact=exact)


def strata(rows, task):
    groups = Counter(r["gold"] for r in rows) if task == "classification" else {}
    return {k: [r for r in rows if r["gold"] == k] for k in groups} if groups else {"all": rows}
