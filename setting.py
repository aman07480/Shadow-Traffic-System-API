MIDDLEWARE += ['myapp.middleware.ShadowTrafficMiddleware']

SHADOW_ENABLED = True
SHADOW_URL = "http://localhost:9000/"      # shadow service base
SHADOW_SAMPLING_RATE = 0.05                # 5% of requests
SHADOW_INCLUDE_PATHS = ['/api/']           # optional
SHADOW_EXCLUDE_PATHS = ['/api/auth/']      # optional
