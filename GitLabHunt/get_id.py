import requests

TOKEN = "glpat-iltl1dsjjj-2ABaMJKWn7G86MQp1OmttczIwCw.01.1217gx9x9"
PROJECT_PATH = "mrnoboddy/ramedivenus-project"

url = f'https://gitlab.com/api/v4/projects/{PROJECT_PATH.replace("/", "%2F")}'
headers = {'PRIVATE-TOKEN': TOKEN}

r = requests.get(url, headers=headers)

if r.status_code == 200:
    project_id = r.json().get('id')
    print(f"SUCCESS - Project ID: {project_id}")
    
    # Save it
    with open('GitLabHunt/project_id.txt', 'w') as f:
        f.write(str(project_id))
else:
    print(f"FAILED - Status: {r.status_code}")
    print(r.text)
