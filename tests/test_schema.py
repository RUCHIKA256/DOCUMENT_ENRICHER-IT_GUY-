import unittest
import sys
import os

# add worker/src to python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../worker/src")))

from schema import ENRICH_SCHEMA
from jsonschema import validate, ValidationError


class TestSchemaValidation(unittest.TestCase):

    def test_valid_json(self):
        valid = {
            "title": "Test Doc",
            "summary": "This is a summary",
            "keywords": ["test"],
            "entities": {
                "people": ["Alice"],
                "organizations": ["Google"],
                "locations": ["CA"]
            },
            "category": "Technology",
            "confidence": 0.95
        }

        validate(instance=valid, schema=ENRICH_SCHEMA)

    def test_missing_field(self):
        invalid = {
            "title": "Missing Summary"
        }

        with self.assertRaises(ValidationError):
            validate(instance=invalid, schema=ENRICH_SCHEMA)

    def test_wrong_type(self):
        invalid = {
            "title": "Wrong Type",
            "summary": "Summary",
            "keywords": "Should be array",
            "entities": {
                "people": [],
                "organizations": [],
                "locations": []
            },
            "category": "General",
            "confidence": 0.5
        }

        with self.assertRaises(ValidationError):
            validate(instance=invalid, schema=ENRICH_SCHEMA)


if __name__ == "__main__":
    unittest.main()
