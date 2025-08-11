Flask Bookstore (CRUD) — Docker-ready

How to run (Docker):

1. Install Docker Desktop.

2. Open terminal in project root and run:
   docker compose up --build

3. Open http://localhost:5000

Notes:
- DB user: postgres, password: mypassword, DB: bookstore
- To reset DB: docker compose down -v
