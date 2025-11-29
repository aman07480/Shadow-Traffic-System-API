from celery import shared_task
import requests
import json
from urllib.parse import urlencode

@shared_task(ignore_result=True)
def send_shadow_request_task(method, url, headers, params, body):
    try:
        headers = {k: v for k, v in headers.items() if k.lower() not in ('authorization','cookie')}
        if params:
            url = f"{url}?{urlencode(params)}"
        data = body
        requests.request(method, url, headers=headers, data=data, timeout=10)
    except Exception:
        pass
