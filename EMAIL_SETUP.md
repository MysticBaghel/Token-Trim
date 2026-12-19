# Report links and email

## Gmail OAuth

Keep the existing root .env. Set GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN and GMAIL_SENDER on the backend. Use the account that granted gmail.send access. A nonempty Gmail setting selects Gmail and requires all four fields. Leave all four empty to use Resend.

Restart FastAPI after changes. Run `python -m scripts.check_email` from backend/ for an offline configuration check. Restart Next.js, calculate a report, choose Email report, enter a recipient and click Send report. Check the inbox. Acceptance means the provider accepted the message. A timeout can leave delivery uncertain, so check before retrying to avoid duplicates. If authorization expires, repeat OAuth consent and update the refresh token.

Gmail sends the cost summary in plain text and HTML even without PUBLIC_SITE_URL. Set a reachable HTTPS frontend URL to include a link. Local links copied from the browser still require the local servers.

## Local development

Copy the root .env.example to .env if you do not have one. Keep existing credentials in .env. Restart FastAPI after a change. The calculator, local links, report previews and PDF printing work without a mail account. Run both servers as described in README.md. Replace the sample inputs and press **Compare models**, then **Create & copy link**. The advanced page uses the same controls after calculation.

Without a configured mail service, **Email report** offers to open your own email app with the link. You must finish sending there. A localhost URL only works on the computer running TokenTrim. Use Print / Save PDF to share a file before deployment. Clipboard access may be blocked by browser settings. In that case select the URL and copy it manually.

## Public links

1. Deploy the FastAPI and Next.js services. Set DATABASE_URL on the backend to a persistent PostgreSQL database. Local SQLite on an ephemeral server can lose every link on redeploy.
2. Set PUBLIC_SITE_URL on both services to the public HTTPS frontend origin with no path. Set ALLOWED_ORIGINS on the backend to that same origin. Separate multiple origins with commas and no spaces. Set NEXT_PUBLIC_API_URL on the frontend to the HTTPS backend origin before building. The Next.js server must also be able to reach this API.
3. Create a link and open it in a private window. Check the chosen model and totals. Append /image to the URL to check the social card. Anyone who knows a report URL can read its saved usage and prices. No account or expiry is enforced. Never publish confidential workloads.

## Transactional delivery with Resend

Verify a sending domain in the [Resend dashboard](https://resend.com/domains). Add the DNS records shown for that domain. Create a sending-only key restricted to the verified domain. Configure these variables on FastAPI only, except for PUBLIC_SITE_URL which both services need. Replace all example values.

```dotenv
PUBLIC_SITE_URL=https://app.example.com
REPORT_FROM="TokenTrim <reports@example.com>"
RESEND_API_KEY=replace_with_your_own_key
```

From backend/ run `python -m scripts.check_email`. This is an offline check for missing or malformed settings. It cannot verify DNS, credentials, delivery or reachability. Never add a secret to NEXT_PUBLIC variables, .env.example or a commit. The root .env is read by FastAPI. For Next.js use the hosting settings or frontend/.env.local with only the frontend settings.

After restarting, check /api/v2/sharing for email_available. Create a test report, choose Email report, enter an address you control and click Send report. Verify acceptance and delivery separately in Resend. Check the inbox and open the link from another device. A rejection or timeout leaves the link usable. Check the sender domain, sending permissions and provider logs before retrying. Use the same address to retry. Reload and create another report to change the recipient after a send attempt.

## Privacy and limits

Only the report creator receives the separate private delivery token. The browser keeps it in memory. The public report ID alone cannot authorize automated delivery. A shared link exposes workload type, model, prices, request and token counts, quality setting and recommendation. The email address, optional organization, role, spend range and interest in alerts are saved separately. Alert interest does not schedule email. Define retention and deletion procedures before launch.

Save and follow-up email requests each have independent limits of five per client IP per UTC hour and 500 globally per UTC day. Legacy combined save-and-send calls use the save budget. Configure trusted proxy forwarding. Resend uses a stable per-report and recipient idempotency key to limit duplicate sends on retries. See [idempotency](https://resend.com/docs/dashboard/emails/idempotency-keys) and [email API](https://resend.com/docs/api-reference/emails/send-email).

[Sample email](docs/email-preview.png) · [Email form](docs/email-form.png) · [Shared report](docs/report.png)
