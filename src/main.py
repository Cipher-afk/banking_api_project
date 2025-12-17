from fastapi import FastAPI
from database.database_conn import init_db
from contextlib import asynccontextmanager
from auth.routes import router
from banking_operations.banking_routes import router as banking_router
from error import register_exception_handlers

@asynccontextmanager
async def life_span(app:FastAPI):
    print("starting server......")
    await init_db()
    yield
    print("server exited.....")

app = FastAPI(lifespan=life_span)
register_exception_handlers(app=app)
app.include_router(router=router,prefix="/auth")
app.include_router(router=banking_router,prefix="/banking")
