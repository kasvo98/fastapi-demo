from fastapi import FastAPI, Depends
from app.routers.rooms import router as rooms_router
from app.routers.bookings import router as bookings_router
from app.routers.users import router as users_router
from app.routers.auth import router as auth_router
from app.cancellations import router as cancellatons_router
from app.settings import Settings, get_settings
from app.database import init_db


init_db()
app = FastAPI()
app.include_router(rooms_router, prefix="/api/rooms")
app.include_router(bookings_router, prefix="/api/rooms")
app.include_router(users_router, prefix="/api/users")
app.include_router(auth_router, prefix="/api/auth")
app.include_router(cancellatons_router, prefix="/api/bookings")


@app.get("/info")
def info(settings: Settings = Depends(get_settings)):
    return {"app": settings.app_name}
