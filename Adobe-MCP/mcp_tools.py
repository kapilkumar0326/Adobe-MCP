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

    event_name,

    settings=None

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

        settings=settings,

        order=50

    )

def find_extension_component(
    property_name,
    extension_name,
    component_type,
    component_name
):
    """Find an event, condition or action of an installed extension by name or display name."""
    launch = LaunchAPI()
    property_id = launch.get_property_by_name(property_name)["id"]
    wanted = component_name.strip().lower()
    components = launch.get_extension_components(
        property_id,
        extension_name,
        component_type
    )
    for component in components:
        if wanted in (
            (component.get("name") or "").strip().lower(),
            (component.get("displayName") or "").strip().lower()
        ):
            return component
    raise ValueError(
        f"{component_type[:-1].capitalize()} '{component_name}' "
        f"not found in extension '{extension_name}'."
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

def delete_data_element(property_name, data_element_name):
   launch = LaunchAPI()
   property_info = launch.get_property_by_name(property_name)
   return launch.delete_data_element(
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


def list_rule_component_options(property_name, extension_name):

    launch = LaunchAPI()

    property_info = launch.get_property_by_name(property_name)
    property_id = property_info["id"]

    return {
        "extension": extension_name,

        "events": launch.get_extension_components(
            property_id,
            extension_name,
            "events"
        ),

        "conditions": launch.get_extension_components(
            property_id,
            extension_name,
            "conditions"
        ),

        "actions": launch.get_extension_components(
            property_id,
            extension_name,
            "actions"
        )
    }

def add_rule_condition(
    property_name,
    rule_name,
    extension_name,
    condition_name,
    settings=None,
    negate=False
):

    launch = LaunchAPI()

    property_info = launch.get_property_by_name(property_name)
    property_id = property_info["id"]

    rule_info = get_rule(property_name, rule_name)

    extension = launch.get_extension_by_name(
        property_id,
        extension_name
    )

    condition = find_extension_component(
        property_name,
        extension_name,
        "conditions",
        condition_name
    )

    return launch.add_rule_component(
        property_id=property_id,
        rule_id=rule_info["id"],
        extension_id=extension["id"],
        delegate_descriptor_id=condition["id"],
        name=condition_name,
        settings=settings or {},
        order=100,
        negate=negate
    )

def add_rule_action(
    property_name,
    rule_name,
    extension_name,
    action_name,
    settings
):

    launch = LaunchAPI()

    property_info = launch.get_property_by_name(property_name)
    property_id = property_info["id"]

    rule_info = get_rule(property_name, rule_name)

    extension = launch.get_extension_by_name(
        property_id,
        extension_name
    )

    action = find_extension_component(
        property_name,
        extension_name,
        "actions",
        action_name
    )

    return launch.add_rule_component(
        property_id=property_id,
        rule_id=rule_info["id"],
        extension_id=extension["id"],
        delegate_descriptor_id=action["id"],
        name=action_name,
        settings=settings,
        order=100
    )

def remove_rule_component(
    property_name,
    rule_name,
    component_name=None,
    component_id=None,
    settings_contains=None
):
    """
    Remove one event, condition or action from a rule.

    Identify it by component_id, or by component_name (component name or
    delegate descriptor id, e.g. "value-comparison") optionally narrowed with
    settings_contains (text that must appear in the component's settings).
    Refuses to act if the match is not exactly one component.
    """
    if not component_id and not component_name:
        raise ValueError("Provide component_id or component_name.")

    components = verify_rule_components(property_name, rule_name)["components"]

    def matches(c):
        if component_id:
            return c["id"] == component_id
        wanted = component_name.strip().lower()
        if wanted not in (
            (c.get("name") or "").lower(),
            (c.get("delegate_descriptor_id") or "").lower(),
            (c.get("delegate_descriptor_id") or "").lower().split("::")[-1]
        ):
            return False
        if settings_contains and settings_contains not in (c.get("settings") or ""):
            return False
        return True

    found = [c for c in components if matches(c)]

    if len(found) != 1:
        raise ValueError(
            f"Expected exactly one matching component in rule '{rule_name}', "
            f"found {len(found)}. Use component_id or settings_contains to narrow it."
        )

    target = found[0]
    LaunchAPI().delete_rule_component(target["id"])

    return {
        "message": f"Removed component '{target['name']}' from rule '{rule_name}'.",
        "removed_component_id": target["id"],
        "removed_settings": target.get("settings")
    }

def verify_rule_components(property_name, rule_name):

    launch = LaunchAPI()

    property_info = launch.get_property_by_name(property_name)

    rule_info = launch.get_rule_by_name(
        property_info["id"],
        rule_name
    )

    components = launch.get_rule_components(
        rule_info["id"]
    )

    return {
        "rule_name": rule_name,
        "rule_id": rule_info["id"],
        "component_count": len(components),
        "components": components
    }
