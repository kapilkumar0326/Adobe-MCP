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
    negate=False,
    component_name=None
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
        name=component_name or condition_name,
        settings=settings or {},
        order=100,
        negate=negate
    )

def add_rule_action(
    property_name,
    rule_name,
    extension_name,
    action_name,
    settings,
    component_name=None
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
        name=component_name or (
            f"{extension.get('display_name') or extension_name} - "
            f"{action.get('displayName') or action_name}"
        ),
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


# ---------------------------------------------------------------------------
# Guided rule creation: suggestion menus for events, conditions and actions
# ---------------------------------------------------------------------------

DEFAULT_EVENT_EXTENSION = "Core"
DEFAULT_CONDITION_EXTENSION = "Core"
DEFAULT_ACTION_EXTENSION = "Adobe Experience Platform Web SDK"


def _component_label(component):
    return (component.get("displayName") or component.get("name") or "").strip()


def _events_by_category(launch, property_id, extension_name):
    """{category: [event names]} using the names add_rule_event resolves."""
    extension = launch.get_extension_by_name(property_id, extension_name)
    grouped = {}
    for e in launch.get_events(property_id, extension["id"]):
        if e.get("name"):
            grouped.setdefault(e.get("category") or "Other", []).append(e["name"])
    return {k: sorted(v) for k, v in sorted(grouped.items())}


def suggest_rule_options(
    property_name,
    event_extension=DEFAULT_EVENT_EXTENSION,
    condition_extension=DEFAULT_CONDITION_EXTENSION,
    action_extension=DEFAULT_ACTION_EXTENSION
):
    """
    Return the choices a user can pick from when building a rule, read live
    from the installed extensions. Includes the default rule and event names.
    """
    launch = LaunchAPI()
    property_id = launch.get_property_by_name(property_name)["id"]

    def menu(extension, kind):
        items = launch.get_extension_components(property_id, extension, kind)
        return sorted(
            {_component_label(c) for c in items if _component_label(c)}
        )

    events_by_category = _events_by_category(launch, property_id, event_extension)
    events = [n for names in events_by_category.values() for n in names]

    return {
        "default_rule_name": get_next_default_rule_name(property_name),
        "event": {
            "extension": event_extension,
            "options": events,
            "options_by_category": events_by_category,
            "default_component_name_format": f"{event_extension} - <Event Name>",
            "example_component_name": (
                format_event_component_name(event_extension, events[0])
                if events else None
            )
        },
        "condition": {
            "extension": condition_extension,
            "options": menu(condition_extension, "conditions"),
            "optional": True
        },
        "action": {
            "extension": action_extension,
            "options": menu(action_extension, "actions")
        }
    }


async def guided_create_rule(
    ctx,
    property_name,
    rule_name=None,
    action_settings=None
):
    """
    Create a rule by asking the user to pick the event, condition and action
    from dropdown lists. The event component name defaults to
    '<Extension> - <Event>'.
    """
    options = suggest_rule_options(property_name)

    if not rule_name or not rule_name.strip():
        default_name = options["default_rule_name"]
        result = await ctx.elicit(
            f"Rule name? (default: {default_name})",
            response_type=str
        )
        if result.action != "accept":
            return {"message": "Rule creation cancelled at the name step."}
        rule_name = (result.data or "").strip() or default_name

    async def ask(prompt, choices):
        result = await ctx.elicit(prompt, response_type=choices)
        if result.action != "accept":
            return None
        return result.data

    event_choice = await ask(
        "What kind of event should trigger this rule?",
        options["event"]["options"]
    )
    if event_choice is None:
        return {"message": "Rule creation cancelled at the event step."}

    skip = "None (no condition)"
    condition_choice = await ask(
        "Which condition do you want to use?",
        [skip] + options["condition"]["options"]
    )
    if condition_choice is None:
        return {"message": "Rule creation cancelled at the condition step."}

    action_choice = await ask(
        "Which action should the rule perform?",
        options["action"]["options"]
    )
    if action_choice is None:
        return {"message": "Rule creation cancelled at the action step."}

    rule = create_rule(property_name, rule_name)
    created_rule_name = rule["rule_name"]

    steps = {"rule": rule}
    steps["event"] = add_rule_event(
        property_name,
        created_rule_name,
        options["event"]["extension"],
        None,
        event_choice
    )
    if condition_choice != skip:
        steps["condition"] = add_rule_condition(
            property_name,
            created_rule_name,
            options["condition"]["extension"],
            condition_choice
        )
    steps["action"] = add_rule_action(
        property_name,
        created_rule_name,
        options["action"]["extension"],
        action_choice,
        action_settings or {}
    )
    return steps


# ---------------------------------------------------------------------------
# Step-by-step flows: each create/add tool asks the user to choose first
# ---------------------------------------------------------------------------

CUSTOM_NAME_CHOICE = "Enter a custom name..."


async def _pick(ctx, prompt, choices):
    """Show a dropdown; return the chosen value or None if cancelled."""
    choices = list(choices)
    if len(choices) == 1:  # nothing to choose between
        return choices[0]
    result = await ctx.elicit(prompt, response_type=choices)
    return result.data if result.action == "accept" else None


async def _pick_name(ctx, prompt, suggestions):
    """One form: choose a suggested name OR type a custom one. None if cancelled."""
    from typing import Literal
    from pydantic import Field, create_model

    Form = create_model(
        "NameForm",
        suggestion=(
            Literal[tuple(suggestions)],
            Field(default=suggestions[0], title="Suggested name")
        ),
        custom_name=(
            str,
            Field(default="", title="Custom name (optional - overrides the suggestion)")
        ),
    )
    result = await ctx.elicit(prompt, response_type=Form)
    if result.action != "accept":
        return None
    custom = (result.data.custom_name or "").strip()
    return custom or result.data.suggestion


async def create_rule_with_suggestions(ctx, property_name, rule_name=None):
    """Suggest rule names, let the user choose, then create the rule."""
    if not rule_name or not rule_name.strip():
        default_name = get_next_default_rule_name(property_name)
        prefix = "Global | AA | "
        rule_name = await _pick_name(
            ctx,
            "Choose a name for the new rule (or type your own):",
            [
                default_name,
                f"{prefix}Page View",
                f"{prefix}Link Click",
                f"{prefix}Form Submit",
            ]
        )
        if rule_name is None:
            return {"message": "Rule creation cancelled."}
    return create_rule(property_name, rule_name)


async def _choose_rule(ctx, property_name, rule_name):
    if rule_name and rule_name.strip():
        return rule_name
    launch = LaunchAPI()
    property_id = launch.get_property_by_name(property_name)["id"]
    names = [r["name"] for r in launch.get_rules(property_id) if r.get("name")]
    if not names:
        raise ValueError("This property has no rules yet. Create a rule first.")
    return await _pick(ctx, "Which rule should this be added to?", names)


def _is_datalayer_extension(launch, property_id, extension_name):
    events = launch.get_extension_components(property_id, extension_name, "events") or []
    return any((e.get("name") or "") == DATALAYER_EVENT for e in events)


def _extensions_with_events(launch, property_id):
    """{label: extension_name} for every installed extension that has events."""
    options = {}
    for ext in launch.get_extensions(property_id):
        if launch.get_extension_components(property_id, ext["name"], "events"):
            label = ext.get("display_name") or ext["name"]
            options[label] = ext["name"]
    return options


async def add_rule_event_with_suggestions(
    ctx, property_name, rule_name=None, extension_name=None,
    category_name=None, event_name=None, settings=None
):
    rule_name = await _choose_rule(ctx, property_name, rule_name)
    if rule_name is None:
        return {"message": "Cancelled."}

    launch = LaunchAPI()
    property_id = launch.get_property_by_name(property_name)["id"]

    if not extension_name:
        options = _extensions_with_events(launch, property_id)
        label = await _pick(
            ctx, "Which extension should the event come from?", list(options)
        )
        if label is None:
            return {"message": "Cancelled."}
        extension_name = options[label]

    # Adobe Client Data Layer has its own settings (method / scope / event key).
    if not event_name and _is_datalayer_extension(launch, property_id, extension_name):
        return await add_datalayer_push_event_with_suggestions(
            ctx, property_name, rule_name, extension_name=extension_name
        )

    if not event_name:
        grouped = _events_by_category(launch, property_id, extension_name)
        if not grouped:
            raise ValueError(f"Extension '{extension_name}' has no events.")
        if not category_name and len(grouped) > 1:
            category_name = await _pick(
                ctx, "Which category of event do you want?", list(grouped)
            )
            if category_name is None:
                return {"message": "Cancelled."}
        names = (
            grouped.get(category_name) if category_name
            else [n for v in grouped.values() for n in v]
        )
        if not names:
            raise ValueError(f"No events found in category '{category_name}'.")
        event_name = await _pick(
            ctx, "Which event should trigger the rule?", names
        )
        if event_name is None:
            return {"message": "Cancelled."}
    return add_rule_event(
        property_name, rule_name, extension_name, category_name, event_name, settings
    )


async def add_rule_condition_with_suggestions(
    ctx, property_name, rule_name=None, extension_name=None,
    condition_name=None, settings=None, negate=False, component_name=None
):
    """Extension -> condition type -> settings -> component name, chosen by the user."""
    rule_name = await _choose_rule(ctx, property_name, rule_name)
    if rule_name is None:
        return {"message": "Cancelled."}

    launch = LaunchAPI()
    property_id = launch.get_property_by_name(property_name)["id"]

    if not extension_name:
        options = {}
        for ext in launch.get_extensions(property_id):
            if launch.get_extension_components(property_id, ext["name"], "conditions"):
                options[ext.get("display_name") or ext["name"]] = ext["name"]
        label = await _pick(ctx, "Which extension should the condition come from?", list(options))
        if label is None:
            return {"message": "Cancelled."}
        extension_name = options[label]

    extension = launch.get_extension_by_name(property_id, extension_name)
    ext_label = extension.get("display_name") or extension_name
    items = launch.get_extension_components(property_id, extension_name, "conditions") or []

    if not condition_name:
        labels = {_component_label(c): c for c in items if _component_label(c)}
        label = await _pick(ctx, "Which condition do you want to use?", sorted(labels))
        if label is None:
            return {"message": "Cancelled."}
        condition = labels[label]
        condition_name = condition.get("name") or label
    else:
        condition = find_extension_component(property_name, extension_name, "conditions", condition_name)
    condition_label = _component_label(condition) or condition_name

    if settings is None:
        settings = await _collect_settings(ctx, launch, property_id, extension, condition)
        if settings is None:
            return {"message": "Cancelled."}

    if not component_name:
        default_name = f"{ext_label} - {condition_label}"
        component_name = await _ask_text(
            ctx, "Name for this condition (edit or keep the default):", default_name
        )
        if component_name is None:
            return {"message": "Cancelled."}
        component_name = component_name or default_name

    return add_rule_condition(
        property_name, rule_name, extension_name, condition_name, settings, negate, component_name
    )


async def _ask_text(ctx, prompt, default=""):
    """Free-text prompt pre-filled with a default. None if cancelled."""
    from pydantic import Field, create_model
    Form = create_model("TextForm", value=(str, Field(default=default, title="Value")))
    result = await ctx.elicit(prompt, response_type=Form)
    return result.data.value.strip() if result.action == "accept" else None


async def _collect_settings(ctx, launch, property_id, extension, component):
    """Prompt for a component's settings from its JSON schema. None if cancelled."""
    extension_name = extension.get("name")
    component_label = _component_label(component) or component.get("name")
    settings = {}
    settings = {}
    schema = component.get("schema") or {}
    props = dict(schema.get("properties", {}))
    required = list(schema.get("required", []))

    # Schemas with variants (oneOf), e.g. Custom Code: javascript | html.
    branches = schema.get("oneOf") or []
    if branches:
        variants = {}
        for branch in branches:
            for key, spec in branch.get("properties", {}).items():
                values = spec.get("enum") or []
                if len(values) == 1 and key in branch.get("required", []):
                    variants[values[0]] = (key, branch)
        if variants:
            chosen = await _pick(ctx, "Which type?", list(variants))
            if chosen is None:
                return None
            key, branch = variants[chosen]
            settings[key] = chosen
            props.update(branch.get("properties", {}))
            required = [r for r in branch.get("required", []) if r != key]

    if "instanceName" in props:
        try:
            instances = json.loads(extension.get("settings") or "{}").get("instances", [])
        except ValueError:
            instances = []
        names = [i["name"] for i in instances if i.get("name")]
        if len(names) > 1:
            settings["instanceName"] = await _pick(
                ctx, "Which Web SDK instance?", names
            )
            if settings["instanceName"] is None:
                return None
        elif names:
            settings["instanceName"] = names[0]

    if "xdm" in props:
        elements = sorted(
            d["name"] for d in launch.get_data_elements(property_id) if d.get("name")
        )
        none = "None (no XDM)"
        choice = await _pick(
            ctx, "Which data element holds the XDM object to send?", [none] + elements
        )
        if choice is None:
            return None
        if choice != none:
            settings["xdm"] = f"%{choice}%"

    if "type" in props and props["type"].get("type") == "string":
        event_type = await _ask_text(
            ctx,
            "Event type (e.g. web.webinteraction.linkClicks) - leave empty to skip:"
        )
        if event_type is None:
            return None
        if event_type:
            settings["type"] = event_type

    for key in required:
        if key in settings:
            continue
        if props.get(key, {}).get("enum"):
            choice = await _pick(ctx, f"Value for '{key}'?", props[key]["enum"])
            if choice is None:
                return None
            settings[key] = choice
        elif props.get(key, {}).get("type") == "string":
            value = await _ask_text(ctx, f"Value for required setting '{key}':")
            if not value:
                return None
            settings[key] = value
        elif props.get(key, {}).get("type") == "boolean":
            choice = await _pick(ctx, f"Value for '{key}'?", ["true", "false"])
            if choice is None:
                return None
            settings[key] = choice == "true"
        else:
            hint = json.dumps(props.get(key, {}))[:300]
            raw = await _ask_text(
                ctx,
                f"Enter JSON for required setting '{key}' (schema: {hint}):"
            )
            if not raw:
                return None
            try:
                settings[key] = json.loads(raw)
            except ValueError:
                raise ValueError(f"Setting '{key}' must be valid JSON, got: {raw}")
    return settings


def _extensions_with_actions(launch, property_id):
    options = {}
    for ext in launch.get_extensions(property_id):
        if launch.get_extension_components(property_id, ext["name"], "actions"):
            options[ext.get("display_name") or ext["name"]] = ext["name"]
    return options


async def add_rule_action_with_suggestions(
    ctx, property_name, rule_name=None, extension_name=None,
    action_name=None, settings=None, component_name=None
):
    """Extension -> action type -> settings -> component name, all chosen by the user."""
    rule_name = await _choose_rule(ctx, property_name, rule_name)
    if rule_name is None:
        return {"message": "Cancelled."}

    launch = LaunchAPI()
    property_id = launch.get_property_by_name(property_name)["id"]

    if not extension_name:
        options = _extensions_with_actions(launch, property_id)
        label = await _pick(ctx, "Which extension should the action come from?", list(options))
        if label is None:
            return {"message": "Cancelled."}
        extension_name = options[label]

    extension = launch.get_extension_by_name(property_id, extension_name)
    ext_label = extension.get("display_name") or extension_name

    actions = launch.get_extension_components(property_id, extension_name, "actions") or []
    if not action_name:
        labels = {_component_label(a): a for a in actions if _component_label(a)}
        label = await _pick(ctx, "Which action should the rule perform?", sorted(labels))
        if label is None:
            return {"message": "Cancelled."}
        action = labels[label]
        action_name = action.get("name") or label
    else:
        action = find_extension_component(property_name, extension_name, "actions", action_name)
    action_label = _component_label(action) or action_name

    if settings is None:
        settings = await _collect_settings(ctx, launch, property_id, extension, action)
        if settings is None:
            return {"message": "Cancelled."}

    if not component_name:
        default_name = f"{ext_label} - {action_label}"
        component_name = await _ask_text(
            ctx, "Name for this action (edit or keep the default):", default_name
        )
        if component_name is None:
            return {"message": "Cancelled."}
        component_name = component_name or default_name

    return add_rule_action(
        property_name, rule_name, extension_name, action_name, settings, component_name
    )


# ---------------------------------------------------------------------------
# Adobe Client Data Layer: "Data Pushed" event (adobeDataLayer.push listener)
# ---------------------------------------------------------------------------

DATALAYER_EXTENSION = "gcoe-adobe-client-data-layer"
DATALAYER_EVENT = "datalayer-push"

DATALAYER_METHODS = {
    "allData": "All Data Changes (every push, including non-event data)",
    "allEvents": "All Events (pushes that contain an 'event' key)",
    "specificEvent": "Specific Event (you give the Event / Key to register for)",
}
DATALAYER_SCOPES = {
    "all": "Past and future pushes",
    "future": "Only pushes after the rule is loaded",
    "past": "Only pushes already in the data layer",
}


def datalayer_push_options():
    """Every valid way to listen to adobeDataLayer.push (method x scope)."""
    combos = []
    for method, method_desc in DATALAYER_METHODS.items():
        for scope, scope_desc in DATALAYER_SCOPES.items():
            combos.append({
                "method": method,
                "scope": scope,
                "needs_event_key": method == "specificEvent",
                "description": f"{method_desc} - {scope_desc}"
            })
    return {
        "extension": DATALAYER_EXTENSION,
        "event": DATALAYER_EVENT,
        "methods": DATALAYER_METHODS,
        "scopes": DATALAYER_SCOPES,
        "combinations": combos
    }


def add_datalayer_push_event(
    property_name,
    rule_name,
    method,
    scope,
    event_key=None,
    extension_name=None
):
    extension_name = extension_name or DATALAYER_EXTENSION
    if method not in DATALAYER_METHODS:
        raise ValueError(f"method must be one of {list(DATALAYER_METHODS)}")
    if scope not in DATALAYER_SCOPES:
        raise ValueError(f"scope must be one of {list(DATALAYER_SCOPES)}")
    if method == "specificEvent" and not (event_key or "").strip():
        raise ValueError("event_key is required when method is 'specificEvent'.")

    settings = {"method": method, "scope": scope}
    if method == "specificEvent":
        settings["eventKey"] = event_key.strip()

    launch = LaunchAPI()
    property_id = launch.get_property_by_name(property_name)["id"]
    rule_id = get_rule(property_name, rule_name)["id"]
    extension = launch.get_extension_by_name(property_id, extension_name)
    component = find_extension_component(
        property_name, extension_name, "events", DATALAYER_EVENT
    )

    target = {
        "allData": "All Data",
        "allEvents": "All Events",
        "specificEvent": settings.get("eventKey")
    }[method]

    return launch.add_rule_component(
        property_id=property_id,
        rule_id=rule_id,
        extension_id=extension["id"],
        delegate_descriptor_id=component["id"],
        name=f"Data Layer - Data Pushed - {target} ({scope})",
        settings=settings,
        order=50
    )


async def add_datalayer_push_event_with_suggestions(
    ctx, property_name, rule_name=None, method=None, scope=None, event_key=None,
    extension_name=None
):
    rule_name = await _choose_rule(ctx, property_name, rule_name)
    if rule_name is None:
        return {"message": "Cancelled."}

    if not method:
        labels = {f"{k} - {v}": k for k, v in DATALAYER_METHODS.items()}
        choice = await _pick(ctx, "Which data layer push do you want to listen to?", labels)
        if choice is None:
            return {"message": "Cancelled."}
        method = labels[choice]

    if method == "specificEvent" and not (event_key or "").strip():
        result = await ctx.elicit(
            "Enter the event name (the value of the 'event' key, e.g. page_view):",
            response_type=str
        )
        if result.action != "accept" or not (result.data or "").strip():
            return {"message": "Cancelled."}
        event_key = result.data

    if not scope:
        labels = {f"{k} - {v}": k for k, v in DATALAYER_SCOPES.items()}
        choice = await _pick(ctx, "Which pushes should it respond to?", labels)
        if choice is None:
            return {"message": "Cancelled."}
        scope = labels[choice]

    return add_datalayer_push_event(
        property_name, rule_name, method, scope, event_key, extension_name
    )


# ---------------------------------------------------------------------------
# Libraries
# ---------------------------------------------------------------------------

def get_libraries(property_name):
    launch = LaunchAPI()
    property_id = launch.get_property_by_name(property_name)["id"]
    return launch.get_libraries(property_id)


def get_next_default_library_name(property_name):
    prefix = "Library "
    numbers = []
    for lib in get_libraries(property_name):
        name = lib.get("name") or ""
        if name.startswith(prefix) and name[len(prefix):].strip().isdigit():
            numbers.append(int(name[len(prefix):].strip()))
    return f"{prefix}{max(numbers, default=0) + 1}"


def create_library(property_name, library_name):
    if not (library_name or "").strip():
        raise ValueError("library_name is required.")
    launch = LaunchAPI()
    property_id = launch.get_property_by_name(property_name)["id"]
    existing = {(l.get("name") or "").strip().lower() for l in launch.get_libraries(property_id)}
    if library_name.strip().lower() in existing:
        raise ValueError(f"A library named '{library_name.strip()}' already exists.")
    result = launch.create_library(property_id, library_name.strip())
    attrs = result.get("data", result).get("attributes", {})
    return {
        "message": f"Created library '{library_name.strip()}' in the {property_name} property.",
        "library_id": result.get("data", result).get("id"),
        "library_name": library_name.strip(),
        "state": attrs.get("state")
    }


async def create_library_with_suggestions(ctx, property_name, library_name=None):
    """Suggest library names, let the user choose, then create the library."""
    if not library_name or not library_name.strip():
        library_name = await _pick_name(
            ctx,
            "Choose a name for the new library (or type your own):",
            [
                get_next_default_library_name(property_name),
                "Development Library",
                "QA Library",
                "Release Library",
            ]
        )
        if library_name is None:
            return {"message": "Library creation cancelled."}
    return create_library(property_name, library_name)


def add_rule_to_library(property_name, library_name, rule_name):
    launch = LaunchAPI()
    property_id = launch.get_property_by_name(property_name)["id"]
    library = next(
        (l for l in launch.get_libraries(property_id)
         if (l.get("name") or "").strip().lower() == library_name.strip().lower()),
        None
    )
    if not library:
        raise ValueError(f"Library '{library_name}' not found.")
    rule = launch.get_rule_by_name(property_id, rule_name)
    launch.add_rules_to_library(library["id"], [rule["id"]])
    return {
        "message": f"Added rule '{rule_name}' to library '{library_name}'.",
        "library_rules": [r["name"] for r in launch.get_library_rules(library["id"])]
    }


async def add_rule_to_library_with_suggestions(
    ctx, property_name, library_name=None, rule_name=None
):
    launch = LaunchAPI()
    property_id = launch.get_property_by_name(property_name)["id"]
    if not library_name:
        names = [l["name"] for l in launch.get_libraries(property_id) if l.get("name")]
        library_name = await _pick(ctx, "Which library should the rule be added to?", names)
        if library_name is None:
            return {"message": "Cancelled."}
    rule_name = await _choose_rule(ctx, property_name, rule_name)
    if rule_name is None:
        return {"message": "Cancelled."}
    return add_rule_to_library(property_name, library_name, rule_name)


def build_library(property_name, library_name):
    """Add the extensions used by the library's rules, then build it."""
    launch = LaunchAPI()
    property_id = launch.get_property_by_name(property_name)["id"]
    library = launch.get_library_by_name(property_id, library_name)
    library_rules = launch.get_library_rules(library["id"])
    if library_rules:
        # Swap each rule for its latest revision so new components are built.
        latest_ids = [
            launch.get_rule_by_name(property_id, r["name"])["id"]
            for r in library_rules
        ]
        launch.remove_rules_from_library(
            library["id"], [r["id"] for r in library_rules]
        )
        response = launch.add_rules_to_library(library["id"], latest_ids)
        if isinstance(response, dict) and response.get("errors"):
            raise RuntimeError(f"Could not refresh rules: {response['errors']}")
        library_rules = launch.get_library_rules(library["id"])
    extension_names = set()
    for rule in library_rules:
        for comp in launch.get_rule_components(rule["id"]):
            descriptor = comp.get("delegate_descriptor_id") or ""
            if "::" in descriptor:
                extension_names.add(descriptor.split("::")[0])
    already_in_library = launch.get_library_extension_names(library["id"])
    extension_ids = {
        launch.get_extension_by_name(property_id, name)["id"]
        for name in extension_names
        if name.lower() not in already_in_library
    }
    if extension_ids:
        response = launch.add_extensions_to_library(library["id"], sorted(extension_ids))
        if isinstance(response, dict) and response.get("errors"):
            raise RuntimeError(f"Could not add extensions: {response['errors']}")
    result = launch.build_library(library["id"])
    result["library"] = library_name
    return result
