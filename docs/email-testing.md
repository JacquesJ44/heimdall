# Email delivery

`MAIL_DELIVERY_MODE` explicitly selects how Heimdall handles email:

- `disabled` (default): no email is delivered. Bulk email reports an error.
- `inbox`: messages go to a local Mailpit inbox. SMTP is fixed to
  `127.0.0.1:1025`, real SMTP credentials are not used, and recipients are
  replaced with `inbox@example.invalid`. Original recipients are included in
  `X-Heimdall-Original-*` headers in the local inbox for testing.
- `live`: real email delivery is enabled using the existing `MAIL_*` SMTP
  settings. Set this explicitly only on the production server.

An unrecognized mode stops the application at startup. Changing the mode
requires restarting the backend. Environment variables override the root
`.env` file.

## Local test inbox

1. Install the official Windows Mailpit executable at
   `%LOCALAPPDATA%\Heimdall\tools\mailpit\mailpit.exe`. Downloads are available
   from [Mailpit's releases](https://github.com/axllent/mailpit/releases).
2. Set `MAIL_DELIVERY_MODE=inbox` in the local, untracked `.env`. For a local
   Vite frontend on its default port, set `APP_URL=http://localhost:5173` so
   captured password-reset links open the local app.
3. From the repository root, start Mailpit in a separate PowerShell terminal:

   ```powershell
   .\scripts\start-mailpit.ps1
   ```

4. Open `http://127.0.0.1:8025`, then start or restart the backend.

Keep the Mailpit terminal open while testing. The script binds SMTP and the web
UI to loopback, restricts SMTP recipients to the test address, and discards
inherited Mailpit configuration so forwarding or relaying is not enabled.
If Mailpit isn't running, attempted sends fail rather than falling back to the
production SMTP server. Captured bulk messages are not saved as sent history.

The inbox can contain sensitive information, including password-reset links and
original recipient addresses. It is local to the computer, not authenticated,
and uses Mailpit's temporary storage by default. Don't expose it to a network
or use real client data for testing. Review links before opening them: the
application's `APP_URL` setting controls where reset links point.

## Production

Production will not send email until `MAIL_DELIVERY_MODE=live` is set in its
environment and the backend is restarted. Keep SMTP credentials and production
configuration out of Git. Live mode requires a nonempty `MAIL_SERVER` and a
valid `MAIL_PORT`; confirm all SMTP settings before testing delivery. Deploy
only after confirming the production SMTP settings and testing the intended
delivery workflow.
