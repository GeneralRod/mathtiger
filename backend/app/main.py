from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db
from app.routers import students, exercises, teacher_dashboard, rekenmuur, number_sense, retention, motivation, parents, ml_diagnostics, reports, transfer, integrations, special_needs, simulation

# Initialize database
init_db()

# Create FastAPI app
app = FastAPI(
    title="Rekenautomatisering Platform",
    version="1.0.0",
    description="Ultieme automatiseringswebsite voor rekenen op de basisschool"
)

# Configure CORS for local frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000", "http://127.0.0.1:5173", "http://127.0.0.1:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(students.router, prefix="/api", tags=["students"])
app.include_router(exercises.router, prefix="/api", tags=["exercises"])
app.include_router(teacher_dashboard.router, prefix="/api", tags=["teacher-dashboard"])
app.include_router(rekenmuur.router, prefix="/api", tags=["rekenmuur"])
app.include_router(number_sense.router, prefix="/api", tags=["number-sense"])
app.include_router(retention.router, prefix="/api", tags=["retention"])
app.include_router(motivation.router, prefix="/api", tags=["motivation"])
app.include_router(parents.router, prefix="/api", tags=["parents"])
app.include_router(ml_diagnostics.router, prefix="/api", tags=["ml-diagnostics"])
app.include_router(reports.router, prefix="/api", tags=["reports"])
app.include_router(transfer.router, prefix="/api", tags=["transfer"])
app.include_router(integrations.router, prefix="/api", tags=["integrations"])
app.include_router(special_needs.router, prefix="/api", tags=["special-needs"])
app.include_router(simulation.router, prefix="/api", tags=["simulation"])


@app.get("/")
def read_root():
    return {"message": "Rekenautomatisering Platform API"}

