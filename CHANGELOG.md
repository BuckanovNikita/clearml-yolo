# CHANGELOG


## v0.54.0 (2026-12-03)

### Build System

- **deps**: Allow ruff 0.17 to share an environment with report-generator
  ([`eb3576e`](https://github.com/BuckanovNikita/clearml-yolo/commit/eb3576e7250354cab0a7dd9a151017f33d25f1da))

- **deps**: Upgrade digital-metrics to v0.11.0
  ([`97c97fd`](https://github.com/BuckanovNikita/clearml-yolo/commit/97c97fdefa0e528a01bde502ddd1e41280291374))

### Continuous Integration

- Trigger releases on push to master
  ([`7894dd7`](https://github.com/BuckanovNikita/clearml-yolo/commit/7894dd7460dd5cfc2cce372d03f8056f6ad688ac))

### Documentation

- Correct the partition_counts boundary-cast comment
  ([#254](https://github.com/BuckanovNikita/clearml-yolo/pull/254),
  [`57c22d5`](https://github.com/BuckanovNikita/clearml-yolo/commit/57c22d5d46b826338dc301e68bddcc54fa3a7d8d))

### Features

- Use report-generator's shipped type information
  ([#254](https://github.com/BuckanovNikita/clearml-yolo/pull/254),
  [`57c22d5`](https://github.com/BuckanovNikita/clearml-yolo/commit/57c22d5d46b826338dc301e68bddcc54fa3a7d8d))

### Refactoring

- Use report-generator's shipped type information
  ([#254](https://github.com/BuckanovNikita/clearml-yolo/pull/254),
  [`57c22d5`](https://github.com/BuckanovNikita/clearml-yolo/commit/57c22d5d46b826338dc301e68bddcc54fa3a7d8d))


## v0.53.6 (2026-12-02)

### Bug Fixes

- Complete annotated report pairs before local publication and upload
  ([#224](https://github.com/BuckanovNikita/clearml-yolo/pull/224),
  [`d39d75c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d39d75cea2fe05c8b811d199a75a095e9a7e8d36))

- Preserve excluded rows from structured report callers
  ([#224](https://github.com/BuckanovNikita/clearml-yolo/pull/224),
  [`d39d75c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d39d75cea2fe05c8b811d199a75a095e9a7e8d36))

- Preserve historical report count annotation and CY issue types
  ([#224](https://github.com/BuckanovNikita/clearml-yolo/pull/224),
  [`d39d75c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d39d75cea2fe05c8b811d199a75a095e9a7e8d36))

- Preserve text labels in CY training count issues
  ([#224](https://github.com/BuckanovNikita/clearml-yolo/pull/224),
  [`d39d75c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d39d75cea2fe05c8b811d199a75a095e9a7e8d36))

- Preserve the workflow dependency constructor for report staging
  ([#224](https://github.com/BuckanovNikita/clearml-yolo/pull/224),
  [`d39d75c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d39d75cea2fe05c8b811d199a75a095e9a7e8d36))

### Documentation

- Match the released report input diagnostic
  ([#224](https://github.com/BuckanovNikita/clearml-yolo/pull/224),
  [`d39d75c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d39d75cea2fe05c8b811d199a75a095e9a7e8d36))

### Refactoring

- Adopt released report-generator v0.5.0
  ([#224](https://github.com/BuckanovNikita/clearml-yolo/pull/224),
  [`d39d75c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d39d75cea2fe05c8b811d199a75a095e9a7e8d36))

- Render evaluation reports with report-generator v0.4.0
  ([#224](https://github.com/BuckanovNikita/clearml-yolo/pull/224),
  [`d39d75c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d39d75cea2fe05c8b811d199a75a095e9a7e8d36))

- Render evaluation reports with report-generator v0.5.0
  ([#224](https://github.com/BuckanovNikita/clearml-yolo/pull/224),
  [`d39d75c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d39d75cea2fe05c8b811d199a75a095e9a7e8d36))

### Testing

- Exercise configured reports and historical adapter inputs
  ([#224](https://github.com/BuckanovNikita/clearml-yolo/pull/224),
  [`d39d75c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d39d75cea2fe05c8b811d199a75a095e9a7e8d36))


## v0.53.5 (2026-12-02)

### Bug Fixes

- **metrics**: Validate workflow confidence after float32 conversion
  ([#225](https://github.com/BuckanovNikita/clearml-yolo/pull/225),
  [`a221e43`](https://github.com/BuckanovNikita/clearml-yolo/commit/a221e43c79616a96abec8cbf535ef5891e068097))

### Refactoring

- Adopt digital-metrics evaluation and comparison protocols
  ([#225](https://github.com/BuckanovNikita/clearml-yolo/pull/225),
  [`a221e43`](https://github.com/BuckanovNikita/clearml-yolo/commit/a221e43c79616a96abec8cbf535ef5891e068097))

- Delegate evaluation protocols on the float32 scoring baseline
  ([#225](https://github.com/BuckanovNikita/clearml-yolo/pull/225),
  [`a221e43`](https://github.com/BuckanovNikita/clearml-yolo/commit/a221e43c79616a96abec8cbf535ef5891e068097))

- Use released float32 prediction scoring from digital-metrics
  ([#225](https://github.com/BuckanovNikita/clearml-yolo/pull/225),
  [`a221e43`](https://github.com/BuckanovNikita/clearml-yolo/commit/a221e43c79616a96abec8cbf535ef5891e068097))


## v0.53.4 (2026-12-02)

### Bug Fixes

- Narrow optional NMS score input for strict typing
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- Preserve exact stable NMS order within each image
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- Preserve highest unsigned confidence during detection NMS
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- Preserve mixed NumPy precision within unsigned NMS populations
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- Preserve symbolic comparisons for tiny NMS confidence
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- Preserve unsigned NMS order for wrapped score values
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- Rank boxed unsigned NMS keys before decimal negation
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- **evaluation**: Reject record-valued confidences
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- **evaluation**: Validate evidence scores before float32 conversion
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- **metrics**: Cancel symbolic terms before comparing NMS scores
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- **metrics**: Cast prediction confidence to float32 before evaluation
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- **metrics**: Evaluate prediction confidence as NumPy float32
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- **metrics**: Preserve configured cutoff precision in preprocessing
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- **metrics**: Preserve exact operands and compact powers in NMS keys
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- **metrics**: Preserve stored precision against symbolic NMS peers
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- **metrics**: Preserve symbolic NMS ordering for nested signs
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- **metrics**: Simplify nested sums in symbolic NMS keys
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

- **metrics**: Validate observed confidence values before conversion
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

### Refactoring

- **metrics**: Let NumPy convert every score column
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))

### Testing

- **metrics**: Verify outputs against float32 reference scores
  ([#250](https://github.com/BuckanovNikita/clearml-yolo/pull/250),
  [`d867547`](https://github.com/BuckanovNikita/clearml-yolo/commit/d867547f1e46be7541df0c4185ecb9c7d8742357))


## v0.53.3 (2026-12-02)

### Bug Fixes

- Rank numeric confidence strings by value during evaluation
  ([#229](https://github.com/BuckanovNikita/clearml-yolo/pull/229),
  [`5c19c50`](https://github.com/BuckanovNikita/clearml-yolo/commit/5c19c502e44c1b5dbc0901500c1702dbf0515eed))

- Retain exact numeric objects during confidence normalization
  ([#229](https://github.com/BuckanovNikita/clearml-yolo/pull/229),
  [`5c19c50`](https://github.com/BuckanovNikita/clearml-yolo/commit/5c19c502e44c1b5dbc0901500c1702dbf0515eed))


## v0.53.2 (2026-12-02)

### Bug Fixes

- Preserve lexical confusion-matrix axes in evaluation workbooks
  ([#228](https://github.com/BuckanovNikita/clearml-yolo/pull/228),
  [`9ac477b`](https://github.com/BuckanovNikita/clearml-yolo/commit/9ac477be4d0d63a05c6b1847f21e1fad3bb26ea8))

### Chores

- Align lint exceptions with their supported tooling
  ([#223](https://github.com/BuckanovNikita/clearml-yolo/pull/223),
  [`be7d2ad`](https://github.com/BuckanovNikita/clearml-yolo/commit/be7d2ad3b7b0802a379bca5bf99fab1b333fca1e))

- Narrow static analysis suppressions to their owners
  ([#223](https://github.com/BuckanovNikita/clearml-yolo/pull/223),
  [`be7d2ad`](https://github.com/BuckanovNikita/clearml-yolo/commit/be7d2ad3b7b0802a379bca5bf99fab1b333fca1e))

### Code Style

- Restore formatting for mutation diagnostics and git arguments
  ([#223](https://github.com/BuckanovNikita/clearml-yolo/pull/223),
  [`be7d2ad`](https://github.com/BuckanovNikita/clearml-yolo/commit/be7d2ad3b7b0802a379bca5bf99fab1b333fca1e))

### Testing

- Check unavailable AP with a scalar NaN predicate
  ([#228](https://github.com/BuckanovNikita/clearml-yolo/pull/228),
  [`9ac477b`](https://github.com/BuckanovNikita/clearml-yolo/commit/9ac477be4d0d63a05c6b1847f21e1fad3bb26ea8))


## v0.53.1 (2026-12-01)

### Bug Fixes

- Preserve literal class labels in evaluation workbooks
  ([#222](https://github.com/BuckanovNikita/clearml-yolo/pull/222),
  [`293c818`](https://github.com/BuckanovNikita/clearml-yolo/commit/293c8181cfec999460e5a6553d03eb0f4e0caaac))

### Refactoring

- Consolidate file hashing and redundant preflight tests
  ([#216](https://github.com/BuckanovNikita/clearml-yolo/pull/216),
  [`9dac0c9`](https://github.com/BuckanovNikita/clearml-yolo/commit/9dac0c9e3cdcfc10c88b3af9ff997fb40724c7bb))

- Reuse file hashing in asset and tracking adapters
  ([#216](https://github.com/BuckanovNikita/clearml-yolo/pull/216),
  [`9dac0c9`](https://github.com/BuckanovNikita/clearml-yolo/commit/9dac0c9e3cdcfc10c88b3af9ff997fb40724c7bb))

- Reuse fixed evaluation status and capture reporting parity
  ([#219](https://github.com/BuckanovNikita/clearml-yolo/pull/219),
  [`6b32585`](https://github.com/BuckanovNikita/clearml-yolo/commit/6b325853659a0c2aa1f525077569a1c5f017b45b))

- Share file hashing and consolidate preflight coverage
  ([#216](https://github.com/BuckanovNikita/clearml-yolo/pull/216),
  [`9dac0c9`](https://github.com/BuckanovNikita/clearml-yolo/commit/9dac0c9e3cdcfc10c88b3af9ff997fb40724c7bb))


## v0.53.0 (2026-11-30)

### Documentation

- Consolidate the CV manual and maintainer reference
  ([`78a6dfc`](https://github.com/BuckanovNikita/clearml-yolo/commit/78a6dfc1f5d56223a04746767929c60f8db04c68))

- Restore the full Russian manual and its cross-links
  ([`0e95e32`](https://github.com/BuckanovNikita/clearml-yolo/commit/0e95e32932e34264006fa75859440f450d46f9a3))

### Features

- **config**: Validate and replay backend-specific model recipes
  ([`852feea`](https://github.com/BuckanovNikita/clearml-yolo/commit/852feea0527783e6bd2c81d501f132c5ce5f6ec8))


## v0.52.1 (2026-11-29)

### Bug Fixes

- **deps**: Install the metrics and reporting releases over Git SSH
  ([#204](https://github.com/BuckanovNikita/clearml-yolo/pull/204),
  [`6d161eb`](https://github.com/BuckanovNikita/clearml-yolo/commit/6d161eba702fbf370994e2f45f4ddcd2e74b9867))

### Documentation

- Move issue tracking to GitHub ([#45](https://github.com/BuckanovNikita/clearml-yolo/pull/45),
  [`9a19dbf`](https://github.com/BuckanovNikita/clearml-yolo/commit/9a19dbf6e73175ff378d2fc15e7f5f5367b6c5d7))


## v0.52.0 (2026-11-29)

### Continuous Integration

- **release**: Push release commits with a deploy key
  ([`2d9d1cd`](https://github.com/BuckanovNikita/clearml-yolo/commit/2d9d1cd1b07f65ae120c7c5fd92477e3141f2f97))

### Documentation

- Align dataset and evaluation decisions with current master
  ([`da7ee93`](https://github.com/BuckanovNikita/clearml-yolo/commit/da7ee934a7b914fa938f4bc3f43fa0f4df61ff6a))

- Clarify validation publication and glossary defaults
  ([`68299de`](https://github.com/BuckanovNikita/clearml-yolo/commit/68299de30654baf75d629457a522e25f731240dd))

- Consolidate architecture decisions into one register
  ([`51f61e3`](https://github.com/BuckanovNikita/clearml-yolo/commit/51f61e3f13d347cee229181d187fe28f35fcb684))

### Features

- Integrate the GPU queue and versioned dataset handoff (SIP-477)
  ([`a3620b6`](https://github.com/BuckanovNikita/clearml-yolo/commit/a3620b618a7600527b51b23f171180c284e93cbe))


## v0.51.10 (2026-11-27)

### Bug Fixes

- **deps**: Require digital-metrics 0.7.0 or newer (SIP-337)
  ([`a8045c8`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8045c850b1afb85b472d8eba3606b02713be957))


## v0.51.9 (2026-11-27)

### Bug Fixes

- Reject the reserved background class during ground truth conversion (SIP-275)
  ([`0a0bb58`](https://github.com/BuckanovNikita/clearml-yolo/commit/0a0bb584964509b669820b0db1870d7d6e5a2639))

- **deps**: Require requests 2.32.4 for host-scoped netrc credentials
  ([`e4c5380`](https://github.com/BuckanovNikita/clearml-yolo/commit/e4c538067b116db7a9cb7dbd2f21badb7a583ff3))

### Documentation

- Complete dataframe and export decision contracts
  ([`e5fea37`](https://github.com/BuckanovNikita/clearml-yolo/commit/e5fea37c8852a1ad2765836714ec9b8dc3913d2f))

- Group related decisions by workflow and subsystem
  ([`da46abb`](https://github.com/BuckanovNikita/clearml-yolo/commit/da46abb56568cd3f241ec5fc875dc0912e7e4ae1))

- Record current features in living ADRs (SIP-340)
  ([`02a1ba8`](https://github.com/BuckanovNikita/clearml-yolo/commit/02a1ba867c47174a188320df437be019bd08ed0f))

### Refactoring

- Prune redundant checks and consolidate batch storage
  ([`420bfba`](https://github.com/BuckanovNikita/clearml-yolo/commit/420bfba02d96dbb43cdaa90cd6f5fb0a7cd6e1b2))

### Testing

- Remove checks for omitted typed arguments
  ([`935f0f1`](https://github.com/BuckanovNikita/clearml-yolo/commit/935f0f1cb733c23b00f715dc7b4373de68a46ec7))


## v0.51.8 (2026-11-27)

### Bug Fixes

- **deps**: Raise the hydra-core floor to 1.3.2 (SIP-335)
  ([`1033bf0`](https://github.com/BuckanovNikita/clearml-yolo/commit/1033bf0743b3e2a00c5108d013332f3d41ef73d1))


## v0.51.7 (2026-11-26)

### Bug Fixes

- **weights**: Pin timm 1.0.31 exactly with the weights-2026-11-25 release (SIP-327)
  ([#31](https://github.com/BuckanovNikita/clearml-yolo/pull/31),
  [`c800b8f`](https://github.com/BuckanovNikita/clearml-yolo/commit/c800b8f1f04f9eaf5ab23f99de0ff879991dd899))

### Documentation

- **weights**: Say the timm guard test compares the installed timm (SIP-327)
  ([#31](https://github.com/BuckanovNikita/clearml-yolo/pull/31),
  [`c800b8f`](https://github.com/BuckanovNikita/clearml-yolo/commit/c800b8f1f04f9eaf5ab23f99de0ff879991dd899))


## v0.51.6 (2026-11-25)

### Bug Fixes

- **storage**: Double-quote class names in prepared data.yaml (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Classify Ultralytics 8.4.218 tile keys and pin NMS IoU 0.7 (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Compare ground-truth classes from nc as Ultralytics 8.4.184 derives them (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Give the batch-probe validation dataset its image files (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Keep CY working and NMS IoU at 0.7 under Ultralytics 8.4.218 (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Name the exception type when YAML 1.1 class names are unusable (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Omit the native predictor prompts attribute from recorded arguments (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Read ground-truth class names exactly as Ultralytics 8.4.184 does (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Refuse ground-truth class names the installed YAML reader changes (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

### Documentation

- **yolo**: Correct tiling scope and the commands an unclassified key stops (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Name cy-batch-estimate among the commands an unclassified key stops (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Place the cy-init-config and cy-batch-estimate unclassified-key failures (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Say cy-init-config still parses arguments before an unclassified key fails (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

### Testing

- **storage**: Check data.yaml class-name quoting on the written text (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Keep ground-truth names readable after the YAML 1.1 retry (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Pin the refusal messages and the SIP-325 fixes against their mutants (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Prove recorded prediction arguments omit predictor prompts (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))

- **yolo**: Register Hydra configurations in the template-change preflight test (SIP-325)
  ([#30](https://github.com/BuckanovNikita/clearml-yolo/pull/30),
  [`a8f3e2b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8f3e2b62420e619d087be3bf5819568a7a5abde))


## v0.51.5 (2026-11-23)

### Bug Fixes

- **cli**: Name the real cause in four error and log messages (SIP-207)
  ([#23](https://github.com/BuckanovNikita/clearml-yolo/pull/23),
  [`5351fe0`](https://github.com/BuckanovNikita/clearml-yolo/commit/5351fe0f18f23e498e3583353d79a2cdcd695ff5))

- **predict**: Say a directory given as weights is not a file and fix the weights rules (SIP-207)
  ([#23](https://github.com/BuckanovNikita/clearml-yolo/pull/23),
  [`5351fe0`](https://github.com/BuckanovNikita/clearml-yolo/commit/5351fe0f18f23e498e3583353d79a2cdcd695ff5))

### Testing

- Pin the memory-budget upper bound and the range-error reasons (SIP-207)
  ([#23](https://github.com/BuckanovNikita/clearml-yolo/pull/23),
  [`5351fe0`](https://github.com/BuckanovNikita/clearml-yolo/commit/5351fe0f18f23e498e3583353d79a2cdcd695ff5))


## v0.51.4 (2026-11-23)

### Bug Fixes

- **dataset-cache**: Reject a cached dataset whose classes include the reserved label (SIP-218)
  ([#21](https://github.com/BuckanovNikita/clearml-yolo/pull/21),
  [`dd4a202`](https://github.com/BuckanovNikita/clearml-yolo/commit/dd4a202fdb7d0020cccb0451ff07a80a4e9fe31e))

- **ground-truth**: Reject the reserved label "background" when the ground truth is first read
  (SIP-218) ([#21](https://github.com/BuckanovNikita/clearml-yolo/pull/21),
  [`dd4a202`](https://github.com/BuckanovNikita/clearml-yolo/commit/dd4a202fdb7d0020cccb0451ff07a80a4e9fe31e))

### Code Style

- Apply ruff import order and formatting (SIP-218)
  ([#21](https://github.com/BuckanovNikita/clearml-yolo/pull/21),
  [`dd4a202`](https://github.com/BuckanovNikita/clearml-yolo/commit/dd4a202fdb7d0020cccb0451ff07a80a4e9fe31e))

### Documentation

- State both errors of a cache hit that records the reserved label (SIP-218)
  ([#21](https://github.com/BuckanovNikita/clearml-yolo/pull/21),
  [`dd4a202`](https://github.com/BuckanovNikita/clearml-yolo/commit/dd4a202fdb7d0020cccb0451ff07a80a4e9fe31e))

- State where each command rejects the reserved label (SIP-218)
  ([#21](https://github.com/BuckanovNikita/clearml-yolo/pull/21),
  [`dd4a202`](https://github.com/BuckanovNikita/clearml-yolo/commit/dd4a202fdb7d0020cccb0451ff07a80a4e9fe31e))

### Testing

- Import the dataframe validator from its owning module (SIP-218)
  ([#21](https://github.com/BuckanovNikita/clearml-yolo/pull/21),
  [`dd4a202`](https://github.com/BuckanovNikita/clearml-yolo/commit/dd4a202fdb7d0020cccb0451ff07a80a4e9fe31e))


## v0.51.3 (2026-11-23)

### Bug Fixes

- **pipeline**: Skip the report stage when the comparison was skipped and none exists (SIP-212)
  ([#22](https://github.com/BuckanovNikita/clearml-yolo/pull/22),
  [`6c619dd`](https://github.com/BuckanovNikita/clearml-yolo/commit/6c619dd06537ef77670a7f7ddbeae38bc6e91ee9))

### Documentation

- Quote the report skip reason and name the comparison manifest (SIP-212)
  ([#22](https://github.com/BuckanovNikita/clearml-yolo/pull/22),
  [`6c619dd`](https://github.com/BuckanovNikita/clearml-yolo/commit/6c619dd06537ef77670a7f7ddbeae38bc6e91ee9))

### Testing

- Cover evaluating weights without comparison on a fresh run directory (SIP-212)
  ([#22](https://github.com/BuckanovNikita/clearml-yolo/pull/22),
  [`6c619dd`](https://github.com/BuckanovNikita/clearml-yolo/commit/6c619dd06537ef77670a7f7ddbeae38bc6e91ee9))

- Let the metrics fake create its output directory (SIP-212)
  ([#22](https://github.com/BuckanovNikita/clearml-yolo/pull/22),
  [`6c619dd`](https://github.com/BuckanovNikita/clearml-yolo/commit/6c619dd06537ef77670a7f7ddbeae38bc6e91ee9))

- Pin the report skip reason when a comparison was expected (SIP-212)
  ([#22](https://github.com/BuckanovNikita/clearml-yolo/pull/22),
  [`6c619dd`](https://github.com/BuckanovNikita/clearml-yolo/commit/6c619dd06537ef77670a7f7ddbeae38bc6e91ee9))


## v0.51.2 (2026-11-23)

### Bug Fixes

- **cli**: Make help text match behavior and hide internal Hydra groups (SIP-208)
  ([#24](https://github.com/BuckanovNikita/clearml-yolo/pull/24),
  [`f591839`](https://github.com/BuckanovNikita/clearml-yolo/commit/f5918399a65306954944f042438dad49db54905d))

### Chores

- **tooling**: Point the local-deps error at the approved revisions and quote it (SIP-208)
  ([#24](https://github.com/BuckanovNikita/clearml-yolo/pull/24),
  [`f591839`](https://github.com/BuckanovNikita/clearml-yolo/commit/f5918399a65306954944f042438dad49db54905d))

### Testing

- Observe the Hydra help construction in process (SIP-208)
  ([#24](https://github.com/BuckanovNikita/clearml-yolo/pull/24),
  [`f591839`](https://github.com/BuckanovNikita/clearml-yolo/commit/f5918399a65306954944f042438dad49db54905d))

- Register the Hydra configurations in the release-config tests (SIP-271)
  ([#25](https://github.com/BuckanovNikita/clearml-yolo/pull/25),
  [`9173f38`](https://github.com/BuckanovNikita/clearml-yolo/commit/9173f38951069ab68a2ea84d1a1339f68e8461ea))


## v0.51.1 (2026-11-23)

### Bug Fixes

- **compare**: Say that the candidate is missing when cy-compare gets no candidate reference
  (SIP-211) ([#27](https://github.com/BuckanovNikita/clearml-yolo/pull/27),
  [`3c8acd4`](https://github.com/BuckanovNikita/clearml-yolo/commit/3c8acd4a9325c1243f624d79635432286e825d31))

- **config**: Accept a removed inactive Ultralytics group in standalone detector commands (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Bind every direct command's call before the task, cy-report too (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Check cy-compare's bootstrap and seed and cy-report's config path before the task
  (SIP-205) ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Check cy-train dataset_format and cy native routes with the run's own validators
  (SIP-205) ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Check only what the direct cy run reads (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Keep a removed fiftyone group absent in the direct preflight (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Keep cy-queue's admission rejecting fiftyone=null as on the stack base (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Leave to the run what the direct commands accepted before the preflight (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Make the direct preflight reject only what the run rejects later (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Reject dataset_format=coco for Ultralytics before the ClearML task (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Reject every invalid setting before the ClearML task, skipped stage or not (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Reject fiftyone=null with a hint to fiftyone.enabled=false (SIP-210)
  ([#26](https://github.com/BuckanovNikita/clearml-yolo/pull/26),
  [`92962f3`](https://github.com/BuckanovNikita/clearml-yolo/commit/92962f363481f2a69b5450ccd10eeb7d3f7fd11e))

- **config**: Reject invalid configuration before the ClearML task is created (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Reject unroutable native output keys in cy without a run directory before the task
  (SIP-205) ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Share every direct preflight rejection with the run or cy-queue (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- **config**: Validate skipped-stage records only with their supported target (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

### Chores

- Remove the session-start hook files and their status script (SIP-247)
  ([#19](https://github.com/BuckanovNikita/clearml-yolo/pull/19),
  [`7ef9202`](https://github.com/BuckanovNikita/clearml-yolo/commit/7ef920203616c562b0e5a326d0ebd681ea2753d5))

### Documentation

- Correct three statements about the preflight (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- Hold stage records to their _target_ only without training (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- List thresholds among the fields that keep the default candidate lookup (SIP-211)
  ([#27](https://github.com/BuckanovNikita/clearml-yolo/pull/27),
  [`3c8acd4`](https://github.com/BuckanovNikita/clearml-yolo/commit/3c8acd4a9325c1243f624d79635432286e825d31))

- Name fiftyone.enabled=false as the replacement for a saved fiftyone: null (SIP-210)
  ([#26](https://github.com/BuckanovNikita/clearml-yolo/pull/26),
  [`92962f3`](https://github.com/BuckanovNikita/clearml-yolo/commit/92962f363481f2a69b5450ccd10eeb7d3f7fd11e))

- Name the cy-compare inference check that stays after the task and link the rule's owner (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- Name the preflight-only rules and the queue's fiftyone: null admission (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- Say that a saved configuration with fiftyone: null fails too (SIP-210)
  ([#26](https://github.com/BuckanovNikita/clearml-yolo/pull/26),
  [`92962f3`](https://github.com/BuckanovNikita/clearml-yolo/commit/92962f363481f2a69b5450ccd10eeb7d3f7fd11e))

- Say that cy-compare checks candidate_model before the task exists (SIP-211)
  ([#27](https://github.com/BuckanovNikita/clearml-yolo/pull/27),
  [`3c8acd4`](https://github.com/BuckanovNikita/clearml-yolo/commit/3c8acd4a9325c1243f624d79635432286e825d31))

- Say that cy-train checks dataset_format and cy checks a null save_dir key before the task
  (SIP-205) ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- State the preflight rule once and drop the skipped-stage exceptions (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- State the preflight rule once and say when route errors appear (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- State the preflight rule, its accepted forms and exceptions as implemented (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

### Refactoring

- **dataset**: Keep the CSV dataset policy pure in core (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

### Testing

- Check the SIP-211 candidate cases through the command preflight (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- Cover a valid fiftyone group in the null check (SIP-210)
  ([#26](https://github.com/BuckanovNikita/clearml-yolo/pull/26),
  [`92962f3`](https://github.com/BuckanovNikita/clearml-yolo/commit/92962f363481f2a69b5450ccd10eeb7d3f7fd11e))

- Cover an interpolated and a null candidate_model (SIP-211)
  ([#27](https://github.com/BuckanovNikita/clearml-yolo/pull/27),
  [`3c8acd4`](https://github.com/BuckanovNikita/clearml-yolo/commit/3c8acd4a9325c1243f624d79635432286e825d31))

- Cover the dataset store and the run directory cache rule (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- Cover the detector settings projection (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- Cover the preflight's routes, records and export inputs (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- Feed published Agent run snapshots through the preflight (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- Import pycocotools.cocoeval before patching it (SIP-269)
  ([#20](https://github.com/BuckanovNikita/clearml-yolo/pull/20),
  [`0d0b1fd`](https://github.com/BuckanovNikita/clearml-yolo/commit/0d0b1fd12e5f9f7a6b46b66821e18404ae20706c))

- Prove an aliased stage record target is left to the run after training (SIP-205)
  ([#28](https://github.com/BuckanovNikita/clearml-yolo/pull/28),
  [`ce04bc1`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce04bc1edfa921e750f4445dee22c95c3ac048dd))

- Prove fiftyone=null fails before the ClearML task is created (SIP-210)
  ([#26](https://github.com/BuckanovNikita/clearml-yolo/pull/26),
  [`92962f3`](https://github.com/BuckanovNikita/clearml-yolo/commit/92962f363481f2a69b5450ccd10eeb7d3f7fd11e))

- Register the Hydra configurations in the default-candidate test (SIP-211)
  ([#27](https://github.com/BuckanovNikita/clearml-yolo/pull/27),
  [`3c8acd4`](https://github.com/BuckanovNikita/clearml-yolo/commit/3c8acd4a9325c1243f624d79635432286e825d31))


## v0.51.0 (2026-11-21)

### Code Style

- Drop the trailing blank line from the Claude workflow files
  ([#18](https://github.com/BuckanovNikita/clearml-yolo/pull/18),
  [`c0eb1f5`](https://github.com/BuckanovNikita/clearml-yolo/commit/c0eb1f539422a95792de54f516a8b1df109192a1))

### Documentation

- Make the Linear status carry the triage role (SIP-234)
  ([#17](https://github.com/BuckanovNikita/clearml-yolo/pull/17),
  [`8191015`](https://github.com/BuckanovNikita/clearml-yolo/commit/819101573418bc32b9b22c648d991581619d1862))

- Record the approved report-generator revision for 0.3.0
  ([#18](https://github.com/BuckanovNikita/clearml-yolo/pull/18),
  [`c0eb1f5`](https://github.com/BuckanovNikita/clearml-yolo/commit/c0eb1f539422a95792de54f516a8b1df109192a1))

- State the issue status on create and the triage query (SIP-234)
  ([#17](https://github.com/BuckanovNikita/clearml-yolo/pull/17),
  [`8191015`](https://github.com/BuckanovNikita/clearml-yolo/commit/819101573418bc32b9b22c648d991581619d1862))

- **report**: State which example-count columns cy-report shows
  ([#18](https://github.com/BuckanovNikita/clearml-yolo/pull/18),
  [`c0eb1f5`](https://github.com/BuckanovNikita/clearml-yolo/commit/c0eb1f539422a95792de54f516a8b1df109192a1))

### Features

- **report**: Write the business workbook in the fixed-column layout
  ([#18](https://github.com/BuckanovNikita/clearml-yolo/pull/18),
  [`c0eb1f5`](https://github.com/BuckanovNikita/clearml-yolo/commit/c0eb1f539422a95792de54f516a8b1df109192a1))

- **report**: Write the fixed-column business workbook on report-generator 0.3.0 (SIP-242)
  ([#18](https://github.com/BuckanovNikita/clearml-yolo/pull/18),
  [`c0eb1f5`](https://github.com/BuckanovNikita/clearml-yolo/commit/c0eb1f539422a95792de54f516a8b1df109192a1))

### Testing

- **report**: Cover the custom report configuration and the comparison sheet
  ([#18](https://github.com/BuckanovNikita/clearml-yolo/pull/18),
  [`c0eb1f5`](https://github.com/BuckanovNikita/clearml-yolo/commit/c0eb1f539422a95792de54f516a8b1df109192a1))

- **report**: Pass the dashboards to build_reports explicitly
  ([#18](https://github.com/BuckanovNikita/clearml-yolo/pull/18),
  [`c0eb1f5`](https://github.com/BuckanovNikita/clearml-yolo/commit/c0eb1f539422a95792de54f516a8b1df109192a1))

- **report**: Pin business number formats, comparison colours and legend fills
  ([#18](https://github.com/BuckanovNikita/clearml-yolo/pull/18),
  [`c0eb1f5`](https://github.com/BuckanovNikita/clearml-yolo/commit/c0eb1f539422a95792de54f516a8b1df109192a1))


## v0.50.2 (2026-11-21)

### Bug Fixes

- **download-weights**: Point the failure hint at the user documentation (SIP-189)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

### Chores

- Remove git hook configuration and installers
  ([#14](https://github.com/BuckanovNikita/clearml-yolo/pull/14),
  [`7aeef60`](https://github.com/BuckanovNikita/clearml-yolo/commit/7aeef60dbf030951b7a4f8aee4bbb7d9637ee0ed))

### Documentation

- Add evaluation, ClearML and FiftyOne configuration and the publication page (SIP-182)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add installation, configuration basics and workspace pages (SIP-180)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add scenarios, queue page and index, shorten the README, update the documentation rules (SIP-191)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add the cy and cy-train command pages (SIP-185)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add the cy-compare command page (SIP-190)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add the cy-export command page (SIP-188)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add the cy-metrics, cy-report and cy-ground-truth command pages (SIP-187)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add the cy-predict and cy-val command pages (SIP-186)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add the file format pages (SIP-183)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add the model and transforms configuration reference (SIP-181)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add the native Ultralytics configuration reference (SIP-184)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add the Russian user documentation tree (SIP-178)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add the user-facing glossary (SIP-179)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Add the utility command pages (SIP-189)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Align page terminology with the verified glossary (SIP-179)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Close the gaps the second review found in the documentation rules (SIP-191)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Compress agent instructions and docs into AGENTS.md and DOCS.md
  ([#14](https://github.com/BuckanovNikita/clearml-yolo/pull/14),
  [`7aeef60`](https://github.com/BuckanovNikita/clearml-yolo/commit/7aeef60dbf030951b7a4f8aee4bbb7d9637ee0ed))

- Compress agent instructions and docs into AGENTS.md and DOCS.md (SIP-159)
  ([#14](https://github.com/BuckanovNikita/clearml-yolo/pull/14),
  [`7aeef60`](https://github.com/BuckanovNikita/clearml-yolo/commit/7aeef60dbf030951b7a4f8aee4bbb7d9637ee0ed))

- Correct examples that failed in the live pass (SIP-192)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Correct standalone run-directory paths, add the install command and licence notices (SIP-192)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Point DOCS.md at the current user documentation (SIP-191)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Restore the facts the comparison pass dropped, verified against the code (SIP-192)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))

- Tighten the documentation rules after independent review (SIP-191)
  ([#15](https://github.com/BuckanovNikita/clearml-yolo/pull/15),
  [`c729409`](https://github.com/BuckanovNikita/clearml-yolo/commit/c729409e2b6b0ef5848aecf383dd91bbe443a568))


## v0.50.1 (2026-11-17)

### Bug Fixes

- Point the weights download hint at the feature documentation
  ([#12](https://github.com/BuckanovNikita/clearml-yolo/pull/12),
  [`e3be91a`](https://github.com/BuckanovNikita/clearml-yolo/commit/e3be91ac1908cd390001d29af6c0730b1739c6f9))

### Documentation

- Correct statements found by the follow-up review
  ([#12](https://github.com/BuckanovNikita/clearml-yolo/pull/12),
  [`e3be91a`](https://github.com/BuckanovNikita/clearml-yolo/commit/e3be91ac1908cd390001d29af6c0730b1739c6f9))

- Rebuild documentation around feature files and remove Spec Kit
  ([#12](https://github.com/BuckanovNikita/clearml-yolo/pull/12),
  [`e3be91a`](https://github.com/BuckanovNikita/clearml-yolo/commit/e3be91ac1908cd390001d29af6c0730b1739c6f9))

- **readme**: Simplify the user guide for CV engineers
  ([#12](https://github.com/BuckanovNikita/clearml-yolo/pull/12),
  [`e3be91a`](https://github.com/BuckanovNikita/clearml-yolo/commit/e3be91ac1908cd390001d29af6c0730b1739c6f9))

- **src**: Correct three docstrings found wrong in review
  ([#12](https://github.com/BuckanovNikita/clearml-yolo/pull/12),
  [`e3be91a`](https://github.com/BuckanovNikita/clearml-yolo/commit/e3be91ac1908cd390001d29af6c0730b1739c6f9))

- **src**: Move technical detail into module docstrings
  ([#12](https://github.com/BuckanovNikita/clearml-yolo/pull/12),
  [`e3be91a`](https://github.com/BuckanovNikita/clearml-yolo/commit/e3be91ac1908cd390001d29af6c0730b1739c6f9))


## v0.50.0 (2026-11-17)

### Continuous Integration

- Automate semantic releases after merges to master
  ([#11](https://github.com/BuckanovNikita/clearml-yolo/pull/11),
  [`80302bf`](https://github.com/BuckanovNikita/clearml-yolo/commit/80302bfadd95d460d644a4a4f98dbb124fd05616))

### Documentation

- Migrate workflow to Linear and GitHub PRs
  ([#9](https://github.com/BuckanovNikita/clearml-yolo/pull/9),
  [`99d45b4`](https://github.com/BuckanovNikita/clearml-yolo/commit/99d45b48ef8fdb7f8f9d4fcc60bd8ce677421022))

### Features

- Prepare releases through GitHub pull requests
  ([#10](https://github.com/BuckanovNikita/clearml-yolo/pull/10),
  [`d5381dd`](https://github.com/BuckanovNikita/clearml-yolo/commit/d5381ddb701af3509c64c94bc4e22e807d61ba00))


## v0.49.0 (2026-11-17)

### Bug Fixes

- **batch**: Apply native YOLO deterministic policy
  ([`7c8f694`](https://github.com/BuckanovNikita/clearml-yolo/commit/7c8f69431e470b1fc3aa4a1b4bd2831d8cf4e2ff))

- **batch**: Bind native probe candidate batch
  ([`fbcfa25`](https://github.com/BuckanovNikita/clearml-yolo/commit/fbcfa251e4b26ffd786d2e4cb72174fa4fe8606a))

- **compare**: Report only eligible compared classes
  ([`31e2733`](https://github.com/BuckanovNikita/clearml-yolo/commit/31e2733dd79f82f1b7d5a9166dbe3b90a8c73b47))

- **runtime**: Align CUDA and NVML reserve memory bases
  ([`4cbb3d4`](https://github.com/BuckanovNikita/clearml-yolo/commit/4cbb3d4f47e92f9fa5673b535b39abf7ce1f3591))

- **runtime**: Bound CUDA allocations by whole-device memory
  ([`5f6746b`](https://github.com/BuckanovNikita/clearml-yolo/commit/5f6746b9781e960534c5f7e413fcb93f8c5784a8))

- **runtime**: Include driver reservations in GPU admission
  ([`04ad0e5`](https://github.com/BuckanovNikita/clearml-yolo/commit/04ad0e5443cbd9855a57cf5c8ebbfd0b35dfbfac))

- **runtime**: Preserve nested worker ownership
  ([`e1fe64e`](https://github.com/BuckanovNikita/clearml-yolo/commit/e1fe64ea7a053bb39daf4d8f477f63e4a6a8a236))

- **train**: Stop hidden YOLO OOM batch retries
  ([`4b73f62`](https://github.com/BuckanovNikita/clearml-yolo/commit/4b73f6227e789e17b3431f4de1039c1351890862))

### Code Style

- **evidence**: Format probe mutation invocation
  ([`c161f3f`](https://github.com/BuckanovNikita/clearml-yolo/commit/c161f3f7e1baca638d13d0bc366e4101437ee11d))

- **evidence**: Format reserve mutation invocation
  ([`872fe25`](https://github.com/BuckanovNikita/clearml-yolo/commit/872fe2500cf1e73afb23d473681882e225218af9))

- **evidence**: Normalize captured log whitespace
  ([`f822b7e`](https://github.com/BuckanovNikita/clearml-yolo/commit/f822b7ecee2ec533c826dde0a6c29b1a043afdb5))

- **evidence**: Normalize captured pytest whitespace
  ([`6560160`](https://github.com/BuckanovNikita/clearml-yolo/commit/65601608c6f9bcae0f792298e9578e1aa97b3744))

- **evidence**: Normalize paired check log whitespace
  ([`755bee1`](https://github.com/BuckanovNikita/clearml-yolo/commit/755bee109f7cb9125b64cbbce62f9eb21ace703c))

- **runtime**: Format memory-basis correction
  ([`8b7b4b3`](https://github.com/BuckanovNikita/clearml-yolo/commit/8b7b4b3aea4d950e9cc3c4422c3d5e6714a80511))

- **tests**: Format metadata boundary regressions
  ([`b3a8bd8`](https://github.com/BuckanovNikita/clearml-yolo/commit/b3a8bd8888b382087917a3cda4f2a09e2ba965c7))

### Documentation

- Accept DEIM M matrix and L native verification
  ([`5477685`](https://github.com/BuckanovNikita/clearml-yolo/commit/5477685025c70cb0454340c311a65681375de846))

- Accept medium variants and queue recovery
  ([`98d7dc4`](https://github.com/BuckanovNikita/clearml-yolo/commit/98d7dc455d8653fec705e122a3edd7ee072235d2))

- Accept Nano mosaic and geometry readback correction
  ([`001ce6c`](https://github.com/BuckanovNikita/clearml-yolo/commit/001ce6c9406f44077dc1579c928b5799edf05a46))

- Accept queue lifecycle observation verification
  ([`a8fc8b6`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8fc8b6f16accde0d07fb594800e602f5df8db84))

- Accept RF-DETR Large native verification
  ([`213fbe8`](https://github.com/BuckanovNikita/clearml-yolo/commit/213fbe8c280224f577564fb8219e3abdc1ad6758))

- Accept RF-DETR Nano native and JSON verification
  ([`c0576a4`](https://github.com/BuckanovNikita/clearml-yolo/commit/c0576a49200e030c2315d6cbe9bc1269b7e34b2e))

- Accept RF-DETR Small and queue parity verification
  ([`9676174`](https://github.com/BuckanovNikita/clearml-yolo/commit/9676174e5263c75fdcdaf3d06fee3b5b919bc986))

- Accept Small JSON and native queue cancellation
  ([`c0b6065`](https://github.com/BuckanovNikita/clearml-yolo/commit/c0b6065572ac6e1b92147acd58f667a72bc5eac6))

- Accept Small mosaic and Medium native verification
  ([`b8417c2`](https://github.com/BuckanovNikita/clearml-yolo/commit/b8417c2ccbeb01a3411901325ed9f9cc5a425ef7))

- Accept ticket15 and guarded verification resumption
  ([`657edda`](https://github.com/BuckanovNikita/clearml-yolo/commit/657edda357539fb6640533ca3de557c5f91f5970))

- Preserve Windows-local diagnostic failures
  ([`15e47f2`](https://github.com/BuckanovNikita/clearml-yolo/commit/15e47f2cd45550904dfd97af029e3fe798bf065e))

- Record completed DEIM L and X verification
  ([`17fdb61`](https://github.com/BuckanovNikita/clearml-yolo/commit/17fdb61e426c7c690e3be4220228c1de21613abf))

- Record GPU telemetry recurrence and idle diagnosis
  ([`0eea850`](https://github.com/BuckanovNikita/clearml-yolo/commit/0eea850878b4666d137713a0614033d3cf098fdb))

- Record guarded WSL telemetry diagnosis
  ([`58abcf0`](https://github.com/BuckanovNikita/clearml-yolo/commit/58abcf0eb4400992f01042f0e0109a9f4fa20502))

- Record isolated TensorRT prerequisite verification
  ([`378af90`](https://github.com/BuckanovNikita/clearml-yolo/commit/378af90717e0f8ca606bf725a2e4c208824078cc))

- Record owned service recovery after WSL restart
  ([`50c32e7`](https://github.com/BuckanovNikita/clearml-yolo/commit/50c32e78f5278df07b59f5e123832666ba9f1eb1))

- Record queue runtime alignment and pairing gaps
  ([`a71737e`](https://github.com/BuckanovNikita/clearml-yolo/commit/a71737e0dc0b756a8e0428318f31713ca740091f))

- Record Windows telemetry timeout comparison
  ([`a4a9ef4`](https://github.com/BuckanovNikita/clearml-yolo/commit/a4a9ef46955cc6c85aa937200f87ed6d9f842fb7))

- **batch**: Record native probe corrections and mutation limits
  ([`4565f42`](https://github.com/BuckanovNikita/clearml-yolo/commit/4565f426c7eced30809b7c54371402415fb68314))

- **readme**: Rewrite the user guide in plain language
  ([`88caee9`](https://github.com/BuckanovNikita/clearml-yolo/commit/88caee98560b7571fa08e15d783c545468405f3c))

- **release**: Record accepted ticket scope and verification
  ([`60329b5`](https://github.com/BuckanovNikita/clearml-yolo/commit/60329b55a9e1a4da9dde4ee35f36f29eac9339d9))

- **release**: Record final independent approval
  ([`eb00c69`](https://github.com/BuckanovNikita/clearml-yolo/commit/eb00c697fe860e14a16e881f6f194313ec2343d4))

- **verification**: Accept DEIM JSON and live memory correction
  ([`5c0ece1`](https://github.com/BuckanovNikita/clearml-yolo/commit/5c0ece16a73ecc9ce279b564b7d69471c69007fa))

- **verification**: Accept DEIM mosaic execution and readback
  ([`ba56e2f`](https://github.com/BuckanovNikita/clearml-yolo/commit/ba56e2f2751954fb9c65799817d22b9e51b36b89))

- **verification**: Accept representative GPU recipe and record cleanup
  ([`60b5c63`](https://github.com/BuckanovNikita/clearml-yolo/commit/60b5c63aebd70fbe6329f6e0534bd1cccfc6832b))

- **verification**: Preserve raw evidence hash provenance
  ([`ba2b984`](https://github.com/BuckanovNikita/clearml-yolo/commit/ba2b98436638f361c25ce786d5e51e9602190b21))

- **verification**: Record fixture, service and replay evidence
  ([`56fbf8b`](https://github.com/BuckanovNikita/clearml-yolo/commit/56fbf8bbcf05d92662bd747031a407433f286dc5))

- **verification**: Record guarded queue admission failure
  ([`41d2053`](https://github.com/BuckanovNikita/clearml-yolo/commit/41d20533b9437e019e8c61c54c56bb2dfa484477))

- **verification**: Record JSON run, remote readback and queue pairing
  ([`de29281`](https://github.com/BuckanovNikita/clearml-yolo/commit/de292813633de5d130bbf3a73311631017a8dd29))

- **verification**: Record memory guard coverage and mutation evidence
  ([`d665668`](https://github.com/BuckanovNikita/clearml-yolo/commit/d665668e85b9d0a99e1ce2c361c1e8d74a8c70f3))

- **verification**: Record Mosaic and reporting outcomes
  ([`137079d`](https://github.com/BuckanovNikita/clearml-yolo/commit/137079d099490e2153405f042befe8325e9a38bc))

- **verification**: Record native DEIM execution and readback
  ([`0e1d039`](https://github.com/BuckanovNikita/clearml-yolo/commit/0e1d03920725b33c2a6aed68c8ecaa089af17892))

- **verification**: Record native FiftyOne publication and views
  ([`c026a75`](https://github.com/BuckanovNikita/clearml-yolo/commit/c026a75148378240070c9a588f93eb19964719b7))

- **verification**: Record remote asset and cache checks
  ([`5dda250`](https://github.com/BuckanovNikita/clearml-yolo/commit/5dda250c56a074f1dd174783e4d71025f673083a))

- **verification**: Retain filesystem and resumed execution evidence
  ([`a8e6ac5`](https://github.com/BuckanovNikita/clearml-yolo/commit/a8e6ac52f8999417bac056eaf788a59b38018267))

### Features

- **verification**: Estimate batches for two-epoch acceptance
  ([`cbf076d`](https://github.com/BuckanovNikita/clearml-yolo/commit/cbf076d6a35186466c4241da76ad138e103a3b9b))

### Testing

- **runtime**: Cover metadata subprocess and allocator boundaries
  ([`93680d2`](https://github.com/BuckanovNikita/clearml-yolo/commit/93680d2fe4b6fed085c004e49b7bdb3991e8c9b7))

- **runtime**: Cover reserve device and equality boundaries
  ([`e38ab36`](https://github.com/BuckanovNikita/clearml-yolo/commit/e38ab36f1099dd67f68f7f824c7b1bf89a6c240c))

- **verification**: Close memory boundaries and record native acceptance
  ([`cd1b2ce`](https://github.com/BuckanovNikita/clearml-yolo/commit/cd1b2ce615fb9852e9c300e91503319a61559675))


## v0.48.2 (2026-11-13)

### Bug Fixes

- **tests**: Use stable live identity and patch the native import seam
  ([`4aebcb7`](https://github.com/BuckanovNikita/clearml-yolo/commit/4aebcb7adb6f4ae106cbb5fc265eeb701cc0c509))

- **workflow**: Preserve test history and release identities
  ([`4ef5d96`](https://github.com/BuckanovNikita/clearml-yolo/commit/4ef5d9628ce025192b7234930d48157d0019d317))

### Documentation

- Record architecture reduction verification
  ([`5044d23`](https://github.com/BuckanovNikita/clearml-yolo/commit/5044d236cf2377db071614b1432d69c7f9b8497a))

- Record consolidation verification and review
  ([`ec1a4c8`](https://github.com/BuckanovNikita/clearml-yolo/commit/ec1a4c8a806f35e6dccd95231222a4bfa36672dd))

- Record custom skill review and verification
  ([`863c688`](https://github.com/BuckanovNikita/clearml-yolo/commit/863c68828e6edfddb1f147da3f7f2435335b2469))

- Record integrated release verification
  ([`25d2414`](https://github.com/BuckanovNikita/clearml-yolo/commit/25d2414fa75486ed93e3fb404483c7df0f8af1c3))

- Record persistent helper verification
  ([`05f107c`](https://github.com/BuckanovNikita/clearml-yolo/commit/05f107c3effe940ce70ea856c882365c7ce42668))

- Record workflow cleanup verification
  ([`d81e29e`](https://github.com/BuckanovNikita/clearml-yolo/commit/d81e29ebc99bdb9d839244271e75a6aa4b7d3569))

- Record workflow simplification verification
  ([`505f48d`](https://github.com/BuckanovNikita/clearml-yolo/commit/505f48df1c10d371c5105bec2c661042eccc0ed2))

- Simplify custom skills and remove relative links
  ([`cf5ede0`](https://github.com/BuckanovNikita/clearml-yolo/commit/cf5ede069d35346ab6ddccbff16cff35d66b237a))

### Refactoring

- Replace architecture scanners with native checks and product tests
  ([`14b3740`](https://github.com/BuckanovNikita/clearml-yolo/commit/14b3740dccea1d7f266f6cc954dd06eef1cfaa22))

- **tooling**: Expose development tools in the root Taskfile
  ([`40ee215`](https://github.com/BuckanovNikita/clearml-yolo/commit/40ee215a200de70fb9c08de1d626b9e873c19519))

- **tooling**: Extract inline Python into persistent scripts
  ([`0e44ec5`](https://github.com/BuckanovNikita/clearml-yolo/commit/0e44ec5a14f4271ed8c044f1efb8805a9e5cfb56))

- **workflow**: Consolidate skills and reviewed verification
  ([`7b3ce9f`](https://github.com/BuckanovNikita/clearml-yolo/commit/7b3ce9fc64a649e3eecbbdf947b132a416f137a3))

- **workflow**: Route verification by changes and automate release mechanics
  ([`ab61cb2`](https://github.com/BuckanovNikita/clearml-yolo/commit/ab61cb2466947f9e3e54bae5813b4d8acfa3b02d))

### Testing

- Adapt weight settings fixtures to ordinary imports
  ([`e2c83e5`](https://github.com/BuckanovNikita/clearml-yolo/commit/e2c83e5ee390e70b2f23755999a1d2507419c286))


## v0.48.1 (2026-11-13)

### Bug Fixes

- Recover original model population counts across splits
  ([`8526f60`](https://github.com/BuckanovNikita/clearml-yolo/commit/8526f60d9de86783158a49ad072854430a45c081))


## v0.48.0 (2026-11-12)

### Bug Fixes

- **hooks**: Never fail the session-start status hooks
  ([`8131f58`](https://github.com/BuckanovNikita/clearml-yolo/commit/8131f5858a441aae2e9b7e14fcd667886741e2e9))

- **infra**: Own test environments and architecture checks through Task
  ([`964579e`](https://github.com/BuckanovNikita/clearml-yolo/commit/964579eb802a8834a1592393ef03281c7e41f4bf))

- **infra**: Run lifecycle signal traps under Bash
  ([`8c95600`](https://github.com/BuckanovNikita/clearml-yolo/commit/8c95600ec689bb5cf8aa6d100042bb201dda78fb))

- **mutation**: Always add importing tests to the testmon selection
  ([`90fd22b`](https://github.com/BuckanovNikita/clearml-yolo/commit/90fd22b6a921411ead0765b3c312aa5c0a3b23f4))

- **mutation**: Kill the group after an interrupted grace wait
  ([`d77ac85`](https://github.com/BuckanovNikita/clearml-yolo/commit/d77ac850dbf5a6e8042050753a7fa86e5f483750))

- **mutation**: Narrow test selection to node ids and harden the stop path
  ([`fbc06e9`](https://github.com/BuckanovNikita/clearml-yolo/commit/fbc06e9e4fbeb3e412c6a6da71ea228ceb16c064))

- **mutation**: Select tests per change and stop stray descendants
  ([`cb5ff29`](https://github.com/BuckanovNikita/clearml-yolo/commit/cb5ff29488078f9f3bc1c7d3cd7d5f54a2e96ff1))

- **tests**: Defer on a stopped API server and refuse a foreign active run
  ([`a25ab61`](https://github.com/BuckanovNikita/clearml-yolo/commit/a25ab61c0cd0b30865cc585c4ab8850c847a19c0))

- **tests**: Give GPU live suites the tagged stand credentials
  ([`9d96948`](https://github.com/BuckanovNikita/clearml-yolo/commit/9d96948e12b7b04eb4572f7db91ab62811f8e8a2))

- **tests**: Keep kubectl config errors permanent and guide corrupt run tags
  ([`58cb2f1`](https://github.com/BuckanovNikita/clearml-yolo/commit/58cb2f14b4de853c6446c385eeaa37460f74b7db))

- **verification**: Enforce coverage and strict unreached outcomes
  ([`f1a3755`](https://github.com/BuckanovNikita/clearml-yolo/commit/f1a3755377ce76e919fe87e65d3a751c1fc9a76f))

### Build System

- Add changed-function mutation driver and Task stage
  ([`6a15294`](https://github.com/BuckanovNikita/clearml-yolo/commit/6a1529474499cfa373131ddf182c6f66a8bac0e6))

- Add infra-check, integration and acceptance tasks
  ([`3854e81`](https://github.com/BuckanovNikita/clearml-yolo/commit/3854e81d77dbc508065c9b197d0b02533bfd881e))

- Add Task command owner and verification foundation
  ([`ba7ee91`](https://github.com/BuckanovNikita/clearml-yolo/commit/ba7ee9181b082ec8f6ad618eeb74b94034cc65b9))

- Derive the mutmut scope from each change
  ([`13b8301`](https://github.com/BuckanovNikita/clearml-yolo/commit/13b83015de1b1b1d9ef50b590d24448651986559))

- Resolve external packages from a local wheelhouse (R15)
  ([`b3227a1`](https://github.com/BuckanovNikita/clearml-yolo/commit/b3227a1f232debd5240e8ff10bbec66a7277c9a6))

- **deps**: Declare psutil for the mutation driver
  ([`690dfa2`](https://github.com/BuckanovNikita/clearml-yolo/commit/690dfa2ba195db74795df65b6fc3b081329c4795))

- **deps**: Lock external packages from a local wheelhouse
  ([`54a2885`](https://github.com/BuckanovNikita/clearml-yolo/commit/54a2885a5bd3299ca3c7e73b41478ac1fa2833ca))

- **hooks**: Run Task verification through worktree-aware hooks
  ([`563db02`](https://github.com/BuckanovNikita/clearml-yolo/commit/563db0273394e834d1bbe5633da35be72033d7bc))

- **release**: Version the lockfile and guard release commits
  ([`554b713`](https://github.com/BuckanovNikita/clearml-yolo/commit/554b71370a0d363604ebda7ae7e1d50e6feea551))

- **task**: Defer GPU outages and stage local-deps builds
  ([`c68e49c`](https://github.com/BuckanovNikita/clearml-yolo/commit/c68e49cfe65077fe247cd40346408fbe5964256d))

### Chores

- Report parallel work at agent session start
  ([`c5f5919`](https://github.com/BuckanovNikita/clearml-yolo/commit/c5f591902dcf07dd4b862526120a462b8df58429))

### Documentation

- Align live, mutation and setup guidance with feature 011
  ([`b62dc05`](https://github.com/BuckanovNikita/clearml-yolo/commit/b62dc058e55a37040169e4feef5d590b5938de27))

- Complete the live evidence and note capture and adopted smoke reruns
  ([`d25b8eb`](https://github.com/BuckanovNikita/clearml-yolo/commit/d25b8eb583086ef3bb983fdd7fc939314cac1895))

- Describe local wheelhouse setup and final verification stages
  ([`2fdfde9`](https://github.com/BuckanovNikita/clearml-yolo/commit/2fdfde99dc7dd20691189b7198e342b3b1aeeeab))

- Describe node-level mutation selection and GPU deferral accurately
  ([`e04cae5`](https://github.com/BuckanovNikita/clearml-yolo/commit/e04cae5fb2fc4e68eda01c60bad3f221d4801094))

- Describe Task stages, acceptance tiers and the flock release
  ([`b17c046`](https://github.com/BuckanovNikita/clearml-yolo/commit/b17c046c0329be9b87b2b2b2d546b7c877cd4e16))

- Describe the project-owned test environment instead of the shared stand
  ([`58a466f`](https://github.com/BuckanovNikita/clearml-yolo/commit/58a466f2f4ce62f6834223bbb552e733881048ee))

- Keep the cy-queue DDP matrix on a tagged run
  ([`1df40ff`](https://github.com/BuckanovNikita/clearml-yolo/commit/1df40ffbf41be9b77c76243de57451e670363d15))

- Point entry guidance at the wheelhouse setup and locked stages
  ([`ca0c737`](https://github.com/BuckanovNikita/clearml-yolo/commit/ca0c73750b047f795a9a0f20582105211b0e8ea1))

- Read only the environment identifier from the record
  ([`d09e60b`](https://github.com/BuckanovNikita/clearml-yolo/commit/d09e60b4ec49d43f8eb2dec7fe183f33e146e769))

- Reconcile DDP evidence cleanup and mutation exclusions
  ([`172bfa8`](https://github.com/BuckanovNikita/clearml-yolo/commit/172bfa8a08a508280e37aad36970d87a94313b5c))

- Record the wheelhouse release decision and moved test links
  ([`c24e6a8`](https://github.com/BuckanovNikita/clearml-yolo/commit/c24e6a87e063e27085d3db7477464d8571645481))

- Require only a minimum CY version in the queue
  ([`5def369`](https://github.com/BuckanovNikita/clearml-yolo/commit/5def369c058229bd32e3c476731fa91b2f9eaf7b))

- **batch**: Narrow T009 evidence to what the runs observed
  ([`9d2f12c`](https://github.com/BuckanovNikita/clearml-yolo/commit/9d2f12ce4c94717c01894f6790f516cea2ff822e))

- **batch**: Record acceptance on the project's own test infrastructure
  ([`ef5d906`](https://github.com/BuckanovNikita/clearml-yolo/commit/ef5d906c3472084a7fd7ae042268c3a0229fff12))

- **batch**: Record clean-tip acceptance evidence
  ([`7bb7e2f`](https://github.com/BuckanovNikita/clearml-yolo/commit/7bb7e2fbfcbaf37a8df1a1107c2d8f2c60fdd1ad))

- **batch**: Record native GPU estimation and training lookup (T009)
  ([`1dc8f8a`](https://github.com/BuckanovNikita/clearml-yolo/commit/1dc8f8a008db60574926f22d6ab3aeae71cd52b4))

- **batch**: Record the final hook pipeline after the native GPU evidence
  ([`56c0c5a`](https://github.com/BuckanovNikita/clearml-yolo/commit/56c0c5aca8a14b641d9e9fdff16cd9ea09078a1c))

- **constitution**: Amend Principle IV for Task stages (9.0.2)
  ([`a32bb4a`](https://github.com/BuckanovNikita/clearml-yolo/commit/a32bb4adaa176aad78cdd90c4d4ed89aece6a405))

- **constitution**: Keep the Principle IV amendment wording-only
  ([`3b7d0a1`](https://github.com/BuckanovNikita/clearml-yolo/commit/3b7d0a15e90b57a7b8e0404b728dd5d98842440d))

- **infra**: Record Task lifecycle acceptance and review
  ([`160ebd8`](https://github.com/BuckanovNikita/clearml-yolo/commit/160ebd8b91d28ebdaf161f9deed2125ab8661d8d))

- **skills**: Add verification, release, mutation and live-test skills
  ([`c1694e4`](https://github.com/BuckanovNikita/clearml-yolo/commit/c1694e47b8c4d697421512d82e3ade10b055424a))

- **skills**: Align verification skills with the final workflow
  ([`9887036`](https://github.com/BuckanovNikita/clearml-yolo/commit/988703672ba201a108775812897af7731391105e))

- **spec**: Add verification and release migration tasks
  ([`b0724ec`](https://github.com/BuckanovNikita/clearml-yolo/commit/b0724ec4539be5e72f3890c38fc36f76a365a5bc))

- **spec**: Align feature 011 artifacts with the local wheelhouse design
  ([`d4c03d4`](https://github.com/BuckanovNikita/clearml-yolo/commit/d4c03d4dd0cdd9b6c0e956b07d2613989c0231f7))

- **spec**: Plan verification and release workflow migration
  ([`aa20a79`](https://github.com/BuckanovNikita/clearml-yolo/commit/aa20a7957e226cd47ae20b6061d128de00e22de4))

- **spec**: Record identity footer GPU and browser acceptance
  ([`a30e1c1`](https://github.com/BuckanovNikita/clearml-yolo/commit/a30e1c13af8c7e1bba57031b4069e34e5d35840e))

- **spec**: Record override exemption and execution constraints
  ([`38875d6`](https://github.com/BuckanovNikita/clearml-yolo/commit/38875d6a281ca9c53e0464b506ad79dc1e515dd0))

- **spec**: Specify verification and release workflow migration
  ([`c182a3e`](https://github.com/BuckanovNikita/clearml-yolo/commit/c182a3ec5e2c44e9b482525d78e34c0d86fdc73a))

- **specs**: Cite this history's commits in the paired-check evidence
  ([`d4a8c46`](https://github.com/BuckanovNikita/clearml-yolo/commit/d4a8c462de7ae75c05382e582931123f34176724))

- **specs**: Guard environment teardown against foreign namespaces
  ([`859a788`](https://github.com/BuckanovNikita/clearml-yolo/commit/859a788111224c7096392e94688694cf66a20254))

- **specs**: Keep adoption checks away from the user's ClearML
  ([`ea85d79`](https://github.com/BuckanovNikita/clearml-yolo/commit/ea85d7943d332df2525cad513a1d97d9b0cea3c9))

- **specs**: Limit setup-failure deletion to created namespaces
  ([`a2dc07b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a2dc07b8c76da8cf6fe00d3a9f94fc4095e5580a))

- **specs**: Record clean-tip change acceptance on the own environment
  ([`9bd3fed`](https://github.com/BuckanovNikita/clearml-yolo/commit/9bd3fed5c6d613efea90524ecc08a559d671c31d))

- **specs**: Record the analyze outcome for own test infrastructure
  ([`89a90de`](https://github.com/BuckanovNikita/clearml-yolo/commit/89a90dea4db2e601bee786935d2b920f58c216a1))

- **specs**: Record the full third analyze pass
  ([`f01ca4f`](https://github.com/BuckanovNikita/clearml-yolo/commit/f01ca4ff8162c0b42fa4cb35144941da5c2f4bea))

- **specs**: Record the live acceptance and the paired check with batch sizes
  ([`4c1b879`](https://github.com/BuckanovNikita/clearml-yolo/commit/4c1b8794619613275cb5b25e6419c6110888d1be))

- **specs**: Resolve the analyze findings on constitution and wording
  ([`007629d`](https://github.com/BuckanovNikita/clearml-yolo/commit/007629d12536785ca0ddaae696396e04033045a8))

- **specs**: Separate record and command-line cases of the teardown guard
  ([`7c160ee`](https://github.com/BuckanovNikita/clearml-yolo/commit/7c160ee07c18f2fbd4b68181de59b361bb933e89))

- **specs**: Settle environment selection and teardown ownership
  ([`c4c8822`](https://github.com/BuckanovNikita/clearml-yolo/commit/c4c882258b456cc3246cf1e0fe62508724d9d881))

- **specs**: Specify own Kubernetes test infrastructure
  ([`98a373d`](https://github.com/BuckanovNikita/clearml-yolo/commit/98a373de0a31839b0b99d0c18e2f388866a9b8a4))

- **specs**: Specify the documented paired check and record its blocker
  ([`0af13e6`](https://github.com/BuckanovNikita/clearml-yolo/commit/0af13e68a1e3466b3629ea442b8dc449ff678cc6))

- **specs**: Trace SC-003 and SC-008 to their tasks
  ([`82a225d`](https://github.com/BuckanovNikita/clearml-yolo/commit/82a225d9e95dbd78a5851ad2a4e658de81f67307))

- **specs**: Update paired-check evidence after the message rewrite
  ([`47aaabe`](https://github.com/BuckanovNikita/clearml-yolo/commit/47aaabe7d308bbbd1dd2337d7568530b04f78ee1))

- **specs**: Use the cy-it- namespace prefix and define session adoption
  ([`655722d`](https://github.com/BuckanovNikita/clearml-yolo/commit/655722d123d4158bd2e435b1e19467b869e572c5))

- **specs**: Wire session adoption through the contract and tasks
  ([`2bb569c`](https://github.com/BuckanovNikita/clearml-yolo/commit/2bb569c552b50fc2d862b02018528de42bf72c1c))

### Features

- **batch**: Use editable GPU table and discover small batches
  ([`0d1889d`](https://github.com/BuckanovNikita/clearml-yolo/commit/0d1889dd1c9198a8827b90754c7eae0b2b9925fe))

- **skills**: Run agent live runs on the project's own test environment
  ([`fb30a59`](https://github.com/BuckanovNikita/clearml-yolo/commit/fb30a59a52ed600c6dcf580af6fd5ce764e1cb54))

- **tests**: Deploy the live tests' own Kubernetes test environment
  ([`3030386`](https://github.com/BuckanovNikita/clearml-yolo/commit/3030386a73c370f88fc3f51958d83f1459e7b5fe))

### Testing

- Add live-run lifecycle, tiered live suites and CPU stand smoke
  ([`6cf9e5b`](https://github.com/BuckanovNikita/clearml-yolo/commit/6cf9e5b183dfc5272ecb4b6164d0db61707284c8))

- Keep path-less GPU selections and run live tests in one process
  ([`34df417`](https://github.com/BuckanovNikita/clearml-yolo/commit/34df4171e734aa864f3ba968c47c79edcf7c29cc))

- **batch**: Align compatibility fixtures with new estimator contract
  ([`8b24262`](https://github.com/BuckanovNikita/clearml-yolo/commit/8b2426242c6f316719b55d42a86d7b0548e6c15c))

- **batch**: Harden device and persisted provenance regressions
  ([`1268846`](https://github.com/BuckanovNikita/clearml-yolo/commit/12688462e6bf931cd623545881f4c231e44dcf17))


## v0.47.0 (2026-11-09)

### Bug Fixes

- **hooks**: Dispatch pytest once per selected change
  ([`f55b927`](https://github.com/BuckanovNikita/clearml-yolo/commit/f55b92798e144edde6d8876fc34824b946412c54))

- **hooks**: Verify interpreter selection changes
  ([`fae45b7`](https://github.com/BuckanovNikita/clearml-yolo/commit/fae45b71c495246a681ffd134f71dbeb0d6abe15))

- **skills**: Restore archived release-030 evidence bytes
  ([`3be0e9c`](https://github.com/BuckanovNikita/clearml-yolo/commit/3be0e9cce42224fce7c874469cf633ee15edf38f))

### Build System

- **deps**: Require report-generator 0.2.0
  ([`7a93bfc`](https://github.com/BuckanovNikita/clearml-yolo/commit/7a93bfc6e2de8bc6f4716937630710c511e5ff78))

### Chores

- Drop release fixtures and the portable skill stage
  ([`8256676`](https://github.com/BuckanovNikita/clearml-yolo/commit/825667696d7b66b544c4a1bfc064d0fea43b1051))

- Remove documentation-specific tests and checks
  ([`ddb069a`](https://github.com/BuckanovNikita/clearml-yolo/commit/ddb069a312587ee2a353275cdd5f8e34b44b1ff6))

- **hooks**: Scope checks and make releases explicit
  ([`de75c71`](https://github.com/BuckanovNikita/clearml-yolo/commit/de75c711aca8f0e41e5fbb489d726a34b600a5b4))

- **tooling**: Consolidate agent and verification policies
  ([`3014e7f`](https://github.com/BuckanovNikita/clearml-yolo/commit/3014e7fa217de1af66c46d75f1b01fb8e96bb898))

### Code Style

- Apply Ruff formatting
  ([`91756fa`](https://github.com/BuckanovNikita/clearml-yolo/commit/91756fa4661c79854dacd7c827832854dc63e787))

### Documentation

- Clarify domain boundaries and preserve specification meaning
  ([`433a0fe`](https://github.com/BuckanovNikita/clearml-yolo/commit/433a0fe1088ca76a180cb2eb7d3d5e87dc37d599))

- Clarify import contract verification scope
  ([`b761d67`](https://github.com/BuckanovNikita/clearml-yolo/commit/b761d671586abf2f5ac6c41f7e5bd42a7d021e46))

- Consolidate specifications into functional descriptions
  ([`cf1175d`](https://github.com/BuckanovNikita/clearml-yolo/commit/cf1175de9db42bd896e89fadc9350ae543d8df06))

- Define self-contained functional behavior
  ([`d7a44c2`](https://github.com/BuckanovNikita/clearml-yolo/commit/d7a44c21dd381daf1fe30413a36294808dc6c5fe))

- Fix dangling references after spec reset
  ([`74d1037`](https://github.com/BuckanovNikita/clearml-yolo/commit/74d10370027c07da494089fdaa473ce8ed9f0c3c))

- Reconcile contracts after branch consolidation
  ([`ad7b273`](https://github.com/BuckanovNikita/clearml-yolo/commit/ad7b273535eafc59c56ce64f6b9d09a51274eb5c))

- Regenerate customization tutorial HTML
  ([`44e24f2`](https://github.com/BuckanovNikita/clearml-yolo/commit/44e24f2933f490ba26e351ba58c908f75fd3b5fb))

- Remove withdrawn cy-docs status entry
  ([`008ef4d`](https://github.com/BuckanovNikita/clearml-yolo/commit/008ef4d1d817c0f03f4d9c09c72efcb8416aec6a))

- Replace progress records with fresh product specifications
  ([`2938d06`](https://github.com/BuckanovNikita/clearml-yolo/commit/2938d0666d70d0cbdc4d240f26e950cb0b9abda2))

- Restore missing specification guarantees
  ([`7fc8929`](https://github.com/BuckanovNikita/clearml-yolo/commit/7fc8929e9fef994f1d64fa6fd9ffb6987cc14128))

- Restore retained release fixture reference
  ([`d104532`](https://github.com/BuckanovNikita/clearml-yolo/commit/d1045322567be82bdc89003030f9d14de22f038e))

- **bugs**: Record the CY 0.46.2 release and paired queue check
  ([`f547e11`](https://github.com/BuckanovNikita/clearml-yolo/commit/f547e114549d97e5cad07de4ec23405be5b6d4dc))

- **bugs**: Record the unverified post-restart sysmem fallback probe
  ([`303a0ae`](https://github.com/BuckanovNikita/clearml-yolo/commit/303a0ae277b9a3a09b0746abe197b7ecd187e7a9))

- **plans**: Add the verification-from-zero plan and supersede WP1, WP2b and WP4
  ([`1c25bd5`](https://github.com/BuckanovNikita/clearml-yolo/commit/1c25bd59849c5033c6af8aed065b8594ac4c7483))

- **skills**: Move ClearML environment guidance into the project
  ([`1abc844`](https://github.com/BuckanovNikita/clearml-yolo/commit/1abc844fde541c74288b983e6c757be9d1e15586))

- **spec**: Record identity footer verification ledger
  ([`99d5c3c`](https://github.com/BuckanovNikita/clearml-yolo/commit/99d5c3c6938afdb1d15c180b49eaa7f9ea06b6b6))

- **spec**: Specify identity footer for Excel reports
  ([`f746094`](https://github.com/BuckanovNikita/clearml-yolo/commit/f746094e77abf9edc6c0a115f709c5bd702f1190))

### Features

- Remove cy-docs local documentation feature
  ([`9bdaa0a`](https://github.com/BuckanovNikita/clearml-yolo/commit/9bdaa0a2f09c8272080f1992e1f42049b9304ba0))

- **reporting**: Move workbook identity to a linked footer
  ([`2e3e55a`](https://github.com/BuckanovNikita/clearml-yolo/commit/2e3e55a5bf2110e0fc8ce7904efedaa2bc993ff7))

### Refactoring

- Consolidate equivalent import contracts
  ([`daba5ff`](https://github.com/BuckanovNikita/clearml-yolo/commit/daba5ff642814e0a5f77f34d5c7cf09525a6a7f4))

### Testing

- Remove development tooling self-tests
  ([`57a1d1d`](https://github.com/BuckanovNikita/clearml-yolo/commit/57a1d1d0bad0cb871f5a740bd84852708186e75c))

- Remove development tooling self-tests
  ([`2f8a12f`](https://github.com/BuckanovNikita/clearml-yolo/commit/2f8a12f9bc39c6e2b65cacc4c23c85ebd3977817))

- Remove import-linter contract tests
  ([`d680192`](https://github.com/BuckanovNikita/clearml-yolo/commit/d680192b82546cdfb59f9111bd912a318537751f))

- Retain contracts for actual dynamic product imports
  ([`28e3ecd`](https://github.com/BuckanovNikita/clearml-yolo/commit/28e3ecdbaaa5ae41717aee66006eed89c1f1d539))


## v0.46.2 (2026-11-07)

### Bug Fixes

- **estimate**: Keep grouped and nvidia-smi failure evidence in batch trials
  ([`bf5c5f6`](https://github.com/BuckanovNikita/clearml-yolo/commit/bf5c5f686be7289297d02c728a6e622a38e209cd))

### Documentation

- **bugs**: Correct selected-L sampling timings and plan prerequisites
  ([`49b2125`](https://github.com/BuckanovNikita/clearml-yolo/commit/49b21251a6677448a4d869ea71831d7729e86819))

- **bugs**: Diagnose the selected-L telemetry loss as WSL GPU oversubscription
  ([`a6505ad`](https://github.com/BuckanovNikita/clearml-yolo/commit/a6505ad1b4319201f39ac57102d939c272dae57e))

- **bugs**: Record fail-first and post-rebase evidence for the estimate diagnostics fix
  ([`f390fe0`](https://github.com/BuckanovNikita/clearml-yolo/commit/f390fe03e6af8abac8e7769dbfe343e08bc7a665))

- **bugs**: Record that WSL2 CUDA ignores the no-sysmem-fallback policy
  ([`fe7332b`](https://github.com/BuckanovNikita/clearml-yolo/commit/fe7332b0d95c60fc5e9ec5f20938356539e6b931))

- **bugs**: Record the CY 0.46.1 release and paired queue check
  ([`255c69c`](https://github.com/BuckanovNikita/clearml-yolo/commit/255c69c7aa4dc115b0f3f4b335e628d081c48098))

- **bugs**: Record the W6 review and fix its evidence-record findings
  ([`04cc4b2`](https://github.com/BuckanovNikita/clearml-yolo/commit/04cc4b219181d393b97306a3a0f0d994d2326367))

- **plans**: Record landing fixups, retired corp-skills checkouts and T6.2
  ([`ce7e48e`](https://github.com/BuckanovNikita/clearml-yolo/commit/ce7e48ef087966be2a4861c86dfc1c0b85f2cc5b))


## v0.46.1 (2026-11-07)

### Bug Fixes

- **deim**: Rebuild derived DINOv3 checkpoints that fail weights-only unpickling
  ([`96581a4`](https://github.com/BuckanovNikita/clearml-yolo/commit/96581a445eac15841da24f4b4d1134458ca662ad))

### Build System

- **hooks**: Stop on changelog rewrite before heavy checks
  ([`e1f65fa`](https://github.com/BuckanovNikita/clearml-yolo/commit/e1f65faf4ffe81b7008bc7229acbf131bb2eede5))

### Documentation

- **ledger**: Correct WP0 reconciliation per verifier findings
  ([`1a83ff7`](https://github.com/BuckanovNikita/clearml-yolo/commit/1a83ff70ab98c0bbb917dd23f5662e4b8c1e4880))

- **ledger**: Reconcile WP0 boxes with existing evidence
  ([`4e5b50b`](https://github.com/BuckanovNikita/clearml-yolo/commit/4e5b50b5d735a2e0c1df1707a02bf6b5964b50f4))

- **plans**: Address WP6 review verification findings
  ([`29d8030`](https://github.com/BuckanovNikita/clearml-yolo/commit/29d8030ab05b7fefa204b5fa8df17b8fdafec618))

- **plans**: Drop physical multi-GPU verification by user decision
  ([`f8f2c51`](https://github.com/BuckanovNikita/clearml-yolo/commit/f8f2c5191a25439fc423aae76f322e09fab39afe))

- **plans**: Plan completion of remaining work after CY 0.46.0
  ([`be56215`](https://github.com/BuckanovNikita/clearml-yolo/commit/be562156242c56cf399f87e3fda1af8111fce92c))

- **plans**: Record independent review of agent-instruction refactor
  ([`f04bd98`](https://github.com/BuckanovNikita/clearml-yolo/commit/f04bd98cfceb00d7fdeec70f839af88b858ff7e9))

- **plans**: Tick Phase-1 remaining-work boxes after landing WP0, WP6 and WP2a
  ([`2a3a95c`](https://github.com/BuckanovNikita/clearml-yolo/commit/2a3a95c060683340786f3fd7cc0029d987112508))

- **review**: Narrow WP2a verdict scope and add a rules lens
  ([`d288428`](https://github.com/BuckanovNikita/clearml-yolo/commit/d288428dc38c5b2039063e4999bb8b73e74c5490))

- **review**: Record the d084dd2 fix review and the WP2a rules lens
  ([`4428ec7`](https://github.com/BuckanovNikita/clearml-yolo/commit/4428ec72c65828a848b2fe5d8f7123989d2bc519))

- **review**: Record WP2a integrated source review verdicts
  ([`e1973ff`](https://github.com/BuckanovNikita/clearml-yolo/commit/e1973ff12893ac8d471795d64b2a965d2ca0755b))

- **specs**: Record 006 delivery state after CY 0.46.0 release
  ([`55bd2b0`](https://github.com/BuckanovNikita/clearml-yolo/commit/55bd2b09aeba85263c6a6636403d69ed61d0d9a5))

- **specs**: Record 011 commit, release-skip and delivery evidence
  ([`9582e4c`](https://github.com/BuckanovNikita/clearml-yolo/commit/9582e4c3703c3240af8a2789fd931e1d1c68808a))

- **specs**: Record resolved CY 0.46 paired delivery check
  ([`dcf3a39`](https://github.com/BuckanovNikita/clearml-yolo/commit/dcf3a39c61b8c4d4339fdbedae22c809d1932850))


## v0.46.0 (2026-11-06)

### Build System

- Replace verify.py with plain prek hooks and cached pytest
  ([`8a1d5a9`](https://github.com/BuckanovNikita/clearml-yolo/commit/8a1d5a9253458ec9e36b8f444aeebd44b6357fbd))

### Documentation

- Reconcile closure records and record work consolidation
  ([`b07aa33`](https://github.com/BuckanovNikita/clearml-yolo/commit/b07aa33414f574f5045f2487eef2c8f8be5a1620))

- **agents**: Refactor agent instructions and skills to current best practices
  ([`43de5af`](https://github.com/BuckanovNikita/clearml-yolo/commit/43de5af1d2466b15048551075c8dfb76b261c6ee))

### Features

- **batch**: Add forced estimation and official HF DINOv3 weights
  ([`c16dbb1`](https://github.com/BuckanovNikita/clearml-yolo/commit/c16dbb19d0b59df30c173696406a5f76ec1ac768))


## v0.45.1 (2026-11-05)

### Bug Fixes

- Preserve training outcomes and report unavailable counts
  ([`42bff25`](https://github.com/BuckanovNikita/clearml-yolo/commit/42bff25c80db044dc757953b0a4bc071a827cc0a))

### Documentation

- Record batch estimate listing release
  ([`8be76e4`](https://github.com/BuckanovNikita/clearml-yolo/commit/8be76e4faaeeb20305f4b9e3be856d8855fc5609))


## v0.45.0 (2026-11-04)

### Documentation

- Record verified instruction publication
  ([`84166d5`](https://github.com/BuckanovNikita/clearml-yolo/commit/84166d53baf765bfd3e5bd13b89c4135df0f9dcf))

- Standardize shared agent instruction discovery
  ([`3e38d11`](https://github.com/BuckanovNikita/clearml-yolo/commit/3e38d11f374868769a2c6f011905f5699081972a))

### Features

- **batch**: List models without saved estimates
  ([`a89e486`](https://github.com/BuckanovNikita/clearml-yolo/commit/a89e4869b0ee801c28ac31f9d99573d9485ac4e3))


## v0.44.8 (2026-11-02)

### Bug Fixes

- **runtime**: Scope batch worker cleanup to invocation descendants
  ([`2bfe1d8`](https://github.com/BuckanovNikita/clearml-yolo/commit/2bfe1d877e1aa4a62edbaeb371aab27db1ac4030))

### Documentation

- Record native acceptance for batch cleanup release
  ([`1897fac`](https://github.com/BuckanovNikita/clearml-yolo/commit/1897fac7cf55526691a2d86edccd7078e4b567ad))

- Record verified aligned batch release
  ([`73bb044`](https://github.com/BuckanovNikita/clearml-yolo/commit/73bb044c333852f76f849e41b4fd35b7d5db674c))


## v0.44.7 (2026-11-02)

### Bug Fixes

- **batch**: Align automatic search to eight per GPU
  ([`b3c9b39`](https://github.com/BuckanovNikita/clearml-yolo/commit/b3c9b39b003c26152fea54efe8b94651d4d516aa))

### Documentation

- Record cleanup release verification
  ([`6cccd55`](https://github.com/BuckanovNikita/clearml-yolo/commit/6cccd554e30e359a06ac3c1553ed5789b3e4ccf7))


## v0.44.6 (2026-11-01)

### Bug Fixes

- Simplify verification and stabilize native cleanup
  ([`9054b96`](https://github.com/BuckanovNikita/clearml-yolo/commit/9054b960f731f83d336ea242e5dc86ad3b280cbd))

### Documentation

- **weights**: Record DINOv3 publication acceptance
  ([`e82cc49`](https://github.com/BuckanovNikita/clearml-yolo/commit/e82cc49bca1fdb82981bf844897b6f6bdad3a78e))


## v0.44.5 (2026-10-31)

### Bug Fixes

- **weights**: Include licensed DINOv3 in bulk preparation
  ([`d276172`](https://github.com/BuckanovNikita/clearml-yolo/commit/d2761725835dae6fd5d8605308f9ccbe3029e7dc))

### Documentation

- **queue**: Document configurable GPU admission
  ([`ffd294c`](https://github.com/BuckanovNikita/clearml-yolo/commit/ffd294c3ac3240a282f87b76b7f40fa6dd963a44))

- **release**: Record verified batch search publication
  ([`b23952c`](https://github.com/BuckanovNikita/clearml-yolo/commit/b23952c433f2addbbdc981fbed1fd8073602cd01))


## v0.44.4 (2026-10-30)

### Performance Improvements

- **batch**: Accelerate capacity searches across idle GPUs
  ([`80615fe`](https://github.com/BuckanovNikita/clearml-yolo/commit/80615fe4e090beb915950cdc9972e72e04959086))


## v0.44.3 (2026-10-30)

### Bug Fixes

- **batch**: Confirm smaller batches after numerical probe failures
  ([`0cf39a0`](https://github.com/BuckanovNikita/clearml-yolo/commit/0cf39a07e17ba1e4d528dbdde91293fb160afc0f))


## v0.44.2 (2026-10-30)

### Bug Fixes

- **weights**: Persist absolute Ultralytics cache directory
  ([`597985f`](https://github.com/BuckanovNikita/clearml-yolo/commit/597985fa39476b262bc05daa66ee3fb3e468724a))

### Documentation

- **weights**: Record final release and paired verification
  ([`3636404`](https://github.com/BuckanovNikita/clearml-yolo/commit/3636404eafaf0c32312fddb4269b8aad0e2b12eb))


## v0.44.1 (2026-10-30)

### Bug Fixes

- **weights**: Download catalogue only from project releases
  ([`254e988`](https://github.com/BuckanovNikita/clearml-yolo/commit/254e988f4a098a2da7cefa294c4e78d84b0916e4))

### Documentation

- Record weight release and paired verification
  ([`2c494c6`](https://github.com/BuckanovNikita/clearml-yolo/commit/2c494c65cea32cfaccd91a2607333d764b1691ec))


## v0.44.0 (2026-10-29)

### Documentation

- Record CY 0.43.0 release verification
  ([`0b5f3f7`](https://github.com/BuckanovNikita/clearml-yolo/commit/0b5f3f725fd65c760f21ea428faf2bbb5e2b6376))

### Features

- **weights**: Restore catalogue from pinned GitHub releases
  ([`b6fead4`](https://github.com/BuckanovNikita/clearml-yolo/commit/b6fead47f7da17435634a1aa744dd6551b9a5fba))


## v0.43.0 (2026-10-29)

### Documentation

- Record CY 0.42.0 release verification
  ([`f8eb8a3`](https://github.com/BuckanovNikita/clearml-yolo/commit/f8eb8a3c198806c08c0a41161aa4e8034dec0273))

### Features

- Add local Russian configuration reference and tutorials
  ([`6009164`](https://github.com/BuckanovNikita/clearml-yolo/commit/60091649dd71087e5dac2a9a712098eaa5be5de6))


## v0.42.0 (2026-10-29)

### Documentation

- Record CY 0.41.0 release verification
  ([`0037059`](https://github.com/BuckanovNikita/clearml-yolo/commit/0037059dcf8a8ed16582f256b98036480cabd842))

### Features

- Prepare model weights in native discovery caches
  ([`9266772`](https://github.com/BuckanovNikita/clearml-yolo/commit/9266772328422e3f6131144a3b1008327e1d83af))


## v0.41.0 (2026-10-27)

### Documentation

- Confirm verification reuse release delivery
  ([`885b85e`](https://github.com/BuckanovNikita/clearml-yolo/commit/885b85ecfadbdf5c4f53795149e605b842b1d1f9))

- Record verification reuse release evidence
  ([`d0a47a6`](https://github.com/BuckanovNikita/clearml-yolo/commit/d0a47a657e71ea8d818403c8a1b63909455c1c73))

- Require compatible CY and queue releases
  ([`9fd2294`](https://github.com/BuckanovNikita/clearml-yolo/commit/9fd2294ab219c534fcce87b59eea7b56e9d01173))

### Features

- Add batch estimation and native detector workflows
  ([`6ff30fe`](https://github.com/BuckanovNikita/clearml-yolo/commit/6ff30fefd2b5018bbd0c64165841d57d51d567f0))


## v0.40.0 (2026-10-24)

### Documentation

- Record custom augmentation release delivery
  ([`9c3f296`](https://github.com/BuckanovNikita/clearml-yolo/commit/9c3f296f370971436afd8cc300c31034d52dd4dc))

### Refactoring

- Reduce runtime code and reuse release verification
  ([`35dd11c`](https://github.com/BuckanovNikita/clearml-yolo/commit/35dd11c8105b8b3ba97d51a6bb2edabeb8e5996b))

### Breaking Changes

- Remove clearml_yolo.adapters.runtime.supervision; use the active process_tree ownership and
  cancellation APIs.


## v0.39.0 (2026-10-24)

### Documentation

- Record portable training release delivery
  ([`d8a3695`](https://github.com/BuckanovNikita/clearml-yolo/commit/d8a3695eb481cdcf9fd523a17fee53a411bcf514))

### Features

- Support custom Albumentations and mosaic across detector models
  ([`3b95fba`](https://github.com/BuckanovNikita/clearml-yolo/commit/3b95fbaae4bc2440e239e7b01a3c47755475ac8f))


## v0.38.0 (2026-10-23)

### Documentation

- Record Git workspace warning release delivery
  ([`b3bef79`](https://github.com/BuckanovNikita/clearml-yolo/commit/b3bef797c732da74ce1734392d914f89417a59e4))

### Features

- Extract queue and support portable training
  ([`ad6a8ec`](https://github.com/BuckanovNikita/clearml-yolo/commit/ad6a8ec81901801c7bb434beed67405da81551ab))


## v0.37.0 (2026-10-20)

### Documentation

- Record verified ground truth release delivery
  ([`38659b5`](https://github.com/BuckanovNikita/clearml-yolo/commit/38659b5ac60b2665f1315938c752aebb018f59b9))

- Restrict distribution builds to debugging
  ([`3b3bd8f`](https://github.com/BuckanovNikita/clearml-yolo/commit/3b3bd8fa5b727e7387a0604b94b1f755e18ae5b8))

### Features

- **cli**: Warn when experiment launches lack a Git working tree
  ([`a609fd7`](https://github.com/BuckanovNikita/clearml-yolo/commit/a609fd7e8ac5d781b8f418e7dad2986dc80dc225))


## v0.36.0 (2026-10-20)

### Documentation

- Consolidate historical specifications into stage-zero baseline
  ([`228be7f`](https://github.com/BuckanovNikita/clearml-yolo/commit/228be7f4e8184667f39cb1ad797c4b00e6958022))

- Preserve reviewed history before stage-zero cutover
  ([`d74945c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d74945c83dc24094c599388bbcfd5e987daeb9bf))

- Record ground truth and dependency acceptance
  ([`de726d9`](https://github.com/BuckanovNikita/clearml-yolo/commit/de726d94df49155ec381591fe84b77728b55987a))

- Record verified cleanup and baseline delivery
  ([`0340e9c`](https://github.com/BuckanovNikita/clearml-yolo/commit/0340e9c503f495b6515592d1aa1452d4978e21ef))

- **clearml**: Record sequential release verification
  ([`41a4036`](https://github.com/BuckanovNikita/clearml-yolo/commit/41a4036666b2225a4e3029e1695499cf914a5f59))

### Features

- Support ClearML ground truth and complete default dependencies
  ([`a3f4c5a`](https://github.com/BuckanovNikita/clearml-yolo/commit/a3f4c5ac248f03ffe5f58c2d3821a0d16babb29f))

### Refactoring

- Remove orphaned helpers and prepare history baseline
  ([`a7d6815`](https://github.com/BuckanovNikita/clearml-yolo/commit/a7d681503381d70eed645efa267726cc9e2ae21b))


## v0.35.0 (2026-10-19)

### Documentation

- **clearml**: Record integrated release review and native evidence
  ([`b4a8164`](https://github.com/BuckanovNikita/clearml-yolo/commit/b4a8164feb486a3864af2e2cfec96501963c2df0))

- **queue**: Record refresh isolation release verification
  ([`129b94b`](https://github.com/BuckanovNikita/clearml-yolo/commit/129b94b749d7d4bcaf6e82b9a504a141796c7bdc))

### Features

- **clearml**: Publish accurate configuration and complete artifacts earlier
  ([`fd395d3`](https://github.com/BuckanovNikita/clearml-yolo/commit/fd395d34bff7f3128047e5d0c302f2c3f0720b78))

- **clearml**: Stabilize experiment parameters and controller cache identity
  ([`2e4b5f2`](https://github.com/BuckanovNikita/clearml-yolo/commit/2e4b5f2fa3c3e9dc90920af75fe3edb8e346bcd0))


## v0.34.1 (2026-10-19)

### Bug Fixes

- **queue**: Isolate private task refresh failures from monitoring
  ([`ac65f80`](https://github.com/BuckanovNikita/clearml-yolo/commit/ac65f80ec74926edca3a1409d3847dec9902124d))

### Documentation

- **queue**: Record user config and NFS release verification
  ([`7dfa425`](https://github.com/BuckanovNikita/clearml-yolo/commit/7dfa425b204f0687311b707e15293d3361e0f177))


## v0.34.0 (2026-10-16)

### Documentation

- Record readable shared queue delivery
  ([`22c2ec7`](https://github.com/BuckanovNikita/clearml-yolo/commit/22c2ec7511fc9bed17fd91cce2c776153dd4fa63))

### Features

- **queue**: Support user config defaults and NFS coordination
  ([`f64e973`](https://github.com/BuckanovNikita/clearml-yolo/commit/f64e973aaed25b2467615947387c5d115e39d585))


## v0.33.0 (2026-10-16)

### Features

- **queue**: Add readable shared queues and reversible archives
  ([`c3e3f15`](https://github.com/BuckanovNikita/clearml-yolo/commit/c3e3f15c7e907ab86d0bf8ccad703654828b0968))

### Breaking Changes

- **queue**: Queue commands require CY_QUEUE_CONFIG. Scripts consuming mutation output must request
  --json. Configure all users and workers together, retaining existing metadata and coordination
  locations during migration.


## v0.32.1 (2026-10-16)

### Bug Fixes

- Extend ClearML finalization deadline to ten minutes
  ([`d247a2e`](https://github.com/BuckanovNikita/clearml-yolo/commit/d247a2e6f6d179a255ea6caaa5017ac477be8f4c))

### Documentation

- Close unavailable external acceptance by user waiver
  ([`c168e62`](https://github.com/BuckanovNikita/clearml-yolo/commit/c168e62e71536246f2ad9a09af307850d8af3708))

- Record v0.32.0 verification and delivery
  ([`6dd22d3`](https://github.com/BuckanovNikita/clearml-yolo/commit/6dd22d33af394da8d83d48b31c635eb712bd2bb1))

### Testing

- Isolate documentation fixtures from enclosing Git hooks
  ([`0c2e720`](https://github.com/BuckanovNikita/clearml-yolo/commit/0c2e720c0f04860dd5d9582c7893279a58945b21))


## v0.32.0 (2026-10-16)

### Documentation

- Record ClearML metadata release verification
  ([`813ef01`](https://github.com/BuckanovNikita/clearml-yolo/commit/813ef01aa03adc5ec5067baa73131e6ed84718d2))

### Features

- Validate documentation and preserve detection input identity
  ([`bdf21a6`](https://github.com/BuckanovNikita/clearml-yolo/commit/bdf21a63be95151759c58d2d701735b548c4baaa))


## v0.31.1 (2026-10-15)

### Bug Fixes

- **clearml**: Publish and verify task source metadata
  ([`5d89443`](https://github.com/BuckanovNikita/clearml-yolo/commit/5d89443b8e1a8e63d21b3c318b2cab0242c4e418))

### Documentation

- Record ClearML metadata acceptance
  ([`d3538cd`](https://github.com/BuckanovNikita/clearml-yolo/commit/d3538cd075ed6644e3a690f52f2f28c690ab3baa))

- Record GPU control release verification
  ([`fd87b47`](https://github.com/BuckanovNikita/clearml-yolo/commit/fd87b47f5105ab87be91cf373ae04d53173f94e2))


## v0.31.0 (2026-10-15)

### Documentation

- Record queue finalization release verification
  ([`9355693`](https://github.com/BuckanovNikita/clearml-yolo/commit/9355693249ee97fa6e5d51ebfe52ceee6d647293))

### Features

- **queue**: Simplify GPU controls and fence freed reservations
  ([`dcbbc49`](https://github.com/BuckanovNikita/clearml-yolo/commit/dcbbc4903cec07c67ce50cd9b116ea3f6dab8216))

### Testing

- **queue**: Stabilize subprocess readiness checks
  ([`c5b19fb`](https://github.com/BuckanovNikita/clearml-yolo/commit/c5b19fb9f9e2471d77fce91dfd1724dc83935760))

### Breaking Changes

- **queue**: Remove reason, token, force and worker threshold options; public GPU fields use
  physical indexes or short labels instead of full UUIDs.


## v0.30.2 (2026-10-15)

### Bug Fixes

- **queue**: Separate job completion from GPU supervision
  ([`427781f`](https://github.com/BuckanovNikita/clearml-yolo/commit/427781f549dd64ec540a48867aa40226fcc9bd5d))

### Documentation

- Lead with training workflows and separate technical reference
  ([`3ae81a5`](https://github.com/BuckanovNikita/clearml-yolo/commit/3ae81a57a939a1cc7494e3c74c6930692e15358c))

- Record Python compatibility release delivery
  ([`eda01e3`](https://github.com/BuckanovNikita/clearml-yolo/commit/eda01e3bb629e3b610f1a0dcfe4ae74c8c33588b))

- Record queue logging release verification
  ([`1ed8182`](https://github.com/BuckanovNikita/clearml-yolo/commit/1ed818284c87d443a6a56dbbd29b49b157f9263d))

- Record training guide master landing
  ([`932614b`](https://github.com/BuckanovNikita/clearml-yolo/commit/932614ba698dede3ec6405476846ecbbc95f0976))

- Record training guide verification and delivery
  ([`448d25e`](https://github.com/BuckanovNikita/clearml-yolo/commit/448d25ed9b9bb5cac23c11783cef92144af350d8))


## v0.30.1 (2026-10-15)

### Bug Fixes

- Show queue worker activity by default
  ([`d817add`](https://github.com/BuckanovNikita/clearml-yolo/commit/d817adda23cad20a1a62df732042314efeab8dc2))


## v0.30.0 (2026-10-15)

### Documentation

- Record verified GPU controls and usage skill releases
  ([`634f3e2`](https://github.com/BuckanovNikita/clearml-yolo/commit/634f3e23165270a285044aba1016883dc34c43bc))

### Features

- Support Python 3.12.13 through 3.13
  ([`68821e9`](https://github.com/BuckanovNikita/clearml-yolo/commit/68821e90ac85377b68aa4a5ae221b1ca231fe9a5))

### Breaking Changes

- Python 3.12 releases older than 3.12.13 are no longer supported.


## v0.29.0 (2026-10-15)

### Documentation

- Align agent workflow with shared Python lifecycle
  ([`38dada3`](https://github.com/BuckanovNikita/clearml-yolo/commit/38dada3fdd730caf38606aa8c1529cf164f34b6b))

- Maintain portable usage skill with feature changes
  ([`665dfd3`](https://github.com/BuckanovNikita/clearml-yolo/commit/665dfd368718a08be91222ef2131250f37927d55))

- Record GPU controls release delivery and remaining remote acceptance
  ([`a6e431a`](https://github.com/BuckanovNikita/clearml-yolo/commit/a6e431a1395869d39def770d9843e5a556125eb1))

- Record Python workflow alignment delivery
  ([`e1b6346`](https://github.com/BuckanovNikita/clearml-yolo/commit/e1b6346d2666f8bc243d4ff0a26f89a0f1cdbc52))

- Record verified multirun tag release
  ([`cb1eb58`](https://github.com/BuckanovNikita/clearml-yolo/commit/cb1eb5878a8e686d2d1137505ececa4b5bf93558))

### Features

- Add physical GPU controls and DDP regression coverage
  ([`c450411`](https://github.com/BuckanovNikita/clearml-yolo/commit/c450411b6ba7dc0cb4fbde2259cd79f43ffdd2d7))


## v0.28.0 (2026-10-14)

### Documentation

- Record verified shared queue release 0.27.0
  ([`7ae9153`](https://github.com/BuckanovNikita/clearml-yolo/commit/7ae9153dcd5f812ada18a2b0f2bddbf2bb7e49c8))

### Features

- Group multirun tasks with a shared random tag
  ([`e248cc2`](https://github.com/BuckanovNikita/clearml-yolo/commit/e248cc266f61b0d5898ce5f0a01e09fbe5417f44))


## v0.27.0 (2026-10-13)

### Documentation

- Record verified cancellation release 0.26.2
  ([`f342471`](https://github.com/BuckanovNikita/clearml-yolo/commit/f342471eba0adf79328e06901527dfbc75f29aa5))

### Features

- Separate direct execution and add shared GPU queue
  ([`31a5bd5`](https://github.com/BuckanovNikita/clearml-yolo/commit/31a5bd5edc2fe122791005526ae747e7fe5b0401))


## v0.26.2 (2026-10-13)

### Bug Fixes

- Clean up detached model ranks on cancellation
  ([`6e7b7a7`](https://github.com/BuckanovNikita/clearml-yolo/commit/6e7b7a730326f829337e259673cd1d830bdd54c4))

### Documentation

- Record static analysis release 0.26.1
  ([`95f07e1`](https://github.com/BuckanovNikita/clearml-yolo/commit/95f07e17f413c369dad6af7b801a540ac12fa756))


## v0.26.1 (2026-10-13)

### Bug Fixes

- **quality**: Tighten lint gates and decode text explicitly
  ([`b43edf6`](https://github.com/BuckanovNikita/clearml-yolo/commit/b43edf6432921b7d2c0e52d16ef24b9e75e99c04))

### Documentation

- Record verified GPU force release 0.26.0
  ([`99befea`](https://github.com/BuckanovNikita/clearml-yolo/commit/99befeafb3dbff05e1206a4b008ae48d00269bf8))


## v0.26.0 (2026-10-13)

### Documentation

- Record GPU force source delivery verification
  ([`8f92a67`](https://github.com/BuckanovNikita/clearml-yolo/commit/8f92a67d3c273b66e0b066839a64cabe1936f55c))

- Record GPU memory threshold release verification
  ([`90e5a96`](https://github.com/BuckanovNikita/clearml-yolo/commit/90e5a96b6836304997c92ca7406012516e0984d5))

- Record shared extraction acceptance and delivery
  ([`8cead7a`](https://github.com/BuckanovNikita/clearml-yolo/commit/8cead7a932280d4da05115c4269e6691f1540fe9))

- Require module architecture planning and acceptance
  ([`4aef37f`](https://github.com/BuckanovNikita/clearml-yolo/commit/4aef37f6adb04e3a2e2540b0cfc1dda12f7bba84))

- Verify forced GPU execution and release readiness
  ([`d240417`](https://github.com/BuckanovNikita/clearml-yolo/commit/d240417d162600f754c93006762884d6469a0757))

### Features

- **gpu**: Force explicit devices and explain admission decisions
  ([`be587ec`](https://github.com/BuckanovNikita/clearml-yolo/commit/be587ec69e112df25302c03694be8a0ec842a5d1))

### Refactoring

- Share evaluation statistics and workbook implementation
  ([`55dcabd`](https://github.com/BuckanovNikita/clearml-yolo/commit/55dcabd87f002502f59fe55b8910f161be01da62))


## v0.25.0 (2026-10-12)

### Documentation

- Record YAML device serialization release verification
  ([`370d321`](https://github.com/BuckanovNikita/clearml-yolo/commit/370d3211d152ca7eb7fedc1c979be2ef6e5538cf))

### Features

- **gpu**: Make used-memory availability threshold configurable
  ([`1369bf0`](https://github.com/BuckanovNikita/clearml-yolo/commit/1369bf0dbc1f0d6a1b23a517ed1b805d25230683))


## v0.24.2 (2026-10-12)

### Bug Fixes

- **config**: Serialize Hydra device lists as plain containers
  ([`2a6fcdb`](https://github.com/BuckanovNikita/clearml-yolo/commit/2a6fcdbb5c5b5b1f6ff4ad14843c4ff17a6b2ccd))

### Documentation

- Record ownership and Torch compatibility release verification
  ([`25d709b`](https://github.com/BuckanovNikita/clearml-yolo/commit/25d709bc381b4a31f4b5244612be755c151ef513))


## v0.24.1 (2026-10-12)

### Bug Fixes

- **runtime**: Restore file ownership boundaries and allow Torch 2.14
  ([`28b74f7`](https://github.com/BuckanovNikita/clearml-yolo/commit/28b74f72054889c4b0706fecb8983c0ed6196235))

### Documentation

- Record multi-model release verification
  ([`9c0c755`](https://github.com/BuckanovNikita/clearml-yolo/commit/9c0c7557a37edc57a4f31a13a94e7df336d45f5a))


## v0.24.0 (2026-10-12)

### Documentation

- Record runtime isolation release verification
  ([`2114714`](https://github.com/BuckanovNikita/clearml-yolo/commit/2114714c55b0367e38a5925982e30714532ec4d0))

### Features

- **models**: Add DEIMv2, RF-DETR and modern Faster R-CNN backends
  ([`43f9e7d`](https://github.com/BuckanovNikita/clearml-yolo/commit/43f9e7dc85672bbb25f29e6abcb27344201ac443))


## v0.23.0 (2026-10-11)

### Documentation

- Record simultaneous GPU verification failure
  ([`59b5caa`](https://github.com/BuckanovNikita/clearml-yolo/commit/59b5caa2aadef2a25e7a1ad489504e4bc5a96d36))

- Record TRACE release verification
  ([`60738a7`](https://github.com/BuckanovNikita/clearml-yolo/commit/60738a7fb8ce634eef25d53ce23b42b90e2f9232))

### Features

- Restore controlled GPU scheduling and isolate runtime state
  ([`27cec1e`](https://github.com/BuckanovNikita/clearml-yolo/commit/27cec1e0b7684e4a871fe5f848864b23c7d63c95))


## v0.22.0 (2026-10-10)


## v0.21.1 (2026-10-10)

### Bug Fixes

- **report**: Present valid class counts below metric tables
  ([`59c5aad`](https://github.com/BuckanovNikita/clearml-yolo/commit/59c5aad11f5324d03406e80495b5f41f77b50bf5))

### Documentation

- Record CPU DDP verification completion
  ([`ea276cd`](https://github.com/BuckanovNikita/clearml-yolo/commit/ea276cd3bdf8aa1da3cef2d2d2dfec3f0ef1f648))

- Record GPU waiting release completion
  ([`0040f8e`](https://github.com/BuckanovNikita/clearml-yolo/commit/0040f8e8f9fd073a69a2fa8a0cd1052861d781dc))

- Record report layout verification
  ([`29404e5`](https://github.com/BuckanovNikita/clearml-yolo/commit/29404e5a560ee20127d6a57f43b08887ff097288))

### Features

- **observability**: Add readable opt-in TRACE diagnostics
  ([`8ca7d6b`](https://github.com/BuckanovNikita/clearml-yolo/commit/8ca7d6bc37a0a28ba2c53eeb73c0b9d51ab58a99))

### Testing

- Cover native YOLO DDP with CPU ranks
  ([`03df7e7`](https://github.com/BuckanovNikita/clearml-yolo/commit/03df7e7e015f8b5dd34a393ac4270c848299f8a5))


## v0.21.0 (2026-10-10)

### Chores

- Add zombie process listing helper
  ([`3f236ff`](https://github.com/BuckanovNikita/clearml-yolo/commit/3f236ff4f552576f9e0ef5742f77cf89bdc08a09))

### Documentation

- Record clean architecture release verification
  ([`95f560d`](https://github.com/BuckanovNikita/clearml-yolo/commit/95f560d96e31a3eb4aa1c0416518301802f09105))

- Record GPU queue removal verification
  ([`d405e86`](https://github.com/BuckanovNikita/clearml-yolo/commit/d405e86a57496ebc6da916d360acfb5bd10fa344))

### Features

- Replace GPU queue with direct availability waiting
  ([`25e874e`](https://github.com/BuckanovNikita/clearml-yolo/commit/25e874ea33fb3cf033c31421e0700152aca2d773))

### Breaking Changes

- FIFO reservations, queued workers and hydra/launcher=cy_queue are removed. Concurrent commands no
  longer reserve GPU capacity.


## v0.20.0 (2026-10-08)

### Documentation

- Record readable plot release verification
  ([`72334f4`](https://github.com/BuckanovNikita/clearml-yolo/commit/72334f4a1668f1e73719d920593ac4ce4c48824c))

### Features

- Enforce clean architecture and Pandera validation
  ([`493f039`](https://github.com/BuckanovNikita/clearml-yolo/commit/493f0399fc10c2f99ac072335115f754176baa14))

### Breaking Changes

- Python modules moved to the new architecture packages; regenerate saved Hydra configuration and
  pass explicit workflow dependencies.


## v0.19.1 (2026-10-07)

### Bug Fixes

- Group readable current-model evaluation plots
  ([`a6a78e8`](https://github.com/BuckanovNikita/clearml-yolo/commit/a6a78e895cb84a2fc960d4b3f91e8327f2ea3e89))

### Documentation

- Record model identity release verification
  ([`b0ace6e`](https://github.com/BuckanovNikita/clearml-yolo/commit/b0ace6ef97d0166f02d967cd18af511fd8c0e020))


## v0.19.0 (2026-10-07)

### Documentation

- Record error diagnostics release verification
  ([`50c2347`](https://github.com/BuckanovNikita/clearml-yolo/commit/50c234792c768c964c6f9707906c55ddb56d08df))

### Features

- Identify source models on every dashboard and report
  ([`79828ba`](https://github.com/BuckanovNikita/clearml-yolo/commit/79828baecea646f3dbe17b0d69195cf2598fcb45))

### Breaking Changes

- Inputs without stored model provenance require an explicit label.


## v0.18.1 (2026-10-06)

### Bug Fixes

- Preserve actionable error diagnostics across library
  ([`34053b9`](https://github.com/BuckanovNikita/clearml-yolo/commit/34053b9e451c1717f4f06847bb9945761a90720a))

### Documentation

- Record cache deduplication release verification
  ([`52184cd`](https://github.com/BuckanovNikita/clearml-yolo/commit/52184cdf3afe652c4ec22839c9332021f09cfb03))


## v0.18.0 (2026-10-06)

### Documentation

- Clarify release push verification
  ([`4044c72`](https://github.com/BuckanovNikita/clearml-yolo/commit/4044c72870e5940365637373da4420866f2042aa))

- Record local dependency release verification
  ([`4f8b033`](https://github.com/BuckanovNikita/clearml-yolo/commit/4f8b033e8dabe59968448fc61c814ee0f999c0a9))

### Features

- Add safe reflink image cache deduplication command
  ([`d9d6fcd`](https://github.com/BuckanovNikita/clearml-yolo/commit/d9d6fcdf2d1f2a8ea986cf72e6dc2aa70d483497))


## v0.17.1 (2026-10-06)

### Bug Fixes

- **deps**: Use local dependency copies instead of submodules
  ([`5b49ec9`](https://github.com/BuckanovNikita/clearml-yolo/commit/5b49ec9370654607d17ec9def4fdca55e32d9403))

### Documentation

- Record YAML quickstart minor release verification
  ([`2cbbd3b`](https://github.com/BuckanovNikita/clearml-yolo/commit/2cbbd3b6b90e77cdfa99b2ab2eed250951766f63))


## v0.17.0 (2026-10-06)

### Documentation

- Clarify baseline re-inference and FiftyOne inspection
  ([`1ee21e9`](https://github.com/BuckanovNikita/clearml-yolo/commit/1ee21e98b230d8ad281dd7a680776ab11d2bf525))

- Focus on configured cy usage and YAML examples
  ([`5cfa47b`](https://github.com/BuckanovNikita/clearml-yolo/commit/5cfa47b5943e705d3f7ed213c6ff8008fa84d912))

- Focus README on cy quickstart and Ultralytics migration
  ([`952ba62`](https://github.com/BuckanovNikita/clearml-yolo/commit/952ba62686900582f9ea71f9afd49cdb71f5253e))

- Make generated YAML the primary cy workflow
  ([`fef18ba`](https://github.com/BuckanovNikita/clearml-yolo/commit/fef18bad78b739949befea9297048c6d59c3f361))

- Record native FiftyOne evaluation release acceptance
  ([`ae1455c`](https://github.com/BuckanovNikita/clearml-yolo/commit/ae1455cc6d90d7f5eef5793181207593f6a2bb72))

- Simplify Russian quickstart and explain automatic DDP requests
  ([`e057b7c`](https://github.com/BuckanovNikita/clearml-yolo/commit/e057b7c42b5efa0bcfc041b683538c7dae5ab852))


## v0.16.0 (2026-10-06)

### Documentation

- Record evaluation publication release acceptance
  ([`d2ef6c1`](https://github.com/BuckanovNikita/clearml-yolo/commit/d2ef6c1ccfa43367e3fa791f5d00d31934f3f1b4))

### Features

- Publish native FiftyOne evaluation results and reports
  ([`60ab70b`](https://github.com/BuckanovNikita/clearml-yolo/commit/60ab70bf90fffab7747f0f53ab2e0e67ac08b764))


## v0.15.0 (2026-10-05)

### Features

- Publish complete evaluation evidence and interactive plots
  ([`0946121`](https://github.com/BuckanovNikita/clearml-yolo/commit/0946121fd91edecaf873df1a074f8146e46d0480))


## v0.14.4 (2026-10-05)

### Bug Fixes

- **metrics**: Warn and drop invalid prediction geometry
  ([`6cab994`](https://github.com/BuckanovNikita/clearml-yolo/commit/6cab9943da31c0f16be4398df91812be0db6717b))


## v0.14.3 (2026-10-05)

### Bug Fixes

- **compare**: Restore legacy ClearML artifact recovery
  ([`db33015`](https://github.com/BuckanovNikita/clearml-yolo/commit/db33015eb1b5d88050ce6e592002e3abc0b14bd7))


## v0.14.2 (2026-10-05)

### Bug Fixes

- **reports**: Retain metrics for new and deleted classes
  ([`b535aa8`](https://github.com/BuckanovNikita/clearml-yolo/commit/b535aa804bcb40f2b8cb05b9fb42fd874a4df4ee))


## v0.14.1 (2026-10-05)

### Bug Fixes

- **deps**: Require current metrics and report releases
  ([`7af1db6`](https://github.com/BuckanovNikita/clearml-yolo/commit/7af1db6cf19b8d62d5b8529e74169861afe76c81))


## v0.14.0 (2026-10-05)

### Bug Fixes

- Resolve reviewed tracking evaluation and queue defects
  ([`347344d`](https://github.com/BuckanovNikita/clearml-yolo/commit/347344d875013ba11ff4dea89e3a1789c65631c2))

### Documentation

- Use Sol orchestration and refresh GPU changelog
  ([`c7b77b8`](https://github.com/BuckanovNikita/clearml-yolo/commit/c7b77b83abc9b84c7ea21382b97d02e8d795aba4))

### Features

- **gpu**: Add user-wide FIFO experiment queue
  ([`6a55413`](https://github.com/BuckanovNikita/clearml-yolo/commit/6a55413a83c4542bc0721774ad588a22fbddca8f))

### Refactoring

- Remove legacy compatibility paths
  ([`4ca463f`](https://github.com/BuckanovNikita/clearml-yolo/commit/4ca463fc0f3e44cbdf9099f4a46175eca3b984a9))

### Breaking Changes

- Native-only training, historical checkpoint/threshold recovery, comparison overlays and legacy
  cache aliases are no longer supported.


## v0.13.2 (2026-10-02)

### Bug Fixes

- **clearml**: Restore task console logs
  ([`063b670`](https://github.com/BuckanovNikita/clearml-yolo/commit/063b670e3ecb0ee9dca9acaffa83244f40eb76e2))

- **publishing**: Keep visualization failures nonfatal
  ([`772e508`](https://github.com/BuckanovNikita/clearml-yolo/commit/772e50872016b5c84a35379d5da8c1f87a953380))


## v0.13.1 (2026-10-02)

### Bug Fixes

- Narrow workspace cache ownership
  ([`1e4b8db`](https://github.com/BuckanovNikita/clearml-yolo/commit/1e4b8dbc6add0c181067b82112bcf968b9a6a0a8))


## v0.13.0 (2026-10-01)

### Features

- Contain workspace writes and export evaluation evidence as CSV
  ([`eb7fdc6`](https://github.com/BuckanovNikita/clearml-yolo/commit/eb7fdc6b5ba09dadae5bdb12f82745769c25eb1d))

### Testing

- Consolidate redundant regression tests
  ([`bedc3af`](https://github.com/BuckanovNikita/clearml-yolo/commit/bedc3afa0d341e8fbdc520e01f4b0075b3d9f1f4))


## v0.12.0 (2026-09-30)

### Features

- **release**: Generate changelog in commit hooks and releases
  ([`2372b9a`](https://github.com/BuckanovNikita/clearml-yolo/commit/2372b9a558b3fa30a4515ce580ddd4956a5352b1))


## v0.11.0 (2026-09-30)

### Documentation

- Record resolved config upload verification and release
  ([`7f59526`](https://github.com/BuckanovNikita/clearml-yolo/commit/7f5952683fd011517e4d14c858c64f1a54190555))

### Features

- **tracking**: Stream native ClearML training progress
  ([`d96263c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d96263c2444f6d69bd5e862a7acd1c0f01f6061f))


## v0.10.0 (2026-09-30)

### Features

- **config**: Resolve configuration files before ClearML upload
  ([`6aefaa3`](https://github.com/BuckanovNikita/clearml-yolo/commit/6aefaa354e2f20ef05e3d62b7901399548045133))


## v0.9.0 (2026-09-29)

### Features

- **tracking**: Reuse datasets and publish native ClearML models
  ([`589dc4a`](https://github.com/BuckanovNikita/clearml-yolo/commit/589dc4a563e8a767a3cf9b675df66820b0a3c83b))

### Breaking Changes

- **tracking**: Downloadable artifacts now follow the canonical CSV/XLSX inventory; best.pt is
  published as a native ClearML Output Model.


## v0.8.0 (2026-09-29)

### Features

- **config**: Derive task outputs and evaluate all dataset splits
  ([`5cbd93a`](https://github.com/BuckanovNikita/clearml-yolo/commit/5cbd93a07dd598cde788492e41455ff681a6e971))


## v0.7.0 (2026-09-29)

### Features

- **publishing**: Integrate default-enabled FiftyOne review layer
  ([`63fd899`](https://github.com/BuckanovNikita/clearml-yolo/commit/63fd89940303402af3fcd957dcd3cfabb5eea795))


## v0.6.0 (2026-09-29)

### Features

- **config**: Make detection settings explicit across native stages
  ([`a04e17e`](https://github.com/BuckanovNikita/clearml-yolo/commit/a04e17ee466d1bb69fdb2ca01b6ae394e6432a08))

### Breaking Changes

- **config**: Regenerate sparse native configuration examples. Default imgsz is 960, compile and nms
  are enabled, and incomplete native execution mappings are rejected.


## v0.5.0 (2026-09-29)

### Documentation

- Reconcile Spec Kit records with current implementation
  ([`0cdd8d1`](https://github.com/BuckanovNikita/clearml-yolo/commit/0cdd8d1feb7a585693180d9aba8798c7554cca5a))

- Record release GPU verification
  ([`cefcb8c`](https://github.com/BuckanovNikita/clearml-yolo/commit/cefcb8ce70a0f60dedfd4baf9a8d51f694c6204e))

### Features

- **training**: Train from ground-truth CSV with local NDJSON and flat datasets
  ([`ef7c6d9`](https://github.com/BuckanovNikita/clearml-yolo/commit/ef7c6d9d4118431a4716dc40ae9372960b664f72))


## v0.4.0 (2026-09-28)

### Documentation

- Record verified 0.3.0 publication
  ([`9f0475c`](https://github.com/BuckanovNikita/clearml-yolo/commit/9f0475c7815331bebd1b724a61e289766001a3af))

### Features

- **config**: Adopt native Ultralytics Hydra groups
  ([`23f8645`](https://github.com/BuckanovNikita/clearml-yolo/commit/23f864510abe0dc5a8d90546954f7e1dc670577d))

- **release**: Automate local semantic version tags
  ([`17cd5d5`](https://github.com/BuckanovNikita/clearml-yolo/commit/17cd5d5b6f4e0596302393b9ba4539b95529af03))


## v0.3.0 (2026-09-28)

### Bug Fixes

- Refuse a cfg file that is not a set of parameters
  ([`ac12bb6`](https://github.com/BuckanovNikita/clearml-yolo/commit/ac12bb6a19933145ba74cbc264c64e12d53f8bfd))

### Chores

- Finalize environment cleanup and metrics update
  ([`a5c80eb`](https://github.com/BuckanovNikita/clearml-yolo/commit/a5c80ebf04298299b588bb11fcee8110c7dad8cf))

- Upgrade ultralytics to 8.4.126 and re-sync the parameter files
  ([`12bd025`](https://github.com/BuckanovNikita/clearml-yolo/commit/12bd02567c9400a54b04886606b0972d7b7052c2))

### Documentation

- Describe the ClearML stand as the agents' target and the run-tag conventions
  ([`bae3454`](https://github.com/BuckanovNikita/clearml-yolo/commit/bae34547ac01a458120789d9bb47c46c9d29971e))

- Say that a run names its ultralytics file by path
  ([`988bb3e`](https://github.com/BuckanovNikita/clearml-yolo/commit/988bb3e4e5c8e8423d22a35ce8c3dc1e9b7b1ed9))

- **skills**: Clarify ClearML run contracts
  ([`ee512de`](https://github.com/BuckanovNikita/clearml-yolo/commit/ee512de50e1721c2ffab9ef6dbeaacb59d8d4a53))

### Features

- Deliver clearml-yolo 0.3.0 workflow
  ([`93ef462`](https://github.com/BuckanovNikita/clearml-yolo/commit/93ef462faac0a5929e4b48d64730c3bf53d110be))

- Keep the albumentations pipeline in the ClearML experiment
  ([`c81a696`](https://github.com/BuckanovNikita/clearml-yolo/commit/c81a6962214946df638a66e7a2e810c9817e1e3a))

- Load a custom albumentations pipeline from JSON
  ([`ddfc332`](https://github.com/BuckanovNikita/clearml-yolo/commit/ddfc33252582947d6592cb3e76b18471fe21445a))

- Name an ultralytics file by path instead of mounting a group
  ([`12511bd`](https://github.com/BuckanovNikita/clearml-yolo/commit/12511bd425cdc75ff24321d2cecab5995551eaee))

- Restore config examples and prepare 0.3.0 release
  ([`f52bcb0`](https://github.com/BuckanovNikita/clearml-yolo/commit/f52bcb09e9c2ff5da183e9edfc4388e660fc20c7))

- **agent**: Source the ClearML stand identity and mint a run tag for agent runs
  ([`f961ad6`](https://github.com/BuckanovNikita/clearml-yolo/commit/f961ad6b3d5ef12702fa460b236decf5ab06b22f))

- **cy**: Honour a queue wait deadline and derive the ClearML project from the run tag
  ([`d695fff`](https://github.com/BuckanovNikita/clearml-yolo/commit/d695fff0029ce825f5716707737ad30cc8b081d2))

### Testing

- **pipeline**: Write the ground truth the baseline check runs behind
  ([`f2730a1`](https://github.com/BuckanovNikita/clearml-yolo/commit/f2730a1ea070c4cb504afcb58ac235c942ada8c5))


## v0.2.0 (2026-08-19)

### Bug Fixes

- Detect GPU occupancy on WSL, where NVML names nobody
  ([`6b82a3b`](https://github.com/BuckanovNikita/clearml-yolo/commit/6b82a3b7b75b0e845be45238e859f70c50a22f8e))

- Hand one card to one run, and give every run its own folder
  ([`7ef1c10`](https://github.com/BuckanovNikita/clearml-yolo/commit/7ef1c10ab4d633d4b9535aef24167bdb5c5247da))

- Harden the ClearML comparison report against odd frames
  ([#6](https://github.com/BuckanovNikita/clearml-yolo/pull/6),
  [`567cb3b`](https://github.com/BuckanovNikita/clearml-yolo/commit/567cb3b2b85b0c9544b176fc6c5d9a4d49d16dc7))

- Honour a named device at every stage, and name the precision outright
  ([`bd41291`](https://github.com/BuckanovNikita/clearml-yolo/commit/bd41291abb90dd740205d4af564fe9a309c8c9a5))

- Keep p-values exact and reject drifting excluded columns
  ([#2](https://github.com/BuckanovNikita/clearml-yolo/pull/2),
  [`b1c1b0d`](https://github.com/BuckanovNikita/clearml-yolo/commit/b1c1b0d8d2a0e5c5035c556784f4a59ad99ec13d))

- Name the exclusion reasons and the pooled verdict honestly
  ([`288afa8`](https://github.com/BuckanovNikita/clearml-yolo/commit/288afa8e8fa06e406f5a64b2f4b567851c9c1d80))

- Never let a missing methodology value render as nan
  ([#2](https://github.com/BuckanovNikita/clearml-yolo/pull/2),
  [`b1c1b0d`](https://github.com/BuckanovNikita/clearml-yolo/commit/b1c1b0d8d2a0e5c5035c556784f4a59ad99ec13d))

- Read the pinned comparison contract, and count hypotheses not classes
  ([#6](https://github.com/BuckanovNikita/clearml-yolo/pull/6),
  [`567cb3b`](https://github.com/BuckanovNikita/clearml-yolo/commit/567cb3b2b85b0c9544b176fc6c5d9a4d49d16dc7))

- Refuse a run that cannot finish, before it trains for an hour
  ([`f63f4a7`](https://github.com/BuckanovNikita/clearml-yolo/commit/f63f4a71e575def97c0fbda6d293634d7caba9ca))

- Reject a named checkpoint a run is about to train over
  ([`bb44fda`](https://github.com/BuckanovNikita/clearml-yolo/commit/bb44fda4c47325a15041feea14df67bb9927528f))

- Reject ground truth a name collision would silently merge
  ([#5](https://github.com/BuckanovNikita/clearml-yolo/pull/5),
  [`8221d23`](https://github.com/BuckanovNikita/clearml-yolo/commit/8221d23c7fae3d20d5a6c6f3a51eb57b9153f6fa))

- Reject index labels that cannot carry the match-record join
  ([#4](https://github.com/BuckanovNikita/clearml-yolo/pull/4),
  [`d4402d6`](https://github.com/BuckanovNikita/clearml-yolo/commit/d4402d6097fb5594f5210313c3172064418a4b85))

- Reject missing detection flags instead of reading them as detected
  ([#1](https://github.com/BuckanovNikita/clearml-yolo/pull/1),
  [`5bef976`](https://github.com/BuckanovNikita/clearml-yolo/commit/5bef97682d3406a0aedc88deded62298d61716f8))

- Resolve stage sub-configs to plain Python in the pipeline
  ([`d889f1c`](https://github.com/BuckanovNikita/clearml-yolo/commit/d889f1c6f90a736fe878b339d668c9fe4f63f142))

- Say so when NVML refuses to name the processes on a card
  ([`1d085ea`](https://github.com/BuckanovNikita/clearml-yolo/commit/1d085eaeb455f9e60cbafac22e0e69c9c394e46b))

- Size the batch on the card a stage was handed, not only on one it found
  ([`94a084e`](https://github.com/BuckanovNikita/clearml-yolo/commit/94a084eb25f7af4e090118e772b2ce5a59c9c549))

- Speed inference up by decoding off the main thread, not by batching
  ([`e2a70ff`](https://github.com/BuckanovNikita/clearml-yolo/commit/e2a70ffcc5ea334401a10a03cfde244601685474))

- Stop Hydra's defaults list reaching a task as a keyword argument
  ([`5cac098`](https://github.com/BuckanovNikita/clearml-yolo/commit/5cac098326e77df12149dd6bfb09ba0228cad7d8))

- Stop the comparison from resolving both sides to one model
  ([`c2f685e`](https://github.com/BuckanovNikita/clearml-yolo/commit/c2f685ea17a5cf5cc09850f7b9d3953f1e71fdb1))

- Stop the comparison reusing another checkpoint's predictions
  ([`0269998`](https://github.com/BuckanovNikita/clearml-yolo/commit/0269998163861ff9be824b15b720d3d00ace01ec))

### Chores

- Drop the obsolete augmentation fixture from .gitignore
  ([`8550424`](https://github.com/BuckanovNikita/clearml-yolo/commit/8550424f35fbfe2d3cf4331fcfaa24da3da95f19))

- Hold the layering with import contracts, and tighten ruff and mypy
  ([`15636d1`](https://github.com/BuckanovNikita/clearml-yolo/commit/15636d1b2acc60a6cab755b3f15d3ccecbb56428))

- Release 0.2.0
  ([`6931e10`](https://github.com/BuckanovNikita/clearml-yolo/commit/6931e1043b40aabcfb4784e320642f37ffeec6f4))

### Documentation

- Anchor the drift-prone references this pass introduced
  ([`01e0f73`](https://github.com/BuckanovNikita/clearml-yolo/commit/01e0f73119fbbe6b49f3cdeb659eee8b444059b2))

- Describe the manifest source and what dropping the decode-ahead cost
  ([`10317e0`](https://github.com/BuckanovNikita/clearml-yolo/commit/10317e0b88e8ce9893ecd1baf09d6c5b630d1bf2))

- Describe the shared keys, the new artifact names and the decode-ahead
  ([`e7f84a6`](https://github.com/BuckanovNikita/clearml-yolo/commit/e7f84a6357cfc34a920dae593df56a652483492e))

- Describe the ultralytics parameter files and their null rule
  ([`cff2870`](https://github.com/BuckanovNikita/clearml-yolo/commit/cff2870d31c30a0de53550a6fbe0eba81f529403))

- Design ultralytics params as a config group of their own
  ([`6693ed4`](https://github.com/BuckanovNikita/clearml-yolo/commit/6693ed481ccbc73888eb478c7a5ed32c5d2518bb))

- Document waiting, the reserve, cy-compare and the config folder
  ([`a01ba3b`](https://github.com/BuckanovNikita/clearml-yolo/commit/a01ba3b8db48a93c035c808154ab230b2b249a09))

- Drop the secure-shell pointer now that auto mode handles permissions
  ([`8cf8934`](https://github.com/BuckanovNikita/clearml-yolo/commit/8cf8934c8011f4493adf15e0b2202dfb59574e02))

- Hand each stage its shared values from code, not by interpolation
  ([`f178c52`](https://github.com/BuckanovNikita/clearml-yolo/commit/f178c528cfb6bda24628ddacd6914074b06da996))

- Make the commands run, and name where a first run breaks
  ([`daaa12d`](https://github.com/BuckanovNikita/clearml-yolo/commit/daaa12d991d93e61d5b9c38f1c5ed89aaf0d640a))

- Name the prod model, the resolution and the split check once
  ([`5941330`](https://github.com/BuckanovNikita/clearml-yolo/commit/59413301f0c1c0e95a09f62eb5d8a8226642510f))

- Name what a run produces, not how much of it there was
  ([`da2b2a8`](https://github.com/BuckanovNikita/clearml-yolo/commit/da2b2a823db195542569d25f5d1a9c046b6ccc05))

- Pin the end state of a ClearML run to what one actually produced
  ([`5482121`](https://github.com/BuckanovNikita/clearml-yolo/commit/5482121e2e71619d68c449a4a2a6c6bfbd980ed6))

- Pin the predict confidence the key-union test cannot see
  ([`d34ff98`](https://github.com/BuckanovNikita/clearml-yolo/commit/d34ff983943a7f1da8f6e539d84356fa4a9093d7))

- Plan the move from interpolations to values handed over in code
  ([`777063e`](https://github.com/BuckanovNikita/clearml-yolo/commit/777063ef670ad19a4fc76b81ac92dc4bcb48abfb))

- Record what implementation changed about the design
  ([`c02082e`](https://github.com/BuckanovNikita/clearml-yolo/commit/c02082e6317079b5d9d05672c66b45baa94a200a))

- Say that compile and FP16 are on by default here, off upstream
  ([`2efe918`](https://github.com/BuckanovNikita/clearml-yolo/commit/2efe918bdce8aa4ec02853950f82dbb886d5c925))

- Say that the run hands each stage its shared values
  ([`22aa56b`](https://github.com/BuckanovNikita/clearml-yolo/commit/22aa56b5ac5c46f3ecb110e2c2800936669c96a9))

- Say that two plain runs split seven and one, not evenly
  ([`4d52fc9`](https://github.com/BuckanovNikita/clearml-yolo/commit/4d52fc9ca913c2540cf67b2355291e758cd2f9bf))

- Say what the full tests are here, and check the tools before trusting them
  ([`91cd97b`](https://github.com/BuckanovNikita/clearml-yolo/commit/91cd97b52dbd3d2b3aa2efb46d31102bdcb1a127))

- Say what the two card bounds mean and where force gets you
  ([`705ef6c`](https://github.com/BuckanovNikita/clearml-yolo/commit/705ef6c4169273311cffa710dfdeb8fde1a16933))

- Say where a run now refuses, and where it keeps the resolution it used
  ([`ff78c92`](https://github.com/BuckanovNikita/clearml-yolo/commit/ff78c92361af6a3e34556a3d6ed0b113a7b92be8))

- Say where the batch comes from and what it moves
  ([`ca3e5cb`](https://github.com/BuckanovNikita/clearml-yolo/commit/ca3e5cb4a0f4c708df512ad5739311205a295e73))

- Say which run a card and a folder belong to
  ([`a08c583`](https://github.com/BuckanovNikita/clearml-yolo/commit/a08c58392760337d494f6fb9fc6ecaeede72a088))

- Show the command-line form Hydra actually accepts
  ([`f7885e8`](https://github.com/BuckanovNikita/clearml-yolo/commit/f7885e83fd584135477e56d382e9ccd72c8546f2))

- Tell an old config folder's owner to re-dump it too
  ([`c6a9f9d`](https://github.com/BuckanovNikita/clearml-yolo/commit/c6a9f9d2fbf773dbba424dde47c15824c7e49ad0))

### Features

- Add significance tests for per-class model comparison
  ([#1](https://github.com/BuckanovNikita/clearml-yolo/pull/1),
  [`5bef976`](https://github.com/BuckanovNikita/clearml-yolo/commit/5bef97682d3406a0aedc88deded62298d61716f8))

- Bootstrap a confidence interval for the recall delta too
  ([#1](https://github.com/BuckanovNikita/clearml-yolo/pull/1),
  [`5bef976`](https://github.com/BuckanovNikita/clearml-yolo/commit/5bef97682d3406a0aedc88deded62298d61716f8))

- Build the digital-metrics ground truth from a YOLO dataset yaml
  ([#5](https://github.com/BuckanovNikita/clearml-yolo/pull/5),
  [`8221d23`](https://github.com/BuckanovNikita/clearml-yolo/commit/8221d23c7fae3d20d5a6c6f3a51eb57b9153f6fa))

- Give auto_gpu a floor, a ceiling and one batch
  ([`9fc9a32`](https://github.com/BuckanovNikita/clearml-yolo/commit/9fc9a32b14dd94905458e577ba1a00f8676f7cb1))

- Give every run its own folder, and a queue that arbitrates the cards
  ([`e211e88`](https://github.com/BuckanovNikita/clearml-yolo/commit/e211e8873be8c131f299d7bcdb92156ecdc1067d))

- Give the comparison, the ground truth and the defaults a way in
  ([`900f097`](https://github.com/BuckanovNikita/clearml-yolo/commit/900f0979094b7e35f13a266e5fc8b38c9a17d67b))

- Give ultralytics a parameter file of its own, with every key visible
  ([`44c3cd3`](https://github.com/BuckanovNikita/clearml-yolo/commit/44c3cd3bcc00717441207acb2ac7cdf7991c7f5e))

- Hydra-zen apps for YOLO training, metrics and model comparison
  ([`e4ec105`](https://github.com/BuckanovNikita/clearml-yolo/commit/e4ec105b98cb531f49f68aa9bf64fa13b761a5fe))

- Make the comparison the last stage of the pipeline
  ([`3610720`](https://github.com/BuckanovNikita/clearml-yolo/commit/36107204703c7d4ca08156c888b0021369507034))

- Minimal model-comparison workbook ([#2](https://github.com/BuckanovNikita/clearml-yolo/pull/2),
  [`b1c1b0d`](https://github.com/BuckanovNikita/clearml-yolo/commit/b1c1b0d8d2a0e5c5035c556784f4a59ad99ec13d))

- Name each shared value once, batch inference, show progress
  ([`f0e428c`](https://github.com/BuckanovNikita/clearml-yolo/commit/f0e428c8f0e130d95630b109944d77639b87e628))

- Patch ultralytics to recognise every albumentations transform type
  ([`6e048c5`](https://github.com/BuckanovNikita/clearml-yolo/commit/6e048c546658fafa0bacd9299385e109966e5e23))

- Publish the model comparison to ClearML readably
  ([#6](https://github.com/BuckanovNikita/clearml-yolo/pull/6),
  [`567cb3b`](https://github.com/BuckanovNikita/clearml-yolo/commit/567cb3b2b85b0c9544b176fc6c5d9a4d49d16dc7))

- Re-infer the previous model on the current test split
  ([#3](https://github.com/BuckanovNikita/clearml-yolo/pull/3),
  [`f088bfc`](https://github.com/BuckanovNikita/clearml-yolo/commit/f088bfc7b71e2bfbe0ea785c9032f4079c84f646))

- Readable ClearML reporting for the model comparison
  ([#6](https://github.com/BuckanovNikita/clearml-yolo/pull/6),
  [`567cb3b`](https://github.com/BuckanovNikita/clearml-yolo/commit/567cb3b2b85b0c9544b176fc6c5d9a4d49d16dc7))

- Reconcile custom albumentations with ultralytics' own augmentations
  ([`d7366e3`](https://github.com/BuckanovNikita/clearml-yolo/commit/d7366e37637864585092529815a7a0a5f22c0fdb))

- Refuse the resolution a run cannot honour, and record the one it used
  ([`bcfb53f`](https://github.com/BuckanovNikita/clearml-yolo/commit/bcfb53fd1e7fa7b2cf9898be27ea2fb6fad5363c))

- Run inference from a ClearML task, on a device it waited for
  ([`fe68cda`](https://github.com/BuckanovNikita/clearml-yolo/commit/fe68cdaaed8e74cb4dd5984afa7244bab9eef0cb))

- Score a split at frozen per-class thresholds
  ([#4](https://github.com/BuckanovNikita/clearml-yolo/pull/4),
  [`d4402d6`](https://github.com/BuckanovNikita/clearml-yolo/commit/d4402d6097fb5594f5210313c3172064418a4b85))

- Significance tests for per-class model comparison
  ([#1](https://github.com/BuckanovNikita/clearml-yolo/pull/1),
  [`5bef976`](https://github.com/BuckanovNikita/clearml-yolo/commit/5bef97682d3406a0aedc88deded62298d61716f8))

- Size the batch from the model and the card, once, for every stage
  ([`08d9db1`](https://github.com/BuckanovNikita/clearml-yolo/commit/08d9db1c0b15f399e9932d43a17e5bd6221219b6))

- Train in mixed precision with torch.compile, and drop the deprecated half flag
  ([`5fec9d6`](https://github.com/BuckanovNikita/clearml-yolo/commit/5fec9d6464628241c7acf46a02fe26b3df9dace4))

- Turn on half precision and torch.compile on CUDA by default
  ([`1792e84`](https://github.com/BuckanovNikita/clearml-yolo/commit/1792e840bb0207a451a049fd29b0100747ca5e8c))

- Wait for GPUs and reserve one for other runs' inference
  ([`cfd669c`](https://github.com/BuckanovNikita/clearml-yolo/commit/cfd669c21f8ed1d571ec6c8c083b64164e93d5b0))

- Write the minimal model-comparison workbook
  ([#2](https://github.com/BuckanovNikita/clearml-yolo/pull/2),
  [`b1c1b0d`](https://github.com/BuckanovNikita/clearml-yolo/commit/b1c1b0d8d2a0e5c5035c556784f4a59ad99ec13d))

### Refactoring

- Find both sides of the report with one lookup
  ([`963bdfc`](https://github.com/BuckanovNikita/clearml-yolo/commit/963bdfc577ce4b883281c28a533d8b59ce28bd9a))

- Forward each stage's config whole, and name a baseline once per run
  ([`af8d8c5`](https://github.com/BuckanovNikita/clearml-yolo/commit/af8d8c51829747cd77311151401585ac9106f254))

- Hand each stage the values the run decided
  ([`0dc3b59`](https://github.com/BuckanovNikita/clearml-yolo/commit/0dc3b59aaa033eaa349b6b15f88cdc32b343fe57))

- Lead the headline value names with the direction
  ([#6](https://github.com/BuckanovNikita/clearml-yolo/pull/6),
  [`567cb3b`](https://github.com/BuckanovNikita/clearml-yolo/commit/567cb3b2b85b0c9544b176fc6c5d9a4d49d16dc7))

- Let a stage declare only what it alone decides
  ([`c39ee7a`](https://github.com/BuckanovNikita/clearml-yolo/commit/c39ee7a6db9f0beb974858af021f8c737494e417))

- Let ultralytics do the batching, decoding and path attribution
  ([`ea08f6b`](https://github.com/BuckanovNikita/clearml-yolo/commit/ea08f6b6a1bb46513e13cfcf2ba68f21bde7e3b6))

- Name the run layout where training decides it
  ([`c61adf4`](https://github.com/BuckanovNikita/clearml-yolo/commit/c61adf49760df358a613f796e1f26886ef0d0741))

### Testing

- Keep the GPU suite off the real machine
  ([`fea116f`](https://github.com/BuckanovNikita/clearml-yolo/commit/fea116f9176f1040dba160a711031032717b4261))

- Keep the mirrored bootstrap case off the p-value floor
  ([#1](https://github.com/BuckanovNikita/clearml-yolo/pull/1),
  [`5bef976`](https://github.com/BuckanovNikita/clearml-yolo/commit/5bef97682d3406a0aedc88deded62298d61716f8))

- Name the mirrored bootstrap frames by their strength
  ([#1](https://github.com/BuckanovNikita/clearml-yolo/pull/1),
  [`5bef976`](https://github.com/BuckanovNikita/clearml-yolo/commit/5bef97682d3406a0aedc88deded62298d61716f8))

- Pin each rung of the batch ladder and the resolution it runs at
  ([`462dd5a`](https://github.com/BuckanovNikita/clearml-yolo/commit/462dd5a970187c185911ae85ca97a97d37b14e5e))

- Pin the baseline with the report switched off
  ([`9fea658`](https://github.com/BuckanovNikita/clearml-yolo/commit/9fea65855153d84b49a26b1ca199a4a176b279fd))

- Pin the iou_prior recall-denominator invariant
  ([#4](https://github.com/BuckanovNikita/clearml-yolo/pull/4),
  [`d4402d6`](https://github.com/BuckanovNikita/clearml-yolo/commit/d4402d6097fb5594f5210313c3172064418a4b85))

- Pin the run directory the file and the code both name
  ([`cf08ef6`](https://github.com/BuckanovNikita/clearml-yolo/commit/cf08ef683ecc50f560d74d701c1d247ac2794399))

- Pin the shared config keys and the batched predictor
  ([`97ef1d5`](https://github.com/BuckanovNikita/clearml-yolo/commit/97ef1d5ec27ea08cd49ced2d3606bf7dcf751807))

- Pin the split, the settling pass, the release and the seizure
  ([`c6122ef`](https://github.com/BuckanovNikita/clearml-yolo/commit/c6122ef0fc24cc1ba44dfed859e04282e38b9a4c))

- Pin the two gaps the parity check let through
  ([`797f094`](https://github.com/BuckanovNikita/clearml-yolo/commit/797f094adc657c8a0a4d6c55201490c9e6357472))
