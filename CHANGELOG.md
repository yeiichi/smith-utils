# CHANGELOG


## v3.0.0 (2026-12-13)

### Features

- Add UUIDv4 account IDs and versioned HMAC-SHA256 fingerprints for duplicate lookups.
  ([`68ef899`](https://github.com/yeiichi/smith-utils/commit/68ef8992ba3d209a37bc8336351652219aa04472))

### Breaking Changes

- Remove `generate_person_id()` and `PersonID`. Use `create_user_identity()` for account IDs and
  `compute_person_fingerprint()` for duplicate lookups.
  [Migration guide](https://smith-utils.readthedocs.io/en/latest/api/person_id.html#migrating-legacy-person-ids)


## v2.3.0 (2026-12-12)

### Features

- Add Japanese prefecture extractor
  ([`7798fc4`](https://github.com/yeiichi/smith-utils/commit/7798fc45c13de38ed3ae2a8e38689b9ede5b2b27))


## v2.2.0 (2026-12-12)

### Bug Fixes

- Treat singleton Japanese names as family names
  ([`3cc9f7c`](https://github.com/yeiichi/smith-utils/commit/3cc9f7cff56df2d199cb97d9adf1cf108fba978d))

### Features

- Add person ID generator
  ([`a538c65`](https://github.com/yeiichi/smith-utils/commit/a538c655a65f3a0d905e1de8d679d0aa6e766464))


## v2.1.0 (2026-11-29)

### Features

- Add Japanese personal name parser
  ([`8b67bde`](https://github.com/yeiichi/smith-utils/commit/8b67bded5504ad688ea1bcb3124ae9a0d2916038))


## v2.0.0 (2026-11-28)

### Chores

- Release 2.0.0
  ([`a47ee6b`](https://github.com/yeiichi/smith-utils/commit/a47ee6b0e10c59d6a589a9ba6e2a17ec386c7c0e))

### Features

- **com-name-cleaner**: Default split names to full-width stems
  ([`5f11942`](https://github.com/yeiichi/smith-utils/commit/5f1194297c58986a53eb5e2e271e9ccb2c2b8e35))


## v1.0.0 (2026-11-28)

### Chores

- Release 1.0.0
  ([`8632ae2`](https://github.com/yeiichi/smith-utils/commit/8632ae2223ae91519bbc7b70cfb89f051d5885da))

### Features

- Add MJSU kanji variant normalization
  ([`1b82aa7`](https://github.com/yeiichi/smith-utils/commit/1b82aa7c1eed61ef16969ef477ecdecea2ed8d41))

Expose a standard-library Python API and the smith normalize-kanji-variants command. Preserve
  unmapped text and apply exact variation-sequence mappings from the bundled MJSU 1.2.0 data.

Include source attribution, a reproducible data generator, Sphinx usage documentation, and tests for
  idempotence and CLI input modes.

- **com-name-cleaner**: Expand legal-form support and default to full-width output
  ([`2c81b55`](https://github.com/yeiichi/smith-utils/commit/2c81b55040a80270e717f2168b99bb555c4d9797))

Expand the parser to recognize 78 legal forms and flag shared abbreviations such as (特) as
  ambiguous.

Add a Sphinx Quick Start for Python, CLI, and CSV workflows, and use fictional organization names in
  examples and test fixtures.

BREAKING CHANGE: normalize_name() now returns full-width ASCII equivalents by default while
  preserving letter case. Pass full_width=False to retain the previous output.

### Breaking Changes

- **com-name-cleaner**: Normalize_name() now returns full-width ASCII equivalents by default while
  preserving letter case. Pass full_width=False to retain the previous output.


## v0.6.0 (2026-11-22)

### Chores

- Release 0.6.0
  ([`6313ae1`](https://github.com/yeiichi/smith-utils/commit/6313ae147437d4224841e44adeb3d591c43d6ebe))

### Features

- Add Japanese organization name cleaner
  ([`0418557`](https://github.com/yeiichi/smith-utils/commit/04185574d525bb80430b231c27adbcd7658095cf))

Normalize Japanese organization names and extract legal forms from text and CSV. Expose the cleaner
  through smith and as a standalone command, with API documentation and test coverage.


## v0.5.0 (2026-07-31)

### Chores

- Release 0.5.0
  ([`3597deb`](https://github.com/yeiichi/smith-utils/commit/3597debe36e0e6fa3861828a7dd24aebc1de66a5))

### Features

- Add positive gaussian sampling
  ([`bc33b25`](https://github.com/yeiichi/smith-utils/commit/bc33b257ee3ff7c8e00c5ccb59ba86a0d241c703))


## v0.4.1 (2026-07-30)

### Build System

- Update lockfile for 0.4.0
  ([`6cf3413`](https://github.com/yeiichi/smith-utils/commit/6cf341336102592946900c934bde3a8f8ae8c1d2))

### Continuous Integration

- Add GitHub Actions release workflows
  ([`d69d637`](https://github.com/yeiichi/smith-utils/commit/d69d6377e83e0f8093d14b872a573dfa951ec7c8))

### Features

- Add smith cli utilities
  ([`9ef079c`](https://github.com/yeiichi/smith-utils/commit/9ef079c0e24bef00aabf07491b04736d136dbff1))


## v0.4.0 (2026-06-06)

### Build System

- Switch to Hatchling
  ([`e1521e2`](https://github.com/yeiichi/smith-utils/commit/e1521e2dae3f0e37d74bb05deb04fb3631cf1f23))

### Features

- Add file classification utilities
  ([`9fa0248`](https://github.com/yeiichi/smith-utils/commit/9fa0248a4aa28848cea8563069e7a28504ee9a20))


## v0.3.1 (2026-06-04)

### Features

- Add SHA-256 hash utilities
  ([`bec198c`](https://github.com/yeiichi/smith-utils/commit/bec198cd05872fb73cce2bdbfb2be1197aa139a4))


## v0.3.0 (2026-05-29)

### Features

- Expose text utilities at package root
  ([`93ee497`](https://github.com/yeiichi/smith-utils/commit/93ee4970a0e5f30b17fc5c235e07c11a9affd7c9))


## v0.2.1 (2026-05-28)

### Bug Fixes

- Trigger patch release for URL correction
  ([`07ae073`](https://github.com/yeiichi/smith-utils/commit/07ae073eb2edf1d029faf7b491f95098fe390309))

### Documentation

- Correct URLs for Documentation and Changelog in TOML
  ([`860d3a0`](https://github.com/yeiichi/smith-utils/commit/860d3a07e3539180279cc0e7f78012a0d18ec3e0))


## v0.2.0 (2026-05-28)

### Chores

- Update .gitignore
  ([`156ea65`](https://github.com/yeiichi/smith-utils/commit/156ea657e54a4115c39133226e10c72c5ec2ae07))

### Features

- **text**: Add unicode/newlines APIs and configure semantic-release
  ([`aed682e`](https://github.com/yeiichi/smith-utils/commit/aed682e0c7ecf1751ab0719d4560b3afbb6b1a1e))


## v0.1.0 (2026-04-13)

### Chores

- Add .gitignore
  ([`69711c1`](https://github.com/yeiichi/smith-utils/commit/69711c1dce56f9d65e5e114b0f22e3ccc44ea3ee))

- Add .readthedocs.yaml
  ([`e3ac30b`](https://github.com/yeiichi/smith-utils/commit/e3ac30bf87549470edc8f1bb7d86cc3f3ddf782c))

### Documentation

- Update API documentation and export refinement utilities
  ([`bc3be3f`](https://github.com/yeiichi/smith-utils/commit/bc3be3fa1298a120bcc29bba36e8edda771028f7))

- Update API documentation for datetime, numeric, and text modules - Update quickstart guide in
  documentation - Update README.md with latest information - Expose `parse_numeric_value` and
  `parse_currency_value` in `smith_utils/__init__.py`

### Features

- Add Documentation/Changelog URLs to projects.urls (pyproject.toml)
  ([`4751df4`](https://github.com/yeiichi/smith-utils/commit/4751df419b6411c0587f0bcc9e300c0a62f36def))

- Initial commit of smith_utils package
  ([`f2d9ca8`](https://github.com/yeiichi/smith-utils/commit/f2d9ca81e5aac4341fbf3f2fa140ad7d4e5fbfd2))

- Add core utility modules: datetime, numeric, and text - Set up project structure with
  pyproject.toml and Makefiles - Add unit tests for all utility modules - Initialize Sphinx
  documentation setup - Add MIT License and initial README
