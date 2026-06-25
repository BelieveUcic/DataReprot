import json
import os

class QueryManager:
    def __init__(self):
        self.queries_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'data', 'saved_queries.json')
        os.makedirs(os.path.dirname(self.queries_path), exist_ok=True)
    
    def save_query(self, name, query, description=""):
        queries = self.load_queries()
        queries[name] = {
            'name': name,
            'query': query,
            'description': description
        }
        with open(self.queries_path, 'w', encoding='utf-8') as f:
            json.dump(queries, f, ensure_ascii=False, indent=2)
        return True
    
    def load_queries(self):
        if os.path.exists(self.queries_path):
            with open(self.queries_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def delete_query(self, name):
        queries = self.load_queries()
        if name in queries:
            del queries[name]
            with open(self.queries_path, 'w', encoding='utf-8') as f:
                json.dump(queries, f, ensure_ascii=False, indent=2)
            return True
        return False
