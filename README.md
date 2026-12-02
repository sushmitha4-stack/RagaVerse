# RagaVerse

RagaVerse is a Flask application for exploring and managing Carnatic music
ragas, talas, swaras, artists, compositions, and recordings.

## Requirements

- Python 3.10 or newer
- PostgreSQL

## Setup

Create and activate a virtual environment, then install the dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Create the PostgreSQL database and tables expected by the application before
starting it. The database host, name, user, password, and port can be configured
with these environment variables:

| Variable | Default |
| --- | --- |
| `RAGAVERSE_DB_HOST` | `localhost` |
| `RAGAVERSE_DB_NAME` | `ragaverse_db` |
| `RAGAVERSE_DB_USER` | `postgres` |
| `RAGAVERSE_DB_PASSWORD` | No default; configure for your database |
| `RAGAVERSE_DB_PORT` | `5432` |

For example, in PowerShell:

```powershell
$env:RAGAVERSE_DB_PASSWORD = "your-local-database-password"
python app.py
```

Do not commit passwords or other credentials. The app starts in Flask's
development mode; use a production WSGI server and appropriate configuration
when deploying.
