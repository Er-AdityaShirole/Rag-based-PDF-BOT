import chromadb
import inspect
from chromadb.config import Settings as ChromaSettings
print('chromadb', chromadb.__version__)
print('Client signature', inspect.signature(chromadb.Client))
print('Settings signature', inspect.signature(ChromaSettings))
