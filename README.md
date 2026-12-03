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

Make sure the database credentials

## Project Structure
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
├── app.py
├── chang_password.py
├── create_user.py
├── db.py
├── README.md
├── requirements.txt
├── schema.sql
└── Tanktrack.py
```

### File and Folder Description

| File/Folder | Description |
|---|---|
| `database/` | Contains additional SQL scripts for database tables. |
| `static/` | Stores static files such as CSS stylesheets. |
| `templates/` | Contains HTML templates used for the web interface. |
| `.env.example` | Provides a template for environment variables. |
| `.gitignore` | Specifies files and folders excluded from Git. |
| `app.py` | Main Flask application. |
| `chang_password.py` | Handles password-changing functionality. |
| `create_user.py` | Script for creating user accounts. |
| `db.py` | Handles PostgreSQL database connections. |
| `README.md` | Contains project information and setup instructions. |
| `requirements.txt` | Lists the Python dependencies. |
| `schema.sql` | Contains the PostgreSQL database structure. |
| `Tanktrack.py` | Additional Python file included in the repository. |
