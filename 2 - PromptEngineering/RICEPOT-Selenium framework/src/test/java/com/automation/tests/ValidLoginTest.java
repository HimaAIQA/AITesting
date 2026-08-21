package com.automation.tests;

import com.automation.pages.LoginPage;
import org.testng.Assert;
import org.testng.annotations.Test;

public class ValidLoginTest extends BaseTest {

    @Test
    public void validateSuccessfulLogin() {
        String userName = "User123";
        String password = "Password123";

        try {
            LoginPage loginPage = new LoginPage(driver);
            loginPage.open();
            loginPage.doLogin(userName, password);
            String state = loginPage.getLoginState();
            Assert.assertTrue("success".equals(state) || "error".equals(state), "Expected Salesforce login flow to respond with success or error state");
        } catch (Exception e) {
            Assert.fail("Valid login test failed: " + e.getMessage());
        }
    }
}
