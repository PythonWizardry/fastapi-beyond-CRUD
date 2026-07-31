import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
import time
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

logger = logging.getLogger("uvicorn.access")

# * the line below is disabling logging which is default thing in uvicorn
# logger.disabled = True


def register_middleware(app: FastAPI):
    
    @app.middleware("http")
    async def custom_logging(request: Request, call_next):
        start_time = time.time()
        print("Before", start_time)
        response = await call_next(request)
        processing_time = time.time() - start_time

        # actually thsi message is printed in terminal, kinda custom logging, cause uvicorn default logging is disabled
        message = f"Client details: {request.client.host}:{request.client.port} | Request: {request.method} - {request.url.path} - {response.status_code} | completed after {processing_time}s"
        # print("After", processing_time)
        print(message)
        return response

    # * the middleware below is for authorization, 
    # * but it's not needed, cause authorization is already implemented 
    # * by Dependency injection in routes


    # * as i said above, it's not needed, but can be used instead of dependecies injections in routes
    # @app.middleware("http")
    # async def authorization(request: Request, call_next):
    #     if not "Authorization" in request.headers:
    #         return JSONResponse(
    #             content={
    #                 "message": "No authorization token provided",
    #                 "resolution": "Please provide authorization token in the header👺👺👺"
    #             },
    #             status_code=status.HTTP_401_UNAUTHORIZED
    #         )
    #     response = await call_next(request)

    #     return response
    
    

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
        allow_credentials=True
    )

    app.add_middleware(
        TrustedHostMiddleware,
        # allowed_hosts=["localhost", "127.0.0.1", "testserver"]
        # "*" means allow any host — needed so Docker containers can reach the app.
        # In production you'd put your real domain here e.g. ["api.myapp.com"]
        allowed_hosts=["*"]
    )
