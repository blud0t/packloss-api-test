from behave import given, when, then
from playwright.sync_api import expect, Error
import allure
import json

# Test 1 - Successful retrieval from NASA API

@given('the test environment is configured for standard API testing')
def step_impl(context):
    context.page = context.browser_context.new_page()

@when('a standard request is made to the NASA API')
def step_impl(context):
    # Using goto to trigger the test as request.get is too fast to visualise
    context.response = context.page.goto("https://api.nasa.gov/neo/rest/v1/feed?api_key=DEMO_KEY")

@then('the system should receive a 200 OK response status')
def step_impl(context):
    assert context.response.status == 200, f"Expected status 200, but got {context.response.status}"

@then('the response must contain valid asteroid tracking data')
def step_impl(context):
    response_json = context.response.json()
    
    # Validating the structure of the real NASA payload
    assert "near_earth_objects" in response_json, "Asteroid data array missing from payload"
    
    # Extracting the first date key from near_earth_objects
    dates = list(response_json["near_earth_objects"].keys())
    assert len(dates) > 0, "No dates found in asteroid data"
    first_date = dates[0]
    
    # Only grabbing first data to keep the report concise
    first_asteroid = response_json["near_earth_objects"][first_date][0]
    
    # Format the extracted JSON
    formatted_asteroid_json = json.dumps(first_asteroid, indent=4)
    
    # Readable JSON attached to allure reports
    allure.attach(
        formatted_asteroid_json, 
        name=f"Sample Asteroid Data (Date: {first_date})", 
        attachment_type=allure.attachment_type.JSON
    )

# Tests 2 & 3 - 503 Error and packet loss

@given('the test environment is configured for network failure simulation')
def step_impl(context):
    # Opening a fresh browser page to enable network routing interception
    context.page = context.browser_context.new_page()

@when('the outgoing NASA API request is intercepted and forced to return a 503 HTTP error')
def step_impl(context):
    def handle_route(route):
        # Mocking a standard 503 server error payload
        route.fulfill(
            status=503, 
            content_type="application/json", 
            body='{"error": "Service Unavailable", "details": "Simulated 503 error for test coverage"}'
        )
        
    context.page.route("**/neo/rest/v1/feed**", handle_route)
    context.response = context.page.goto("https://api.nasa.gov/neo/rest/v1/feed?api_key=DEMO_KEY")

@then('the system should receive a strict 503 response status')
def step_impl(context):
    assert context.response.status == 503, f"Expected status 503, but got {context.response.status}"
    
    allure.attach(
        context.response.text(), 
        name="Mocked 503 Payload", 
        attachment_type=allure.attachment_type.JSON
    )

@then('the simulated outage must be logged without causing a framework crash')
def step_impl(context):
    response_json = context.response.json()
    # Verifying mocked payload was parsed correctly by the framework
    assert "Simulated 503 error" in response_json["details"]


@when('the outgoing NASA API connection is abruptly severed')
def step_impl(context):
    def handle_dropped_route(route):
        # Aborting the request to simulate a hard network cut-off or DNS failure
        route.abort(error_code="failed") 
        
    context.page.route("**/neo/rest/v1/feed**", handle_dropped_route)

@then('the framework must catch and handle the connection refusal exception')
def step_impl(context):
    try:
        context.page.goto("https://api.nasa.gov/neo/rest/v1/feed?api_key=DEMO_KEY")
        assert False, "Test failed: Expected network connection to abort, but it succeeded."
    except Error as e:
        allure.attach(
            str(e), 
            name="Network Exception Trace", 
            attachment_type=allure.attachment_type.TEXT
        )
        assert "ERR_FAILED" in str(e) or "net::" in str(e) or "Target page, context or browser has been closed" not in str(e)
