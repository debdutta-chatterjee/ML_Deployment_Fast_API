from fastapi import FastAPI, Path,HTTPException,Query
import json
app = FastAPI()

def load_data():
    with open('patients.json','r') as f:
        # data = json.load(f)
        content = f.read()
        if content.strip():
            data = json.loads(content)
        else:
            print("File is empty")
    return data

def save_data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)


@app.get('/')
def hello():
    return {'message':'Hello world!'}

@app.get('/about')
def about():
    return {'message':'About'}

@app.get('/view')
def view():
    data = load_data()
    return data

@app.get('/patient/{patient_id}')
def view_patient(patient_id:str = Path(...,description='id',example='P001')):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    # return{'error':'not found'}
    raise HTTPException(status_code=404,detail='not found')

@app.get('sort')
def sort_patients(sort_by:str=Query(...,description='sort'),
                  order:str=Query('asc',description='asc/desc')):
    valid_fields = ['height','weight','bmi']
    if sort_by not in valid_fields:
        raise HTTPException(status_code=400,detail='invalid')
    if order not in ['asc','desc']:
        raise HTTPException(status_code=400,detail='invalid')
    
    data = load_data()

    sort_order = True if order=='desc' else False

    sorted_data = sorted(data.values(), key=lambda x: x.get(sort_by, 0), reverse=sort_order)

    return sorted_data


from pydantic import BaseModel,Field,computed_field
from typing import Annotated,Literal
from fastapi.responses import JSONResponse

class Patient(BaseModel):

    id:Annotated[str,Field(...,description='id',example='P0001')]
    name:Annotated[str,Field(...,description='name')]
    city:Annotated[str,Field(...,description='city')]
    age:Annotated[int,Field(...,gt=0,lt=120,description='age')]
    gender: Annotated[Literal['male', 'female', 'others'], Field(..., description='Gender of the patient')]
    height:Annotated[int,Field(...,gt=0,lt=120,description='height')]
    weight:Annotated[int,Field(...,gt=0,description='weight')]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight/(self.height**2),2)
        return bmi
    
    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return 'Underweight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Normal'
        else:
            return 'Obese'

@app.post('/create')
def create_patient(patient:Patient):
    data = load_data()
    if patient.id in data:
        raise HTTPException(status_code=400,detail='already exists')
    
    data[patient.id] = patient.model_dump(exclude=['id'])

    save_data(data)

    return JSONResponse(status_code=201,content={'message':'patient created successfully'})

from typing import Optional
class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0)]
    gender: Annotated[Optional[Literal['male', 'female']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]


@app.put('/edit/{patient_id}')
def update_patient(patient_id:str,patient_update:PatientUpdate):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail='not found')
    
    existing_info = data[patient_id]

    new_info= patient_update.model_dump(exclude_unset=True)

    for k,v in new_info.items():
        existing_info[k]=v
    existing_info['id'] = patient_id
    patient_pydantic = Patient(**existing_info)
    existing_info = patient_pydantic.model_dump(exclude='id')
    data[patient_id] = existing_info

    save_data(data)
    return JSONResponse(status_code=200,content={'message':'patient updated successfully'})


@app.delete('/delete/{patient_id}')
def delete(patient_id:str):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail='not found')
    
    del data[patient_id]
    save_data(data)
    return JSONResponse(status_code=204,content={'message':'patient deleted successfully'})
