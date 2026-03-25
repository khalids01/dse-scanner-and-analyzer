from fastapi import APIRouter, Request

router = APIRouter()

@router.get("/signals")
async def get_signals(request: Request):
    """
    Returns the latest buy/sell signals.
    Accesses the global `latest_signals` from the app state.
    """
    # Using app.state is the senior way to share data from main to routers
    return {"signals": request.app.state.latest_signals}
