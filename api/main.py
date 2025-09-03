# Import FastAPI class to create the API instance
from fastapi import FastAPI

# Import CORS middleware to allow cross-origin requests (important when frontend and backend are hosted on different domains)
from fastapi.middleware.cors import CORSMiddleware

# Create the FastAPI application instance with a custom title (visible in API docs: /docs or /redoc)
app = FastAPI(title="Logistics Optimizer API")

# Add CORS (Cross-Origin Resource Sharing) middleware to control which origins can interact with the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # Allow requests from ANY origin (⚠️ unsafe in production → should be restricted to trusted domains)
    allow_credentials=True, # Allow cookies, authentication headers, etc.
    allow_methods=["*"],    # Allow all HTTP methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],    # Allow all headers in requests
)

# Define a health-check endpoint to verify the service is running
@app.get("/health")
def health():
    """
    Health check endpoint.
    - Returns a simple JSON response indicating the service is alive.
    - Can be used by monitoring tools, Kubernetes liveness/readiness probes, or load balancers.
    """
    return {"ok": True, "service": "optimizer-api"}