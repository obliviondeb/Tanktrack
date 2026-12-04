from pathlib import Path

source = Path("schema.sql")
destination = Path("schema_render.sql")

lines = source.read_text(encoding="utf-8").splitlines()

filtered = [
    line for line in lines
    if not line.startswith("\\restrict")
    and not line.startswith("\\unrestrict")
]

destination.write_text(
    "\n".join(filtered) + "\n",
    encoding="utf-8"
)

print("Created schema_render.sql successfully!")