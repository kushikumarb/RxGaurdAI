from backend.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert "RxGuideAI API is running!" in response.json()["message"]

def test_analyze_with_interaction():
    payload = {
        "age": 40,
        "drugs": ["warfarin", "ibuprofen"]
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "Increased risk of bleeding." in data["interactions"]

def test_analyze_with_nlp():
    payload = {
        "age": 50,
        "drugs": ["ibuprofen"],
        "unstructured_text": "Patient prescribed ibuprofen 200 mg every 6 hours."
    }
    response = client.post("/analyze", json=payload)
    assert response.status_code == 200
    assert "dosages" in response.json()


def test_analyze_with_age():
    """
    Tests the /analyze endpoint with both required fields: drugs and age.
    Assertions are updated to match the actual API response structure.
    """
    payload = {
        "drugs": ["Aspirin", "Ibuprofen"],
        "age": 30
    }
    
    response = client.post("/analyze", json=payload)
    
    assert response.status_code == 200
    
    data = response.json()

    # The API returns a flat dictionary, so we assert for its specific keys
    assert "alternatives" in data
    assert "dosages" in data
    assert "interactions" in data
    assert "nlp_extraction" in data
    
    # Assert that the drugs we sent are present in the response dictionaries
    assert "Aspirin" in data["alternatives"]
    assert "Ibuprofen" in data["alternatives"]
    assert "Aspirin" in data["dosages"]
    assert "Ibuprofen" in data["dosages"]
    
    # We can also add more specific checks on the values if needed
    assert len(data["interactions"]) == 0

def test_analyze_with_age_and_one_drug():
    """
    Tests the /analyze endpoint with one drug and the required age field.
    Assertions are updated to match the actual API response structure.
    """
    payload = {
        "drugs": ["Aspirin"],
        "age": 30
    }

    response = client.post("/analyze", json=payload)

    assert response.status_code == 200
    
    data = response.json()
    
    # Assert for the specific keys returned by the API
    assert "alternatives" in data
    assert "dosages" in data
    assert "interactions" in data
    assert "nlp_extraction" in data
    
    # Assert that the drug we sent is present in the response
    assert "Aspirin" in data["alternatives"]
    assert "Aspirin" in data["dosages"]
    assert len(data["interactions"]) == 0