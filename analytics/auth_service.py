import json
import hashlib
from pathlib import Path

USERS_PATH = Path(__file__).parent / 'users.json'


def _load_users():
    if not USERS_PATH.exists():
        return []
    with open(USERS_PATH) as f:
        return json.load(f)


def _save_users(users):
    with open(USERS_PATH, 'w') as f:
        json.dump(users, f, indent=2)


def authenticate(username, password):
    users = _load_users()
    for u in users:
        if u['username'] == username and u['password'] == password:
            return {'username': u['username'], 'role': u['role'], 'full_name': u['full_name']}
    return None


def get_all_users():
    return _load_users()


def add_user(username, password, role, full_name, email):
    users = _load_users()
    if any(u['username'] == username for u in users):
        return False, 'Username already exists'
    users.append({'username': username, 'password': password,
                  'role': role, 'full_name': full_name, 'email': email})
    _save_users(users)
    return True, 'User created'


def delete_user(username):
    users = _load_users()
    users = [u for u in users if u['username'] != username]
    _save_users(users)
    return True, 'User deleted'


def update_user(username, data):
    users = _load_users()
    for u in users:
        if u['username'] == username:
            u.update({k: v for k, v in data.items() if v})
            _save_users(users)
            return True, 'Updated'
    return False, 'User not found'
