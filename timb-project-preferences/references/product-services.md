# Product service preferences

- Daytona for sandboxing dangerous or untrusted code execution.
- PostHog for product analytics and feature flags.
- A typed product event map: name, owner, trigger, payload shape, PII policy, retention. Track meaningful lifecycle events, not every click.
- Feature flags: typed, documented, owned keys with planned cleanup; never permanent config.
- Novu for product notification workflows.
- Postmark when two-way support, inbound handling, or high-deliverability product email matters; Resend for simpler outbound-only email.
- Polar for payments and billing, with BillingSDK for billing UI and customer-facing flows.
- Document provider choices in `CONTRIBUTING.md`, deployment docs, and env examples.
- Secrets live only in env/secret stores; non-secret provider, model, and product config lives in versioned code.
