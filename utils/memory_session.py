import time
import jwt
from threading import Lock
from typing import Dict, Optional


class MemorySessionStore:
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._store: Dict[str, dict] = {}
        return cls._instance
    
    def set(self, key: str, value: dict):
        with self._lock:
            self._store[key] = {
                'value': value,
                'created_at': time.time(),
                'expires_at': time.time() + 86400 * 7,
            }
    
    def get(self, key: str) -> Optional[dict]:
        with self._lock:
            if key in self._store:
                data = self._store[key]
                if time.time() < data.get('expires_at', float('inf')):
                    return data.get('value')
                else:
                    del self._store[key]
            return None
    
    def delete(self, key: str):
        with self._lock:
            if key in self._store:
                del self._store[key]
    
    def cleanup_expired(self):
        with self._lock:
            current_time = time.time()
            expired_keys = [
                k for k, v in self._store.items()
                if current_time >= v.get('expires_at', float('inf'))
            ]
            for key in expired_keys:
                del self._store[key]


class Session:
    ALGORITHM = 'HS256'
    
    def __init__(self, app=None):
        self._store = MemorySessionStore()
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        self.secret_key = app.config.get('SECRET_KEY')
        if not hasattr(app, 'extensions'):
            app.extensions = {}
        app.extensions['session'] = self
    
    def set_session(self, user_id):
        payload = {
            'user_id': user_id,
            'timestamp': time.time(),
        }
        token = jwt.encode(payload, self.secret_key, self.ALGORITHM)
        if isinstance(token, bytes):
            token = token.decode('utf-8')
        
        self._store.set(token, {'user_id': user_id})
        
        return token
    
    def get_session(self, token):
        if isinstance(token, bytes):
            token = token.decode('utf-8')
        
        session_data = self._store.get(token)
        if not session_data:
            return None
        
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.ALGORITHM])
            user_id = payload.get('user_id')
            return user_id
        except jwt.InvalidTokenError:
            return None
    
    def clear_session(self, token):
        if isinstance(token, bytes):
            token = token.decode('utf-8')
        self._store.delete(token)
