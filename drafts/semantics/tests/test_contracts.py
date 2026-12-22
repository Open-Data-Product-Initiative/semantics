import copy
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import jsonschema
import yaml

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]


class ContractsDraftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads((HERE / 'schema/odps.json').read_text())
        cls.baseline = json.loads((ROOT / 'source/schema/odps.json').read_text())
        cls.validator = jsonschema.Draft202012Validator(cls.schema, format_checker=jsonschema.FormatChecker())
        cls.example = yaml.safe_load((HERE / 'examples/fluid-and-odcs.yaml').read_text())

    def test_schema_and_yaml_representation(self):
        jsonschema.Draft202012Validator.check_schema(self.schema)
        self.assertEqual(self.schema, yaml.safe_load((HERE / 'schema/odps.yaml').read_text()))

    def test_examples_and_data_access_binding(self):
        for path in (HERE / 'examples/fluid-and-odcs.yaml', HERE / 'examples/odcs-and-fluid.yaml'):
            with self.subTest(path=path.name):
                doc = yaml.safe_load(path.read_text())
                self.validator.validate(doc)
                pointer = doc['product']['dataAccess']['default']['contract']['$ref']
                self.assertTrue(pointer.startswith('#/product/contract/'))
                name = pointer.removeprefix('#/product/contract/').replace('~1', '/').replace('~0', '~')
                self.assertIn(name, doc['product']['contract'])

    def test_access_and_pricing_bind_distinct_contract_build_profiles(self):
        doc = yaml.safe_load((HERE / 'examples/contract-build-profiles.yaml').read_text())
        self.validator.validate(doc)
        product = doc['product']
        standard = product['contract']['default']
        premium = product['contract']['premium']
        self.assertNotEqual(standard['buildURL'], premium['buildURL'])
        for name in ('default', 'premium'):
            self.assertEqual(product['dataAccess'][name]['contract']['$ref'],
                             f'#/product/contract/{name}')
        plans = product['pricingPlans']['declarative']['en']
        self.assertEqual([p['access']['$ref'] for p in plans],
                         ['#/product/dataAccess/default', '#/product/dataAccess/premium'])

    def test_build_fields_are_defined_only_in_contract_profile(self):
        properties = self.schema['$defs']['Contract']['properties']
        product_properties = self.schema['properties']['product']['properties']
        for field in ('buildURL', 'hashType', 'checksum'):
            with self.subTest(field=field):
                self.assertIn(field, properties)
                self.assertNotIn(field, product_properties)

    def test_42_profiles_require_version_migration_when_present(self):
        doc = yaml.safe_load((ROOT / 'tests/fixtures/schema-conformance/v4.2-migrated-contract.yml').read_text())
        self.assertFalse(self.validator.is_valid(doc))
        profile = doc['product']['contract']['default']
        profile['version'] = profile.pop('contractVersion')
        profile['url'] = profile.pop('contractURL')
        doc['version'] = '4.3'
        self.validator.validate(doc)

    def test_complete_contract_examples_validate(self):
        for path in sorted((HERE / 'examples/contracts').glob('*.yml')):
            with self.subTest(path=path.name):
                example = yaml.safe_load(path.read_text())
                if 'product' in example:
                    self.validator.validate(example)
                else:
                    doc = copy.deepcopy(self.example)
                    doc['product']['contract'] = example
                    doc['product'].pop('dataAccess', None)
                    self.validator.validate(doc)

    def test_scope_is_optional_and_not_implied_by_type(self):
        doc = copy.deepcopy(self.example)
        del doc['product']['contract']['default']['scope']
        doc['product']['contract']['ordersData']['scope'] = 'product'
        self.validator.validate(doc)

    def test_invalid_scope_type_and_extra_property_are_rejected(self):
        for key, value in [('scope', 'dataAccess'), ('type', 'unknown'), ('scpoe', 'data')]:
            with self.subTest(key=key):
                doc = copy.deepcopy(self.example)
                doc['product']['contract']['default'][key] = value
                self.assertFalse(self.validator.is_valid(doc))

    def test_checksum_pair_requires_artifact_url_and_matching_digest_length(self):
        for algorithm, digits in [('SHA-256', 64), ('SHA-384', 96), ('SHA-512', 128)]:
            doc = copy.deepcopy(self.example)
            target = doc['product']['contract']['default']
            target['hashType'] = algorithm
            target['checksum'] = 'a' * digits
            with self.subTest(algorithm=algorithm):
                self.validator.validate(doc)
                target['checksum'] = 'a' * (digits - 1)
                self.assertFalse(self.validator.is_valid(doc))
                target['checksum'] = 'g' * digits
                self.assertFalse(self.validator.is_valid(doc))
        for missing in ('hashType', 'checksum', 'buildURL'):
            doc = copy.deepcopy(self.example)
            del doc['product']['contract']['default'][missing]
            with self.subTest(missing=missing):
                self.assertFalse(self.validator.is_valid(doc))
        doc = copy.deepcopy(self.example)
        doc['product']['contract']['default']['hashType'] = 'MD5'
        self.assertFalse(self.validator.is_valid(doc))
        doc = copy.deepcopy(self.example)
        del doc['product']['contract']['default']['hashType']
        del doc['product']['contract']['default']['checksum']
        self.validator.validate(doc)

    def test_build_reference_is_independent_of_contract_url(self):
        doc = copy.deepcopy(self.example)
        profile = doc['product']['contract']['default']
        del profile['url']
        self.validator.validate(doc)
        del profile['hashType']
        del profile['checksum']
        self.validator.validate(doc)  # buildURL can be published without a digest
        del profile['buildURL']
        self.validator.validate(doc)  # existing profiles need no build reference

    def test_build_url_must_be_a_uri(self):
        doc = copy.deepcopy(self.example)
        doc['product']['contract']['default']['buildURL'] = 'not a uri'
        self.assertFalse(self.validator.is_valid(doc))

    def test_contract_url_cannot_substitute_for_build_url_with_checksum(self):
        doc = copy.deepcopy(self.example)
        del doc['product']['contract']['default']['buildURL']
        self.assertFalse(self.validator.is_valid(doc))

    def test_only_version_is_accepted(self):
        doc = copy.deepcopy(self.example)
        profile = doc['product']['contract']['default']
        self.assertEqual(profile['version'], '0.7.7')
        self.validator.validate(doc)
        profile['contractVersion'] = profile.pop('version')
        self.assertFalse(self.validator.is_valid(doc))

    def test_only_url_is_accepted(self):
        doc = copy.deepcopy(self.example)
        profile = doc['product']['contract']['default']
        self.validator.validate(doc)
        profile['contractURL'] = profile.pop('url')
        self.assertFalse(self.validator.is_valid(doc))

    def test_default_and_reference_object_rules_are_preserved(self):
        doc = copy.deepcopy(self.example)
        del doc['product']['contract']['default']
        self.assertFalse(self.validator.is_valid(doc))
        doc = copy.deepcopy(self.example)
        doc['product']['dataAccess']['default']['contract']['scope'] = 'data'
        self.assertFalse(self.validator.is_valid(doc))

    def test_semantics_remains_available(self):
        self.assertIn('semantics', self.schema['properties']['product']['properties'])
        self.assertIn('semantics', self.schema['$defs']['DataAccessItem']['properties'])
        self.assertIn('SemanticObject', self.schema['$defs'])

    def test_site_stages_contract_spec_and_examples(self):
        with tempfile.TemporaryDirectory() as temp:
            staged = Path(temp)
            shutil.copytree(ROOT / 'source', staged / 'source')
            shutil.copytree(HERE, staged / 'drafts/semantics')
            subprocess.run([sys.executable, str(staged / 'drafts/semantics/prepare_site.py')], check=True)
            page = (staged / 'source/includes/_datacontract.md').read_text()
            index = (staged / 'source/index.html.md').read_text()
            self.assertNotIn('  - migration\n', index)
            self.assertIn('  - migration43\n', index)
            migration = (staged / 'source/includes/_migration43.md').read_text()
            self.assertIn('ODPS 4.2 → 4.3 Migration Guide', migration)
            self.assertIn('contractVersion', migration)
            self.assertIn('contractURL', migration)
            self.assertNotIn('## Compatibility', page)
            self.assertNotIn('ODPS 4.1 to 4.2 migration guide', index)
            self.assertIn('FLUID', page)
            self.assertIn('scope', page)
            self.assertEqual(page.count('```yaml'), 2)
            self.assertIn('type: ODCS', page)
            self.assertIn('type: FLUID', page)
            self.assertIn('external profile package', page)
            self.assertIn('buildURL: https://example.org/builds/nested-events.tgz', page)
            self.assertIn('hashType: SHA-256', page)
            self.assertIn("#/product/contract/ordersData", page)
            for snippet in re.findall(r'```yaml\s*\n(.*?)```', page, re.DOTALL):
                for excerpt in yaml.safe_load_all(snippet):
                    doc = copy.deepcopy(self.example)
                    doc['product'].pop('contract', None)
                    doc['product'].pop('dataAccess', None)
                    doc['product'].update(excerpt['product'])
                    self.validator.validate(doc)

            self.assertTrue((staged / 'source/semantics-examples/contract-build-profiles.yaml').is_file())
            self.assertTrue((staged / 'source/semantics-examples/fluid-and-odcs.yaml').is_file())
            self.assertTrue((staged / 'source/semantics-examples/contracts/contract-profiles.yml').is_file())
            self.assertIn('Contract profile', (staged / 'source/includes/_dataaccess.md').read_text())

    def test_contract_schema_keeps_existing_profile_fields(self):
        old = self.baseline['$defs']['Contract']['properties']
        new = self.schema['$defs']['Contract']['properties']
        self.assertEqual(set(old) - set(new), {'contractVersion', 'contractURL'})
        self.assertIn('version', new)
        self.assertEqual(new['type']['enum'], ['ODCS', 'DCS', 'FLUID'])
        self.assertEqual(new['scope']['enum'], ['data', 'product'])


if __name__ == '__main__':
    unittest.main()
