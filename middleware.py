import threading
import requests
import random
import json
from urllib.parse import urljoin, urlencode

from django.conf import settings
from django.utils.deprecation import MiddlewareMixin

# Config in settings.py:
# SHADOW_ENABLED = True
# SHADOW_URL = 'http://localhost:9000/'  # target shadow base URL
# SHADOW_SAMPLING_RATE = 0.01  # 1% of requests

def _send_shadow_request(method, url, headers, params, body):
    try:
        # strip sensitive headers
        headers = {k: v for k, v in headers.items()
                   if k.lower() not in ('authorization', 'cookie')}

        if params:
            url = f"{url}?{urlencode(params)}"

        if isinstance(body, (bytes, bytearray)):
            data = body
        else:
            data = json.dumps(body) if body is not None else None

        resp = requests.request(method, url, headers=headers, data=data, timeout=5)
        # optionally log resp.status_code or resp.text to a file or DB
        # print("Shadow resp:", resp.status_code)
    except Exception as e:
        # swallow exceptions — shadow must not break main flow
        # optionally log to monitoring
        # print("Shadow request failed:", e)
        pass

class ShadowTrafficMiddleware(MiddlewareMixin):
    def process_request(self, request):
        # Only if enabled
        if not getattr(settings, "SHADOW_ENABLED", False):
            return None

        # sampling check
        if random.random() > getattr(settings, "SHADOW_SAMPLING_RATE", 0.01):
            return None

        # only duplicate certain methods/endpoints if you want
        path = request.path
        include_paths = getattr(settings, "SHADOW_INCLUDE_PATHS", None)
        exclude_paths = getattr(settings, "SHADOW_EXCLUDE_PATHS", None)
        if include_paths and not any(path.startswith(p) for p in include_paths):
            return None
        if exclude_paths and any(path.startswith(p) for p in (exclude_paths or [])):
            return None

        shadow_base = getattr(settings, "SHADOW_URL", None)
        if not shadow_base:
            return None

        # Prepare shadow request details
        method = request.method
        # build target url: map original path to shadow base
        target_url = urljoin(shadow_base, path.lstrip('/'))

        # headers: copy but be careful with sensitive ones
        headers = {k: v for k, v in request.headers.items()}
        # query params
        params = request.GET.dict()
        # body: read raw body (works for DRF JSON/form)
        body = None
        try:
            body = request.body  # bytes
        except:
            body = None

        # fire-and-forget thread
        t = threading.Thread(
            target=_send_shadow_request,
            args=(method, target_url, headers, params, body),
            daemon=True
        )
        t.start()
        return None
