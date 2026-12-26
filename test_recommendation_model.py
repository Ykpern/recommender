from recommendation_model import recommend, similarity
assert similarity(['a'], ['a']) == 1
assert similarity([], ['a']) == 0
items = [{'title': 'Networks', 'tags': ['network']}, {'title': 'Python API', 'tags': ['python', 'api']}]
assert recommend(items, ['python'])[0]['title'] == 'Python API'
print('3 checks passed')
