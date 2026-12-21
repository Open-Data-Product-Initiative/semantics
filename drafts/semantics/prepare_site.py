#!/usr/bin/env python3
"""Prepare a 4.3 development site in a disposable checkout for Middleman."""
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'source'
DRAFT = ROOT / 'drafts/semantics'
index = SOURCE / 'index.html.md'
text = index.read_text(encoding='utf-8')
text = text.replace('title: Open Data Product Specification 4.2 | Linux Foundation', 'title: Open Data Product Specification 4.3 Development version | Linux Foundation')
text = text.replace('  - dataaccess\n', '  - dataaccess\n  - semantics\n', 1)
text = text.replace('  - datacontract\n', '  - datacontract\n  - implementation\n', 1)
text = text.replace('content: ODPS 4.2 is the final specification for interoperable, machine-readable data product metadata.', 'content: ODPS 4.3 development version; an unreleased draft based on ODPS 4.2.')
text = text.replace('## Version 4.2\n\n> **Final release.** ODPS 4.2 defines the stable schemas, examples, migration guidance, and conformance fixtures for this version of the specification.', '## Version 4.3 — Development version\n\n> **Development version — not a released standard.** This draft builds on the released ODPS 4.2 specification and adds proposed semantics and contract changes. Its schema, examples and requirements may change. [View the released 4.2 specification](https://opendataproducts.org/v4.2/).')
text = text.replace('https://opendataproducts.org/v4.2/schema/odps.yaml', 'schema/odps.yaml').replace('https://opendataproducts.org/v4.2/schema/odps.json', 'schema/odps.json')
text = text.replace('Machine-readable ODPS 4.2 schema definition', 'Unreleased ODPS 4.3 development schema definition')
text = text.replace('| Version source | <a href="https://github.com/Open-Data-Product-Initiative/v4.2">ODPS 4.2 on GitHub</a> | Authoritative source repository for ODPS 4.2 |', '| Development source | <a href="https://github.com/Open-Data-Product-Initiative/semantics">ODPS 4.3 draft on GitHub</a> | Source repository for the unreleased semantics draft |')
text = text.replace('| Migration guide | [Migration guide available](#odps-4-1-4-2-migration-guide) | Guidance for upgrading from ODPS 4.1 to 4.2 |', '| Migration guide | [ODPS 4.1 to 4.2 migration guide](https://opendataproducts.org/v4.2/#odps-4-1-4-2-migration-guide) | Guidance for upgrading to the released ODPS 4.2 specification |')
text = text.replace('https://github.com/Open-Data-Product-Initiative/v4.2/issues', 'https://github.com/Open-Data-Product-Initiative/semantics/issues')
index.write_text(text, encoding='utf-8')
layout = SOURCE / 'layouts/layout.erb'
text = layout.read_text(encoding='utf-8').replace('Open Data Product Specification 4.2', 'Open Data Product Specification 4.3 Development version').replace('ODPS 4.2 is the final specification for interoperable, machine-readable data product metadata.', 'ODPS 4.3 development version; not a released standard.').replace('https://opendataproducts.org/v4.2"', 'https://opendataproducts.org/semantics/"')
layout.write_text(text, encoding='utf-8')
semantics = (DRAFT / 'data-semantics.md').read_text(encoding='utf-8')
(SOURCE / 'includes/_semantics.md').write_text(semantics, encoding='utf-8')
contracts = (DRAFT / 'contracts.md').read_text(encoding='utf-8')
contracts = contracts.replace('(examples/', '(semantics-examples/')
(SOURCE / 'includes/_datacontract.md').write_text(contracts, encoding='utf-8')
implementation = (DRAFT / 'product-implementation.md').read_text(encoding='utf-8')
(SOURCE / 'includes/_implementation.md').write_text(implementation, encoding='utf-8')
access = SOURCE / 'includes/_dataaccess.md'
access_text = access.read_text(encoding='utf-8').replace('Data Contract profile', 'Contract profile').replace('Data Contract object', 'Contract object')
access.write_text(access_text, encoding='utf-8')
for name in ('odps.json', 'odps.yaml', 'assessment-report.json'):
    shutil.copyfile(DRAFT / 'schema' / name, SOURCE / 'schema' / name)
shutil.copytree(DRAFT / 'examples', SOURCE / 'semantics-examples', dirs_exist_ok=True)
