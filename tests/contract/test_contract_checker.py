import pytest
import yaml
from check_contracts import ContractReader, check_document


def document(value=1, error_example=True):
    error_media = {"schema": {"type": "object"}}
    if error_example:
        error_media["example"] = {}
    return {
        "openapi": "3.1.0",
        "info": {"title": "Checker fixture", "version": "1.0.0"},
        "paths": {
            "/fixture": {
                "get": {
                    "responses": {
                        "200": {
                            "description": "Success",
                            "content": {
                                "application/json": {
                                    "schema": {"type": "integer", "minimum": 1},
                                    "example": value,
                                }
                            },
                        },
                        "400": {
                            "description": "Error",
                            "content": {"application/json": error_media},
                        },
                    }
                }
            }
        },
    }


@pytest.mark.parametrize("value,expected", [(1, True), (0, False)])
def test_checker_validates_inline_examples(tmp_path, value, expected):
    root = tmp_path / "contracts"
    root.mkdir()
    path = root / "fixture.yaml"
    path.write_text(yaml.safe_dump(document(value)))
    result = check_document(path, ContractReader(root))
    assert (not result["issues"]) is expected


def test_checker_requires_error_example(tmp_path):
    root = tmp_path / "contracts"
    root.mkdir()
    path = root / "fixture.yaml"
    path.write_text(yaml.safe_dump(document(error_example=False)))
    result = check_document(path, ContractReader(root))
    assert any(
        "Missing success or error" in issue["detail"] for issue in result["issues"]
    )


def test_checker_rejects_reference_outside_contracts(tmp_path):
    root = tmp_path / "contracts"
    root.mkdir()
    outside = tmp_path / "outside.yaml"
    outside.write_text("type: string\n")
    with pytest.raises(ValueError, match="escapes"):
        ContractReader(root).resolve({"$ref": "../outside.yaml"}, root / "fixture.yaml")
