package com.automation.tests;

import com.automation.pages.LoginPage;
import org.testng.Assert;
import org.testng.annotations.Test;

public class InvalidLoginTest extends BaseTest {

    @Test
    public void validateInvalidLogin() {
        String userName = "User123";
        String password = "Password123";

        try {
            LoginPage loginPage = new LoginPage(driver);
            loginPage.open();
            loginPage.doLogin(userName + "invalid", password + "invalid");
            String state = loginPage.getLoginState();
            Assert.assertTrue("error".equals(state) || "pending".equals(state), "Expected invalid login flow to trigger an error state");
        } catch (Exception e) {
            Assert.fail("Invalid login test failed: " + e.getMessage());
        }
    }
}
