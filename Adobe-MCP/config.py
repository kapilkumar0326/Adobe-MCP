from dotenv import load_dotenv
import os

# =====================================
# Load Environment Variables
# =====================================

load_dotenv()

# =====================================
# Adobe Authentication
# =====================================

ADOBE_CLIENT_ID = os.getenv("CLIENT_ID")
ADOBE_CLIENT_SECRET = os.getenv("CLIENT_SECRET")
ADOBE_ORG_ID = os.getenv("ORG_ID")

# =====================================
# OAuth Scopes
# =====================================

ANALYTICS_SCOPES = os.getenv("ANALYTICS_SCOPES")
LAUNCH_SCOPES = os.getenv("LAUNCH_SCOPES")

# =====================================
# Adobe Analytics
# =====================================

GLOBAL_COMPANY_ID = os.getenv("GLOBAL_COMPANY_ID")
RSID = os.getenv("RSID")

# =====================================
# Adobe Launch
# =====================================

PROPERTY_ID = os.getenv("PROPERTY_ID")
ENVIRONMENT_ID = os.getenv("ENVIRONMENT_ID")
LIBRARY_ID = os.getenv("LIBRARY_ID")
HOST_ID = os.getenv("HOST_ID")


MAX_PARALLEL_REQUESTS = 5