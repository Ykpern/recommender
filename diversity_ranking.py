"""Relevance-diversity reranking with catalog coverage and exclusions."""

from recommendation_model import similarity

def rank(catalog,preferences,seen,k,diversity=.35):
    remaining=[item for item in catalog if item["title"] not in seen]
    selected=[]
    while remaining and len(selected)<k:
        def score(item):
            relevance=similarity(item["tags"],preferences)
            overlap=max((similarity(item["tags"],x["tags"]) for x in selected),default=0)
            return (1-diversity)*relevance-diversity*overlap
        best=max(remaining,key=lambda item:(score(item),item["title"]))
        selected.append(best); remaining.remove(best)
    return [x["title"] for x in selected]

def analyze(data):
    selected=set()
    rows=[]
    for profile in data["profiles"]:
        items=rank(data["catalog"],profile["tags"],profile["seen"],data["k"])
        selected.update(items)
        rows.append({"profile":profile["id"],"recommendations":items,"hits":len(set(items)&set(profile["relevant"]))})
    return {"profiles":rows,"coverage":len(selected)/max(1,len(data["catalog"]))}
