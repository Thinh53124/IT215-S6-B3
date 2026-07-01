from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

app = FastAPI()


class RoomCreate(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    capacity: int = Field(..., gt=0)
    status: str = Field(...)


class RoomUpdate(BaseModel):
    code: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    capacity: int = Field(..., gt=0)
    status: str = Field(...)


class RoomBookingCreate(BaseModel):
    room_id: int
    class_name: str = Field(..., min_length=1)
    student_count: int = Field(..., gt=0)
    date: str
    slot: str


def not_found_room(room_id: int):
    for room in rooms:
        if room["id"] == room_id:
            return room
    raise HTTPException(status_code=404, detail="Room not found")


@app.post("/rooms")
async def create_room(room: RoomCreate):
    for i in rooms:
        if i["code"] == room.code:
            raise HTTPException(status_code=409, detail="This code already exist!")

    if room.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        raise HTTPException(status_code=400, detail="Invalid status")

    new_room = {
        "id": len(rooms) + 1,
        **room.model_dump()
    }

    rooms.append(new_room)

    return {"message": "Create room successfully", "data": new_room}


@app.get("/rooms")
async def get_rooms(keyword: str = "", status: str = "", min_capacity: int = 0):
    result = []

    for room in rooms:
        if keyword and keyword.lower() not in room["code"].lower() and keyword.lower() not in room["name"].lower():
            continue

        if status and room["status"] != status:
            continue

        if min_capacity and room["capacity"] < min_capacity:
            continue

        result.append(room)

    return {"message": "Get rooms successfully", "data": result}


@app.get("/rooms/{room_id}")
async def get_room(room_id: int):
    room = not_found_room(room_id)
    return {"message": "Get room successfully", "data": room}


@app.put("/rooms/{room_id}")
async def update_room(room_id: int, room_update: RoomUpdate):
    room = not_found_room(room_id)

    for i in rooms:
        if i["code"] == room_update.code and i["id"] != room_id:
            raise HTTPException(status_code=409, detail="This code already exist!")

    if room_update.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]:
        raise HTTPException(status_code=400, detail="Invalid status")

    room["code"] = room_update.code
    room["name"] = room_update.name
    room["capacity"] = room_update.capacity
    room["status"] = room_update.status

    return {"message": "Room updated successfully", "data": room}


@app.delete("/rooms/{room_id}")
async def delete_room(room_id: int):
    room = not_found_room(room_id)
    rooms.remove(room)

    return {"message": "Room deleted successfully"}


@app.post("/room-bookings")
async def create_booking(booking: RoomBookingCreate):
    room = not_found_room(booking.room_id)

    if room["status"] != "AVAILABLE":
        raise HTTPException(status_code=400, detail="Room is not available")

    if booking.student_count > room["capacity"]:
        raise HTTPException(status_code=400, detail="Student count exceeds room capacity")

    if booking.slot not in ["MORNING", "AFTERNOON", "EVENING"]:
        raise HTTPException(status_code=400, detail="Invalid slot")

    for i in room_bookings:
        if i["room_id"] == booking.room_id and i["date"] == booking.date and i["slot"] == booking.slot:
            raise HTTPException(status_code=409, detail="Room already booked")

    new_booking = {
        "id": len(room_bookings) + 1,
        **booking.model_dump()
    }

    room_bookings.append(new_booking)

    return {"message": "Booking created successfully", "data": new_booking}


@app.get("/room-bookings")
async def get_bookings():
    return {"message": "Get bookings successfully", "data": room_bookings}