# Plan: Salesforce Login Automation Framework

## Objective
Build a robust Selenium Java + Maven + TestNG framework for Salesforce login validation using Page Object Model and XPath-only locators.

## Scope
- Valid login test
- Invalid login test
- Base browser setup and teardown
- Page object with reusable actions
- WebDriverWait-based waits
- Structured exception handling
- Use only XPath selectors

## Structure
- pom.xml
- src/main/java/com/automation/pages/LoginPage.java
- src/test/java/com/automation/tests/BaseTest.java
- src/test/java/com/automation/tests/ValidLoginTest.java
- src/test/java/com/automation/tests/InvalidLoginTest.java

## Implementation notes
1. Create Maven project with Selenium and TestNG dependencies.
2. Add browser setup in a base test class.
3. Model the Salesforce login page as a Page Object.
4. Store credentials via environment variables or system properties.
5. Validate login success and failure states using XPath-only locators.
6. Keep the framework ready for real execution with valid Salesforce credentials.
