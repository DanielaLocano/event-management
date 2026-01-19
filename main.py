import os 
from fastapi import FastAPI, File, UploadFile, HTTPException 
from fastapi.responses import StreamingResponse 
from pydantic import BaseModel 
from typing import Optional 
from datetime import datetime 
from dotenv import load_dotenv 
import motor.motor_asyncio 
import io 
from bson import ObjectId # this was added to convert MongoDB ObjectId to string 
import re # for input sanitization
 
# Load environment variables from .env file 
load_dotenv() 
MONGO_URI = os.getenv("MONGO_URI") # MongoDB connection string from the .env file
 
app = FastAPI() 
 
# Connect to MongoDB Atlas 
client = motor.motor_asyncio.AsyncIOMotorClient(MONGO_URI) 
db = client.test 

# This function takes a MongoDB document and converts it into a format that can be returned as JSON
# It converts the ObjectId type of the _id field into a string
def convert_to_string(doc):
    """Convert a single MongoDB document to a JSON-safe dict with string _id"""
    if doc is None:
        return None
    data = {}
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            data[key] = str(value)
        else:
            data[key] = value
    return data

# This function sanitizes string inputs to prevent SQL injection
# It makes a pattern that allows only alphanumeric characters 
def sanitize_string(input_string):
    pattern = re.compile(r'^[a-zA-Z0-9 ]+$')
    if pattern.fullmatch(input_string):
        return input_string
    else:
        raise ValueError("Invalid characters in the input")

# Data Models 
class Event(BaseModel): 
    name: str 
    description: str 
    date: str 
    venue_id: str 
    max_attendees: int 
 
class Attendee(BaseModel): 
    name: str 
    email: str 
    phone: Optional[str] = None 
 
class Venue(BaseModel): 
    name: str 
    address: str 
    capacity: int 
 
class Booking(BaseModel): 
    event_id: str 
    attendee_id: str 
    ticket_type: str 
    quantity: int 
 
# Event Endpoints
# Create an Event
# This creates a new event in the MongoDB database, in the collection called "events"
# It takes the event data in the request body
@app.post("/events")
async def create_event(event: Event):
    event_doc = event.dict() 

    #Sanitize the name field
    event_doc["name"] = sanitize_string(event_doc["name"])

    result = await db.events.insert_one(event_doc) # Insert the new event into MongoDB in the "events" collection

    # MongoDB auto-generates the id for the new event and it is inserted to the response returned 
    event_doc["_id"] = result.inserted_id

    # Return the id of the new event created and convert it to string
    return {
        "message": "Event created", 
        "event": convert_to_string(event_doc)
    }

# Get Events
# This endpoint retreives all the events in the databse stored inside the "events" collection
# It returns a list of the events found
@app.get("/events")
async def get_events():
    # Iterates over all the events in the "events" collection
    cursor = db.events.find()
    events_raw = await cursor.to_list(length=100)
    
    # Convert each event's _id from ObjectId to string to make it compatible with JSON
    events = [convert_to_string(event) for event in events_raw]
    
    # Return the list of events
    return {"events": events}

# Update Events
#This endpoint updates an existing event in the "events" collection by its MongoDB _id
# The _id is passed in the URL path to update the specified event
#The updated event data is passed in the request body
@app.put("/events/{event_id}")
async def update_event(event_id: str, event: Event):
    event_doc = event.dict()

    # Update the event in the database according to the passed _id in the URL path
    result = await db.events.update_one(
        {"_id": ObjectId(event_id)},
        {"$set": event_doc}
    )
    # Check if the event was found and updated
    if result.matched_count == 1:
        # Retrieve the updated event from the database
        updated_event = await db.events.find_one({"_id": ObjectId(event_id)}) #The "_id" ensures that the id is in the right format

        #Return this message with the _id converted to string of the updated event
        return {
            "message": "Event updated", 
            "event": convert_to_string(updated_event)
        }
    else:
        #If no event with the provided _id in the URL was found, return a not found error
        raise HTTPException(status_code=404, detail="Event not found")

# Delete Event
# This endpoint deletes an existing event in the "events" collection by passign the _id in the URL path
@app.delete("/events/{event_id}")
async def delete_event(event_id: str):
    # Delete the event from the database with the given _id
    result = await db.events.delete_one({"_id": ObjectId(event_id)})
    if result.deleted_count == 1:
        return {"message": "Event deleted"}
    else:
        raise HTTPException(status_code=404, detail="Event not found") #Return a not found error if the event wasn't found

