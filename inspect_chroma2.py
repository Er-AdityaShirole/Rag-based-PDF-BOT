import chromadb
import inspect
import chromadb.config as cfg
print('chromadb version', chromadb.__version__)
print('Client doc:', chromadb.Client.__doc__)
print('Client signature:', inspect.signature(chromadb.Client))
print('Settings class:', cfg.Settings)
print('Settings signature:', inspect.signature(cfg.Settings))
print('Settings defaults sample:', cfg.Settings().model_dump())
