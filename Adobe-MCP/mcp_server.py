from fastmcp import FastMCP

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
   description="Create a new Adobe Launch rule. If no rule name is provided, a default sequential name is generated."
)
def create_launch_rule(
   property_name: str,
   name: str | None = None
):
   return create_rule(
       property_name,
       name
   )


@mcp.tool(
   name="add_rule_event",
   description="Add an event to an existing Adobe Launch rule using the selected extension, category, and event."
)
def add_rule_event_tool(
   property_name: str,
   rule_name: str,
   extension_name: str,
   category_name: str,
   event_name: str,
   settings: dict | None = None
):
   return add_rule_event(
       property_name,
       rule_name,
       extension_name,
       category_name,
       event_name,
       settings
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
    description="Add a condition component to an existing Adobe Launch rule."
)
def add_rule_condition_tool(
    property_name: str,
    rule_name: str,
    extension_name: str,
    condition_name: str,
    settings: dict = {},
    negate: bool = False
):
    return add_rule_condition(
        property_name,
        rule_name,
        extension_name,
        condition_name,
        settings,
        negate
    )


@mcp.tool(
    name="add_rule_action",
    description="Add an action component, such as Adobe Web SDK Send Event, to an existing Adobe Launch rule."
)
def add_rule_action_tool(
    property_name: str,
    rule_name: str,
    extension_name: str,
    action_name: str,
    settings: dict
):
    return add_rule_action(
        property_name,
        rule_name,
        extension_name,
        action_name,
        settings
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


if __name__ == "__main__":
    mcp.run()