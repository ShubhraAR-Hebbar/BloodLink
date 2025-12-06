from fastapi import FastAPI
from pydantic import BaseModel
from typing import List
from blood_logic import get_compatible_donors, predict_demand

app = FastAPI(title="BloodLink AI", version="1.0")

class Donor(BaseModel):
    id: str
    blood_group: str
    latitude: float
    longitude: float
    availability_status: str

class MatchRequest(BaseModel):
    recipient_blood_group: str
    latitude: float
    longitude: float
    radius_km: float = 10.0
    donors_pool: List[Donor]

@app.get("/")
def home():
    return {"status": "AI Service Online", "version": "1.0"}

@app.post("/match")
def match_donors(request: MatchRequest):
    """
    Receives Recipient Data + List of Potential Donors.
    Returns sorted list of compatible donors within radius.
    """
    try:
        donors_list = [d.model_dump() for d in request.donors_pool]
        patient_coords = (request.latitude, request.longitude)
        
        matches = get_compatible_donors(
            request.recipient_blood_group, 
            donors_list, 
            request.radius_km, 
            patient_coords
        )
        
        return {
            "success": True,
            "matches": matches, 
            "total_found": len(matches)
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

@app.get("/prediction")
def ai_prediction():
    return predict_demand(None)
