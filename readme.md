# API Tests for JSONPlaceholder

This is a Python test suite for verifying the MySQL database.

## Project Structure
project/
├─ tests/
│ ├─ .env
│ ├─ test_api_mysqldb.py
│ └─ init.py
├─ utils/
│ ├─ init.py
│ └─ mysql_connect.py
├─ .gitignore
└─ README.md

## Setup

1. Make sure you have **Python 3.10+** and MySQLDB installed.
2. Install dependencies globally:
```pip install mysql-connector-python python-dotenv pytest```
3. Execute all SQL files in this repository in ```classicmodels``` schema starting from ```mysqlsampledatabase.sql``` file.
4. Set "user" and "password" values in .env in utils directory with your actual database data.

## Running Tests

### Run all tests:
```python -m pytest```