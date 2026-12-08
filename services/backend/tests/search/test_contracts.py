import json
import pytest
import yaml
from jsonschema import Draft202012Validator, FormatChecker
from openapi_spec_validator import validate
from .sandbox import ROOT


@pytest.mark.parametrize("path", ["contracts/model.yaml", "contracts/openapi/search.yaml"])
def test_each_operation_has_valid_success_and_failure_examples(path):
    file = ROOT / path
    spec = yaml.safe_load(file.read_text("utf-8"))
    validate(spec)

    def check(schema, data):
        root = {"components": spec["components"], **schema}
        Draft202012Validator(root, format_checker=FormatChecker()).validate(data)

    for methods in spec["paths"].values():
        for op in methods.values():
            statuses = set(op["responses"])
            assert "200" in statuses and any(s.startswith(("4", "5")) for s in statuses)
            for response in op["responses"].values():
                content = response["content"]["application/json"]
                for example in content["examples"].values():
                    data = json.loads((file.parent / example["externalValue"]).read_text("utf-8"))
                    check(content["schema"], data)
            for content in op.get("requestBody", {}).get("content", {}).values():
                if "example" in content:
                    check(content["schema"], content["example"])
