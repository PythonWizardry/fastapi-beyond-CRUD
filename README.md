# Books API

A RESTful API for managing books and reviews, built while following the [FastAPI Beyond CRUD](https://www.youtube.com/watch?v=TO4aQ3ghFOc&t=43921s) YouTube course by Ssali Jonathan, with additional features and tests.

## Purpose of this branch
This branch is used for deploying the application to Render. It contains all the features from the main branch, but with additional optimizations for production deployment, mostly importantly, I changed the logic so the app use fastapi Bagroundtask instead Celery, cause using service for Baground tasks at Render is need a paid plan.
