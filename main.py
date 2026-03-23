from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from typing import List, Optional
import math

app = FastAPI()

# Data storage
doctors = []
appointments = []
doctor_counter = 1
appointment_counter = 1

# Initial sample data
doctors = [
    {
        "id": 1,
        "name": "Dr. Sarah Johnson",
        "specialization": "Cardiologist",
        "experience_years": 15,
        "consultation_fee": 500,
        "is_available": True,
        "rating": 4.8
    },
    {
        "id": 2,
        "name": "Dr. Michael Chen",
        "specialization": "Neurologist", 
        "experience_years": 12,
        "consultation_fee": 600,
        "is_available": True,
        "rating": 4.9
    },
    {
        "id": 3,
        "name": "Dr. Emily Davis",
        "specialization": "Pediatrician",
        "experience_years": 8,
        "consultation_fee": 400,
        "is_available": False,
        "rating": 4.7
    },
    {
        "id": 4,
        "name": "Dr. Robert Wilson",
        "specialization": "Orthopedic",
        "experience_years": 20,
        "consultation_fee": 550,
        "is_available": True,
        "rating": 4.6
    },
    {
        "id": 5,
        "name": "Dr. Lisa Anderson",
        "specialization": "Dermatologist",
        "experience_years": 10,
        "consultation_fee": 450,
        "is_available": True,
        "rating": 4.8
    },
    {
        "id": 6,
        "name": "Dr. James Taylor",
        "specialization": "General Physician",
        "experience_years": 25,
        "consultation_fee": 350,
        "is_available": True,
        "rating": 4.5
    }
]

doctor_counter = 7
appointment_counter = 1

# Pydantic Models
class AppointmentRequest(BaseModel):
    patient_name: str = Field(..., min_length=2)
    doctor_id: int = Field(..., gt=0)
    appointment_date: str = Field(..., min_length=8)  # YYYY-MM-DD format
    appointment_time: str = Field(..., min_length=5)  # HH:MM format
    reason: str = Field(..., min_length=5)
    is_emergency: bool = Field(default=False)

class NewDoctorRequest(BaseModel):
    name: str = Field(..., min_length=2)
    specialization: str = Field(..., min_length=2)
    experience_years: int = Field(..., gt=0, le=50)
    consultation_fee: int = Field(..., gt=0, le=2000)
    is_available: bool = Field(default=True)
    rating: float = Field(default=4.0, ge=1.0, le=5.0)

class BulkAppointmentRequest(BaseModel):
    patient_name: str = Field(..., min_length=2)
    appointments: List[dict] = Field(..., min_items=1)

# Helper Functions
def find_doctor(doctor_id: int) -> Optional[dict]:
    """Find doctor by ID"""
    for doctor in doctors:
        if doctor["id"] == doctor_id:
            return doctor
    return None

def find_appointment(appointment_id: int) -> Optional[dict]:
    """Find appointment by ID"""
    for appointment in appointments:
        if appointment["id"] == appointment_id:
            return appointment
    return None

def calculate_appointment_cost(doctor: dict, is_emergency: bool = False) -> dict:
    """Calculate appointment cost with breakdown"""
    base_fee = doctor["consultation_fee"]
    emergency_charge = 200 if is_emergency else 0
    total = base_fee + emergency_charge
    
    return {
        "base_fee": base_fee,
        "emergency_charge": emergency_charge,
        "total_cost": total
    }

def filter_doctors_logic(specialization: Optional[str] = None, 
                        max_fee: Optional[int] = None,
                        is_available: Optional[bool] = None,
                        min_experience: Optional[int] = None) -> List[dict]:
    """Filter doctors based on criteria"""
    filtered = doctors.copy()
    
    if specialization is not None:
        filtered = [d for d in filtered if d["specialization"].lower() == specialization.lower()]
    
    if max_fee is not None:
        filtered = [d for d in filtered if d["consultation_fee"] <= max_fee]
    
    if is_available is not None:
        filtered = [d for d in filtered if d["is_available"] == is_available]
    
    if min_experience is not None:
        filtered = [d for d in filtered if d["experience_years"] >= min_experience]
    
    return filtered

# ===== DAY 1 - GET ENDPOINTS =====

@app.get("/")
def home():
    """Q1: Home route with welcome message"""
    return {"message": "Welcome to MedCare Medical Appointment System"}

@app.get("/doctors")
def get_all_doctors():
    """Q2: Get all doctors with total count"""
    return {
        "doctors": doctors,
        "total": len(doctors),
        "available_count": len([d for d in doctors if d["is_available"]])
    }

