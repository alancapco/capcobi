"""
Utility functions for JSON schema manipulation for structured LLM outputs.
"""


def add_additional_properties_false(schema: dict) -> dict:
    """
    Recursively add 'additionalProperties': false to all object types in a JSON schema.

    This ensures strict validation for structured LLM outputs, preventing extra fields
    that aren't defined in the schema. Required by some LLM providers (OpenAI, etc.)
    for structured output validation.

    Args:
        schema: JSON schema dictionary from Pydantic model_json_schema()

    Returns:
        Modified schema with additionalProperties: false added to all objects
    """
    if isinstance(schema, dict):
        # If this is an object type, ensure additionalProperties is false
        if schema.get("type") == "object":
            schema["additionalProperties"] = False
            # Ensure all properties are in the required array
            if "properties" in schema:
                all_keys = list(schema["properties"].keys())
                schema["required"] = all_keys

        # Recursively process all nested schemas
        for key, value in schema.items():
            if isinstance(value, dict):
                add_additional_properties_false(value)
            elif isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        add_additional_properties_false(item)

    return schema