# Attendee Endpoints
# Create Attendee
# This creates a new attendee in the MongoDB database, in the collection called "attendees"
# It takes the attendee data in the request body
@app.post("/attendees")
async def create_attendee(attendee: Attendee):
    attendee_doc = attendee.dict()
    #Sanitize the name field
    attendee_doc["name"] = sanitize_string(attendee_doc["name"])
    result = await db.attendees.insert_one(attendee_doc)
    attendee_doc["_id"] = result.inserted_id
    return {"message": "Attendee created", "attendee": convert_to_string(attendee_doc)}

#Get Attendees
# This endpoint retreives all the attendees in the databse stored inside the "attendees" collection
# It returns a list of the attendees found
@app.get("/attendees")
async def get_attendees():
    cursor = db.attendees.find()
    attendees_raw = await cursor.to_list(length=100)
    attendees = [convert_to_string(attendee) for attendee in attendees_raw]
    return {"attendees": attendees}

# Delete Attendee
# This endpoint deletes an existing attendee in the "attendees" collection by passing the _id in the URL path
@app.delete("/attendees/{attendee_id}")
async def delete_attendee(attendee_id: str):
    result = await db.attendees.delete_one({"_id": ObjectId(attendee_id)})
    if result.deleted_count == 1:
        return {"message": "Attendee deleted"}
    else:
        raise HTTPException(status_code=404, detail="Attendee not found")

# Update Attendee
# This endpoint updates an existing attendee in the "attendees" collection by its MongoDB _id
# The _id is passed in the URL path to update the specified attendee
@app.put("/attendees/{attendee_id}")
async def update_attendee(attendee_id: str, attendee: Attendee):
    attendee_doc = attendee.dict()
    result = await db.attendees.update_one(
        {"_id": ObjectId(attendee_id)},
        {"$set": attendee_doc}
    )
    if result.matched_count == 1:
        updated_attendee = await db.attendees.find_one({"_id": ObjectId(attendee_id)})
        return {"message": "Attendee updated", "attendee": convert_to_string(updated_attendee)}
    else:
        raise HTTPException(status_code=404, detail="Attendee not found")


# Create Venue
# This creates a new venue in the MongoDB database, in the collection called "venues"
# It takes the venue data in the request body
@app.post("/venues")
async def create_venue(venue: Venue):
    venue_doc = venue.dict()

    #Sanitize the name field
    venue_doc["name"] = sanitize_string(venue_doc["name"])

    result = await db.venues.insert_one(venue_doc)
    venue_doc["_id"] = result.inserted_id
    return {"message": "Venue created", "venue": convert_to_string(venue_doc)}

# Get Venues
# This endpoint retreives all the venues in the databse stored inside the "venues" collection
# It returns a list of the venues found
@app.get("/venues")
async def get_venues():
    cursor = db.venues.find()
    venues_raw = await cursor.to_list(length=100)
    venues = [convert_to_string(venue) for venue in venues_raw]
    return {"venues": venues}

# Update Venue
# This endpoint updates an existing venue in the "venues" collection by its MongoDB _id
# The _id is passed in the URL path to update the specified venue
@app.put("/venues/{venue_id}")  
async def update_venue(venue_id: str, venue: Venue):
    venue_doc = venue.dict()
    result = await db.venues.update_one(
        {"_id": ObjectId(venue_id)},
        {"$set": venue_doc}
    )
    if result.matched_count == 1:
        updated_venue = await db.venues.find_one({"_id": ObjectId(venue_id)})
        return {"message": "Venue updated", "venue": convert_to_string(updated_venue)}
    else:
        raise HTTPException(status_code=404, detail="Venue not found")

# Delete Venue
# This endpoint deletes an existing venue in the "venues" collection by passing the _id in the URL path
@app.delete("/venues/{venue_id}")
async def delete_venue(venue_id: str):
    result = await db.venues.delete_one({"_id": ObjectId(venue_id)})
    if result.deleted_count == 1:
        return {"message": "Venue deleted"}
    else:
        raise HTTPException(status_code=404, detail="Venue not found")

# Booking Endpoints
# Create Booking
# This creates a new booking in the MongoDB database, in the collection called "bookings"
# It takes the booking data in the request body
@app.post("/bookings")
async def create_booking(booking: Booking):
    booking_doc = booking.dict()

    #Sanitize the ticket type field
    booking_doc["ticket_type"] = sanitize_string(booking_doc["ticket_type"])
    result = await db.bookings.insert_one(booking_doc)
    booking_doc["_id"] = result.inserted_id
    return {"message": "Booking created", "booking": convert_to_string(booking_doc)}

# Get Bookings
# This endpoint retreives all the bookings in the databse stored inside the "bookings" collection
# It returns a list of the bookings found
@app.get("/bookings")
async def get_bookings():
    cursor = db.bookings.find()
    bookings_raw = await cursor.to_list(length=100)
    bookings = [convert_to_string(booking) for booking in bookings_raw]
    return {"bookings": bookings}

