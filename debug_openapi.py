from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)
openapi = client.get('/openapi.json').json()
post = openapi['paths']['/upload']['post']
print('requestBody:')
print(post['requestBody'])
print('\nmultipart schema:')
print(post['requestBody']['content']['multipart/form-data']['schema'])
print('\nparameters:')
print(post.get('parameters'))
