"""Google Analytics: a two-operator filter language for reports.

From the Google connector (tools_analytics.py), where `_filter_expr` is nested inside the
module's register function. It is lifted to the top level here, unchanged, so it can be
tested. An agent writes `pagePath=~/champions` or `country==Canada`; the GA4 Data API
wants a nested filter expression.
"""


def _filter_expr(filters: list[str]):
    exprs = []
    for f in filters:
        if "=~" in f:
            name, val = f.split("=~", 1)
            mt = "CONTAINS"
        elif "==" in f:
            name, val = f.split("==", 1)
            mt = "EXACT"
        else:
            raise ValueError(f"Filter '{f}' must be 'name==value' or 'name=~text'")
        exprs.append({"filter": {"fieldName": name.strip(),
                                 "stringFilter": {"value": val.strip(), "matchType": mt}}})
    if not exprs:
        return None
    return exprs[0] if len(exprs) == 1 else {"andGroup": {"expressions": exprs}}
