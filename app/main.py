import uvicorn
from app.api import app
from app.config import config


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=config.FASTAPI_PORT,
        log_level="info"
    )
