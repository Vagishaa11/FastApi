from fastapi import FastAPI ,Path,HTTPException,Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel ,Field,computed_field
from typing import List, Annotated , Literal ,Optional
import json 

app = FastAPI()

class Patient(BaseModel):
    id: Annotated[str, Field(..., description="Unique identifier for the patient", example="P001")]
    name: Annotated[str, Field(..., description="Full name of the patient")]
    city: Annotated[str, Field(..., description="City of residence of the patient")]
    age: Annotated[int, Field(..., description="Age of the patient", gt=0,lt=120)]
    gender: Annotated[Literal['Male', 'Female', 'Other'], Field(..., description="Gender of the patient")]
    height: Annotated[float, Field(..., description="Height of the patient in centimeters", gt=0)]
    weight: Annotated[float, Field(description="Weight of the patient in kilograms", gt=0)]
    

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight / ((self.height / 100) ** 2), 2)
        return bmi
    
    @computed_field
    @property
    def verdict(self)-> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif 18.5 <= self.bmi < 25:
            return "Normal weight"
        elif 25 <= self.bmi < 30:
            return "Overweight"
        else:
            return "Obese"
        
class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None, description="Full name of the patient")]
    city: Annotated[Optional[str], Field(default=None, description="City of residence of the patient")]
    age: Annotated[Optional[int], Field(default=None, description="Age of the patient", gt=0,lt=120)]
    gender: Annotated[Optional[Literal['Male', 'Female', 'Other']], Field(default=None, description="Gender of the patient")]
    height: Annotated[Optional[float], Field(default=None, description="Height of the patient in centimeters", gt=0)]
    weight: Annotated[Optional[float], Field(default=None, description="Weight of the patient in kilograms", gt=0)]

def load_data():
    with open('patients.json', 'r') as f:
        data= json.load(f)
        return data

def save_data(data):
    with open('patients.json', 'w') as f:
        json.dump(data, f)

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

@app.post('/create')
def create_patient(patient: Patient):
    # load existing data
    data=load_data()
    # check if patient with the same id already exists
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient with this ID already exists")
    # add new patient to the data
    data[patient.id]=patient.model_dump(exclude=['id'])
    # save the updated data back to the file
    save_data(data)
    return JSONResponse(status_code=201, content={"message": "Patient created successfully"})


@app.put('/edit/{patient_id}')
def update_patient(patient_id: str,patient_update: PatientUpdate):
    # load existing data
    data = load_data()
    
    # check if patient exists
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # get the existing patient data
    existing_patient_info = data[patient_id]
    
    # update the patient data with the new values
    update_data = patient_update.model_dump(exclude_unset=True)
    
    for key, value in update_data.items():
        existing_patient_info[key] = value

    # existing_patient_info -> pydantic object -> updated bmi + verdict ->
    # pydantic object -> dict -> save to file
    existing_patient_info['id'] = patient_id
    patient_pydantic_object = Patient(**existing_patient_info)
    patient_pydantic_object.model_dump(exclude=['id'])

    # save the updated patient data back to the file
    data[patient_id] = existing_patient_info
    save_data(data)

    
    return JSONResponse(status_code=200, content={"message": "Patient updated successfully"})

@app.delete('/delete/{patient_id}')
def delete_patient(patient_id: str):
    # load existing data
    data = load_data()
    
    # check if patient exists
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")
    
    # delete the patient from the data
    del data[patient_id]
    
    # save the updated data back to the file
    save_data(data)
    
    return JSONResponse(status_code=200, content={"message": "Patient deleted successfully"})