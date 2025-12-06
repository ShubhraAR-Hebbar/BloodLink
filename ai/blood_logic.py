from geopy.distance import geodesic

# Key: Recipient Blood Type
# Value: List of Compatible Donor Blood Types
RECIPIENT_RULES = {
    'A+': ['A+', 'A-', 'O+', 'O-'],
    'O+': ['O+', 'O-'],
    'B+': ['B+', 'B-', 'O+', 'O-'],
    'AB+': ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'],
    'A-': ['A-', 'O-'],
    'O-': ['O-'],
    'B-': ['B-', 'O-'],
    'AB-': ['AB-', 'A-', 'B-', 'O-']
}

def get_compatible_donors(recipient_blood_group: str, donors: list[dict], max_distance_km: float = 10.0, patient_coords: tuple = (0,0)):
    """
    Filters donors based on:
    1. Blood Compatibility
    2. Distance (using Geodesic)
    """
    compatible_types = RECIPIENT_RULES.get(recipient_blood_group, [])
    
    matched = []
    
    for donor in donors:
        # Check Blood Compatibility
        if donor['blood_group'] not in compatible_types:
            continue
            
        # Check Availability
        if donor.get('availability_status') != 'available':
            continue

        # Check Distance
        donor_coords = (donor['latitude'], donor['longitude'])
        distance = geodesic(patient_coords, donor_coords).km
        
        if distance <= max_distance_km:
            donor['distance_km'] = round(distance, 2)
            matched.append(donor)
            
    # Sort by distance (nearest first)
    matched.sort(key=lambda x: x['distance_km'])
    
    return matched

def predict_demand(data):
    """
    AI Stub: Predict high demand areas based on historical data
    """
    # This would ideally use a Random Forest or LSTM model trained on accident/hospital data
    return {"prediction": "High demand expected in Sector 4"}
