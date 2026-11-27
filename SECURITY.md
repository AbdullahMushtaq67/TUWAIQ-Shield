# Security Policy

**Built by Abdullah Muhammad Mushtaq**

## Project security scope

TUWAIQ Shield v2.0 is a local educational experiment, not a production service. It has no user accounts, authentication, or deployment hardening. The server is intended to bind to `127.0.0.1` and should not be exposed to a public or shared network.

The project intentionally simulates training-label corruption against local synthetic data or a user-imported SMS corpus. It is not designed to attack live services or third-party systems.

## Reporting a vulnerability

Please do not publish secrets, private messages, raw SMS data, or sensitive exploit details in a public issue.

If GitHub private vulnerability reporting is enabled for the repository, use the repository's **Security → Report a vulnerability** flow. Otherwise, contact the repository owner through their GitHub profile and request a private channel before sharing technical details. Include:

- The affected version, file, and relevant configuration.
- A concise description of impact and prerequisites.
- Safe reproduction details using only a local test instance and synthetic data.
- Any suggested mitigation.

Do not access, modify, or test systems that you do not own or have explicit permission to assess. There is no guaranteed response time or service-level commitment.

## Handling data safely

- Keep the server on localhost; do not bind it to `0.0.0.0` or publish it behind an unauthenticated proxy.
- Do not use real private SMS messages for previews or experiments.
- Do not commit credentials, local databases, imported datasets, generated internal PDFs, or private academic submissions.
- Review `.gitignore` and inspect the staged diff before publishing.

## Supported versions

Security fixes, if any, are considered for the current `2.0.x` project line. This statement does not imply that the application is suitable for production deployment.
