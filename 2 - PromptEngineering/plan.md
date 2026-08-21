# Plan: Salesforce Login Automation Framework

## Objective
Build a Selenium Java + Maven + TestNG automation suite for Salesforce login testing using a Page Object Model and XPath-only locators.

## Scope
- Valid login scenario
- Invalid login scenario
- Browser setup and teardown utility
- Login page object model
- Explicit waits using WebDriverWait
- Exception handling in page and test layers
- No CSS selectors, IDs, names, or Thread.sleep

## Proposed structure
- pom.xml
- src/main/java/com/automation/pages/LoginPage.java
- src/test/java/com/automation/tests/BaseTest.java
- src/test/java/com/automation/tests/ValidLoginTest.java
- src/test/java/com/automation/tests/InvalidLoginTest.java

## Implementation steps
1. Create the Maven project and add Selenium, TestNG, and browser driver dependencies.
2. Configure a base test class to initialize the browser, manage waits, and close the session properly.
3. Build the login page object with XPath-only locators for the username field, password field, login button, and validation elements.
4. Add reusable methods for entering credentials, clicking Login, and verifying login results.
5. Write the valid login test to confirm successful authentication.
6. Write the invalid login test to confirm failed authentication is handled correctly.
7. Run the suite and validate all requirements from the prompt.

## Verification
1. Run the Maven test command from the project root.
2. Confirm both login tests pass.
3. Check the code for XPath-only locators.
4. Confirm there are no Thread.sleep calls or CSS selectors.
5. Ensure try/catch or explicit exception handling is implemented in page and test scripts.

## Constraints
- XPath-only locators are mandatory.
- WebDriverWait or implicit waits must be used instead of fixed sleeps.
- Keep the project modular, readable, and enterprise-ready.
- Match the prompt exactly: two test scripts, one page object, and a Maven setup.
