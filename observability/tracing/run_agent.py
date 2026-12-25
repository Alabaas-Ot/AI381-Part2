import uvicorn

from agent.main import app
from observability.tracing.tracing import configure_tracing

configure_tracing(app)

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8001,
    )

