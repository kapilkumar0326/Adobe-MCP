import json

from adobe_client import AdobeClient
from config import GLOBAL_COMPANY_ID


class AnalyticsAPI:

    def __init__(self):
        self.client = AdobeClient()

    # =====================================
    # Report Suites
    # =====================================

    def get_report_suites(self):

        url = f"https://analytics.adobe.io/api/{GLOBAL_COMPANY_ID}/collections/suites"

        response = self.client.get(url)

        if "content" not in response:
            return []

        report_suites = []

        for rs in response["content"]:

            report_suites.append({
                "name": rs["name"],
                "rsid": rs["rsid"]
            })

        return report_suites
    # =====================================
    # ALL DIMENSIONS (RAW)
    # =====================================

    def get_all_dimensions(self, rsid):

        url = (
            f"https://analytics.adobe.io/api/{GLOBAL_COMPANY_ID}"
            f"/dimensions"
            f"?rsid={rsid}"
            f"&expansion=tags,allowedForReporting,categories"
        )

        return self.client.get(url)

    # =====================================
    # ALL METRICS (RAW)
    # =====================================

    def get_all_metrics(self, rsid):

        url = (
            f"https://analytics.adobe.io/api/{GLOBAL_COMPANY_ID}"
            f"/metrics"
            f"?rsid={rsid}"
            f"&expansion=tags,allowedForReporting,categories"
        )

        return self.client.get(url)

    # =====================================
    # CUSTOM EVARS
    # =====================================

    def get_custom_evars(self, rsid):

        dimensions = self.get_all_dimensions(rsid)

        return [
            d for d in dimensions
            if d["id"].startswith("variables/evar")
        ]

    # =====================================
    # CUSTOM PROPS
    # =====================================

    def get_custom_props(self, rsid):

        dimensions = self.get_all_dimensions(rsid)

        return [
            d for d in dimensions
            if d["id"].startswith("variables/prop")
        ]

    # =====================================
    # CUSTOM EVENTS
    # =====================================

    def get_custom_events(self, rsid):

        metrics = self.get_all_metrics(rsid)

        return [
            m for m in metrics
            if m["id"].startswith("metrics/event")
        ]

    # =====================================
    # SAVE RAW JSON
    # =====================================

    def export_metadata(self, rsid):

        dimensions = self.get_all_dimensions(rsid)
        metrics = self.get_all_metrics(rsid)

        with open("dimensions.json", "w") as f:
            json.dump(dimensions, f, indent=4)

        with open("metrics.json", "w") as f:
            json.dump(metrics, f, indent=4)

        return {
            "dimensions_file": "dimensions.json",
            "metrics_file": "metrics.json"
        }