@app.get("/doctors/{doctor_id}")
def get_doctor_by_id(doctor_id: int):
    """Q3: Get doctor by ID"""
    doctor = find_doctor(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    return doctor

@app.get("/appointments")
def get_all_appointments():
    """Q4: Get all appointments with total count"""
    return {
        "appointments": appointments,
        "total": len(appointments),
        "total_revenue": sum([a["total_cost"] for a in appointments])
    }

@app.get("/doctors/summary")
def get_doctors_summary():
    """Q5: Doctors summary endpoint"""
    specializations = list(set([d["specialization"] for d in doctors]))
    specialization_counts = {}
    for spec in specializations:
        specialization_counts[spec] = len([d for d in doctors if d["specialization"] == spec])
    
    return {
        "total_doctors": len(doctors),
        "available_doctors": len([d for d in doctors if d["is_available"]]),
        "unavailable_doctors": len([d for d in doctors if not d["is_available"]]),
        "specializations": specializations,
        "specialization_breakdown": specialization_counts,
        "average_consultation_fee": sum([d["consultation_fee"] for d in doctors]) / len(doctors),
        "highest_rated_doctor": max(doctors, key=lambda x: x["rating"])["name"],
        "most_experienced_doctor": max(doctors, key=lambda x: x["experience_years"])["name"]
    }

# ===== DAY 2 - POST + PYDANTIC =====

@app.post("/appointments")
def book_appointment(appointment: AppointmentRequest):
    """Q6: Book new appointment with Pydantic validation"""
    doctor = find_doctor(appointment.doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    if not doctor["is_available"]:
        raise HTTPException(status_code=400, detail="Doctor is not available for appointments")
    
    # Calculate cost
    cost_breakdown = calculate_appointment_cost(doctor, appointment.is_emergency)
    
    # Create appointment
    global appointment_counter
    new_appointment = {
        "id": appointment_counter,
        "patient_name": appointment.patient_name,
        "doctor_id": appointment.doctor_id,
        "doctor_name": doctor["name"],
        "specialization": doctor["specialization"],
        "appointment_date": appointment.appointment_date,
        "appointment_time": appointment.appointment_time,
        "reason": appointment.reason,
        "is_emergency": appointment.is_emergency,
        "status": "scheduled",
        "cost_breakdown": cost_breakdown,
        "total_cost": cost_breakdown["total_cost"]
    }
    
    appointments.append(new_appointment)
    appointment_counter += 1
    
    return {
        "message": "Appointment booked successfully",
        "appointment": new_appointment
    }

# ===== DAY 3 - HELPER FUNCTIONS =====

@app.get("/doctors/filter")
def filter_doctors(
    specialization: Optional[str] = Query(None),
    max_fee: Optional[int] = Query(None),
    is_available: Optional[bool] = Query(None),
    min_experience: Optional[int] = Query(None)
):
    """Q10: Filter doctors with multiple criteria"""
    filtered_doctors = filter_doctors_logic(specialization, max_fee, is_available, min_experience)
    
    return {
        "filtered_doctors": filtered_doctors,
        "total_found": len(filtered_doctors),
        "filters_applied": {
            "specialization": specialization,
            "max_fee": max_fee,
            "is_available": is_available,
            "min_experience": min_experience
        }
    }

# ===== DAY 4 - CRUD OPERATIONS =====

@app.post("/doctors", status_code=201)
def add_doctor(doctor: NewDoctorRequest):
    """Q11: Add new doctor"""
    # Check for duplicate doctor name
    for existing_doctor in doctors:
        if existing_doctor["name"].lower() == doctor.name.lower():
            raise HTTPException(status_code=400, detail="Doctor with this name already exists")
    
    global doctor_counter
    new_doctor = {
        "id": doctor_counter,
        "name": doctor.name,
        "specialization": doctor.specialization,
        "experience_years": doctor.experience_years,
        "consultation_fee": doctor.consultation_fee,
        "is_available": doctor.is_available,
        "rating": doctor.rating
    }
    
    doctors.append(new_doctor)
    doctor_counter += 1
    
    return {
        "message": "Doctor added successfully",
        "doctor": new_doctor
    }

@app.put("/doctors/{doctor_id}")
def update_doctor(doctor_id: int, 
                  consultation_fee: Optional[int] = Query(None),
                  is_available: Optional[bool] = Query(None)):
    """Q12: Update doctor information"""
    doctor = find_doctor(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    if consultation_fee is not None:
        if consultation_fee <= 0 or consultation_fee > 2000:
            raise HTTPException(status_code=400, detail="Invalid consultation fee")
        doctor["consultation_fee"] = consultation_fee
    
    if is_available is not None:
        doctor["is_available"] = is_available
    
    return {
        "message": "Doctor updated successfully",
        "doctor": doctor
    }

@app.delete("/doctors/{doctor_id}")
def delete_doctor(doctor_id: int):
    """Q13: Delete doctor"""
    doctor = find_doctor(doctor_id)
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    # Check if doctor has active appointments
    active_appointments = [a for a in appointments if a["doctor_id"] == doctor_id and a["status"] == "scheduled"]
    if active_appointments:
        raise HTTPException(status_code=400, detail="Cannot delete doctor with active appointments")
    
    doctors.remove(doctor)
    
    return {
        "message": "Doctor deleted successfully",
        "deleted_doctor": doctor
    }

# ===== DAY 5 - MULTI-STEP WORKFLOW =====

@app.get("/appointments/patient/{patient_name}")
def get_patient_appointments(patient_name: str):
    """Q14: Get patient appointment history"""
    patient_appointments = [a for a in appointments if a["patient_name"].lower() == patient_name.lower()]
    
    if not patient_appointments:
        return {"message": "No appointments found for this patient", "appointments": []}
    
    total_spent = sum([a["total_cost"] for a in patient_appointments])
    
    return {
        "patient_name": patient_name,
        "appointments": patient_appointments,
        "total_appointments": len(patient_appointments),
        "total_spent": total_spent,
        "upcoming_appointments": [a for a in patient_appointments if a["status"] == "scheduled"],
        "completed_appointments": [a for a in patient_appointments if a["status"] == "completed"]
    }

@app.get("/doctors/available")
def get_available_doctors():
    """Q15: Get available doctors"""
    available_doctors = [d for d in doctors if d["is_available"]]
    
    return {
        "available_doctors": available_doctors,
        "total_available": len(available_doctors),
        "specializations_available": list(set([d["specialization"] for d in available_doctors]))
    }

@app.delete("/appointments/{appointment_id}")
def cancel_appointment(appointment_id: int):
    """Q15: Cancel appointment"""
    appointment = find_appointment(appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    
    if appointment["status"] == "cancelled":
        raise HTTPException(status_code=400, detail="Appointment already cancelled")
    
    appointment["status"] = "cancelled"
    
    return {
        "message": "Appointment cancelled successfully",
        "appointment": appointment
    }

# ===== DAY 6 - SEARCH, SORT, PAGINATION =====

@app.get("/doctors/search")
def search_doctors(keyword: str = Query(..., min_length=1)):
    """Q16: Search doctors by name or specialization"""
    keyword_lower = keyword.lower()
    results = []
    
    for doctor in doctors:
        if (keyword_lower in doctor["name"].lower() or 
            keyword_lower in doctor["specialization"].lower()):
            results.append(doctor)
    
    if not results:
        return {"message": f"No doctors found matching '{keyword}'", "results": [], "total_found": 0}
    
    return {
        "search_keyword": keyword,
        "results": results,
        "total_found": len(results)
    }

@app.get("/doctors/sort")
def sort_doctors(sort_by: str = Query(default="consultation_fee"), 
                order: str = Query(default="asc")):
    """Q17: Sort doctors"""
    valid_sort_fields = ["name", "consultation_fee", "experience_years", "rating"]
    valid_orders = ["asc", "desc"]
    
    if sort_by not in valid_sort_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort field. Choose from: {valid_sort_fields}")
    
    if order not in valid_orders:
        raise HTTPException(status_code=400, detail=f"Invalid order. Choose from: {valid_orders}")
    
    reverse_order = order == "desc"
    sorted_doctors = sorted(doctors, key=lambda x: x[sort_by], reverse=reverse_order)
    
    return {
        "sorted_doctors": sorted_doctors,
        "sort_by": sort_by,
        "order": order,
        "total": len(sorted_doctors)
    }

@app.get("/doctors/page")
def paginate_doctors(page: int = Query(default=1, ge=1),
                    limit: int = Query(default=3, ge=1, le=10)):
    """Q18: Paginate doctors"""
    total = len(doctors)
    total_pages = math.ceil(total / limit)
    
    if page > total_pages:
        raise HTTPException(status_code=404, detail="Page not found")
    
    start = (page - 1) * limit
    end = start + limit
    paginated_doctors = doctors[start:end]
    
    return {
        "doctors": paginated_doctors,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1
    }

@app.get("/appointments/search")
def search_appointments(patient_name: str = Query(..., min_length=1)):
    """Q19: Search appointments by patient name"""
    name_lower = patient_name.lower()
    results = [a for a in appointments if name_lower in a["patient_name"].lower()]
    
    if not results:
        return {"message": f"No appointments found for patient '{patient_name}'", "results": [], "total_found": 0}
    
    return {
        "search_patient": patient_name,
        "results": results,
        "total_found": len(results)
    }

@app.get("/appointments/sort")
def sort_appointments(sort_by: str = Query(default="total_cost"),
                    order: str = Query(default="asc")):
    """Q19: Sort appointments"""
    valid_sort_fields = ["total_cost", "appointment_date", "patient_name"]
    valid_orders = ["asc", "desc"]
    
    if sort_by not in valid_sort_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort field. Choose from: {valid_sort_fields}")
    
    if order not in valid_orders:
        raise HTTPException(status_code=400, detail=f"Invalid order. Choose from: {valid_orders}")
    
    reverse_order = order == "desc"
    sorted_appointments = sorted(appointments, key=lambda x: x[sort_by], reverse=reverse_order)
    
    return {
        "sorted_appointments": sorted_appointments,
        "sort_by": sort_by,
        "order": order,
        "total": len(sorted_appointments)
    }

@app.get("/appointments/page")
def paginate_appointments(page: int = Query(default=1, ge=1),
                        limit: int = Query(default=3, ge=1, le=10)):
    """Q19: Paginate appointments"""
    total = len(appointments)
    total_pages = math.ceil(total / limit)
    
    if page > total_pages:
        raise HTTPException(status_code=404, detail="Page not found")
    
    start = (page - 1) * limit
    end = start + limit
    paginated_appointments = appointments[start:end]
    
    return {
        "appointments": paginated_appointments,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1
    }

@app.get("/doctors/browse")
def browse_doctors(
    keyword: Optional[str] = Query(None),
    specialization: Optional[str] = Query(None),
    max_fee: Optional[int] = Query(None),
    is_available: Optional[bool] = Query(None),
    min_experience: Optional[int] = Query(None),
    sort_by: str = Query(default="consultation_fee"),
    order: str = Query(default="asc"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=4, ge=1, le=10)
):
    """Q20: Combined browse endpoint"""
    # Step 1: Filter
    filtered = filter_doctors_logic(specialization, max_fee, is_available, min_experience)
    
    # Step 2: Search
    if keyword:
        keyword_lower = keyword.lower()
        filtered = [d for d in filtered if (keyword_lower in d["name"].lower() or 
                                           keyword_lower in d["specialization"].lower())]
    
    # Step 3: Sort
    valid_sort_fields = ["name", "consultation_fee", "experience_years", "rating"]
    if sort_by not in valid_sort_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort field. Choose from: {valid_sort_fields}")
    
    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Invalid order. Choose from: ['asc', 'desc']")
    
    reverse_order = order == "desc"
    filtered.sort(key=lambda x: x[sort_by], reverse=reverse_order)
    
    # Step 4: Paginate
    total = len(filtered)
    total_pages = math.ceil(total / limit)
    
    if page > total_pages:
        raise HTTPException(status_code=404, detail="Page not found")
    
    start = (page - 1) * limit
    end = start + limit
    paginated_results = filtered[start:end]
    
    return {
        "doctors": paginated_results,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1,
        "filters_applied": {
            "keyword": keyword,
            "specialization": specialization,
            "max_fee": max_fee,
            "is_available": is_available,
            "min_experience": min_experience,
            "sort_by": sort_by,
            "order": order
        }
    }

# Additional workflow endpoints
@app.post("/appointments/bulk", status_code=201)
def bulk_book_appointments(request: BulkAppointmentRequest):
    """Additional: Bulk appointment booking"""
    booked_appointments = []
    total_cost = 0
    
    for apt_data in request.appointments:
        doctor_id = apt_data.get("doctor_id")
        doctor = find_doctor(doctor_id)
        
        if not doctor:
            raise HTTPException(status_code=404, detail=f"Doctor with ID {doctor_id} not found")
        
        if not doctor["is_available"]:
            raise HTTPException(status_code=400, detail=f"Doctor {doctor['name']} is not available")
        
        cost_breakdown = calculate_appointment_cost(doctor, apt_data.get("is_emergency", False))
        
        global appointment_counter
        new_appointment = {
            "id": appointment_counter,
            "patient_name": request.patient_name,
            "doctor_id": doctor_id,
            "doctor_name": doctor["name"],
            "specialization": doctor["specialization"],
            "appointment_date": apt_data.get("appointment_date"),
            "appointment_time": apt_data.get("appointment_time"),
            "reason": apt_data.get("reason"),
            "is_emergency": apt_data.get("is_emergency", False),
            "status": "scheduled",
            "cost_breakdown": cost_breakdown,
            "total_cost": cost_breakdown["total_cost"]
        }
        
        appointments.append(new_appointment)
        booked_appointments.append(new_appointment)
        total_cost += cost_breakdown["total_cost"]
        appointment_counter += 1
    
    return {
        "message": f"Successfully booked {len(booked_appointments)} appointments",
        "appointments": booked_appointments,
        "total_cost": total_cost
    }

@app.get("/appointments/{appointment_id}")
def get_appointment_by_id(appointment_id: int):
    """Additional: Get appointment by ID"""
    appointment = find_appointment(appointment_id)
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appointment
