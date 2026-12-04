import json

from models import DataElement


class LaunchPayloadBuilder:

    def __init__(self, extension_id):

        self.extension_id = extension_id

    # =====================================
    # Build Single Payload
    # =====================================

    def build(self, element: DataElement):

        javascript = (
            "try {\n"
            f"    return {element.path};\n"
            "} catch(e) {\n"
            "    return undefined;\n"
            "}"
        )

        payload = {
            "data": {
                "type": "data_elements",
                "attributes": {
                    "name": element.name,
                    "delegate_descriptor_id": "core::dataElements::custom-code",
                    "extension_id": self.extension_id,
                    "settings": json.dumps({
                        "source": javascript
                    }),
                    "storage_duration": None,
                    "default_value": None,
                    "force_lower_case": False,
                    "clean_text": False,
                    "order": 0,
                    "revision": False
                },
                "relationships": {
                    "extension": {
                        "data": {
                            "id": self.extension_id,
                            "type": "extensions"
                        }
                    }
                }
            }
        }

        return payload

    # =====================================
    # Build Multiple Payloads
    # =====================================

    def build_all(self, data_elements):

        payloads = []

        for element in data_elements:

            payloads.append(
                self.build(element)
            )

        return payloads