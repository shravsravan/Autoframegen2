"""
Configuration templates for different frameworks
"""

class ConfigTemplates:
    """Configuration file templates"""
    
    def get_config_template(self):
        """Get the main configuration template"""
        return '''"""
Configuration settings for testing framework
"""
import os

class Config:
    """Main configuration class"""
    
    def __init__(self):
        self.settings = {
            # Base URL for testing
            'base_url': os.getenv('BASE_URL', 'http://localhost:8000'),
            
            # Browser settings
            'browser': os.getenv('BROWSER', 'chrome'),
            'headless': os.getenv('HEADLESS', 'true').lower() == 'true',
            
            # Test data
            'test_data_path': os.getenv('TEST_DATA_PATH', 'tests/data'),
            
            # Timeouts
            'implicit_wait': int(os.getenv('IMPLICIT_WAIT', '10')),
            'explicit_wait': int(os.getenv('EXPLICIT_WAIT', '30')),
            
            # Database (if needed)
            'db_host': os.getenv('DB_HOST', 'localhost'),
            'db_port': int(os.getenv('DB_PORT', '5432')),
            'db_name': os.getenv('DB_NAME', 'testdb'),
            'db_user': os.getenv('DB_USER', 'testuser'),
            'db_password': os.getenv('DB_PASSWORD', 'testpass'),
            
            # API settings
            'api_base_url': os.getenv('API_BASE_URL', 'http://localhost:8000/api'),
            'api_timeout': int(os.getenv('API_TIMEOUT', '30')),
            
            # Reports
            'report_path': os.getenv('REPORT_PATH', 'reports'),
            
            # Parallel execution
            'parallel_workers': int(os.getenv('PARALLEL_WORKERS', '4')),
            
            # Environment
            'environment': os.getenv('TEST_ENV', 'development'),
            
            # Logging
            'log_level': os.getenv('LOG_LEVEL', 'INFO'),
            'log_file': os.getenv('LOG_FILE', 'tests.log')
        }
    
    def get(self, key, default=None):
        """Get configuration value"""
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """Set configuration value"""
        self.settings[key] = value
    
    def get_browser_config(self):
        """Get browser-specific configuration"""
        browser_configs = {
            'chrome': {
                'options': [
                    '--disable-gpu',
                    '--no-sandbox',
                    '--disable-dev-shm-usage',
                    '--disable-extensions',
                    '--disable-infobars'
                ],
                'headless_options': ['--headless'] if self.get('headless') else []
            },
            'firefox': {
                'options': [
                    '--disable-gpu',
                    '--no-sandbox'
                ],
                'headless_options': ['--headless'] if self.get('headless') else []
            }
        }
        
        browser = self.get('browser', 'chrome')
        return browser_configs.get(browser, browser_configs['chrome'])
    
    def get_environment_config(self):
        """Get environment-specific configuration"""
        env_configs = {
            'development': {
                'base_url': 'http://localhost:8000',
                'api_base_url': 'http://localhost:8000/api',
                'debug': True
            },
            'staging': {
                'base_url': 'https://staging.example.com',
                'api_base_url': 'https://staging.example.com/api',
                'debug': False
            },
            'production': {
                'base_url': 'https://example.com',
                'api_base_url': 'https://example.com/api',
                'debug': False
            }
        }
        
        env = self.get('environment', 'development')
        return env_configs.get(env, env_configs['development'])

# Global config instance
config = Config()
'''
