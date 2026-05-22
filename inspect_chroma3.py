import pathlib
import chromadb
print('chromadb path', pathlib.Path(chromadb.__file__).parent)
config_path = pathlib.Path(chromadb.__file__).parent / 'config.py'
print('config path', config_path)
text = config_path.read_text(encoding='utf-8')
for term in ['New Clients', 'legacy', 'deprecated', 'MIGRATION', 'ClientCreator', 'Client', 'Settings', 'ChromaSettings']:
    if term in text:
        print('found', term)
print('--- snippet ---')
for i, line in enumerate(text.splitlines(), start=1):
    if 'deprecated' in line.lower() or 'legacy' in line.lower() or 'ClientCreator' in line or 'Settings' in line:
        print(i, line)
        if i+1 <= len(text.splitlines()):
            print('   ', text.splitlines()[i])
