import uvicorn
import sys

def main():
    """Run uvicorn for development with reload."""
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)

if __name__ == "__main__":
    main()
