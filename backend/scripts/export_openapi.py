import json
import os
import sys

# add parent dir to path
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from app.main import app

def export_openapi():
    openapi_schema = app.openapi()

    docs_dir = os.path.join(os.path.dirname(__file__), "../../docs")
    os.makedirs(docs_dir, exist_ok=True)

    output_file = os.path.join(docs_dir, "openapi.json")
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(openapi_schema, f, indent=2, ensure_ascii=False)

    print(f"OpenAPI schema successfully exported to {output_file}")

if __name__ == "__main__":
    export_openapi()
