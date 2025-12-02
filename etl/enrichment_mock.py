import time

_cache = {}

def enrich_with_api(df, mock):
    out = []
    for _, row in df.iterrows():
        ein = row["ein"]
        if ein not in _cache:
            time.sleep(0.05)  # simulate latency
            _cache[ein] = mock.get(str(ein), {})
        enriched = {**row.to_dict(), **_cache[ein]}
        out.append(enriched)
    return df.__class__(out)
