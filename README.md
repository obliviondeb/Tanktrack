## TankTrack: An Inventory, Sales and Payment Management System for Dragons Den Ornamental Fish Trading Co.

TankTrack is a web-based Inventory, Sales, and Payment Management System developed for Dragons Den Ornamental Fish Trading Co. It streamlines product inventory, customer records, sales transactions, reservations, and payment tracking while monitoring stock availability, low-stock products, and sales performance. It also includes a Fish Care and Health feature that gives the owners a reference for each fish product, covering a care guide, the common causes of death, and fun facts. The system aims to improve operational efficiency, accuracy, and record management through a centralized platform accessible via web browser

Link for more details: https://docs.google.com/document/d/1POzYuxuCkPiZriyQaHylAEOGb-PP3ale/edit

## Developers

| Name | Role |
|---|---|
| Diane Beatrice Al kasem | Database Lead, Backend Lead |
| Dave John P. Cadigal | Frontend Lead, Design Documenter |
| Vince Diwetes | Paper Lead |
| Jemebricks Osorio | QA and Repo maintainer |

## Technology Stack

- **Backend:** Python (Flask)
- **Frontend:** HTML and CSS
- **Database:** PostgreSQL

## How to access Tanktrack

### Prerequisites
Make sure the following are installed on your computer:
- Python
- PostgreSQL
- Git

### 1. Clone the Repository

Open your terminal and run:

```bash
git clone https://github.com/obliviondeb/Tanktrack.git
```

Navigate to the project folder:

```bash
cd Tanktrack
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment (Windows):

```powershell
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create your own `.env` file:

```powershell
copy .env.example .env
```

Open the `.env` file and configure your PostgreSQL database credentials.

**Note:** Never upload or share your `.env` file because it contains sensitive configuration information.

### 5. Set Up the Database

Create a PostgreSQL database named `tanktrack`.

Import the database structure using:

```bash
psql -U postgres -d tanktrack -f schema.sql
```

## Project Structure

```text
Tanktrack/
│
├── database/
│   └── category_tables.sql
│
├── static/
│   └── style.css
│
├── templates/
│   ├── base.html
│   ├── customers.html
│   ├── dashboard.html
│   ├── fish.html
│   ├── fish_detail.html
│   ├── login.html
│   ├── low_stock.html
│   ├── products.html
│   ├── reports.html
│   ├── reservations.html
│   ├── sale_detail.html
│   └── sales.html
│
├── .env.example
├── .gitignore
├── add_isfish_column.py
├── app.py
├── chang_password.py
├── check_tables.py
├── create_user.py
├── db.py
├── import_schema.py
├── prepare_schema.py
├── README.md
├── requirements.txt
├── schema.sql
├── schema_render.sql
└── test_login.py
```

### File and Folder Description

| File/Folder | Description |
|---|---|
| `database/` | Contains the original table design script. |
| `static/` | Stores static files such as the CSS stylesheet. |
| `templates/` | Contains the HTML templates for each page of the web interface. |
| `.env.example` | Template for the environment variables (database connection, secret key). Copy it to `.env` and fill in your own values. |
| `.gitignore` | Lists files and folders excluded from Git, such as `.env` and `venv/`. |
| `add_isfish_column.py` | Updates an existing database: adds the `IsFish` column to `CATEGORY` and inserts the default categories, marking which ones are fish. |
| `app.py` | Main Flask application: pages, form handling, input validation, login and logout. |
| `chang_password.py` | Resets an account's password from the terminal. |
| `check_tables.py` | Lists the tables in the connected database, to confirm the schema was imported. |
| `create_user.py` | Creates an owner account from the terminal (password of at least 12 characters). |
| `db.py` | Connects to the PostgreSQL database using the settings in `.env`. |
| `import_schema.py` | Imports `schema_render.sql` into the database set in `.env`; used to set up the database on Render. |
| `prepare_schema.py` | Creates `schema_render.sql` from `schema.sql` by removing the `\restrict` and `\unrestrict` lines, which only work in `psql`. |
| `README.md` | Project information and setup instructions. |
| `requirements.txt` | Lists the Python dependencies, including Gunicorn for running the app on Render. |
| `schema.sql` | PostgreSQL database structure and default categories. |
| `schema_render.sql` | Copy of `schema.sql` without the `psql`-only lines, used by `import_schema.py`. |
| `test_login.py` | Troubleshooting tool that checks whether a username exists and its password matches. |