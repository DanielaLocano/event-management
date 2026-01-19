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

## Add the file endpoints and CRUD 
For the Attendees, Events, Bookings and Venues, add the endpoints with Post, Get, Put and Delete for each

## Testing
All the endpoints for each collection were tested in Postman.
The FastAPI in the browser gave all the CRUD endpoints a success code of 200.

## Uploading and Retrieval of Mutimedia Files
The images and videos were uploaded using the POST endpoint and upload them as binary data
They were retreived using the GET endpoint to stream the video and image back to the user

These endpoints were tested in Postman by uploading the files (images and video) from the device

## Preventing SQL Injection
A function was created to sanitize the inputs by only allowing alphanumeric values.
This was added to the name fields in the post endpoints.