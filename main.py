from core.optimizition import run_optimization
import json

with open('date/people.json', 'r', encoding='utf-8') as f:
    people_dir=json.load(f)
run_optimization(people_dir)
