# Event Management DB

# Project Overview 
This project is made in an environment and uses python and Fast API backend which manahes events, venues, attendees, bookings and and multimedia files.

# Setup Instructions
Python 3.11+ version installed

# Setup Steps
## 1. Create the Virtual Environment
Open terminal on Visual Studio Code and run the following commands:

python -m venv .venv 

## Activate the virtual environment
.venv\Scripts\activate

## 2. Install the Requirements
Write the following in terminal:

pip install fastapi uvicorn motor pydantic python-dotenv requests

## Generate a Requirements file
pip freeze > requirements.txt 

## Add Necessary files
Add the following files to the project folder:

.env
main.py
.gitignore

## Run the FastAPI 
In the main.py, add the code for the Fast API.

Write the following in terminal to launch the API:

uvicorn main:app --reload

