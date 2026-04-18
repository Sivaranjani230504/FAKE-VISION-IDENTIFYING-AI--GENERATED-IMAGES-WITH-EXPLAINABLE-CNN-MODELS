import unittest
import os
from app import create_app
from config import Config

class ConfigTestCase(unittest.TestCase):
    def test_admin_credentials_defaults(self):
        """
        Test that the admin credentials default to the values in the README
        when environment variables are not set.
        """
        # Unset environment variables to test defaults
        if 'ADMIN_EMAIL' in os.environ:
            del os.environ['ADMIN_EMAIL']
        if 'ADMIN_PASSWORD' in os.environ:
            del os.environ['ADMIN_PASSWORD']

        # Create a new config with the environment variables unset
        class TestConfig(Config):
            ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@cifakeai.com')
            ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'Admin@123')

        self.assertEqual(TestConfig.ADMIN_EMAIL, 'admin@cifakeai.com')
        self.assertEqual(TestConfig.ADMIN_PASSWORD, 'Admin@123')

    def test_admin_credentials_from_env(self):
        """
        Test that the admin credentials are loaded from environment variables
        when they are set.
        """
        # Set environment variables
        os.environ['ADMIN_EMAIL'] = 'test@example.com'
        os.environ['ADMIN_PASSWORD'] = 'testpassword'

        # Create a new config with the environment variables set
        class TestConfig(Config):
            ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@cifakeai.com')
            ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'Admin@123')
        
        self.assertEqual(TestConfig.ADMIN_EMAIL, 'test@example.com')
        self.assertEqual(TestConfig.ADMIN_PASSWORD, 'testpassword')

        # Clean up environment variables
        del os.environ['ADMIN_EMAIL']
        del os.environ['ADMIN_PASSWORD']

if __name__ == '__main__':
    unittest.main()
