import json
import sys
from adobe_client import AdobeClient


class LaunchAPI:

    def get_core_extension(self, property_id):

        extensions = self.get_extensions(property_id)

        for ext in extensions:

            display_name = (ext.get("display_name") or "").lower()

            if display_name == "core":
                return ext["id"]

        raise Exception("Core Extension not found.")

    def __init__(self):
        self.client = AdobeClient(service="launch")

    def get_extensions(self, property_id):
        url = f"https://reactor.adobe.io/properties/{property_id}/extensions"
        response = self.client.get(url)
        if "data" not in response:
            return []
        extensions = []
        for ext in response["data"]:
            attr = ext["attributes"]
            extensions.append({
                "id": ext["id"],
                "name": attr.get("name"),
                "display_name": attr.get("display_name"),
                "version": attr.get("version"),
                "settings": attr.get("settings"),
                "review_status": attr.get("review_status"),
                "created_at": attr.get("created_at"),
                "updated_at": attr.get("updated_at"),
                "extension_package_id": (
                    ext["relationships"]["extension_package"]["data"]["id"]
                    if ext.get("relationships", {}).get("extension_package", {}).get("data")
                    else None
                ),
            })

        return extensions

        # =====================================

    def get_events(self, property_id, extension_id=None):
        extensions = self.get_extensions(property_id)
        if extension_id is None:
            extension = next(
                (
                    ext for ext in self.get_extensions(property_id)
                    if (ext.get("name") or "").lower() == "core"
                ),
                None
            )
            if not extension:
                raise Exception("Core extension not found.")
            extension_id = extension["id"]
        extension = next(
            (
                ext for ext in extensions
                if ext.get("id") == extension_id
            ),
            None
        )
        if not extension:
            raise Exception(f"Extension not found: {extension_id}")
        package_id = extension.get("extension_package_id")
        if not package_id:
            raise Exception("Extension package ID not found.")
        url = f"https://reactor.adobe.io/extension_packages/{package_id}"
        response = self.client.get(url)
        events = (
            response
            .get("data", {})
            .get("attributes", {})
            .get("events", [])
        )
        print(events, file=sys.stderr)
        return [
            {
                "id": event.get("id"),
                "name": event.get("name"),
                "category": event.get("categoryName")
            }
            for event in events
        ]
 
    def get_event_categories(self, property_id, extension_id=None):
        events = self.get_events(property_id, extension_id)
        categories = sorted({
            event["category"]
            for event in events
            if event.get("category")
        })
        return categories

    def get_core_events_by_category(self, property_id, extension_id, category):
        events = self.get_events(property_id, extension_id)
        return [
            event
            for event in events
            if (event.get("category") or "").lower() == category.lower()
        ]

    _property_cache = {}

    def get_property_by_name(self, property_name):
        key = " ".join(property_name.split()).lower()
        if key not in LaunchAPI._property_cache:
            LaunchAPI._property_cache[key] = self._find_property_by_name(property_name)
        return LaunchAPI._property_cache[key]

    def _find_property_by_name(self, property_name):
        company = self.client.get(
            "https://reactor.adobe.io/companies"
        )
        company_id = company["data"][0]["id"]
        url = (
            f"https://reactor.adobe.io/"
            f"companies/{company_id}/properties"
        )
        wanted = " ".join(property_name.split()).lower()
        found = None
        while url:
            response = self.client.get(url)
            for prop in response.get("data", []):
                attributes = prop.get("attributes", {})
                info = {
                    "id": prop["id"],
                    "name": attributes.get("name"),
                    "platform": attributes.get("platform"),
                    "development": attributes.get("development"),
                    "domains": attributes.get("domains")
                }
                key = " ".join((attributes.get("name") or "").split()).lower()
                LaunchAPI._property_cache.setdefault(key, info)
                if key == wanted:
                    return info
            url = response.get("links", {}).get("next")
        raise Exception(
            f"Property '{property_name}' not found."
        )
    
        # =====================================

    def create_data_element(
        self,
        property_id,
        extension_id,
        name,
        dl_path
    ):
        import sys

        print(">>> create_data_element() called", file=sys.stderr)
        print(f"Property: {property_id}", file=sys.stderr)
        print(f"Extension: {extension_id}", file=sys.stderr)
        print(f"Name: {name}", file=sys.stderr)
        print(f"DL Path: {dl_path}", file=sys.stderr)

        url = f"https://reactor.adobe.io/properties/{property_id}/data_elements"

        payload = {
            "data": {
                "type": "data_elements",

                "attributes": {
                    "name": name,
                    "delegate_descriptor_id": "core::dataElements::custom-code",
                    "settings": json.dumps({
                        "source": (
                            "return window._dl?."
                            + dl_path.replace(".", "?.")
                            + ";"
                        )
                    }, separators=(",", ":")),
                    "default_value": "",
                    "enabled": True,
                    "force_lower_case": False,
                    "clean_text": False,
                    "storage_duration": None
                },

                

                "relationships": {
                    "extension": {
                        "data": {
                            "id": extension_id,
                            "type": "extensions"
                        }
                    }
                }
            }
        }
        print(json.dumps(payload, indent=2))
        return self.client.post(url, payload)

    def filter_data_elements(self, property_id, **filters):

        data_elements = self.get_data_elements(property_id)

        output = []

        for de in data_elements:

            matched = True

            for key, value in filters.items():

                if de.get(key) != value:
                    matched = False
                    break

            if matched:
                output.append(de)

        return output

    def get_rules(self, property_id):

        url = (

            f"https://reactor.adobe.io/"

            f"properties/{property_id}/rules"

        )

        rules = []

        while url:

            response = self.client.get(url)

            for rule in response.get("data", []):

                attr = rule.get("attributes", {})

                rules.append({

                    "id": rule["id"],

                    "name": attr.get("name"),

                    "enabled": attr.get("enabled"),

                    "published": attr.get("published"),

                    "review_status": attr.get("review_status"),

                    "dirty": attr.get("dirty"),

                    "created_at": attr.get("created_at"),

                    "updated_at": attr.get("updated_at")

                })

            url = response.get("links", {}).get("next")

        return rules
    
    def get_rule_by_name(self, property_id, rule_name):

        url = (

            f"https://reactor.adobe.io/"

            f"properties/{property_id}/rules"

        )

        while url:

            response = self.client.get(url)

            for rule in response.get("data", []):

                attr = rule.get("attributes", {})

                if (

                    attr.get("name", "").lower()

                    == rule_name.lower()

                ):

                    return {

                        "id": rule["id"],

                        "name": attr.get("name"),

                        "enabled": attr.get("enabled"),

                        "published": attr.get("published"),

                        "review_status": attr.get("review_status"),

                        "dirty": attr.get("dirty"),

                        "created_at": attr.get("created_at"),

                        "updated_at": attr.get("updated_at")

                    }

            url = response.get("links", {}).get("next")

        raise Exception(

            f"Rule '{rule_name}' not found."

        )

    def get_data_elements(self, property_id):

        url = (

            f"https://reactor.adobe.io/"

            f"properties/{property_id}/data_elements"

        )

        data_elements = []

        while url:

            response = self.client.get(url)

            for de in response.get("data", []):

                attr = de.get("attributes", {})

                data_elements.append({

                    "id": de["id"],

                    "name": attr.get("name"),

                    "enabled": attr.get("enabled"),

                    "published": attr.get("published"),

                    "dirty": attr.get("dirty"),

                    "review_status": attr.get("review_status"),

                    "revision_number": attr.get("revision_number"),

                    "created_at": attr.get("created_at"),

                    "updated_at": attr.get("updated_at"),

                    "created_by_email": attr.get("created_by_email"),

                    "created_by_display_name": attr.get(

                        "created_by_display_name"

                    ),

                    "updated_by_email": attr.get(

                        "updated_by_email"

                    ),

                    "updated_by_display_name": attr.get(

                        "updated_by_display_name"

                    ),

                    "delegate_descriptor_id": attr.get(

                        "delegate_descriptor_id"

                    ),

                    "storage_duration": attr.get(

                        "storage_duration"

                    ),

                    "default_value": attr.get(

                        "default_value"

                    ),

                    "force_lower_case": attr.get(

                        "force_lower_case"

                    ),

                    "clean_text": attr.get(

                        "clean_text"

                    ),

                    "settings": attr.get("settings")

                })

            url = response.get("links", {}).get("next")

        return data_elements
    
    def delete_data_element(self, property_id, data_element_name):
        """Delete a data element by name (case/whitespace-insensitive).

        Raises if no data element matches. Returns the deleted id/name.
        """
        target = " ".join(data_element_name.split()).lower()
        matches = [
            de for de in self.get_data_elements(property_id)
            if " ".join((de.get("name") or "").split()).lower() == target
        ]
        if not matches:
            raise Exception(f"Data element '{data_element_name}' not found.")
        if len(matches) > 1:
            raise Exception(
                f"Multiple data elements match '{data_element_name}'."
            )
        de = matches[0]
        self.client.delete(f"https://reactor.adobe.io/data_elements/{de['id']}")
        return {"deleted": True, "id": de["id"], "name": de["name"]}

    def get_data_element_by_name(self, property_id, data_element_name):

        url = (

            f"https://reactor.adobe.io/"

            f"properties/{property_id}/data_elements"

        )

        while url:

            response = self.client.get(url)

            for de in response.get("data", []):

                attr = de.get("attributes", {})

                if (

                    attr.get("name", "").lower()

                    == data_element_name.lower()

                ):

                    return {

                        "id": de["id"],

                        "name": attr.get("name"),

                        "enabled": attr.get("enabled"),

                        "published": attr.get("published"),

                        "dirty": attr.get("dirty"),

                        "review_status": attr.get(

                            "review_status"

                        ),

                        "revision_number": attr.get(

                            "revision_number"

                        ),

                        "created_at": attr.get(

                            "created_at"

                        ),

                        "updated_at": attr.get(

                            "updated_at"

                        ),

                        "created_by_email": attr.get(

                            "created_by_email"

                        ),

                        "created_by_display_name": attr.get(

                            "created_by_display_name"

                        ),

                        "updated_by_email": attr.get(

                            "updated_by_email"

                        ),

                        "updated_by_display_name": attr.get(

                            "updated_by_display_name"

                        ),

                        "delegate_descriptor_id": attr.get(

                            "delegate_descriptor_id"

                        ),

                        "storage_duration": attr.get(

                            "storage_duration"

                        ),

                        "default_value": attr.get(

                            "default_value"

                        ),

                        "force_lower_case": attr.get(

                            "force_lower_case"

                        ),

                        "clean_text": attr.get(

                            "clean_text"

                        ),

                        "settings": attr.get("settings")

                    }

            url = response.get("links", {}).get("next")

        raise Exception(

            f"Data Element '{data_element_name}' not found."

        )
    
    def create_rule(self, property_id, name):
        url = f"https://reactor.adobe.io/properties/{property_id}/rules"
        payload = {
            "data": {
                "attributes": {
                    "name": name,
                    "enabled": True
                },
                "type": "rules"
            }
        }
        return self.client.post(url, payload)

    def get_libraries(self, property_id):
        url = f"https://reactor.adobe.io/properties/{property_id}/libraries"
        libraries = []
        while url:
            response = self.client.get(url)
            for lib in response.get("data", []):
                attr = lib.get("attributes", {})
                libraries.append({
                    "id": lib["id"],
                    "name": attr.get("name"),
                    "state": attr.get("state"),
                    "published": attr.get("published"),
                    "created_at": attr.get("created_at")
                })
            url = response.get("links", {}).get("next")
        return libraries

    def create_library(self, property_id, name):
        url = f"https://reactor.adobe.io/properties/{property_id}/libraries"
        payload = {
            "data": {
                "type": "libraries",
                "attributes": {"name": name}
            }
        }
        return self.client.post(url, payload)

    def add_rules_to_library(self, library_id, rule_ids):
        url = f"https://reactor.adobe.io/libraries/{library_id}/relationships/rules"
        payload = {
            "data": [
                {"id": rid, "type": "rules", "meta": {"action": "revise"}}
                for rid in rule_ids
            ]
        }
        return self.client.post(url, payload)

    def remove_rules_from_library(self, library_id, rule_ids):
        import requests
        response = requests.delete(
            f"https://reactor.adobe.io/libraries/{library_id}/relationships/rules",
            json={"data": [{"id": rid, "type": "rules"} for rid in rule_ids]},
            headers=self.client.headers,
            timeout=60
        )
        response.raise_for_status()

    def get_library_rules(self, library_id):
        url = f"https://reactor.adobe.io/libraries/{library_id}/rules"
        out = []
        while url:
            response = self.client.get(url)
            out += [
                {"id": r["id"], "name": r.get("attributes", {}).get("name")}
                for r in response.get("data", [])
            ]
            url = response.get("links", {}).get("next")
        return out

    def get_library_by_name(self, property_id, library_name):
        for lib in self.get_libraries(property_id):
            if (lib.get("name") or "").strip().lower() == library_name.strip().lower():
                return lib
        raise ValueError(f"Library '{library_name}' not found.")

    def get_library_extension_names(self, library_id):
        response = self.client.get(
            f"https://reactor.adobe.io/libraries/{library_id}/extensions"
        )
        return {
            (e.get("attributes", {}).get("name") or "").lower()
            for e in response.get("data", [])
        }

    def add_extensions_to_library(self, library_id, extension_ids):
        url = f"https://reactor.adobe.io/libraries/{library_id}/relationships/extensions"
        payload = {"data": [
            {"id": i, "type": "extensions", "meta": {"action": "revise"}}
            for i in extension_ids
        ]}
        try:
            return self.client.post(url, payload)
        except ValueError:  # empty response body
            return {}

    def build_library(self, library_id, wait_seconds=120):
        import time
        base = "https://reactor.adobe.io"
        response = self.client.post(
            f"{base}/libraries/{library_id}/builds",
            {"data": {"type": "builds", "attributes": {}}}
        )
        if "data" not in response:
            raise RuntimeError(f"Build was not created: {response}")
        build_id = response["data"]["id"]
        status = response["data"]["attributes"].get("status")
        deadline = time.time() + wait_seconds
        while status not in ("succeeded", "failed") and time.time() < deadline:
            time.sleep(4)
            status = self.client.get(
                f"{base}/builds/{build_id}"
            )["data"]["attributes"]["status"]
        return {"build_id": build_id, "status": status}

    def update_rule_component(self, component_id, name=None):
        url = f"https://reactor.adobe.io/rule_components/{component_id}"
        payload = {
            "data": {
                "id": component_id,
                "type": "rule_components",
                "attributes": {}
            }
        }
        if name is not None:
            payload["data"]["attributes"]["name"] = name
        print("UPDATING RULE COMPONENT")
        print("URL:", url)
        print("PAYLOAD:", json.dumps(payload, indent=2))
        return self.client.patch(url, payload)
    
    def add_rule_component(
        self,
        property_id,
        rule_id,
        extension_id,
        delegate_descriptor_id,
        name=None,
        settings=None,
        order=0,
        negate=False
    ):
        url = (
            f"https://reactor.adobe.io/properties/"
            f"{property_id}/rule_components"
        )

        if settings is None:
            settings = {}

        if isinstance(settings, str):
            # Confirm that settings contains valid JSON.
            json.loads(settings)
            settings_json = settings
        else:
            settings_json = json.dumps(
                settings,
                separators=(",", ":")
            )

        payload = {
            "data": {
                "type": "rule_components",
                "attributes": {
                    "delegate_descriptor_id": delegate_descriptor_id,
                    "name": name,
                    "settings": settings_json,
                    "order": order,
                    "negate": negate
                },
                "relationships": {
                    "extension": {
                        "data": {
                            "id": extension_id,
                            "type": "extensions"
                        }
                    },
                    "rules": {
                        "data": [
                            {
                                "id": rule_id,
                                "type": "rules"
                            }
                        ]
                    }
                }
            }
        }

        print(
            "Creating Adobe rule component:",
            json.dumps(payload, indent=2),
            file=sys.stderr
        )

        return self.client.post(url, payload)

    def delete_rule_component(self, component_id):
        """Delete a rule component (event, condition or action) by its ID."""
        return self.client.delete(
            f"https://reactor.adobe.io/rule_components/{component_id}"
        )

    def get_properties(self):
        # Get company
        company = self.client.get(
            "https://reactor.adobe.io/companies"
        )
        company_id = company["data"][0]["id"]
        print("Company ID:", company_id)
        url = (
            f"https://reactor.adobe.io/"
            f"companies/{company_id}/properties"
        )
        properties = []
        while url:
            response = self.client.get(url)
            for prop in response.get("data", []):
                attributes = prop.get("attributes", {})
                properties.append({
                    "id": prop["id"],
                    "name": attributes.get("name"),
                    "platform": attributes.get("platform"),
                    "development": attributes.get("development"),
                    "domains": attributes.get("domains")
                })
            url = response.get("links", {}).get("next")
        return properties

    def data_element_exists(self, property_id, data_element_name):

        data_elements = self.get_data_elements(property_id)

        for de in data_elements:

            if de["name"].lower() == data_element_name.lower():
                return True

        return False

    def query_data_elements(
        self,
        property_id,
        published=None,
        enabled=None,
        dirty=None,
        review_status=None,
        name=None,
        delegate_descriptor_id=None,
        revision_number=None,
        created_by_email=None,
        updated_by_email=None
    ):
    

        data_elements = self.get_data_elements(property_id)

        output = []

        for de in data_elements:

            if published is not None and de.get("published") != published:
                continue

            if enabled is not None and de.get("enabled") != enabled:
                continue

            if dirty is not None and de.get("dirty") != dirty:
                continue

            if review_status is not None and de.get("review_status") != review_status:
                continue

            if name is not None:

                if name.lower() not in de["name"].lower():
                    continue

            if delegate_descriptor_id is not None:
                if de.get("delegate_descriptor_id") != delegate_descriptor_id:
                    continue

            if revision_number is not None:
                if de.get("revision_number") != revision_number:
                    continue

            if created_by_email is not None:
                if de.get("created_by_email") != created_by_email:
                    continue

            if updated_by_email is not None:
                if de.get("updated_by_email") != updated_by_email:
                    continue        
            output.append(de)

        return output


    def get_extension_by_name(self, property_id, extension_name):
        extensions = self.get_extensions(property_id)
        for extension in extensions:
            name = (extension.get("name") or "").strip().lower()
            display_name = (extension.get("display_name") or "").strip().lower()
            if extension_name.strip().lower() in (name, display_name):
                return extension
        raise ValueError(
            f"Extension '{extension_name}' not found in this property."
        )

    
    def get_extension_components(
        self,
        property_id,
        extension_name,
        component_type
    ):
        """
        Retrieve events, conditions or actions from an installed extension.
        """

        if component_type not in ("events", "conditions", "actions"):
            raise ValueError(
                "component_type must be events, conditions or actions"
            )

        extension = self.get_extension_by_name(
            property_id,
            extension_name
        )

        package_id = extension.get("extension_package_id")

        if not package_id:
            raise ValueError("Extension package ID not found.")

        url = (
            f"https://reactor.adobe.io/"
            f"extension_packages/{package_id}"
        )

        response = self.client.get(url)
        attributes = response.get("data", {}).get("attributes", {})

        return attributes.get(component_type, [])


    def get_rule_components(self, rule_id):
        """
        Retrieve all components attached to an Adobe Launch rule.
        """

        url = (
            f"https://reactor.adobe.io/rules/"
            f"{rule_id}/rule_components"
        )

        components = []

        while url:
            response = self.client.get(url)

            for item in response.get("data", []):
                attributes = item.get("attributes", {})

                components.append({
                    "id": item.get("id"),
                    "name": attributes.get("name"),
                    "delegate_descriptor_id": attributes.get(
                        "delegate_descriptor_id"
                    ),
                    "settings": attributes.get("settings"),
                    "order": attributes.get("order"),
                    "negate": attributes.get("negate")
                })

            url = response.get("links", {}).get("next")

        return components


    def get_event_by_name(self, property_id, extension_id, event_name):

        events = self.get_events(property_id, extension_id)

        extension = next(

            (

                ext for ext in self.get_extensions(property_id)

                if ext.get("id") == extension_id

            ),

            None

        )

        for event in events:

            if (event.get("name") or "").strip().lower() == event_name.strip().lower():

                return {

                    **event,

                    "extension_name": (

                        extension.get("display_name")

                        or extension.get("name")

                        if extension

                        else None

                    )

                }

        raise ValueError(

            f"Event type '{event_name}' not found for the selected extension."

        )
    