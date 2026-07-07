from fastapi import FastAPI

app = FastAPI(
    title="TradeDataAgent",
    description="Open-source Data Agent for commerce and supply-chain analytics.",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": "TradeDataAgent"}

