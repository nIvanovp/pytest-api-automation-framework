from __future__ import annotations
import json
import allure
import requests


def attach_request(response: requests.Response) -> None:
    """Attach the request URL and query parameters to the Allure report."""
    req = response.request
    allure.attach(
        str(req.url),
        name="Request URL",
        attachment_type=allure.attachment_type.TEXT,
    )
    if req.body:
        allure.attach(
            str(req.body),
            name="Request Body",
            attachment_type=allure.attachment_type.TEXT,
        )


def attach_response(response: requests.Response) -> None:
    """Attach the response status and pretty-printed JSON body."""
    allure.attach(
        str(response.status_code),
        name="Response Status Code",
        attachment_type=allure.attachment_type.TEXT,
    )
    try:
        body = json.dumps(response.json(), indent=2, ensure_ascii=False)
    except (ValueError, TypeError):
        body = response.text
    allure.attach(
        body,
        name="Response Body",
        attachment_type=allure.attachment_type.JSON,
    )


def attach_exchange(response: requests.Response) -> None:
    """Convenience: attach both request and response in one call."""
    attach_request(response)
    attach_response(response)
