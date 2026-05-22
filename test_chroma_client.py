import chromadb
from chromadb.config import Settings
print('chromadb version', chromadb.__version__)
settings = Settings(persist_directory='./test_chroma', chroma_db_impl='duckdb+parquet', is_persistent=True)
print('settings', settings)
client = chromadb.Client(settings)
print('client created', client)
col = client.get_or_create_collection(name='test_docs')
print('collection created', col)
print('keys', dir(col)[:20])
