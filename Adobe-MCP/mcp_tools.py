import re
import json
import time
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from analytics_api import AnalyticsAPI
from launch_api import LaunchAPI
from sdr_generator import SDRGenerator
from datetime import datetime
from config import MAX_PARALLEL_REQUESTS

def get_report_suites():
    print("===== MCP TOOL INVOKED =====")

    analytics = AnalyticsAPI()

    suites = analytics.get_report_suites()

    print(suites)

    return suites

def extract_data_elements(dl):

    ignore = {
        "event",
        "timestamp"
    }

    keys = re.findall(r'"([^"]+)"\s*:', dl)

    output = []

    for key in keys:

        if key in ignore:
            continue

        if key.startswith("_"):
            continue

        output.append({
            "name": key,
            "path": key
        })

    return output

def get_web_properties():

    launch = LaunchAPI()

    return launch.get_properties()

def get_web_property(property_name):

    launch = LaunchAPI()

    return launch.get_property_by_name(property_name)

def get_extensions(property_id):
    launch = LaunchAPI()
    return launch.get_extensions(property_id)

def get_events(property_name, extension_name):
   launch = LaunchAPI()
   property_info = launch.get_property_by_name(property_name)
   property_id = property_info["id"]
   extension = launch.get_extension_by_name(
       property_id,
       extension_name
   )
   extension_id = extension["id"]
   return launch.get_events(
       property_id,
       extension_id
   )

def get_event_categories(property_name, extension_name):
   launch = LaunchAPI()
   property_info = launch.get_property_by_name(property_name)
   property_id = property_info["id"]
   extension = launch.get_extension_by_name(
       property_id,
       extension_name
   )
   extension_id = extension["id"]
   return launch.get_event_categories(
       property_id,
       extension_id
   )

def get_events_by_category(
   property_name,
   extension_name,
   category
):
   launch = LaunchAPI()
   property_info = launch.get_property_by_name(property_name)
   property_id = property_info["id"]
   extension = launch.get_extension_by_name(
       property_id,
       extension_name
   )
   extension_id = extension["id"]
   return launch.get_events_by_category(
       property_id,
       extension_id,
       category
   )

def get_rules(property_id):

    launch = LaunchAPI()

    return launch.get_rules(property_id)

def get_rule(property_name, rule_name):
   launch = LaunchAPI()
   property_info = launch.get_property_by_name(property_name)
   return launch.get_rule_by_name(
       property_info["id"],
       rule_name
   )

def create_rule(property_name, rule_name=None):
   launch = LaunchAPI()
   property_info = launch.get_property_by_name(property_name)
   property_id = property_info["id"]
   if not rule_name or not rule_name.strip():
       rule_name = get_next_default_rule_name(
           property_name
       )
   result = launch.create_rule(
   property_id=property_id,
   name=rule_name.strip()
   )
   return {
        "message": f"Created new rule '{rule_name.strip()}' in the {property_name} property.",
        "rule_name": rule_name.strip(),
        "status": result.get("attributes", {}).get("status"),
        "enabled": result.get("attributes", {}).get("enabled")
    }

def update_rule_event_name(component_id, event_name):
   launch = LaunchAPI()
   component_name = f"Core - {event_name.strip().title()}"
   return launch.update_rule_component(
       component_id=component_id,
       name=component_name
   )

def get_next_default_rule_name(property_name):
   launch = LaunchAPI()
   property_info = launch.get_property_by_name(property_name)
   property_id = property_info["id"]
   rules = launch.get_rules(property_id)
   prefix = "Global | AA | Rule "
   numbers = []
   for rule in rules:
       name = rule.get("name", "")
       if name.startswith(prefix):
           suffix = name[len(prefix):].strip()
           if suffix.isdigit():
               numbers.append(int(suffix))
   next_number = max(numbers, default=0) + 1
   return f"{prefix}{next_number}"

def resolve_event_id(property_name, extension_id, event_name):
   launch = LaunchAPI()
   property_info = launch.get_property_by_name(property_name)
   property_id = property_info["id"]
   events = launch.get_core_events(property_id)
   for event in events:
       if event["name"].lower().replace("-", " ").strip() == event_name.lower().replace("-", " ").strip():
           return event["id"]
   raise Exception(
       f"Core event '{event_name}' not found."
   )

def resolve_extension_id(property_name, extension_name):
   launch = LaunchAPI()
   property_info = launch.get_property_by_name(property_name)
   property_id = property_info["id"]
   extensions = launch.get_extensions(property_id)
   for extension in extensions:
       if extension["name"].lower().strip() == extension_name.lower().strip():
           return extension["id"]
   raise Exception(
       f"Extension '{extension_name}' not found."
   )

def add_rule_event(

    property_name,

    rule_name,

    extension_name,

    category_name,

    event_name

):

    launch = LaunchAPI()

    property_info = launch.get_property_by_name(property_name)

    property_id = property_info["id"]

    # Resolve rule name to Adobe rule ID internally

    rule_info = get_rule(property_name, rule_name)

    rule_id = rule_info["id"]

    extension = launch.get_extension_by_name(

        property_id,

        extension_name

    )

    extension_id = extension["id"]

    event = launch.get_event_by_name(

        property_id,

        extension_id,

        event_name

    )

    event_id = event["id"]

    # Validate that the selected event belongs to the selected category

    if category_name:

        event_category = (event.get("category") or "").strip().lower()

        if event_category != category_name.strip().lower():

            raise ValueError(

                f"Event '{event_name}' does not belong to "

                f"category '{category_name}'."

            )

    return launch.add_rule_component(

        property_id=property_id,

        rule_id=rule_id,

        extension_id=extension_id,

        delegate_descriptor_id=event_id,

        name=format_event_component_name(
            event.get("extension_name") or extension_name,
            event_name
            ),

        order=50

    )
 
