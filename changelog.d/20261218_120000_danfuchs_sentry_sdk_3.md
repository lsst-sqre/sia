### Bug fixes

- Include the SIA version as the release in Sentry events.

### Other changes

- Update to version 3 of the Sentry SDK and use `safir.sentry.initialize_sentry` to configure it. Cookies, request bodies, user information from requests, and the values of local variables in stack traces are no longer sent to Sentry.
