# Pesapal RDBMS Challenge 2026

A simple Relational Database Management System (RDBMS) built from scratch in Python as part of the Pesapal Junior Developer 2026 challenge.

## Features
- **Custom Storage Engine**: Row-oriented data storage with persistence (JSON).
- **Table Schema**: Support for `INTEGER` and `STRING` types.
- **Indexing**: O(1) primary key lookups.
- **SQL-like Syntax**: Support for:
  - `CREATE TABLE` (including Primary Key)
  - `INSERT INTO` (Shorthand and named columns)
  - `SELECT * FROM ... WHERE col = val`
  - `JOIN` operations on matching keys.
- **Interactive REPL**: A command-line shell for direct database interaction.
- **Web Demo**: A minimal task manager web app demonstrating CRUD operations.

## Project Structure
- `rdbms_core.py`: The heart of the database engine.
- `sql_parser.py`: Regex-based parser to translate SQL strings into engine commands.
- `repl.py`: Interactive CLI interface.
- `demo_app/`:
    - `server.py`: Zero-dependency Python HTTP server.
    - `index.html`: Simple frontend for the demo.

## How to Run

### 1. Interactive REPL
To interact with the database directly via command line:
```bash
python3 repl.py
```
**Example Commands:**
```sql
CREATE TABLE users (id INTEGER PRIMARY KEY, name STRING)
INSERT INTO users (id, name) VALUES (1, 'Evans')
SELECT * FROM users
.tables
.exit
```

### 2. Web Application Demo
To run the web application:
1. Start the server:
   ```bash
   cd demo_app
   python3 server.py
   ```
2. Open your browser and go to: **[http://localhost:8000](http://localhost:8000)**

## Technical Decisions
- **Zero-Dependency**: The entire project uses only Python's standard library to ensure it runs anywhere and demonstrates deep understanding of core concepts.
- **Regex-based Parsing**: Chosen for simplicity and readability for this challenge, while still providing a familiar SQL interface.
- **Index Optimization**: Implemented a primary key index to showcase performance awareness.

## Author
Evans Mumo Mwendwa
[GitHub](https://github.com/Evansgit254)
