from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routers import admin, auth, billing, patients, prescriptions, visits

settings = get_settings()
app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)


@app.get('/healthz')
def healthz():
    return {'status': 'ok'}


app.include_router(auth.router, prefix='/api/v1')
app.include_router(patients.router, prefix='/api/v1')
app.include_router(visits.router, prefix='/api/v1')
app.include_router(prescriptions.router, prefix='/api/v1')
app.include_router(billing.router, prefix='/api/v1')
app.include_router(admin.router, prefix='/api/v1')
