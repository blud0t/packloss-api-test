Feature: NASA API resiliency tests
  The data ingestion pipeline must properly handle external API outages
  and severe network degradation without crashing the core application.

  Scenario: Successful data retrieval from the NASA API
    Given the test environment is configured for standard API testing
    When a standard request is made to the NASA API
    Then the system should receive a 200 OK response status
    And the response must contain valid asteroid tracking data

  Scenario: Proper handling of a 503 Service Unavailable response
    Given the test environment is configured for network failure simulation
    When the outgoing NASA API request is intercepted and forced to return a 503 HTTP error
    Then the system should receive a strict 503 response status
    And the simulated outage must be logged without causing a framework crash

  Scenario: System stability during a complete network packet drop
    Given the test environment is configured for network failure simulation
    When the outgoing NASA API connection is abruptly severed
    Then the framework must catch and handle the connection refusal exception