package com.automation.tests;

import com.automation.pages.LoginPage;
import org.testng.Assert;
import org.testng.annotations.Test;

public class InvalidLoginTest extends BaseTest {

    @Test
    public void validateInvalidLogin() {
        try {
            LoginPage loginPage = new LoginPage(driver);
            loginPage.open(getUrl());
            loginPage.doLogin(getUsername() + "invalid", getPassword() + "invalid");
            String state = loginPage.getLoginState();
            Assert.assertTrue("error".equals(state) || "pending".equals(state), "Expected invalid login flow to trigger an error state");
        } catch (Exception e) {
            Assert.fail("Invalid login test failed: " + e.getMessage());
        }
    }
}
