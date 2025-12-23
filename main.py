from typing import Optional, List
from datetime import date, time

from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Field, SQLModel, create_engine, Session, select

# ----------------- DB CONFIG -----------------
DATABASE_URL = "sqlite:///./hospital.db"
engine = create_engine(DATABASE_URL, echo=False)


class Doctor(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    specialty: Optional[str] = None
    phone: Optional[str] = None


class Patient(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    age: int
    diagnosis: Optional[str] = None
    doctor_id: Optional[int] = Field(default=None, foreign_key="doctor.id")


class Room(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    room_number: str
    type: Optional[str] = None  # ICU / Normal / ER
    status: str = "Available"   # Available / Occupied


class Appointment(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    patient_id: int = Field(foreign_key="patient.id")
    doctor_id: int = Field(foreign_key="doctor.id")
    date: date
    time: time
    status: str = "Scheduled"  # Scheduled / Completed / Cancelled


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


app = FastAPI(title="Hospital Management API")

# ----------------- CORS -----------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # في الإنتاج خليه دومين الفرونت
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    create_db_and_tables()


# ----------------- DASHBOARD STATS -----------------
@app.get("/dashboard/stats")
def get_stats(session: Session = Depends(get_session)):
    total_doctors = session.exec(select(Doctor)).all()
    total_patients = session.exec(select(Patient)).all()
    available_rooms = session.exec(
        select(Room).where(Room.status == "Available")
    ).all()
    return {
        "totalDoctors": len(total_doctors),
        "totalPatients": len(total_patients),
        "availableRooms": len(available_rooms),
    }


# ----------------- DOCTORS CRUD -----------------
@app.get("/doctors", response_model=List[Doctor])
def list_doctors(session: Session = Depends(get_session)):
    return session.exec(select(Doctor)).all()


@app.post("/doctors", response_model=Doctor)
def create_doctor(doctor: Doctor, session: Session = Depends(get_session)):
    session.add(doctor)
    session.commit()
    session.refresh(doctor)
    return doctor


@app.put("/doctors/{doctor_id}", response_model=Doctor)
def update_doctor(
    doctor_id: int, data: Doctor, session: Session = Depends(get_session)
):
    doctor = session.get(Doctor, doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(doctor, key, value)
    session.add(doctor)
    session.commit()
    session.refresh(doctor)
    return doctor


@app.delete("/doctors/{doctor_id}")
def delete_doctor(doctor_id: int, session: Session = Depends(get_session)):
    doctor = session.get(Doctor, doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    session.delete(doctor)
    session.commit()
    return {"ok": True}


# ----------------- PATIENTS CRUD -----------------
@app.get("/patients", response_model=List[Patient])
def list_patients(session: Session = Depends(get_session)):
    return session.exec(select(Patient)).all()


@app.post("/patients", response_model=Patient)
def create_patient(patient: Patient, session: Session = Depends(get_session)):
    session.add(patient)
    session.commit()
    session.refresh(patient)
    return patient


@app.put("/patients/{patient_id}", response_model=Patient)
def update_patient(
    patient_id: int, data: Patient, session: Session = Depends(get_session)
):
    patient = session.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(patient, key, value)
    session.add(patient)
    session.commit()
    session.refresh(patient)
    return patient


@app.delete("/patients/{patient_id}")
def delete_patient(patient_id: int, session: Session = Depends(get_session)):
    patient = session.get(Patient, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    session.delete(patient)
    session.commit()
    return {"ok": True}


# ----------------- ROOMS CRUD -----------------
@app.get("/rooms", response_model=List[Room])
def list_rooms(session: Session = Depends(get_session)):
    return session.exec(select(Room)).all()


@app.post("/rooms", response_model=Room)
def create_room(room: Room, session: Session = Depends(get_session)):
    session.add(room)
    session.commit()
    session.refresh(room)
    return room


@app.put("/rooms/{room_id}", response_model=Room)
def update_room(
    room_id: int, data: Room, session: Session = Depends(get_session)
):
    room = session.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(room, key, value)
    session.add(room)
    session.commit()
    session.refresh(room)
    return room


@app.delete("/rooms/{room_id}")
def delete_room(room_id: int, session: Session = Depends(get_session)):
    room = session.get(Room, room_id)
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    session.delete(room)
    session.commit()
    return {"ok": True}


# ----------------- APPOINTMENTS CRUD -----------------
@app.get("/appointments", response_model=List[Appointment])
def list_appointments(session: Session = Depends(get_session)):
    return session.exec(select(Appointment)).all()


@app.post("/appointments", response_model=Appointment)
def create_appointment(
    appointment: Appointment, session: Session = Depends(get_session)
):
    session.add(appointment)
    session.commit()
    session.refresh(appointment)
    return appointment


@app.put("/appointments/{appointment_id}", response_model=Appointment)
def update_appointment(
    appointment_id: int,
    data: Appointment,
    session: Session = Depends(get_session),
):
    appointment = session.get(Appointment, appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(appointment, key, value)
    session.add(appointment)
    session.commit()
    session.refresh(appointment)
    return appointment


@app.delete("/appointments/{appointment_id}")
def delete_appointment(
    appointment_id: int, session: Session = Depends(get_session)
):
    appointment = session.get(Appointment, appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    session.delete(appointment)
    session.commit()
    return {"ok": True}
