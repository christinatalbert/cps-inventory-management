
# Resource and Inventory Management System

### Clark Atlanta University | CPS Department

**Developer:** Christina Talbert  
**Course:** CCIS 493 – Senior Design  
**Semester:** Fall 2026  


## Project Overview

The Resource and Inventory Management System is a
web-based application designed to centralize departmental
resource management at Clark Atlanta University.

The application allows students, faculty, and staff to
discover available equipment, manage resource usage,
schedule activities, and access departmental information
through a personalized digital workspace.

It also supports inventory tracking, equipment transactions,
office supply distribution, and analytical reporting.

## Project Objectives

- Centralize departmental inventory information.
- Simplify equipment checkouts and returns.
- Maintain accurate inventory records.
- Reduce manual resource tracking.
- Improve resource accessibility and organization.
- Provide a personalized and user-friendly experience.
- Support departmental decision-making through analytics.

## Application Features

| Feature | Description |
|---|---|
| Dashboard | Inventory metrics, charts and quick actions |
| Resource Catalog | Search, filter and browse equipment |
| Equipment Transactions | Process checkouts and returns |
| Office Supplies | Manage supply distribution and stock |
| Card Identification | Simulated RFID/NFC identification |
| My Resources | Favorites, watchlists and usage history |
| My Calendar | Personal scheduling and recurring events |
| Notifications | Availability and low-stock alerts |
| Announcements | Demonstration departmental updates |
| Help and Support | FAQs, links and support requests |
| Analytics and Reports | Interactive charts and CSV exports |
| Settings | Custom colors and dashboard preferences |

## Technologies Used

- Python – Application logic
- Streamlit – Web-based user interface
- SQLite – Relational database
- SQL – Database queries and transactions
- Pandas – Data processing
- Plotly – Interactive data visualization
- HTML and CSS – Interface customization
- GitHub – Version control
- GitHub Codespaces – Development environment
- ChatGPT – AI-assisted development and troubleshooting

## System Architecture

User
  ↓
Streamlit User Interface
  ↓
Python Application Logic
  ↓
SQL Queries and Transactions
  ↓
SQLite Database

## Demonstration Dataset

The initial expanded database contains:

- 150 fictional registered users
- 128 equipment assets
- 94 available equipment assets
- 34 active equipment checkouts
- 15 office supply types
- 2,450 office supply units
- 300 equipment checkout records
- 12 relational database tables

These values may change as transactions are performed.

All records are fictional and are intended exclusively
for academic demonstration purposes.

## Database Design

The application uses twelve relational database tables:

- users
- equipment
- checkouts
- supplies
- distributions
- favorites
- recent_views
- watchlist
- calendar_events
- preferences
- announcements
- support_requests

Primary keys, foreign keys, unique constraints,
parameterized queries, and transaction controls support
database consistency and integrity.

### Entity Relationship Diagram

![Database ERD](ERD.png)

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/christinatalbert/cps-inventory-management.git
cd cps-inventory-management
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Initialize the database

```bash
python seed_data.py
```

The seed script initializes and expands the fictional
database. The supplied database can also be used for
the submitted demonstration.

### 4. Launch the application

```bash
streamlit run app.py
```

Open the forwarded port in GitHub Codespaces or visit
http://localhost:8501 when running locally.

## Demonstration Credentials

| Name | Role | Card ID |
|---|---|---|
| Jordan Smith | Student | CARD001 |
| Taylor Brown | Faculty | CARD002 |
| Morgan Davis | Staff | CARD003 |
| Alex Wilson | Student | CARD004 |

CARD999 can be used to demonstrate invalid identification.

These are simulated identification cards, not secure
login credentials or actual university identification.

## Example Application Workflow

1. Open the application dashboard.
2. Select a fictional user workspace.
3. Identify a user through their card ID.
4. Browse the resource catalog.
5. Select an available equipment asset.
6. Process an equipment checkout.
7. Review the updated inventory status.
8. Return the equipment using the same borrower card.
9. Explore personal scheduling and dashboard settings.
10. Review analytics and download a report.

## Project File Structure

cps-inventory-management/
    app.py
    database.py
    seed_data.py
    schema.sql
    inventory.db
    requirements.txt
    README.md
    ERD.png
    Project_Report.docx
    .streamlit/
        config.toml

## Testing and Validation

The application includes validation for:

- Unknown identification cards
- Missing required information
- Duplicate equipment checkouts
- Invalid equipment returns
- Insufficient supply inventory
- Database transaction consistency

See the project report for documented test results
and verification status.

## AI-Assisted Development

ChatGPT was used throughout development to assist with
requirements planning, database design, Python and SQL
implementation, interface customization, and debugging.

AI-generated suggestions were reviewed and adjusted
during development. The project report contains the
AI development journal and documented troubleshooting.

## Current Limitations

- Identification uses simulated RFID/NFC card values.
- Secure user authentication is not implemented.
- Calendar events do not guarantee equipment reservations.
- Notifications are evaluated within the application.
- Background mobile notifications are not supported.
- Support requests are stored locally.
- Department announcements contain fictional content.

## Future Improvements

- Physical RFID/NFC reader integration
- Secure authentication and role-based permissions
- Equipment reservations and waitlists
- Mobile application and home-screen widgets
- Email and push notifications
- Google and Apple Calendar integration
- Department communication integration
- Predictive inventory analytics
- Resource usage recommendations

## Developer

Christina Talbert  
Computer Science  
Clark Atlanta University  
Senior Design | Fall 2026

## Disclaimer

This application is an academic prototype developed
for educational purposes. It is not an official
Clark Atlanta University production system and does
not contain actual university inventory or student data.
