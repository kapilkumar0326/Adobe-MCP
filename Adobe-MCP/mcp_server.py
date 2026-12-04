from fastmcp import FastMCP

from mcp_tools import (
    get_report_suites,
    generate_sdr,
    get_web_properties,
    get_web_property,
    get_data_elements,
    get_data_element,
    get_rules,
    get_rule,
    create_rule,
    add_rule_event,
    get_extensions,
    get_events,
    get_event_categories,
    get_events_by_category,
    generate_data_elements,
    query_data_elements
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
   event_name: str
):
   return add_rule_event(
       property_name,
       rule_name,
       extension_name,
       category_name,
       event_name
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


if __name__ == "__main__":
    mcp.run()