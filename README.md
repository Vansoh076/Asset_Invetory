# Corporate Asset Management 

A lightweight, secure, IT hardware inventory dashboard built with Flask and SQLite. The application separates workflows between administrators (who track global logistics, modify metadata, and run system exports) and employees (who can browse the global corporate catalog, claim available stock, or return currently checked-out equipment).

First user to register becomes the admin

# Current users
admin pass= 123456 # actual admin
test pass=123456
test1 pass=123456
test2 pass=123456
test3 pass=123456

Can delete the current 'invetory.db' and start with new db

# tech used 
 Backend - python ,Flask
 Frontend -Html/Css ,Boostrap
 Database -SQLite3
 
# db logic in ini_db.py

## 🛠️ Environment & Local Setup

This project utilizes **`uv`**, a fast Python package installer 

### 1. Install `uv` on Your Machine

#### Linux / macOS

curl -LsSf [https://astral.sh/uv/install.sh](https://astral.sh/uv/install.sh) | sh

# Windows 

powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Any issue check their documentation
https://docs.astral.sh/uv/getting-started/installation/

# Auto set_up 
uv sync 
# then

uv run main.py

### manual setup
uv venv
uv pip install flask reportlab

or 

python3 -m venv .venv
### Activate env then install requirements

pip install flask reportlab

# Activate the Virtual Environment
# Linux / macOS:
source .venv/bin/activate

# Windows (Command Prompt):
.venv\Scripts\activate.bat

# Windows (PowerShell):
.venv\Scripts\Activate.ps1

# Run using uv 
uv run main.py
or 
# After env activation
python3 main.py /python main.py
