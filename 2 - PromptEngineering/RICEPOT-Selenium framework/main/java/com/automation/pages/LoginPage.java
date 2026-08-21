package com.automation.pages;

import org.openqa.selenium.By;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.FindBy;
import org.openqa.selenium.support.PageFactory;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.ui.WebDriverWait;

import java.time.Duration;

public class LoginPage {
    private final WebDriver driver;
    private final WebDriverWait wait;

    @FindBy(xpath = "//input[@id='username']")
    private WebElement username;

    @FindBy(xpath = "//input[@id='password']")
    private WebElement password;

    @FindBy(xpath = "//input[@id='Login']")
    private WebElement loginButton;

    public LoginPage(WebDriver driver) {
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(15));
        PageFactory.initElements(driver, this);
    }

    public void open() {
        driver.get("https://login.salesforce.com/?locale=in");
    }

    public void doLogin(String userName, String passWord) {
        try {
            wait.until(ExpectedConditions.visibilityOf(username));
            wait.until(ExpectedConditions.visibilityOf(password));
            wait.until(ExpectedConditions.elementToBeClickable(loginButton));
            username.clear();
            username.sendKeys(userName);
            password.clear();
            password.sendKeys(passWord);
            loginButton.click();
        } catch (Exception e) {
            throw new RuntimeException("Login attempt failed for Salesforce page", e);
        }
    }

    public boolean isLoginSuccessful() {
        try {
            wait.until(driver1 -> !driver.getCurrentUrl().contains("login.salesforce.com")
                    || driver.findElements(By.xpath("//div[contains(@id,'error') or contains(@class,'error')]")).size() == 0);
            return !driver.getCurrentUrl().contains("login.salesforce.com")
                    && !driver.getPageSource().contains("Please check your username and password");
        } catch (Exception e) {
            return false;
        }
    }

    public boolean isErrorDisplayed() {
        try {
            return driver.findElements(By.xpath("//div[contains(@id,'error') or contains(@class,'error')]")).size() > 0
                    || driver.getPageSource().contains("Please check your username and password");
        } catch (Exception e) {
            return false;
        }
    }
}
