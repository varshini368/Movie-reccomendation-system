# Authentication Setup

This project uses a small Flask application and MongoDB to handle user registration and login. An HTML template (`auth.html`) provides the front-end form, and `app.py` contains the server logic.

## Files added

- `templates/auth.html` – HTML containing login and registration forms, toggled via JavaScript.
- `app.py` – Flask server that connects to MongoDB, hashes passwords, and provides `/register`, `/login`, `/logout` and `/` routes.

> You can remove the original `auth.html` in the project root; the version in `templates/` is the one used by Flask.

## Prerequisites

1. **Install Python packages**
   ```powershell
   python -m pip install flask pymongo werkzeug
   ```

2. **MongoDB**
   - Either run a local instance (`mongod`) or use an Atlas connection string.
   - Update the `MongoClient` URI in `app.py` if you need to change the host/credentials.

## How it works

1. Start MongoDB (e.g. `mongod --dbpath <your-db-folder>` or use Atlas).
2. Run the Flask server:
   ```powershell
   python app.py
   ```
3. Browse to `http://127.0.0.1:5000/auth`.
   - Register a new account; the credentials (username + hashed password) are saved in the `users` collection of the `auth_demo` database.
   - After registration, log in with the same credentials. A session cookie keeps the user logged in and the root route (`/`) will display a welcome message.

## Integrating with your Streamlit project

If you want to protect your Streamlit pages behind this authentication:

1. Use the Flask server as a lightweight authentication service. After successful login, set a cookie or return a token.
2. In Streamlit (`bvarshu.py` or others) check for this token/cookie at the start of the app; redirect to the Flask login page if the user is not authenticated.
3. Alternatively, move the Streamlit code into Flask or create a single combined application (e.g., use `streamlit.components.v1.iframe` to show Streamlit inside the Flask app).

The above is a basic starting point; modify and secure it further as needed (HTTPS, input validation, session expiration, etc.).

## Example MongoDB document

```json
{ "_id": { "$oid": "..." }, "username": "alice", "password": "pbkdf2:sha256:..." }
```

---

Feel free to ask for help adapting this to your specific workflow or deploying to production.