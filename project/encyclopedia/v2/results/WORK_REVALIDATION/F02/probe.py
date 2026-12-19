"""Probe the currently supported structured-value boundary without a DB write."""
import json
from pathlib import Path

from validate import Invalid, structured_field

catalog = json.loads(Path("results/E01/field_mapping.json").read_text())
fields = {f["field_id"] for f in catalog["fields"] if f["type"] == "structured"}
trials = [
    ("supported_offset", "method.application_parameters", {"delta": [0, 0, -9], "unit": "model_unit"}, "ACCEPT"),
    ("supported_plate", "method.application_parameters",
     {"unit": "model_unit", "width": 16, "depth": 16, "thickness": 2, "y_start": 14}, "ACCEPT"),
    ("new_uv_method", "method.application_parameters",
     {"unit": "texel_per_model_unit", "target_density": 1, "rotation": 90}, "REJECT"),
    ("new_contact", "connection.contact_geometry", {"axis": "y", "coordinate": 5}, "UNIMPLEMENTED"),
]
results = []
for name, field, value, expected in trials:
    assert field in fields, field
    try:
        actual = "ACCEPT" if structured_field(field, value) else "REJECT"
    except Invalid as error:
        assert str(error) == f"unimplemented structured subtype {field}"
        actual = "UNIMPLEMENTED"
    assert actual == expected, (name, expected, actual)
    results.append(dict(case=name, field=field, expected=expected, actual=actual))
print(json.dumps({"tests": results, "structured_catalog_fields": len(fields),
                  "database_writes": 0}, indent=2))
