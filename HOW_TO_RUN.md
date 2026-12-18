# EcoShare - Flask + MySQL

## Requirements
- Python 3.10 or newer
- MySQL Server and MySQL Workbench (or MySQL command line)

## 1. Create the database
Open MySQL Workbench, open `database/ecoshare.sql`, and execute the whole script.
It creates the `ecoshare` database, tables, and two demo users.

Demo login:
- Owner: name `AbhayDamle`, password `123`
- Renter: name `AryaBhide`, password `1234`

## 2. Configure MySQL password
Open `backend/db.py`. Default MySQL settings are user `root`, password `root`.
Change the password to your own MySQL root password, or set environment variables:
`DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`.

## 3. Install Python packages
Open terminal in the `EcoShare` project folder:
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## 4. Run the project
From the `backend` folder:
```bash
python app.py
```
Open `http://127.0.0.1:5000` in your browser. Do not open the HTML files directly.

## Main workflow
1. Owner logs in and opens Upload Item.
2. Owner enters item name, category, description, price per day and image.
3. Uploaded items are stored in MySQL; image files are saved in `backend/static/uploads`.
4. Renter logs in, browses/searches available items and opens item details.
5. Renter selects dates and submits a rental request. The request is stored with Pending status.

## Notes
- Registration is intentionally not enabled; demo accounts are inserted by the SQL script.
- This is a classroom demo. Passwords are plain text in the seed data for simplicity. Do not use this authentication approach for a public/production website.
- Maximum image size is 5 MB. Supported image types: JPG, JPEG, PNG, WEBP.
