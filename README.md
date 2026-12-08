# CodeCraftHub

CodeCraftHub is a simple personalized learning platform for developers. It is a Flask REST API that lets you track the courses you want to learn, with each course's description, target completion date and status. Data is stored in a local JSON file, so no database or authentication is needed.

## Features

- Add, list, view, update and delete courses (full CRUD)
- Data stored in `courses.json`, created automatically on first run
- Input validation for required fields, date format (YYYY-MM-DD) and status
- Clear error responses for missing fields, unknown course IDs, invalid status values and file read/write problems
- Statistics endpoint showing total courses and counts per status

## Course fields

| Field | Type | Notes |
|---|---|---|
| `id` | integer | Auto-generated, starts at 1 |
| `name` | string | Required |
| `description` | string | Required |
| `target_date` | string | Required, format YYYY-MM-DD |
| `status` | string | Required: `Not Started`, `In Progress` or `Completed` |
| `created_at` | string | Auto-generated timestamp |

## Installation

```bash
git clone https://github.com/Topdeveloper1234/CodeCraftHub.git
cd CodeCraftHub
pip install -r requirements.txt
```

## Running the app

```bash
python app.py
```

The API runs at `http://localhost:5000`.

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/courses` | Add a new course |
| GET | `/api/courses` | Get all courses |
| GET | `/api/courses/<id>` | Get a specific course |
| PUT | `/api/courses/<id>` | Update a course |
| DELETE | `/api/courses/<id>` | Delete a course |
| GET | `/api/courses/stats` | Total courses and counts per status |

## Testing with curl

Run these in a second terminal while the app is running.

Add a course:
```bash
curl -X POST http://localhost:5000/api/courses -H "Content-Type: application/json" -d '{"name": "Python Basics", "description": "Learn Python fundamentals", "target_date": "2026-12-31", "status": "Not Started"}'
```

Get all courses:
```bash
curl http://localhost:5000/api/courses
```

Get one course:
```bash
curl http://localhost:5000/api/courses/1
```

Update a course:
```bash
curl -X PUT http://localhost:5000/api/courses/1 -H "Content-Type: application/json" -d '{"status": "In Progress"}'
```

Get statistics:
```bash
curl http://localhost:5000/api/courses/stats
```

Delete a course:
```bash
curl -X DELETE http://localhost:5000/api/courses/1
```

Error cases:
```bash
# Missing fields -> 400
curl -X POST http://localhost:5000/api/courses -H "Content-Type: application/json" -d '{"name": "Only a name"}'

# Invalid status -> 400
curl -X POST http://localhost:5000/api/courses -H "Content-Type: application/json" -d '{"name": "A", "description": "B", "target_date": "2026-12-31", "status": "Done"}'

# Course not found -> 404
curl http://localhost:5000/api/courses/999
```

## Troubleshooting

- **Port 5000 already in use:** stop the other process or change the port in `app.py`.
- **`ModuleNotFoundError: flask`:** run `pip install -r requirements.txt`.
- **Data file errors:** delete a corrupted `courses.json`; the app recreates it on the next request.

## Project structure

```
CodeCraftHub/
├── app.py            # Flask application
├── courses.json      # Data file (created automatically)
├── requirements.txt  # Dependencies
└── README.md         # Documentation
```
