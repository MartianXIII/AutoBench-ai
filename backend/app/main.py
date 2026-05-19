from fastapi import FastAPI

app = FastAPI(
    title="AutoBench AI",
    description="Automated CPU benchmarking platform",
    version="0.1.0",
)


@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "service": "autobench-ai",
    }


@app.get("/")
def root():
    return {
        "message": "AutoBench AI API",
        "docs": "/docs",
    }