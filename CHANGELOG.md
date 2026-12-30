# Change log

vo-siav2 is versioned with [semver](https://semver.org/).
Dependencies are updated to the latest available version during each release, and aren't noted here.

Find changes for the upcoming release in the project's [changelog.d directory](https://github.com/lsst-sqre/vo-siav2/tree/main/changelog.d/).

<!-- scriv-insert-here -->

<a id='changelog-3.1.0'></a>
## 3.1.0 (2026-12-30)

### Other changes
- Migrate to Safir 16 and httpx2
- Upload docs to Docverse on published releases
- Authenticate the Docverse upload with GitHub OIDC
- Publish docs to Docverse and adopt documenteer 2.5.0b4
- Update dependencies

<a id='changelog-3.0.0'></a>
## 3.0.0 (2026-09-22)

### Backwards-incompatible changes

- Fully rely on service discovery for configuration. Obtain the URL for the ObsCore exporter configuration from service discovery. Serve any dataset that has both a Butler config and an ObsCore exporter config in service discovery and drop the explicit configuration of which collections to serve.

### New features

- Report uncaught exceptions to Slack if a Slack webhook is configured.

<a id='changelog-2.0.0'></a>
## 2.0.0 (2026-08-25)

### Backwards-incompatible changes

- Rework the SIA dataset configuration. Drop the `config.butlerDataCollections` parameter and replace it with `config.datasets`, which lists the enabled datasets, and `config.obscoreConfig`, which maps dataset names to ObsCore exporter configuration URLs. All other information is retrieved from service discovery or from the ObsCore configuration.
- Remove support for direct Butler. Only the remote client/server Butler is now supported.

### New features

- Get the DataLink links URL for a given Butler dataset from service discovery rather than requiring it be set in the SIA configuration.
- Get the Butler configuration URL for a given dataset from service discovery rather than requiring it be set in the SIA configuration. Refresh the Butler configuration if the available datasets change.
- Allow configuration of the format used for the IVOID in the service self-description, since this should vary by Phalanx environment.
- Publish multi-platform images that support both linux/amd64 and linux/arm64.

### Other changes

- SIA now uses [nox](https://nox.thea.codes/en/stable/index.html) as the build system for development and testing instead of tox.

<a id='changelog-1.3.1'></a>
## 1.3.1 (2026-04-16)

### Other changes

- Upgrade dependencies

<a id='changelog-1.3.0'></a>
## 1.3.0 (2026-02-10)

### Other changes

- Fix linting issues (Pathlib, logger & error handling)
- Update dependencies

<a id='changelog-1.2.1'></a>
## 1.2.1 (2025-12-04)

### Bug fixes

- Use updated Safir so that app metrics won't break the app in rare situations if the underlying Kafka infrastructure is down.

### Other changes

- Upgrade to documenteer 2.

<a id='changelog-1.2.0'></a>

## 1.2.0 (2025-09-30)

- Upgrade to Python 3.14
- Upgrade Dependencies

<a id='changelog-1.1.0'></a>

## 1.1.0 (2025-09-23)

- Include `query_url` and `query_string` in the data origin of results.

<a id='changelog-1.0.1'></a>

## 1.0.1 (2025-07-17)

### New features

- Show coosys/timesys in the self-description response

### Other changes

- Upgrade requirements & fix VOTable header for 1.5

<a id='changelog-1.0.0'></a>

## 1.0.0 (2025-06-26)

### Bug fixes

- Fix maxrec>0 but no params "bug"

### Other changes

- Add more detailed logging on SIA query execution
- Dont send UsageFault and ValueError queries to Sentry
- Change VOTable to return bytes

- Remove UsageFault and ValueError from errors reported to Sentry

<a id='changelog-0.6.4'></a>

## 0.6.4 (2025-06-24)

### Other changes

- Upgrade requirements and fix maxrec=0 output

<a id='changelog-0.6.3'></a>

## 0.6.3 (2025-06-23)

### Other changes

- Upgrade requirements

<a id='changelog-0.6.2'></a>

## 0.6.2 (2025-06-17)

### Other changes

- Upgrade requirements and fix lint/typing issues

<a id='changelog-0.6.1'></a>

##  0.6.1 (2025-06-13)

### New features

- Add support for dpsubtype parameters

### Other changes

- Upgrade requirements

<a id='changelog-0.6.0'></a>

##  0.6.0 (2025-06-05)

### New features

- Add support for dpsubtype parameters

### Other changes

- Upgrade requirements

<a id='changelog-0.5.0'></a>

## 0.5.0 (2025-05-29)

### Changed

- Upgraded dependencies (Includes dax_obscore band bugfix)
- Upgraded Python to 3.13.3

<a id='changelog-0.4.0'></a>

## 0.4.0 (2025-05-02)

### Changed

- Upgraded dependencies
- Upgraded Python to 3.13
- Fixed test to match upgraded dependecies

<a id='changelog-0.3.0'></a>

## 0.3.0 (2025-03-21)

### Changed

- Make query route and handler asynchronous, to allow publishing events in Sentry which is async


<a id='changelog-0.2.1'></a>

## 0.2.1 (2025-03-20)

### New features

- Record username for Sentry events

<a id='changelog-0.2.0'></a>
## 0.2.0  (2025-03-19)

### Changed

- Enable Sentry metrics (events)

<a id='changelog-0.1.7'></a>
## 0.1.7  (2025-03-18)

### Changed

- Capture sia query in sentry tracing
- Update Python and pre-commit dependencies


<a id='changelog-0.1.6'></a>
## 0.1.6  (2025-01-31)

### New features

- Now reads bands information from obscore config
- Fix some of the self-descirption documentation (calibs and remove specify statements)
- Enable Sentry telemetry

<a id='changelog-0.1.5'></a>
## 0.1.5  (2024-12-21)

### Bug fixes

- Update dependencies

<a id='changelog-0.1.4'></a>
## 0.1.4  (2024-12-12)

### Bug fixes

- Fixed missing attribute (type) in VOTable Error resource element

<a id='changelog-0.1.3'></a>
## 0.1.3  (2024-10-29)

### Other changes

- Remove default_instrument from ButlerDataCollection, no longer needed

<a id='changelog-0.1.2'></a>
## 0.1.2  (2024-10-28)

### New features

- Added documentation for the SIA application (/docs)

<a id='changelog-0.1.1'></a>
## 0.1.1  (2024-10-22)

### Other changes

- Change query to be synchronous (Needs to be because dax_obscore siav2_query is sync)
- Update requirements

<a id='changelog-0.1.0'></a>
## 0.1.0 (2024-10-21)

### New features

- Initial release
