from fastapi import FastAPI
from contextlib import asynccontextmanager
from .db.main import init_db
from .main_folder import routes
from .auth import routers
from .reviews import routes as review_routes
from .middleware import register_middleware
from .errors import register_all_errors

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Startup...")
    await init_db()
    
    yield
    print("Shutdown...")

version = "v1"

app = FastAPI(
    title="Books API",
    description="Books API, that's it!",
    version=version
    # The line below is not needed right now cause i am using alembic for upgrading database now
    # lifespan=lifespan
)

register_all_errors(app)
register_middleware(app)

app.include_router(routes.router)
app.include_router(routers.router)
app.include_router(review_routes.router)
