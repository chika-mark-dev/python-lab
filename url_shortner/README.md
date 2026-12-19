# Snip — URL Shortener

## 1. What Snip is

Snip is a URL-shortening API built with Python, FastAPI, and SQLAlchemy. It turns long URLs into short links, redirects visitors to their original destinations, and tracks how many times each link is visited.

## 2. Run it

### Requirements
- Python 3.12 or compatible version
- Git

### Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd url_shortner
```

### Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

On Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure the database

Create a `.env` file in the project root:

```env
DATABASE_URL=sqlite:///./app.db
```

### Start the application

```bash
uvicorn main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## 3. Run the tests

Run the complete test suite:

```bash
pytest -v
```

A successful run should show all tests passing, with a final summary similar to:

```text
13 passed
```

The tests cover health checks, link creation, duplicate URLs, redirects, expiry, invalid input, collision retries, and concurrent clicks.

## 4. API

| Method | Route | Successful status | Other relevant statuses |
|---|---|---:|---|
| GET | `/health` | 200 | — |
| POST | `/links` | 201 | 422, 503 |
| GET | `/{short_code}` | 302 | 404, 410 |
| GET | `/links/{short_code}/stats` | 200 | 404 |

### Create a short link

`POST /links`

Example request:

```json
{
  "url": "https://www.python.org/",
  "expires_in_days": 5
}
```

The expiry period is optional. When supplied, it must be between 1 and 3650 days.

### Redirect

`GET /{short_code}`

Redirects the visitor to the original URL and increments the click counter.

### Link statistics

`GET /links/{short_code}/stats`

Returns information about a short link, including its click count.

## 5. Design decisions

### SQLite for persistence
I chose SQLite because it provides a simple way to persist data without requiring a separate database server.

**Cost:** SQLite has limited write concurrency and is not my intended production database.

### SQLAlchemy for database access
I used SQLAlchemy's ORM to represent database records as Python objects and manage database operations.

**Cost:** It introduces an abstraction that requires understanding sessions, queries, transactions, and database lifecycle management.

### Random short codes
Each link receives a randomly generated short code. The application retries when a generated code conflicts with an existing one.

**Cost:** Random codes can collide. The application therefore needs collision handling and a finite retry limit.

### Atomic click-counter updates
The click counter is incremented inside a database update rather than through Python read-modify-write logic.

**Cost:** This relies on database-level update semantics and transaction behaviour, which must be tested against the production database.

### Expiry validation
Links can have an optional expiry period, with a maximum of 3650 days.

**Cost:** Expiry introduces additional validation and requires redirect requests to check whether a link is still valid.

## 6. What I found by testing

I tested the redirect endpoint using 100 concurrent requests distributed across 10 threads.

Initially, the counter used Python read-modify-write logic:

```python
result.count += 1
db.commit()
```

Although all 100 requests returned successful redirects, the database recorded only 7 clicks.

That meant 93 increments were lost.

This exposed a race condition known as a lost update: multiple requests read the same old counter value and overwrite one another's changes.

I replaced the Python increment with a single database update:

```python
db.execute(
    update(Links)
    .where(Links.id == result.id)
    .values(count=Links.count + 1)
)
db.commit()
```

After the change, the same concurrency test recorded all 100 clicks.

This experiment demonstrated why atomic database updates matter when multiple requests modify the same record.

**Testing qualification:** This experiment was performed using SQLite. PostgreSQL concurrency testing is still a future step.

## 7. Known limits

- **SQLite write concurrency:** SQLite allows only one writer at a time. It may become a bottleneck under heavier write workloads.
- **No rate limiting:** The API currently does not limit how frequently clients can create links or make requests.
- **No accounts:** Users do not authenticate or own links through individual accounts.
- **Single application instance:** The current design has not been tested as a horizontally scaled deployment.

## 8. Next steps

1. **PostgreSQL:** Migrate from SQLite and repeat the concurrency tests against PostgreSQL.
2. **Caching:** Introduce caching for frequently accessed short codes and define an appropriate invalidation strategy.
3. **Rate limiting:** Protect the API against excessive requests and abuse.
