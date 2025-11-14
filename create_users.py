import json
import os
from getpass import getpass
from werkzeug.security import generate_password_hash

USERS_FILE = 'users.json'

def load_users():
    if not os.path.exists(USERS_FILE):
        return []
    with open(USERS_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=4)

def user_exists(users, username):
    return any(user['username'] == username for user in users)

def create_user():
    users = load_users()
    username = input("Enter new username: ").strip()
    if user_exists(users, username):
        print(f"User '{username}' already exists.")
        return

    password = getpass("Enter password (hidden): ")
    password_confirm = getpass("Confirm password: ")
    if password != password_confirm:
        print("Passwords do not match. Try again.")
        return

    hashed_password = generate_password_hash(password)
    users.append({
        'username': username,
        'password': hashed_password
    })
    save_users(users)
    print(f"User '{username}' created and saved successfully.")

if __name__ == "__main__":
    create_user()
