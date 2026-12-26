from rest_framework.views import exception_handler


def first_message(data):
    if isinstance(data, dict):
        for field, value in data.items():
            message = first_message(value)

            if field in ("detail", "non_field_errors"):
                return message

            return f"{field}: {message}"

    if isinstance(data, list):
        for item in data:
            if item:
                return first_message(item)

    return str(data)


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        response.data = {
            "detail": first_message(response.data)
        }

    return response