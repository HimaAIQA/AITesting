# KAN-3 Test Plan

## Summary
Issue: KAN-3  
Description: VWOTestplan  
Title: User login with valid credentials

## Objective
Verify that a registered user can log in successfully using valid credentials and that the system presents appropriate validation and error feedback for invalid or incomplete input.

## Scope
### In scope
- Login page rendering
- Required field validation
- Successful login flow
- Rejected login with invalid credentials
- Post-login redirection to the dashboard

### Out of scope
- Password reset flow
- Multi-factor authentication
- External identity provider integrations

## Preconditions
- User account exists with a valid email and password
- Application is running in the target environment
- Database or authentication service is available
- Browser is configured for the test environment

## Test Data / Environment
- Valid user: user@example.com / validPassword123
- Invalid password scenario
- Empty username and password scenario
- Dashboard page is available after successful authentication

## Test Cases
### TC-01: Successful login with valid credentials
Steps:
1. Open the login page.
2. Enter a valid email address.
3. Enter the correct password.
4. Click the Login button.

Expected result:
The user is authenticated successfully and redirected to the dashboard without an error message.

Priority: High

### TC-02: Empty email and password fields
Steps:
1. Open the login page.
2. Leave both email and password empty.
3. Click Login.

Expected result:
Validation errors are shown for both required fields and login is not attempted.

Priority: High

### TC-03: Invalid password scenario
Steps:
1. Open the login page.
2. Enter a valid email address.
3. Enter an incorrect password.
4. Click Login.

Expected result:
A clear authentication error is displayed and the user remains on the login page.

Priority: High

### TC-04: Invalid email format
Steps:
1. Open the login page.
2. Enter an invalid email format such as abc123.
3. Enter a password.
4. Click Login.

Expected result:
The form shows a validation message for the email field and prevents login submission.

Priority: Medium

### TC-05: Successful login retains user session state
Steps:
1. Log in successfully with valid credentials.
2. Confirm the dashboard loads.
3. Refresh the page or navigate to a protected route.

Expected result:
The authenticated session remains valid and the user is not redirected back to the login page unexpectedly.

Priority: Medium

## Risks / Gaps
- The exact UI text for validation messages should be confirmed from the product requirements.
- No password reset or MFA flow has been described for this ticket, so those are intentionally out of scope.
- Actual environment URLs and user credentials should be validated before execution.

## Summary
KAN-3 covers the core login scenario and should be considered ready for smoke validation once valid credentials and environment access are confirmed.
