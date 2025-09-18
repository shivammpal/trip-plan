# File: app/main.py (Updated)

from fastapi import FastAPI
from app.routers import auth, profile,trips, destinations,  itinerary, expenses, recommendations, gamification,transport# <-- 1. IMPORT THE NEW ROUTER

# Create an instance of the FastAPI application
app = FastAPI(
    title="BudgetTripPlanner API",
    description="API for planning budget-friendly trips.",
    version="0.1.0"
)

# Include the existing and new routers
app.include_router(auth.router)
app.include_router(profile.router) # <-- 2. INCLUDE THE NEW ROUTER
app.include_router(trips.router)
app.include_router(destinations.router)
app.include_router(itinerary.router) # <-- ADD THIS
app.include_router(expenses.router) 
app.include_router(recommendations.router)
app.include_router(gamification.router) # <-- ADD THIS
app.include_router(transport.router)
# Root endpoint for health checks
@app.get("/", tags=["Root"])
async def read_root():
    """
    A simple health-check endpoint.
    """
    return {"status": "ok", "message": "Welcome to the BudgetTripPlanner API!"}