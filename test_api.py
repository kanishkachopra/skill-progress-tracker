import requests

response = requests.post("http://localhost:8000/api/skills", json={"name": "Test", "category": "Test", "goal_count": 5})
print("Create:", response.status_code, response.json())
skill_id = response.json()["id"]

response = requests.delete(f"http://localhost:8000/api/skills/{skill_id}")
print("Delete:", response.status_code, response.json())
