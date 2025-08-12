from fastapi import FastAPI, Path,HTTPException,Query
import json
app = FastAPI()

def load_data():
    with open('patients.json','r') as f:
        data = json.load(f)
    return data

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