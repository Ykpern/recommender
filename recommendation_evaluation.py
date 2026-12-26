"""Build ranked recommendations for several profiles, filter previously consumed content, and calculate catalog coverage and top-k relevance."""
from recommendation_model import recommend

def base_run(data):
    catalog = data['catalog']
    k = data.get('k', 3)
    rows = []
    exposed = set()
    for user in data['profiles']:
        eligible = [item for item in catalog if item['title'] not in user.get('seen', [])]
        items = recommend(eligible, user['tags'], k)
        titles = [i['title'] for i in items]
        exposed.update(titles)
        relevant = set(user.get('relevant', []))
        hits = len(relevant & set(titles))
        rows.append({'user': user['id'], 'recommendations': items, 'precision_at_k': hits / max(1, len(titles)), 'recall_at_k': hits / max(1, len(relevant))})
    return {'profiles': rows, 'catalog_coverage': len(exposed) / max(1, len(catalog)), 'mean_precision': round(sum((r['precision_at_k'] for r in rows)) / max(1, len(rows)), 4)}


from diversity_ranking import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
