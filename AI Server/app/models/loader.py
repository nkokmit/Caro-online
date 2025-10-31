import os
import threading
from functools import lru_cache
import tensorflow as tf

_lock = threading.Lock()

def _load_model(path: str):
    with _lock:
        return tf.keras.models.load_model(path, compile=False)

@lru_cache(maxsize=8)
def get_model(path: str):
    return _load_model(path)
