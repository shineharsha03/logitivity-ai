"""Run the Longevity AI FastAPI server."""
import sys
from pathlib import Path

# Ensure parent directory is in path for longevity_ai package
_root = Path(__file__).resolve().parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

import uvicorn

if __name__ == "__main__":
    uvicorn.run("longevity_ai.api.main:app", host="0.0.0.0", port=8003, reload=False)
