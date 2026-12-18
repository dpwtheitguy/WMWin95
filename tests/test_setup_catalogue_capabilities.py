"""Design metadata cannot authorize an unimplemented Windows Setup control."""
import unittest
from win95lx.control_panel.addremove_preferences import Catalogue
from win95lx.control_panel.setup_components import Binding, pilot_catalogue


class SetupCatalogueCapabilities(unittest.TestCase):
    def catalogue(self):
        return Catalogue.from_data({'schema_version': 1, 'features': [{
            'id': 'desktop.unbound', 'label': 'Desktop option',
            'group': 'desktop', 'user_selectable': True,
            'global_binding': 'accepted', 'implementation': 'implemented',
            'apply_mode': 'live',
        }]})

    def test_claimed_acceptance_does_not_enable_unbound_control(self):
        component = self.catalogue().components[0]
        self.assertFalse(component.available)
        self.assertTrue(component.reason)

    def test_verified_package_binding_enables_only_its_own_leaf(self):
        catalogue = pilot_catalogue(self.catalogue(), Binding(), True, '')
        by_id = {component.id: component for component in catalogue.components}
        self.assertFalse(by_id['desktop.unbound'].available)
        self.assertTrue(by_id['components.diagnostics'].available)

    def test_unavailable_package_binding_retains_specific_reason(self):
        catalogue = pilot_catalogue(self.catalogue(), Binding(), False,
                                    'Package information is unavailable.')
        component = next(c for c in catalogue.components
                         if c.id == 'components.diagnostics')
        self.assertFalse(component.available)
        self.assertEqual(component.reason, 'Package information is unavailable.')


if __name__ == '__main__':
    unittest.main()
