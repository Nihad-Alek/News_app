News API

A REST API built with FastAPI that provides data for the home page of a news website: the hero article, breaking news ticker, latest stories with pagination, live coverage and editor's picks.

Features
Get the featured article for the Hero section.
Get breaking news for the ticker.
Get latest stories filtered by tab (latest, think, health).
Paginate articles with page and limit parameters.
Get the live article and editor's picks.
Get a single article and related articles by id.
Handle invalid ids and invalid request parameters.
Check the database connection on startup.
Configure CORS through environment variables.
Return structured JSON responses in a single standard format.
Technologies
Python
FastAPI
SQLAlchemy
SQLite
python-dotenv
Uvicorn

Standard Library:

os — used for reading environment variables.
re — used for validating article ids.
math — used for calculating the total number of pages.
datetime — used for article creation timestamps.
Installation

Clone the repository:

bash
git clone https://github.com/Nihad-Alek/News_app

Navigate to the project directory:

bash
cd News_app

Create a virtual environment:

bash
python -m venv venv

Activate the virtual environment:

bash
# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate

Install dependencies:

bash
pip install -r requirements.txt
Environment Variables

Create a .env file in the root directory of the project and add the following:

DATABASE_URL=sqlite:///./news.db
PORT=8000
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
Variable	Description
DATABASE_URL	Path to the SQLite database file
PORT	Port the API runs on
CORS_ORIGINS	Allowed frontend origins, separated by commas (no spaces)

Place the news.db database file in the root directory of the project.

Running

Run the following command:

bash
python main.py

or:

bash
uvicorn main:app --reload --port 8000

The API will be available at:

http://127.0.0.1:8000

If the database connection fails, the server will not start.

API Documentation

Interactive API documentation is available at:

http://127.0.0.1:8000/docs
Endpoints

Base path: /api/news

Method	Endpoint	Description
GET	/featured	Latest article with is_featured = true (Hero)
GET	/breaking	Breaking news, returns only id and title (Ticker)
GET	/articles	Latest stories with tabs and pagination
GET	/live	One article with is_live = true (Live)
GET	/editors-picks	All articles with is_editors_pick = true
GET	/{id}	Full details of a single article
GET	/{id}/related	Related articles from the same category
Query parameters for /articles
Parameter	Values	Default	Description
tab	latest, think, health	latest	Filters articles by category
page	integer, 1 or more	1	Page number
limit	integer, from 1 to 50	4	Number of articles per page

Example:

GET /api/news/articles?tab=think&page=2&limit=4
Response Format

All endpoints return the same structure.

Success:

json
{
  "success": true,
  "message": "OK",
  "data": {}
}

The /articles endpoint also returns pagination:

json
{
  "success": true,
  "message": "OK",
  "data": [],
  "pagination": {
    "current_page": 1,
    "total_pages": 5,
    "total_items": 18,
    "limit": 4
  }
}

Error:

json
{
  "success": false,
  "message": "Information not found",
  "data": null
}
Status code	Meaning
400	Invalid article id
404	Article not found
422	Invalid request parameters
500	Internal server error
Project Structure
News_app/
├── app/
│   ├── __init__.py
│   ├── database_models.py
│   └── router.py
├── .env
├── .gitignore
├── main.py
├── requirements.txt
└── README.md