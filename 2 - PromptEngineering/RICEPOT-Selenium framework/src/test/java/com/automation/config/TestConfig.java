package com.automation.config;

public final class TestConfig {
    private static final String DEFAULT_USERNAME = "User123";
    private static final String DEFAULT_PASSWORD = "Password123";
    private static final String DEFAULT_URL = "https://login.salesforce.com/?locale=in";

    private TestConfig() {
    }

    public static String getUsername() {
        return getValue("salesforce.username", DEFAULT_USERNAME);
    }

    public static String getPassword() {
        return getValue("salesforce.password", DEFAULT_PASSWORD);
    }

    public static String getUrl() {
        return getValue("salesforce.url", DEFAULT_URL);
    }

    private static String getValue(String propertyName, String defaultValue) {
        String value = System.getProperty(propertyName);
        if (value == null || value.isBlank()) {
            value = System.getenv(propertyName.toUpperCase().replace('.', '_'));
        }
        return (value == null || value.isBlank()) ? defaultValue : value;
    }
}
