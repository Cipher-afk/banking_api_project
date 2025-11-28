from fastapi import FastAPI
from database.database_conn import init_db
from contextlib import asynccontextmanager
from auth.routes import router

@asynccontextmanager
async def life_span(app:FastAPI):
    print("starting server......")
    await init_db()
    yield
    print("server exited.....")

app = FastAPI(lifespan=life_span)
app.include_router(router=router,prefix="/auth")
