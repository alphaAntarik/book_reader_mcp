import uvicorn
from host.api import app

if __name__ == "__main__":
    # Access Swagger UI at http://127.0.0.1:8000/docs
    uvicorn.run(app, host="0.0.0.0", port=8000)