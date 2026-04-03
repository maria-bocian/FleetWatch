# FleetWatch

A desktop application for managing a vehicle fleet. Track insurance, ITP (technical inspection), and vignette expiration dates with color-coded status indicators and optional email alerts.

Built with Python and [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter).

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)

## Features

- **Add / Remove vehicles** with license plate, insurance, ITP, and vignette dates
- **Color-coded expiration status**:
  - Red -- expired
  - Yellow -- expires within 7 days
  - Blue -- expires within 30 days
  - White -- all good
- **JSON export** for backups
- **Email alerts** (optional) when documents are about to expire
- SQLite database for local storage

## Screenshot

<!-- Add a screenshot of the app here -->

## Installation

```bash
# Clone the repository
git clone https://github.com/maria-bocian/FleetWatch.git
cd FleetWatch

# Create a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/macOS

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

Enter dates in **DD-MM-YYYY** format.

### Email Alerts (Optional)

Set these environment variables to enable automatic email alerts when documents are within 7 days of expiring:

```bash
set FLEET_EMAIL_SENDER=your_email@gmail.com
set FLEET_EMAIL_PASSWORD=your_google_app_password
set FLEET_EMAIL_RECEIVER=receiver@company.com
```

> Use a [Google App Password](https://support.google.com/accounts/answer/185833), not your regular Gmail password.

## License

MIT