def format_event_component_name(extension_name, event_name):
   words = event_name.replace("-", " ").replace("_", " ").split()
   formatted_words = [
       word.upper() if len(word) <= 3 and word.isalpha()
       else word.capitalize()
       for word in words
   ]
   return f"{extension_name.strip()} - {' '.join(formatted_words)}"


def get_data_elements(property_id):

    launch = LaunchAPI()

    return launch.get_data_elements(property_id)

def get_data_element(property_name, data_element_name):
   launch = LaunchAPI()
   property_info = launch.get_property_by_name(property_name)
   return launch.get_data_element_by_name(
       property_info["id"],
       data_element_name
   )

def generate_sdr(rsid):

    print("STEP 1 - Creating AnalyticsAPI")

    analytics = AnalyticsAPI()

    print("STEP 2 - Fetching eVars")

    evars = analytics.get_custom_evars(rsid)

    print("STEP 3 - Fetching Props")

    props = analytics.get_custom_props(rsid)

    print("STEP 4 - Fetching Events")

    events = analytics.get_custom_events(rsid)

    print("STEP 5 - Creating Generator")

    generator = SDRGenerator()

    print("STEP 6 - Generating Excel")

    filename = generator.generate(
        rsid,
        evars,
        props,
        events
    )

    print("STEP 7 - Done")

    return {
        "status": "success",
        "file": filename
    }

def generate_data_elements(property_name, datalayer):

    start_time = time.time()

    print(">>> generate_data_elements()", file=sys.stderr)
    print(property_name, file=sys.stderr)
    print(type(datalayer), file=sys.stderr)

    launch = LaunchAPI()

    property_info = launch.get_property_by_name(property_name)

    property_id = property_info["id"]

    existing_data_elements = {
        de["name"].lower()
        for de in launch.get_data_elements(property_id)
    }

    core_extension = launch.get_core_extension(property_id)

    fields = flatten_json(datalayer)

    created = []
    futures = []

    with ThreadPoolExecutor(max_workers=MAX_PARALLEL_REQUESTS) as executor:

        for field_name, dl_path in fields:

            de_name = format_data_element_name(dl_path)

            # Skip existing data elements
            if de_name.lower() in existing_data_elements:

                created.append({
                    "name": de_name,
                    "status": "already_exists"
                })

                continue

            futures.append(
                executor.submit(
                    create_single_data_element,
                    launch,
                    property_id,
                    core_extension,
                    de_name,
                    dl_path
                )
            )

            # Prevent duplicate submissions within the same execution
            existing_data_elements.add(de_name.lower())

        # Collect results from all parallel tasks
        for future in as_completed(futures):

            created.append(future.result())

    # ---------------------------------------------------------
    # Verify against Adobe Launch
    # ---------------------------------------------------------

    latest_data_elements = {
        de["name"].lower()
        for de in launch.get_data_elements(property_id)
    }

    verified_results = []

    for item in created:

        if item["status"] == "failed":

            verified_results.append(item)

            continue

        if item["status"] == "already_exists":

            verified_results.append(item)

            continue

        if item["name"].lower() in latest_data_elements:

            verified_results.append({
                "name": item["name"],
                "status": "created"
            })

        else:

            verified_results.append({
                "name": item["name"],
                "status": "verification_failed"
            })

    execution_time = round(time.time() - start_time, 2)

    completed_at = datetime.now().isoformat()

    return {
        "status": "success",
        "property_name": property_name,
        "requested": len(fields),
        "created": len([
            x for x in verified_results
            if x["status"] == "created"
        ]),
        "already_exists": len([
            x for x in verified_results
            if x["status"] == "already_exists"
        ]),
        "failed": len([
            x for x in verified_results
            if x["status"] == "failed"
        ]),
        "verification_failed": len([
            x for x in verified_results
            if x["status"] == "verification_failed"
        ]),
        "execution_time_seconds": execution_time,
        "completed_at": completed_at,
        "results": verified_results
    }

def format_data_element_name(dl_path):

    return "DL|" + "|".join(dl_path.split("."))

def show_data_element(property_name, data_element_name):
   launch = LaunchAPI()
   property_info = launch.get_property_by_name(property_name)
   return launch.get_data_element_by_name(
       property_info["id"],
       data_element_name
   )

def query_data_elements(
    property_name,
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

    launch = LaunchAPI()

    property_info = launch.get_property_by_name(property_name)

    return launch.query_data_elements(
    property_info["id"],
    published,
    enabled,
    dirty,
    review_status,
    name,
    delegate_descriptor_id,
    revision_number,
    created_by_email,
    updated_by_email
)

def flatten_json(data, parent=""):

    fields = []

    for key, value in data.items():

        path = f"{parent}.{key}" if parent else key

        if isinstance(value, dict):
            fields.extend(flatten_json(value, path))
        else:
            fields.append((key, path))

    return fields

def create_single_data_element(
    launch,
    property_id,
    extension_id,
    de_name,
    dl_path
):

    try:

        response = launch.create_data_element(
            property_id=property_id,
            extension_id=extension_id,
            name=de_name,
            dl_path=dl_path
        )

        return {
            "name": de_name,
            "status": "submitted",
            "response": response
        }

    except Exception as ex:

        return {
            "name": de_name,
            "status": "failed",
            "error": str(ex)
        }