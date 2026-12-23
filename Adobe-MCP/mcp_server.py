from fastmcp import FastMCP, Context

from mcp_tools import (
    get_report_suites,
    generate_sdr,
    get_web_properties,
    get_web_property,
    get_data_elements,
    get_data_element,
    delete_data_element,
    get_rules,
    get_rule,
    create_rule,
    add_rule_event,
    get_extensions,
    get_events,
    get_event_categories,
    get_events_by_category,
    generate_data_elements,
    query_data_elements,
    list_rule_component_options,
    add_rule_condition,
    add_rule_action,
    verify_rule_components,
    remove_rule_component,
    suggest_rule_options,
    guided_create_rule,
    create_rule_with_suggestions,
    add_rule_event_with_suggestions,
    add_rule_condition_with_suggestions,
    add_rule_action_with_suggestions,
    datalayer_push_options,
    add_datalayer_push_event_with_suggestions,
    get_libraries,
    create_library_with_suggestions,
    add_rule_to_library_with_suggestions,
    build_library,
)

mcp = FastMCP("Adobe Launch MCP")

@mcp.tool(
    name="query_data_elements",
    description="Query Adobe Launch Data Elements using filters."
)
def query_data_elements_tool(
    property_name: str,
    published: bool = None,
    enabled: bool = None,
    dirty: bool = None,
    review_status: str = None,
    name: str = None,
    delegate_descriptor_id: str = None,
    revision_number: int = None,
    created_by_email: str = None,
    updated_by_email: str = None
):

    return query_data_elements(
    property_name,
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


@mcp.tool(
    name="generate_data_elements",
    description="Generate Adobe Launch Data Elements from a datalayer JSON."
)
def generate_data_elements_tool(
    property_name: str,
    datalayer: dict
):

    return generate_data_elements(
        property_name,
        datalayer
    )

@mcp.tool(
    name="launch_extensions",
    description="Returns all Adobe Launch Extensions for a property."
)
def launch_extensions(property_id: str):

    return get_extensions(property_id)

@mcp.tool(
   name="events",
   description="Returns all available extension's events for an Adobe Launch property."
)
def events(property_name: str, extension_name: str):
   return get_events(property_name, extension_name)

@mcp.tool(
   name="event_categories",
   description="Returns selected available extension event categories for an Adobe Launch property."
)
def event_categories(property_name: str, extension_name: str):
   return get_event_categories(property_name, extension_name)


@mcp.tool(
   name="events_by_category",
   description="Returns extension events for a selected event category."
)
def events_by_category(
   property_name: str,
   extension_name: str,
   category: str
):
   return get_events_by_category(
       property_name,
       extension_name,
       category
   )

@mcp.tool(
    name="launch_rules",
    description="Returns all Adobe Launch Rules for a property."
)
def launch_rules(property_id: str):

    return get_rules(property_id)

@mcp.tool(
   name="launch_rule",
   description="Find an Adobe Launch Rule by property name and rule name."
)
def launch_rule(
   property_name: str,
   rule_name: str
):
   return get_rule(
       property_name,
       rule_name
   )


@mcp.tool(
    name="create_launch_rule",
    description="Create a new Adobe Launch rule. Shows the user a suggestion list of rule names (or a custom name) and creates the rule only after they choose. Skips the list only if name is given."
)
async def create_launch_rule(ctx: Context, property_name: str, name: str | None = None):
    return await create_rule_with_suggestions(ctx, property_name, name)


@mcp.tool(
    name="add_rule_event",
    description="Add an event to a rule. If event_name (or rule_name) is omitted, shows the user a dropdown of available events and adds the one they choose. Default component name: '<Extension> - <Event>'."
)
async def add_rule_event_tool(
    ctx: Context,
    property_name: str,
    rule_name: str | None = None,
    extension_name: str | None = None,
    category_name: str | None = None,
    event_name: str | None = None,
    settings: dict | None = None
):
    return await add_rule_event_with_suggestions(
        ctx, property_name, rule_name, extension_name, category_name, event_name, settings
    )


@mcp.tool(
    name="launch_data_elements",
    description="Returns all Adobe Launch Data Elements for a property."
)
def launch_data_elements(property_id: str):

    return get_data_elements(property_id)


@mcp.tool(

    name="launch_data_element",

    description="Find an Adobe Launch Data Element by property name and Data Element name."

)

def launch_data_element(

    property_name: str,

    data_element_name: str

):

    return get_data_element(

        property_name,

        data_element_name

    )
 

@mcp.tool(
    name="delete_launch_data_element",
    description="Permanently delete an Adobe Launch Data Element by property name and Data Element name. Irreversible; confirm with the user first."
)
def delete_launch_data_element(property_name: str, data_element_name: str):

    return delete_data_element(property_name, data_element_name)


@mcp.tool(
    name="web_properties",
    description="Returns all Adobe Launch Web Properties."
)
def web_properties():

    return get_web_properties()


@mcp.tool(
   name="web_property",
   description="Find an Adobe Launch Web Property by its exact name."
)
def web_property(property_name: str):
   return get_web_property(property_name)

@mcp.tool(
    name="report_suites",
    description="Returns all Adobe Analytics report suites."
)
def report_suites():

    return get_report_suites()


@mcp.tool(
    name="generate_sdr",
    description="Generate an Adobe Analytics SDR Excel for a Report Suite."
)
def generate_sdr_tool(rsid: str):

    return generate_sdr(rsid)

@mcp.tool(
    name="list_rule_component_options",
    description="List available Adobe Launch events, conditions and actions for an installed extension."
)
def list_rule_component_options_tool(
    property_name: str,
    extension_name: str
):
    return list_rule_component_options(
        property_name,
        extension_name
    )


@mcp.tool(
    name="add_rule_condition",
    description="Add a condition to a rule. If condition_name (or rule_name) is omitted, shows the user a dropdown of available conditions and adds the one they choose."
)
async def add_rule_condition_tool(
    ctx: Context,
    property_name: str,
    rule_name: str | None = None,
    extension_name: str | None = None,
    condition_name: str | None = None,
    settings: dict | None = None,
    negate: bool = False,
    component_name: str | None = None
):
    return await add_rule_condition_with_suggestions(
        ctx, property_name, rule_name, extension_name, condition_name, settings, negate, component_name
    )


@mcp.tool(
    name="add_rule_action",
    description="Add an action to a rule. Asks the user to choose the extension, then the action type, then its settings (e.g. XDM data element and event type for Web SDK Send event), then the component name (default '<Extension> - <Action>'). Any value passed in skips its prompt."
)
async def add_rule_action_tool(
    ctx: Context,
    property_name: str,
    rule_name: str | None = None,
    extension_name: str | None = None,
    action_name: str | None = None,
    settings: dict | None = None,
    component_name: str | None = None
):
    return await add_rule_action_with_suggestions(
        ctx, property_name, rule_name, extension_name, action_name, settings, component_name
    )


@mcp.tool(
    name="remove_rule_component",
    description="Remove an event, condition or action from an Adobe Launch rule, identified by component_id or by component_name (optionally narrowed with settings_contains)."
)
def remove_rule_component_tool(
    property_name: str,
    rule_name: str,
    component_name: str | None = None,
    component_id: str | None = None,
    settings_contains: str | None = None
):
    return remove_rule_component(
        property_name,
        rule_name,
        component_name,
        component_id,
        settings_contains
    )


@mcp.tool(
    name="verify_rule_components",
    description="Verify the event, condition and action components attached to an Adobe Launch rule."
)
def verify_rule_components_tool(
    property_name: str,
    rule_name: str
):
    return verify_rule_components(
        property_name,
        rule_name
    )


@mcp.tool(
    name="suggest_rule_options",
    description="Before creating a rule, call this to get the choices for the user: the default rule name, and dropdown-style lists of available events, conditions and actions. Present them to the user and let them choose; do not guess the event, condition or action."
)
def suggest_rule_options_tool(
    property_name: str,
    event_extension: str = "Core",
    condition_extension: str = "Core",
    action_extension: str = "Adobe Experience Platform Web SDK"
):
    return suggest_rule_options(
        property_name,
        event_extension,
        condition_extension,
        action_extension
    )


@mcp.tool(
    name="guided_create_rule",
    description="Create an Adobe Launch rule interactively: the user picks the event, condition and action from dropdown lists. Rule and event names default automatically."
)
async def guided_create_rule_tool(
    ctx: Context,
    property_name: str,
    rule_name: str | None = None,
    action_settings: dict | None = None
):
    return await guided_create_rule(
        ctx,
        property_name,
        rule_name,
        action_settings
    )


@mcp.tool(
    name="datalayer_push_options",
    description="List every way to listen to adobeDataLayer.push in Adobe Launch (Data Pushed event): method (allData, allEvents, specificEvent) x scope (all, future, past)."
)
def datalayer_push_options_tool():
    return datalayer_push_options()


@mcp.tool(
    name="add_datalayer_push_event",
    description="Add the Adobe Client Data Layer 'Data Pushed' event (adobeDataLayer.push listener) to a rule. Any omitted rule, method, scope or event key is asked from the user with a dropdown/prompt before anything is created."
)
async def add_datalayer_push_event_tool(
    ctx: Context,
    property_name: str,
    rule_name: str | None = None,
    method: str | None = None,
    scope: str | None = None,
    event_key: str | None = None
):
    return await add_datalayer_push_event_with_suggestions(
        ctx, property_name, rule_name, method, scope, event_key
    )


@mcp.tool(
    name="launch_libraries",
    description="List the libraries of an Adobe Launch property."
)
def launch_libraries(property_name: str):
    return get_libraries(property_name)


@mcp.tool(
    name="create_launch_library",
    description="Create a new Adobe Launch library. Shows the user a suggestion list of library names (or a custom name) and creates the library only after they choose. Skips the list only if library_name is given."
)
async def create_launch_library(ctx: Context, property_name: str, library_name: str | None = None):
    return await create_library_with_suggestions(ctx, property_name, library_name)


@mcp.tool(
    name="add_rule_to_library",
    description="Add a rule to an Adobe Launch library. Any omitted library or rule is chosen by the user from a dropdown first."
)
async def add_rule_to_library_tool(
    ctx: Context,
    property_name: str,
    library_name: str | None = None,
    rule_name: str | None = None
):
    return await add_rule_to_library_with_suggestions(ctx, property_name, library_name, rule_name)


@mcp.tool(
    name="build_launch_library",
    description="Build an Adobe Launch library (adds the extensions its rules need, then builds). The library must already have a development environment assigned."
)
def build_launch_library(property_name: str, library_name: str):
    return build_library(property_name, library_name)


if __name__ == "__main__":
    mcp.run()