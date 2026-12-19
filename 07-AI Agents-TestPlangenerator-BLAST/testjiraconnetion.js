const axios = require('axios');

const email = process.env.JIRA_EMAIL;
const apiToken = process.env.JIRA_API_TOKEN;
const domain = (process.env.JIRA_DOMAIN || "").replace(/^https?:\/\//, "").replace(/\/$/, "");

if (!email || !apiToken || !domain) {
  throw new Error("Set JIRA_EMAIL, JIRA_API_TOKEN, and JIRA_DOMAIN before running this script.");
}

(async () => {
  try {
    const response = await axios.get(
      `https://${domain}/rest/api/3/myself`,
      {
        headers: {
          "Accept": "application/json"
        },
        auth: {
          username: email,
          password: apiToken
        }
      }
    );

    console.log("✅ Success! Jira responded with:");
    console.log(response.data);
  } catch (error) {
    if (error.response) {
      console.error("❌ Jira returned an error:");
      console.error("Status:", error.response.status);
      console.error("Data:", error.response.data);
    } else {
      console.error("❌ Request failed:", error.message);
    }
  }
})();
