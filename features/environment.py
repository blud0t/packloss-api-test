from playwright.sync_api import sync_playwright

def before_all(context):
    """
    Starting Playwright and launches a headless browser.
    Using full browser instead of an APIRequestContext to use 
    the network routing engine for failure simulation.
    """
    context.playwright = sync_playwright().start()
    context.browser = context.playwright.chromium.launch(        
        headless=True
        # Used headless=False and slow_mo=9000 for local tests
    )

def before_scenario(context, scenario):
    """
    Creating a fresh, isolated browser context for every single test scenario.
    This makes sure that cookies, cache, and our chaos network routes do not bleed 
    from one test into the next.
    """
    context.browser_context = context.browser.new_context(
        base_url="https://api.nasa.gov"
    )

def after_scenario(context, scenario):
    """Shutting down the isolated context after the test finishes."""
    context.browser_context.close()

def after_all(context):
    """Closing the browser and Playwright engine."""
    context.browser.close()
    context.playwright.stop()