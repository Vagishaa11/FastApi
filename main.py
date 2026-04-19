from fastapi import FastAPI ,Path,HTTPException,Query
from pydantic import BaseModel ,Field
from typing import List, Annotated
import json 

app = FastAPI()

class Patient(BaseModel):
    id: Annotated[str, Field(description="Unique identifier for the patient", example="P001")]
    name: Annotated[str, Field(description="Full name of the patient")]
    city: Annotated[str, Field(description="City of residence of the patient")]
    age: Annotated[int, Field(description="Age of the patient", gt=0,lt=120)]
    gender: str
    height: float
    weight: float
    bmi: float

def load_data():
    with open('patients.json', 'r') as f:
        data= json.load(f)
        return data

@app.get("/")

def hello():
    return {"message": "Pateint management system"}

@app.get("/about")

def about():
    return {"message": "A Fully functional Patient Management System."}

@app.get('/view')
def view():
    data=load_data()
    return data

@app.get('/patient/{patient_id}')
def viewPatient(patient_id : str = Path(...,description ='Id of the patient in the DB', example='P001')):
    # load all the patient
    data=load_data()

    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404, detail="Patient not found")

@app.get('/sort')
def sort_patients(sort_by: str=Query(...,description='sort on the basis of height,weight or bmi'),order:str=Query('asc',description='sort order can be either asc or desc')):
    
    valid_fields=['height','weight','bmi']
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid sort field. Valid fields are: {', '.join(valid_fields)}")
    
    if order not in ['asc','desc']:
        raise HTTPException(status_code=400, detail="Invalid sort order. Valid orders are: asc, desc")
    
    data=load_data()
    sort_order=True if order=='desc' else False
    sorted_data=sorted(data.values(), key=lambda x: x.get(sort_by,0), reverse=sort_order)
    return sorted_data 