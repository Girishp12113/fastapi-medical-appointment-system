# FastAPI Medical Appointment System

A complete FastAPI backend system for managing medical appointments, doctors, and patients.

## Features Implemented

### Day 1 - GET APIs
- Home route with welcome message
- List all doctors
- Get doctor by ID
- List all appointments
- Doctors summary endpoint

### Day 2 - POST + Pydantic
- Appointment booking with validation
- Request body validation with Field constraints
- Error handling for invalid inputs

### Day 3 - Helper Functions
- find_doctor() helper function
- calculate_appointment_cost() helper
- Filter doctors with Query parameters

### Day 4 - CRUD Operations
- Add new doctors (POST)
- Update doctor information (PUT)
- Delete doctors (DELETE)
- Proper status codes (201, 404)

### Day 5 - Multi-step Workflow
- Appointment booking workflow
- Appointment cancellation
- Patient appointment history
- Doctor schedule management

### Day 6 - Advanced APIs
- Search doctors by name/specialization
- Sort doctors by name/fee/experience
- Pagination for doctor listings
- Combined browse endpoint

## Installation

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
uvicorn main:app --reload
```

Visit http://127.0.0.1:8000/docs for interactive API documentation.

## API Endpoints

### Doctors
- GET / - Welcome message
- GET /doctors - List all doctors
- GET /doctors/{doctor_id} - Get doctor by ID
- GET /doctors/summary - Doctors summary
- POST /doctors - Add new doctor
- PUT /doctors/{doctor_id} - Update doctor
- DELETE /doctors/{doctor_id} - Remove doctor
- GET /doctors/search - Search doctors
- GET /doctors/sort - Sort doctors
- GET /doctors/page - Paginate doctors
- GET /doctors/browse - Combined search/sort/page

### Appointments
- GET /appointments - List all appointments
- POST /appointments - Book appointment
- GET /appointments/{appointment_id} - Get appointment by ID
- DELETE /appointments/{appointment_id} - Cancel appointment
- GET /appointments/search - Search appointments
- GET /appointments/sort - Sort appointments
- GET /appointments/page - Paginate appointments

### Workflow
- GET /appointments/patient/{patient_name} - Patient history
- GET /doctors/available - Available doctors
- POST /appointments/bulk - Bulk booking