# Put Booking
# This endpoint updates an existing booking in the "bookings" collection by its MongoDB _id
# The _id is passed in the URL path to update the specified booking
@app.put("/bookings/{booking_id}")
async def update_booking(booking_id: str, booking: Booking):
    booking_doc = booking.dict()
    result = await db.bookings.update_one(
        {"_id": ObjectId(booking_id)},
        {"$set": booking_doc}
    )
    if result.matched_count == 1:
        updated_booking = await db.bookings.find_one({"_id": ObjectId(booking_id)})
        return {"message": "Booking updated", "booking": convert_to_string(updated_booking)}
    else:
        raise HTTPException(status_code=404, detail="Booking not found")

# Delete Booking
#  This endpoint deletes an existing booking in the "bookings" collection by passing the _id in the URL path
@app.delete("/bookings/{booking_id}")
async def delete_booking(booking_id: str):
    result = await db.bookings.delete_one({"_id": ObjectId(booking_id)})
    if result.deleted_count == 1:
        return {"message": "Booking deleted"}
    else:
        raise HTTPException(status_code=404, detail="Booking not found")
    

# Upload Event Poster (Image) 
# This endpoint uploads an image for a specific event by providing the event_id in the URL path
# The image file is sent in the request body as form data and was uploaded from the device
# It stores the image in the "multimedia_files" collection in MongoDB and associates it with the given event_id
@app.post("/upload_event_poster/{event_id}") 
async def upload_event_poster(event_id: str, file: UploadFile = File(...)): 
    content = await file.read() 
    poster_doc = { 
        "event_id": event_id, 
        "filename": file.filename, 
        "content_type": file.content_type, 
        "content": content, 
        "uploaded_at": datetime.utcnow() 
    } 
    result = await db.multimedia_files.insert_one(poster_doc) 
    return {"message": "Event poster uploaded", "id": str(result.inserted_id)}

# Display Event Poster
# This retreives and displays an event image by its id passed in the URL path
# The binary file is streamed back to the user
# StreamingResponse prevents loading the whole image into memory at once
@app.get("/get_event_poster/{poster_id}") 
async def get_event_poster(poster_id: str): 
    poster_doc = await db.multimedia_files.find_one({"_id": ObjectId(poster_id)}) 
    if poster_doc is None: 
        raise HTTPException(status_code=404, detail="Event poster not found")   
    return StreamingResponse(io.BytesIO(poster_doc["content"]), media_type=poster_doc["content_type"])

# Upload Video
# This endpoint uploads a promotional video for a specific event by providing the event_id in the URL path
# The video file is sent in the request body as form data
# The video is stored as binary data in the MongoDB multimedia_files collection
@app.post("/upload_promo_video/{event_id}") 
async def upload_promo_video(event_id: str, file: UploadFile = File(...)): 
    content = await file.read() 
    video_doc = { 
        "event_id": event_id, 
        "filename": file.filename, 
        "content_type": file.content_type, 
        "content": content, 
        "uploaded_at": datetime.utcnow() 
    } 
    result = await db.multimedia_files.insert_one(video_doc) 
    return {"message": "Event video uploaded", "id": str(result.inserted_id)}

# Display Video
# This retrieves the video by using streaming response to stream the video back to the user
# The video id is passed in the URL path
# StreamingResponse prevents loading the whole video into memory at once and video can be played
@app.get("/get_promo_video/{video_id}") 
async def get_promo_video(video_id: str): 
    video_doc = await db.multimedia_files.find_one({"_id": ObjectId(video_id)}) 
    if video_doc is None: 
        raise HTTPException(status_code=404, detail="Event video not found")
    return StreamingResponse(io.BytesIO(video_doc["content"]), media_type=video_doc["content_type"])

# Upload Venue Image
# This endpoint uploads an image for a venue by providing its id in the URL path
# The image is uploaded as binary data
@app.post("/upload_venue_photo/{venue_id}")
async def upload_venue_photo(venue_id: str, file: UploadFile = File(...)):
    content = await file.read()
    image_doc = {
        "venue_id": venue_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "content": content,
        "uploaded_at": datetime.utcnow()
    }
    result = await db.multimedia_files.insert_one(image_doc)
    return {"message": "Venue image uploaded", "id": str(result.inserted_id)}

# Display Venue Image
# This endpoint retreives the image by the id passed in the URL path
# It streams the image bytes back to the user
@app.get("/get_venue_photo/{image_id}")
async def get_venue_photo(image_id: str):
    image_doc = await db.multimedia_files.find_one({"_id": ObjectId(image_id)})
    if image_doc is None:
        raise HTTPException(status_code=404, detail="Venue image not found")
    return StreamingResponse(io.BytesIO(image_doc["content"]), media_type=image_doc["content_type"])