import os
from datetime import datetime
from config_templates import ConfigTemplates
from framework_templates import (
    JavaTemplate,
    DotNetTemplate,
    JavaScriptTemplate,
    RubyTemplate,
    GoTemplate,
    PythonTemplate,
    PhpTemplate,
    KotlinTemplate,
    SwiftTemplate,
    RustTemplate
)

class FrameworkGenerator:

    def generate_template(self, language: str):
        """
        Return an in-memory mapping {relative_path: content, ...} for the selected language.
        - Supports common aliases (js/node, c#/dotnet).
        - For .NET, you can pick runner via self.selections['dotnet_runner'] in {'nunit','mstest'}.
        """
        if not language:
            raise ValueError("Language must be provided.")

        text = language.strip().lower()

        # normalize common aliases
        aliases = {
            "js": "javascript",
            "node": "javascript",
            "node.js": "javascript",
            "c#": "dotnet",
            "csharp": "dotnet",
            ".net": "dotnet",
            "dotnet": "dotnet",
        }
        lang = aliases.get(text, text)

        # choose template callable per language
        # (no structural changes; uses your existing template classes)
        def _dotnet_selector():
            runner = (getattr(self, "selections", {}) or {}).get("dotnet_runner", "nunit").lower()
            if runner == "mstest":
                return DotNetTemplate.get_mstest_template()
            # default to nunit
            return DotNetTemplate.get_nunit_template()

        mapping = {
            "python": lambda: PythonTemplate.get_pytest_template(),
            "java": lambda: JavaTemplate.get_junit_template(),
            "dotnet": _dotnet_selector,
            "javascript": lambda: JavaScriptTemplate.get_jest_template(),
            "ruby": lambda: RubyTemplate.get_rspec_template(),
            "go": lambda: GoTemplate.get_testing_template(),
            "php": lambda: PhpTemplate.get_phpunit_template(),
            "kotlin": lambda: KotlinTemplate.get_junit_template(),
            "swift": lambda: SwiftTemplate.get_xctest_template(),
            "rust": lambda: RustTemplate.get_cargo_template(),
        }

        if lang not in mapping:
            supported = ", ".join(sorted(mapping.keys()))
            raise ValueError(f"Unsupported language: {language}. Supported: {supported}")

        files = mapping[lang]()  # call the selected template factory

        if not isinstance(files, dict) or not files:
            raise RuntimeError(f"No files produced for language '{language}'")

        # normalize path separators (helpful when zipping on Windows)
        normalized = {p.replace("\\", "/"): content for p, content in files.items()}
        return normalized

    def save_framework(self, language: str, output_dir: str):
        """
        Save generated template files to the specified output directory.
        """
        template = self.generate_template(language)
        for path, content in template.items():
            file_path = os.path.join(output_dir, path)
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(content)
        return output_dir

    def __init__(self, selections=None):
        self.selections = selections or {}
        self.config_templates = ConfigTemplates()

        # Language mappings
        self.supported_languages = {
            'python': 'Python',
            'java': 'Java',
            'dotnet': '.NET (C#)',
            'javascript': 'JavaScript/Node.js',
            'ruby': 'Ruby',
            'go': 'Go',
            'php': 'PHP',
            'kotlin': 'Kotlin',
            'swift': 'Swift',
            'rust': 'Rust'
        }

        # Framework mappings by language
        self.language_frameworks = {
            'python': {
                'functional': {
                    'pytest': 'PyTest',
                    'unittest': 'unittest',
                    'robotframework': 'Robot Framework',
                    'behave': 'Behave (BDD)',
                    'playwright_python': 'Playwright',
                    'playwright_mcp': 'Playwright with MCP (Model Context Protocol)'
                },
                'non_functional': {
                    'locust': 'Locust (Load Testing)',
                    'jmeter': 'JMeter (Performance Testing)',
                    'selenium_performance': 'Selenium Performance Testing',
                    'security_templates': 'Security Test Templates'
                }
            },
            'java': {
                'functional': {
                    'junit': 'JUnit 5',
                    'testng': 'TestNG',
                    'spock': 'Spock Framework',
                    'cucumber_java': 'Cucumber (BDD)',
                    'playwright_java': 'Playwright',
                    'playwright_mcp_java': 'Playwright with MCP (Model Context Protocol)'
                },
                'non_functional': {
                    'jmeter': 'Apache JMeter',
                    'gatling': 'Gatling',
                    'selenium_java': 'Selenium WebDriver'
                }
            },
            'dotnet': {
                'functional': {
                    'mstest': 'MSTest',
                    'nunit': 'NUnit',
                    'xunit': 'xUnit.net',
                    'specflow': 'SpecFlow (BDD)',
                    'playwright_dotnet': 'Playwright'
                },
                'non_functional': {
                    'nunit_perf': 'NUnit Performance',
                    'selenium_dotnet': 'Selenium .NET'
                }
            },
            'javascript': {
                'functional': {
                    'jest': 'Jest',
                    'mocha': 'Mocha',
                    'jasmine': 'Jasmine',
                    'cypress': 'Cypress',
                    'playwright': 'Playwright',
                    'playwright_mcp': 'Playwright with MCP (Model Context Protocol)'
                },
                'non_functional': {
                    'artillery': 'Artillery',
                    'k6': 'k6 Performance Testing'
                }
            },
            'ruby': {
                'functional': {
                    'rspec': 'RSpec',
                    'minitest': 'Minitest',
                    'cucumber_ruby': 'Cucumber Ruby'
                },
                'non_functional': {
                    'capybara': 'Capybara Web Testing'
                }
            },
            'go': {
                'functional': {
                    'go_test': 'Go Testing Package',
                    'testify': 'Testify',
                    'ginkgo': 'Ginkgo BDD'
                },
                'non_functional': {
                    'vegeta': 'Vegeta Load Testing'
                }
            },
            'rust': {
                'functional': {
                    'cargo_test': 'Cargo Test (Built-in)',
                    'rstest': 'RSTest',
                    'proptest': 'PropTest (Property Testing)',
                    'cucumber_rust': 'Cucumber Rust (BDD)'
                },
                'non_functional': {
                    'criterion': 'Criterion (Benchmarking)',
                    'tokio_test': 'Tokio Test (Async Testing)'
                }
            },
            'php': {
                'functional': {
                    'phpunit': 'PHPUnit',
                    'codeception': 'Codeception',
                    'behat': 'Behat (BDD)',
                    'pest': 'Pest PHP'
                },
                'non_functional': {
                    'jmeter_php': 'Apache JMeter',
                    'blackfire': 'Blackfire Performance Testing'
                }
            },
            'kotlin': {
                'functional': {
                    'junit_kotlin': 'JUnit 5 (Kotlin)',
                    'kotest': 'Kotest',
                    'spek': 'Spek Framework',
                    'mockk': 'MockK Testing'
                },
                'non_functional': {
                    'gatling_kotlin': 'Gatling (Kotlin)',
                    'kotlinx_benchmark': 'Kotlinx Benchmark'
                }
            },
            'swift': {
                'functional': {
                    'xctest': 'XCTest (Built-in)',
                    'quick_nimble': 'Quick & Nimble',
                    'swiftcheck': 'SwiftCheck (Property Testing)'
                },
                'non_functional': {
                    'xctest_performance': 'XCTest Performance Testing',
                    'swift_benchmark': 'Swift Benchmark'
                }
            }
        }

        # Keep backward compatibility
        self.functional_frameworks = self.language_frameworks.get(
            'python', {}).get('functional', {})
        self.non_functional_frameworks = self.language_frameworks.get(
            'python', {}).get('non_functional', {})

    def generate_structure_preview(self):
        """Generate a preview of the project structure"""
        selected_language = self.selections.get('language', 'python')

        structure = {
            'name': self.get_project_name(),
            'type': 'folder',
            'children': []
        }

        # Add language-specific basic structure
        basic_files = self.get_language_basic_files(selected_language)
        for filename, content in basic_files.items():
            structure['children'].append({
                'name': filename,
                'type': 'file',
                'content': content
            })

        # Get the current language frameworks
        current_frameworks = self.language_frameworks.get(
            selected_language, {})
        functional_frameworks = current_frameworks.get('functional', {})
        non_functional_frameworks = current_frameworks.get(
            'non_functional', {})

        # Add framework-specific folders
        functional = self.selections.get('functional_frameworks', [])
        non_functional = self.selections.get('non_functional_frameworks', [])

        # Find the appropriate test folder based on language
        if selected_language == 'java':
            # For Java, tests go in src/test/java
            src_folder = next(
                (item
                 for item in structure['children'] if item['name'] == 'src'),
                None)
            if src_folder:
                test_folder = next((item for item in src_folder['children']
                                    if item['name'] == 'test'), None)
                if test_folder:
                    tests_folder = next((item
                                         for item in test_folder['children']
                                         if item['name'] == 'java'), None)
                    if not tests_folder:
                        test_folder['children'].append({
                            'name': 'java',
                            'type': 'folder',
                            'children': []
                        })
                        tests_folder = test_folder['children'][-1]
                else:
                    src_folder['children'].append({
                        'name':
                        'test',
                        'type':
                        'folder',
                        'children': [{
                            'name': 'java',
                            'type': 'folder',
                            'children': []
                        }]
                    })
                    tests_folder = src_folder['children'][-1]['children'][0]
            else:
                # Fallback: create basic test structure
                structure['children'].append({
                    'name': 'tests',
                    'type': 'folder',
                    'children': []
                })
                tests_folder = structure['children'][-1]
        elif selected_language == 'ruby':
            tests_folder = next(
                (item
                 for item in structure['children'] if item['name'] == 'spec'),
                None)
            if not tests_folder:
                structure['children'].append({
                    'name': 'spec',
                    'type': 'folder',
                    'children': []
                })
                tests_folder = structure['children'][-1]
        elif selected_language == 'dotnet':
            tests_folder = next(
                (item
                 for item in structure['children'] if item['name'] == 'tests'),
                None)
            if not tests_folder:
                structure['children'].append({
                    'name': 'tests',
                    'type': 'folder',
                    'children': []
                })
                tests_folder = structure['children'][-1]
        else:
            # Default for Python, JavaScript, Go, etc.
            tests_folder = next(
                (item
                 for item in structure['children'] if item['name'] == 'tests'),
                None)
            if not tests_folder:
                structure['children'].append({
                    'name': 'tests',
                    'type': 'folder',
                    'children': []
                })
                tests_folder = structure['children'][-1]

        # Language-specific test file extensions
        file_extensions = {
            'python': '.py',
            'java': '.java',
            'dotnet': '.cs',
            'javascript': '.js',
            'ruby': '.rb',
            'go': '.go',
            'rust': '.rs',
            'php': '.php',
            'kotlin': '.kt',
            'swift': '.swift'
        }
        ext = file_extensions.get(selected_language, '.py')

        if functional and tests_folder:

            functional_folder = {
                'name': 'functional',
                'type': 'folder',
                'children': []
            }

            for fw in functional:
                test_files = []
                if selected_language == 'java':
                    test_files = [{
                        'name': f'{fw.title()}Test{ext}',
                        'type': 'file'
                    }]
                elif selected_language == 'dotnet':
                    test_files = [{
                        'name': f'{fw.title()}Test{ext}',
                        'type': 'file'
                    }]
                else:
                    test_files = [{
                        'name': f'test_{fw}_sample{ext}',
                        'type': 'file'
                    }]
                    if fw == 'pytest':
                        test_files.append({
                            'name': 'conftest.py',
                            'type': 'file'
                        })

                functional_folder['children'].append({
                    'name': f'{fw}_tests',
                    'type': 'folder',
                    'children': test_files
                })

            tests_folder['children'].append(functional_folder)

        if non_functional and tests_folder:

            non_functional_folder = {
                'name': 'non_functional',
                'type': 'folder',
                'children': []
            }

            for fw in non_functional:
                test_files = []
                if selected_language == 'java':
                    test_files = [{
                        'name': f'{fw.title()}Test{ext}',
                        'type': 'file'
                    }]
                elif selected_language == 'dotnet':
                    test_files = [{
                        'name': f'{fw.title()}Test{ext}',
                        'type': 'file'
                    }]
                else:
                    test_files = [{
                        'name': f'{fw}_sample{ext}',
                        'type': 'file'
                    }]

                non_functional_folder['children'].append({
                    'name': f'{fw}_tests',
                    'type': 'folder',
                    'children': test_files
                })

            tests_folder['children'].append(non_functional_folder)

        # Add advanced options folders
        advanced_options = self.selections.get('advanced_options', [])

        if 'page_object_model' in advanced_options:
            structure['children'].append({
                'name':
                'page_objects',
                'type':
                'folder',
                'children': [{
                    'name': 'base_page.py',
                    'type': 'file'
                }, {
                    'name': 'login_page.py',
                    'type': 'file'
                }]
            })

        if 'ci_cd_integration' in advanced_options:
            structure['children'].extend([{
                'name':
                '.github',
                'type':
                'folder',
                'children': [{
                    'name': 'workflows',
                    'type': 'folder',
                    'children': [{
                        'name': 'ci.yml',
                        'type': 'file'
                    }]
                }]
            }, {
                'name': 'Jenkinsfile',
                'type': 'file'
            }])

        # Add reporting structure if selected
        reporting_framework = self.selections.get('reporting_framework', '')
        if reporting_framework:
            reports_children = []
            
            if reporting_framework == 'allure':
                reports_children = [
                    {'name': 'allure-results', 'type': 'folder', 'children': [{'name': '.gitkeep', 'type': 'file'}]},
                    {'name': 'allure-report', 'type': 'folder', 'children': [{'name': '.gitkeep', 'type': 'file'}]}
                ]
                # Add generation script
                if selected_language == 'python':
                    structure['children'].append({'name': 'generate_allure_report.py', 'type': 'file'})
                elif selected_language == 'java':
                    structure['children'].append({'name': 'generate-allure-report.sh', 'type': 'file'})
                    
            elif reporting_framework == 'extent':
                reports_children = [
                    {'name': 'extent-reports', 'type': 'folder', 'children': [{'name': '.gitkeep', 'type': 'file'}]},
                    {'name': 'screenshots', 'type': 'folder', 'children': [{'name': '.gitkeep', 'type': 'file'}]}
                ]
            
            structure['children'].append({
                'name': 'reports',
                'type': 'folder',
                'children': reports_children
            })

        # Add Docker support if enabled
        settings = self.selections.get('settings', {})
        if settings.get('docker_support'):
            structure['children'].extend([{
                'name': 'Dockerfile',
                'type': 'file'
            }, {
                'name': 'docker-compose.yml',
                'type': 'file'
            }])

        return structure

    def generate_complete_project(self):
        """Generate all project files with content"""
        project_files = {}
        selected_language = self.selections.get('language', 'python')
        functional = self.selections.get('functional_frameworks', [])
        non_functional = self.selections.get('non_functional_frameworks', [])
        frameworks = {
            'functional': functional,
            'non_functional': non_functional
        }

        # Generate README.md
        project_files['README.md'] = self._generate_readme()

        # Generate requirements.txt
        project_files['requirements.txt'] = self._generate_requirements(
            selected_language, frameworks)

        # Generate config files
        project_files[
            'config/config.py'] = self.config_templates.get_config_template()
        project_files['config/__init__.py'] = ''

        # Generate utility files
        project_files['utils/__init__.py'] = ''
        project_files['utils/helpers.py'] = self._generate_helpers(
            selected_language)

        # Generate functional test files with language-specific paths and extensions
        file_extensions = {
            'python': '.py',
            'java': '.java',
            'dotnet': '.cs',
            'javascript': '.js',
            'ruby': '.rb',
            'go': '.go'
        }
        ext = file_extensions.get(selected_language, '.py')

        # Language-specific test folder mapping
        test_folder_mapping = {
            'python': 'tests',
            'java': 'src/test/java',
            'dotnet': 'tests',
            'javascript': 'tests',
            'ruby': 'spec',
            'go': 'tests',
            'rust': 'tests',
            'php': 'tests',
            'kotlin': 'src/test/kotlin',
            'swift': 'Tests'
        }
        base_test_path = test_folder_mapping.get(selected_language, 'tests')

        # Generate reporting configuration if selected
        reporting_framework = self.selections.get('reporting_framework', '')
        if reporting_framework:
            self._add_reporting_files(project_files, selected_language, reporting_framework)
            self._add_reporting_structure(project_files, selected_language, reporting_framework)

        # Generate functional test files
        for framework in functional:
            framework_path = f'{base_test_path}/functional/{framework}_tests'
            if selected_language == 'python':
                project_files[f'{framework_path}/__init__.py'] = ''

            # Use language-specific test file naming
            if selected_language == 'java':
                test_filename = f'{framework.title()}Test{ext}'
            elif selected_language == 'dotnet':
                test_filename = f'{framework.title()}Test{ext}'
            elif selected_language == 'go':
                test_filename = f'{framework}_test{ext}'
            elif selected_language == 'rust':
                test_filename = f'{framework}_test{ext}'
            else:
                test_filename = f'test_{framework}_sample{ext}'

            project_files[
                f'{framework_path}/{test_filename}'] = self._generate_functional_test(
                    framework, selected_language)

            if framework == 'pytest':
                project_files[
                    f'{framework_path}/conftest.py'] = self._generate_conftest(
                    )

        # Generate non-functional test files
        for framework in non_functional:
            framework_path = f'{base_test_path}/non_functional/{framework}_tests'
            if selected_language == 'python':
                project_files[f'{framework_path}/__init__.py'] = ''

            # Use language-specific test file naming
            if selected_language == 'java':
                test_filename = f'{framework.title()}Test{ext}'
            elif selected_language == 'dotnet':
                test_filename = f'{framework.title()}Test{ext}'
            elif selected_language == 'go':
                test_filename = f'{framework}_test{ext}'
            elif selected_language == 'rust':
                test_filename = f'{framework}_bench{ext}' if 'criterion' in framework else f'{framework}_test{ext}'
            else:
                test_filename = f'{framework}_sample{ext}'

            project_files[
                f'{framework_path}/{test_filename}'] = self._generate_non_functional_test(
                    framework, selected_language)

        # Generate advanced options files
        advanced_options = self.selections.get('advanced_options', [])

        if 'page_object_model' in advanced_options:
            project_files['page_objects/__init__.py'] = ''
            project_files[
                'page_objects/base_page.py'] = self._generate_base_page()
            project_files[
                'page_objects/login_page.py'] = self._generate_login_page()

        if 'ci_cd_integration' in advanced_options:
            project_files[
                '.github/workflows/ci.yml'] = self._generate_github_workflow()
            project_files['Jenkinsfile'] = self._generate_jenkinsfile()

        # Generate Docker files if enabled
        settings = self.selections.get('settings', {})
        if settings.get('docker_support'):
            project_files['Dockerfile'] = self._generate_dockerfile()
            project_files[
                'docker-compose.yml'] = self._generate_docker_compose()

        # Add empty __init__.py files
        project_files['tests/__init__.py'] = ''
        if functional:
            project_files['tests/functional/__init__.py'] = ''
        if non_functional:
            project_files['tests/non_functional/__init__.py'] = ''

        return project_files

    def get_project_summary(self):
        """Generate project summary information"""
        functional = self.selections.get('functional_frameworks', [])
        non_functional = self.selections.get('non_functional_frameworks', [])
        advanced_options = self.selections.get('advanced_options', [])
        settings = self.selections.get('settings', {})

        # Count estimated files
        file_count = 3  # README, requirements, config
        file_count += len(functional) * 2  # test files per framework
        file_count += len(non_functional) * 2  # test files per framework

        if 'page_object_model' in advanced_options:
            file_count += 2
        if 'ci_cd_integration' in advanced_options:
            file_count += 2
        if settings.get('docker_support'):
            file_count += 2

        # Get framework display names using the current language's framework mapping
        language = self.selections.get('language', 'python')
        current_frameworks = self.language_frameworks.get(language, {})
        functional_frameworks = current_frameworks.get('functional', {})
        non_functional_frameworks = current_frameworks.get(
            'non_functional', {})

        frameworks = []
        # Add functional frameworks
        for fw in functional:
            display_name = functional_frameworks.get(fw, fw.title())
            frameworks.append(display_name)

        # Add non-functional frameworks
        for fw in non_functional:
            display_name = non_functional_frameworks.get(fw, fw.title())
            frameworks.append(display_name)
            
        # Add reporting framework
        reporting_framework = self.selections.get('reporting_framework', '')
        if reporting_framework:
            reporting_names = {'allure': 'Allure Reports', 'extent': 'Extent Reports'}
            frameworks.append(reporting_names.get(reporting_framework, reporting_framework.title()))

        return {
            'total_files':
            file_count,
            'included_frameworks':
            frameworks,
            'version_requirement':
            self._get_version_requirement(language),
            'advanced_options':
            [opt.replace('_', ' ').title() for opt in advanced_options],
            'docker_support':
            settings.get('docker_support', False)
        }

    def get_project_name(self):
        """Generate project name based on selections"""
        functional = self.selections.get('functional_frameworks', [])
        non_functional = self.selections.get('non_functional_frameworks', [])

        if functional and non_functional:
            return 'automation_testing_framework'
        elif functional:
            return 'functional_testing_framework'
        elif non_functional:
            return 'performance_testing_framework'
        else:
            return 'testing_framework'

    def _get_version_requirement(self, language):
        """Get version requirement for a language"""
        version_info = {
            'python': '3.8+',
            'java': '11+',
            'dotnet': '.NET 6.0+',
            'javascript': 'Node.js 16+',
            'ruby': '3.0+',
            'go': '1.19+',
            'rust': '1.70+',
            'php': '8.1+',
            'kotlin': '1.8+',
            'swift': '5.8+'
        }
        return version_info.get(language, 'Latest')

    def _generate_readme(self):
        """Generate README.md content"""
        language = self.selections.get('language', 'python')
        functional = self.selections.get('functional_frameworks', [])
        non_functional = self.selections.get('non_functional_frameworks', [])
        advanced_options = self.selections.get('advanced_options', [])
        settings = self.selections.get('settings', {})

        # Get language-specific framework mappings
        current_frameworks = self.language_frameworks.get(language, {})
        functional_frameworks = current_frameworks.get('functional', {})
        non_functional_frameworks = current_frameworks.get(
            'non_functional', {})

        readme_content = f"""# {self.get_project_name().replace('_', ' ').title()}

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overview

This is an automatically generated automation testing framework that includes:

### Functional Testing Frameworks
"""

        if functional:
            for fw in functional:
                display_name = functional_frameworks.get(fw, fw.title())
                readme_content += f"- **{display_name}**: {self._get_framework_description(fw)}\n"
                readme_content += self._get_framework_sample_code(
                    fw, language, 'functional')
                readme_content += "\n"

        if non_functional:
            readme_content += "\n### Non-Functional Testing Frameworks\n"
            for fw in non_functional:
                display_name = non_functional_frameworks.get(fw, fw.title())
                readme_content += f"- **{display_name}**: {self._get_framework_description(fw)}\n"
                readme_content += self._get_framework_sample_code(
                    fw, language, 'non_functional')
                readme_content += "\n"

        # Add reporting framework information
        reporting_framework = self.selections.get('reporting_framework', '')
        if reporting_framework:
            readme_content += f"\n### Test Reporting\n"
            if reporting_framework == 'allure':
                readme_content += """- **Allure Reports**: Beautiful, interactive test reports with detailed test execution data
  - Rich test analytics and history tracking
  - Integration with popular CI/CD systems
  - Detailed failure analysis and screenshots
  - Test results stored in: `reports/allure-results/`
  - HTML reports generated in: `reports/allure-report/`
  - Generate reports with: `allure serve reports/allure-results`
  - Or run the included script: `python generate_allure_report.py` (Python) / `./generate-allure-report.sh` (Java)
"""
            elif reporting_framework == 'extent':
                readme_content += """- **Extent Reports**: Comprehensive HTML test reporting framework
  - Real-time test execution monitoring
  - Detailed test logs and screenshots
  - Dashboard with test metrics and trends
  - Beautiful, responsive HTML reports
  - HTML reports generated in: `reports/extent-reports/`
  - Screenshots stored in: `reports/screenshots/`
  - Access the ExtentManager utility for report management
"""

        if advanced_options:
            readme_content += "\n### Advanced Features\n"
            for option in advanced_options:
                readme_content += f"- {option.replace('_', ' ').title()}\n"

        readme_content += f"""

## Installation

{self._generate_language_specific_installation(language)}

## Usage

{self._generate_language_specific_usage(language)}

## Configuration

Update configuration files in the `config/` directory:
- `config.py`: Main configuration settings
- `test_data/`: Test data files

## Project Structure

The generated framework follows industry best practices with:
- Separate test directories for different test types
- Page Object Model implementation
- Utility functions and common test fixtures
- CI/CD pipeline configurations

## Support

This framework was generated by AutoFrameworkGen.
For questions about the generated code, refer to the inline documentation and comments.
"""

        return readme_content

    def _get_framework_description(self, framework):
        """Get description for a framework"""
        descriptions = {
            'pytest': 'Modern Python testing with fixtures and plugins',
            'unittest': 'Built-in Python testing framework',
            'robotframework': 'Keyword-driven acceptance testing',
            'behave': 'Behavior-driven development with Gherkin syntax',
            'playwright_python': 'Modern web testing framework with cross-browser automation',
            'playwright_mcp': 'Playwright with Model Context Protocol for AI-enhanced testing',
            'locust': 'Modern load testing framework',
            'jmeter': 'Performance testing tool',
            'selenium_performance': 'Web performance testing with Selenium',
            'security_templates': 'Security vulnerability testing templates',
            # Java frameworks
            'junit': 'Industry standard testing framework for Java',
            'testng': 'Flexible testing framework with advanced features',
            'spock': 'Groovy-based testing framework with expressive syntax',
            'cucumber_java': 'Behavior-driven development for Java',
            'playwright_java': 'Modern web testing framework with cross-browser automation',
            'playwright_mcp_java': 'Playwright with Model Context Protocol for AI-enhanced Java testing',
            'gatling': 'High-performance load testing framework',
            # .NET frameworks
            'mstest': 'Microsoft\'s built-in testing framework',
            'nunit': 'Popular open-source testing framework for .NET',
            'xunit': 'Modern, extensible testing framework',
            'specflow': 'BDD framework for .NET applications',
            'playwright_dotnet': 'Modern web testing framework with cross-browser automation',
            # JavaScript frameworks
            'jest': 'Delightful JavaScript testing framework',
            'mocha': 'Feature-rich JavaScript test framework',
            'jasmine': 'Behavior-driven development framework',
            'cypress': 'End-to-end testing for modern web applications',
            'playwright': 'Cross-browser automation library',
            'playwright_mcp': 'Playwright with Model Context Protocol for AI-enhanced JavaScript testing',
            'artillery': 'Modern load testing toolkit',
            'k6': 'Developer-centric load testing tool',
            # Ruby frameworks
            'rspec': 'Behavior-driven development framework for Ruby',
            'minitest': 'Ruby\'s built-in testing framework',
            'cucumber_ruby': 'BDD framework for Ruby applications',
            'capybara': 'Web application testing framework',
            # Go frameworks
            'go_test': 'Go\'s built-in testing package',
            'testify': 'Testing toolkit with rich assertions',
            'ginkgo': 'BDD-style testing framework for Go',
            'vegeta': 'HTTP load testing tool',
            # Rust frameworks
            'cargo_test': 'Rust\'s built-in testing framework',
            'rstest': 'Fixture-based testing framework',
            'proptest': 'Property-based testing framework',
            'cucumber_rust': 'BDD framework for Rust',
            'criterion': 'Statistics-driven benchmarking library',
            'tokio_test': 'Testing utilities for async Rust code',
            # PHP frameworks
            'phpunit': 'De-facto standard for PHP unit testing',
            'codeception': 'Full-stack testing PHP framework',
            'behat': 'BDD framework for PHP',
            'pest': 'Elegant PHP testing framework',
            'blackfire': 'Performance profiling and monitoring',
            # Kotlin frameworks
            'junit_kotlin': 'JUnit 5 with Kotlin support',
            'kotest': 'Kotlin-first testing framework',
            'spek': 'Specification framework for Kotlin',
            'mockk': 'Mocking library for Kotlin',
            'gatling_kotlin': 'Load testing with Kotlin DSL',
            'kotlinx_benchmark': 'Kotlin multiplatform benchmarking',
            # Swift frameworks
            'xctest': 'Apple\'s testing framework for Swift',
            'quick_nimble': 'BDD framework for Swift and Objective-C',
            'swiftcheck': 'Property-based testing for Swift',
            'xctest_performance': 'Performance testing with XCTest',
            'swift_benchmark': 'Benchmarking library for Swift'
        }
        return descriptions.get(framework, 'Testing framework')

    def _get_framework_sample_code(self, framework, language, test_type):
        """Get sample code for a specific framework"""
        samples = {
            # Python samples
            'pytest':
            '''
```python
# Sample PyTest test
import pytest

def test_basic_math():
    assert 2 + 2 == 4

def test_string_operations():
    name = "pytest"
    assert name.upper() == "PYTEST"
    assert len(name) == 6

# Run with: pytest
```''',
            'unittest':
            '''
```python
# Sample unittest test
import unittest

class TestBasicOperations(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(2 + 2, 4)
    
    def test_string_methods(self):
        s = 'hello world'
        self.assertTrue(s.startswith('hello'))
        self.assertFalse(s.endswith('test'))

if __name__ == '__main__':
    unittest.main()

# Run with: python -m unittest
```''',
            'locust':
            '''
```python
# Sample Locust load test
from locust import HttpUser, task, between

class WebsiteUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def view_homepage(self):
        self.client.get("/")
    
    @task(3)
    def view_item(self):
        self.client.get("/item/1")

# Run with: locust -f locust_test.py
```''',
            # Java samples
            'junit':
            '''
```java
// Sample JUnit 5 test
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class CalculatorTest {
    
    @Test
    void testAddition() {
        Calculator calc = new Calculator();
        assertEquals(4, calc.add(2, 2));
    }
    
    @Test
    void testDivision() {
        Calculator calc = new Calculator();
        assertEquals(2.0, calc.divide(4, 2));
    }
}

// Run with: mvn test
```''',
            'testng':
            '''
```java
// Sample TestNG test
import org.testng.Assert;
import org.testng.annotations.Test;

public class CalculatorTest {
    
    @Test
    public void testMultiplication() {
        Calculator calc = new Calculator();
        Assert.assertEquals(calc.multiply(3, 4), 12);
    }
    
    @Test(groups = "smoke")
    public void testSubtraction() {
        Calculator calc = new Calculator();
        Assert.assertEquals(calc.subtract(10, 3), 7);
    }
}

// Run with: mvn test
```''',
            # JavaScript samples
            'jest':
            '''
```javascript
// Sample Jest test
function sum(a, b) {
    return a + b;
}

test('adds 1 + 2 to equal 3', () => {
    expect(sum(1, 2)).toBe(3);
});

test('object assignment', () => {
    const data = {one: 1};
    data['two'] = 2;
    expect(data).toEqual({one: 1, two: 2});
});

// Run with: npm test
```''',
            'cypress':
            '''
```javascript
// Sample Cypress E2E test
describe('My First Test', () => {
    it('Visits the Kitchen Sink', () => {
        cy.visit('https://example.cypress.io')
        
        cy.contains('type').click()
        
        cy.url().should('include', '/commands/actions')
        
        cy.get('.action-email')
            .type('fake@email.com')
            .should('have.value', 'fake@email.com')
    })
})

// Run with: npx cypress run
```''',
            # Go samples
            'go_test':
            '''
```go
// Sample Go test
package main

import "testing"

func TestAdd(t *testing.T) {
    result := Add(2, 3)
    expected := 5
    
    if result != expected {
        t.Errorf("Add(2, 3) = %d; want %d", result, expected)
    }
}

func TestSubtract(t *testing.T) {
    result := Subtract(5, 3)
    expected := 2
    
    if result != expected {
        t.Errorf("Subtract(5, 3) = %d; want %d", result, expected)
    }
}

// Run with: go test
```''',
            'vegeta':
            '''
```bash
# Sample Vegeta load test
echo "GET http://localhost:8080/" | vegeta attack -duration=30s -rate=10 | vegeta report

# Or create targets file
echo "GET http://localhost:8080/api/users" > targets.txt
echo "POST http://localhost:8080/api/users" >> targets.txt

vegeta attack -targets=targets.txt -duration=30s -rate=50 | vegeta report
```''',
            # Rust samples
            'cargo_test':
            '''
```rust
// Sample Rust test
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_addition() {
        assert_eq!(add(2, 2), 4);
    }

    #[test]
    fn test_multiplication() {
        assert_eq!(multiply(3, 4), 12);
    }

    #[test]
    #[should_panic]
    fn test_divide_by_zero() {
        divide(10, 0);
    }
}

// Run with: cargo test
```''',
            'criterion':
            '''
```rust
// Sample Criterion benchmark
use criterion::{black_box, criterion_group, criterion_main, Criterion};

fn fibonacci(n: u64) -> u64 {
    match n {
        0 => 1,
        1 => 1,
        n => fibonacci(n-1) + fibonacci(n-2),
    }
}

fn criterion_benchmark(c: &mut Criterion) {
    c.bench_function("fib 20", |b| b.iter(|| fibonacci(black_box(20))));
}

criterion_group!(benches, criterion_benchmark);
criterion_main!(benches);

// Run with: cargo bench
```''',
            # PHP samples
            'phpunit':
            '''
```php
<?php
// Sample PHPUnit test
use PHPUnit\\Framework\\TestCase;

class CalculatorTest extends TestCase
{
    public function testAddition()
    {
        $calculator = new Calculator();
        $this->assertEquals(4, $calculator->add(2, 2));
    }
    
    public function testDivision()
    {
        $calculator = new Calculator();
        $this->assertEquals(2, $calculator->divide(6, 3));
    }
}

// Run with: vendor/bin/phpunit
?>
```''',
            # Swift samples
            'xctest':
            '''
```swift
// Sample XCTest
import XCTest

class CalculatorTests: XCTestCase {
    
    func testAddition() {
        let calculator = Calculator()
        XCTAssertEqual(calculator.add(2, 3), 5)
    }
    
    func testSubtraction() {
        let calculator = Calculator()
        XCTAssertEqual(calculator.subtract(10, 4), 6)
    }
    
    override func setUp() {
        super.setUp()
        // Setup code here
    }
}

// Run with: swift test
```''',
            # Kotlin samples
            'junit_kotlin':
            '''
```kotlin
// Sample JUnit test in Kotlin
import org.junit.jupiter.api.Test
import org.junit.jupiter.api.Assertions.*

class CalculatorTest {
    
    @Test
    fun `test addition`() {
        val calculator = Calculator()
        assertEquals(7, calculator.add(3, 4))
    }
    
    @Test
    fun `test multiplication`() {
        val calculator = Calculator()
        assertEquals(15, calculator.multiply(3, 5))
    }
}

// Run with: ./gradlew test
```''',
            'kotest':
            '''
```kotlin
// Sample Kotest
import io.kotest.core.spec.style.StringSpec
import io.kotest.matchers.shouldBe

class CalculatorTest : StringSpec({
    
    "addition should work correctly" {
        val calculator = Calculator()
        calculator.add(2, 3) shouldBe 5
    }
    
    "multiplication should work correctly" {
        val calculator = Calculator()
        calculator.multiply(4, 5) shouldBe 20
    }
})

// Run with: ./gradlew test
```''',
            # Additional Python frameworks
            'robotframework':
            '''
```robotframework
*** Settings ***
Library    SeleniumLibrary

*** Variables ***
${URL}        http://localhost:8080
${BROWSER}    Chrome

*** Test Cases ***
Open Browser And Verify Title
    Open Browser    ${URL}    ${BROWSER}
    Title Should Be    Welcome Page
    Close Browser

Login Test
    Open Browser    ${URL}/login    ${BROWSER}
    Input Text    username    testuser
    Input Password    password    testpass
    Click Button    Login
    Page Should Contain    Dashboard
    Close Browser

# Run with: robot tests/
```''',
            'behave':
            '''
```gherkin
# Feature file: features/calculator.feature
Feature: Calculator
  As a user
  I want to use a calculator
  So that I can perform basic math operations

  Scenario: Add two numbers
    Given I have a calculator
    When I add 5 and 3
    Then the result should be 8

  Scenario: Subtract two numbers
    Given I have a calculator
    When I subtract 3 from 10
    Then the result should be 7
```

```python
# steps/calculator_steps.py
from behave import given, when, then

@given('I have a calculator')
def step_calculator(context):
    context.calculator = Calculator()

@when('I add {num1:d} and {num2:d}')
def step_add(context, num1, num2):
    context.result = context.calculator.add(num1, num2)

@then('the result should be {expected:d}')
def step_verify(context, expected):
    assert context.result == expected

# Run with: behave
```''',
            'playwright_python':
            '''
```python
# Sample Playwright test for Python
import pytest
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext, expect

class TestPlaywrightPython:
    
    @pytest.fixture(scope="session")
    def browser(self):
        """Setup browser for the session"""
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            yield browser
            browser.close()
    
    @pytest.fixture(scope="function")
    def context(self, browser: Browser):
        """Create new browser context for each test"""
        context = browser.new_context(
            viewport={'width': 1280, 'height': 720},
            user_agent='Playwright Test Agent'
        )
        yield context
        context.close()
    
    @pytest.fixture(scope="function")
    def page(self, context: BrowserContext):
        """Create new page for each test"""
        page = context.new_page()
        yield page
        page.close()
    
    def test_homepage_navigation(self, page: Page):
        """Test basic page navigation and content verification"""
        page.goto("https://httpbin.org/html")
        
        # Verify page title
        expect(page).to_have_title(lambda title: "Herman Melville" in title)
        
        # Verify page content
        expect(page.locator("h1")).to_contain_text("Herman Melville")
        expect(page.locator("p")).to_contain_text("Moby-Dick")
        
        # Take screenshot
        page.screenshot(path="screenshots/homepage.png")
    
    def test_form_interaction(self, page: Page):
        """Test form filling and submission"""
        page.goto("https://httpbin.org/forms/post")
        
        # Fill form fields
        page.fill('input[name="custname"]', 'John Doe')
        page.fill('input[name="custtel"]', '555-1234')
        page.fill('input[name="custemail"]', 'john.doe@example.com')
        
        # Select radio button
        page.click('input[value="medium"]')
        
        # Submit form
        page.click('input[type="submit"]')
        
        # Verify form submission
        expect(page).to_have_url(lambda url: "/post" in url)
        
        # Verify submitted data appears in response
        expect(page.locator("pre")).to_contain_text("John Doe")
        expect(page.locator("pre")).to_contain_text("john.doe@example.com")
    
    def test_api_requests_and_responses(self, page: Page):
        """Test API endpoints and JSON responses"""
        page.goto("https://httpbin.org/json")
        
        # Verify JSON response is displayed
        json_content = page.locator("pre").text_content()
        assert "slideshow" in json_content
        assert "title" in json_content
        
        # Navigate to different API endpoint
        page.goto("https://httpbin.org/get")
        
        # Verify GET response structure
        response_content = page.locator("pre").text_content()
        assert "args" in response_content
        assert "headers" in response_content
        assert "url" in response_content
    
    def test_multiple_browser_contexts(self):
        """Test using multiple browser contexts for isolation"""
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            
            # Create first context
            context1 = browser.new_context()
            page1 = context1.new_page()
            page1.goto("https://httpbin.org/cookies/set/session1/value1")
            
            # Create second context
            context2 = browser.new_context()
            page2 = context2.new_page()
            page2.goto("https://httpbin.org/cookies/set/session2/value2")
            
            # Verify contexts are isolated
            page1.goto("https://httpbin.org/cookies")
            cookies1 = page1.locator("pre").text_content()
            assert "session1" in cookies1
            assert "session2" not in cookies1
            
            page2.goto("https://httpbin.org/cookies")
            cookies2 = page2.locator("pre").text_content()
            assert "session2" in cookies2
            assert "session1" not in cookies2
            
            context1.close()
            context2.close()
            browser.close()
    
    def test_mobile_viewport(self, browser: Browser):
        """Test mobile viewport simulation"""
        context = browser.new_context(
            viewport={'width': 375, 'height': 667},
            user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15'
        )
        page = context.new_page()
        
        page.goto("https://httpbin.org/user-agent")
        
        # Verify mobile user agent
        user_agent_text = page.locator("pre").text_content()
        assert "iPhone" in user_agent_text
        
        context.close()
    
    def test_network_interception(self, page: Page):
        """Test network request interception and mocking"""
        # Mock API response
        def handle_route(route, request):
            if "json" in request.url:
                route.fulfill(
                    status=200,
                    content_type="application/json",
                    body='{"mocked": true, "message": "This is a mocked response"}'
                )
            else:
                route.continue_()
        
        page.route("**/json", handle_route)
        page.goto("https://httpbin.org/json")
        
        # Verify mocked response
        content = page.locator("pre").text_content()
        assert "mocked" in content
        assert "This is a mocked response" in content
    
    @pytest.mark.parametrize("endpoint", [
        "/get",
        "/post", 
        "/put",
        "/delete",
        "/patch"
    ])
    def test_http_methods(self, page: Page, endpoint: str):
        """Test different HTTP method endpoints"""
        page.goto(f"https://httpbin.org{endpoint}")
        
        # Verify endpoint response contains method information
        if endpoint != "/post":  # POST endpoint requires form submission
            content = page.locator("pre").text_content()
            assert "url" in content.lower()

# Configuration for pytest-playwright
pytest_plugins = ["playwright.pytest_plugin"]

# Run with: python -m pytest test_playwright.py --browser chromium --headed
# Or: python -m pytest test_playwright.py --browser firefox
# Or: python -m pytest test_playwright.py --browser webkit
```''',
            'playwright_mcp':
            '''
```python
# Sample Playwright with MCP (Model Context Protocol) test for Python
import pytest
import json
import asyncio
from playwright.sync_api import sync_playwright, Page, Browser, BrowserContext, expect
from mcp_client import MCPClient
from mcp_tools import PlaywrightMCPTools

class TestPlaywrightMCP:
    
    @pytest.fixture(scope="session")
    def mcp_client(self):
        """Setup MCP client for AI-enhanced testing"""
        client = MCPClient(
            server_url="ws://localhost:8765",
            protocol_version="2024-11-05"
        )
        client.connect()
        yield client
        client.disconnect()
    
    @pytest.fixture(scope="session")
    def browser(self):
        """Setup browser for the session"""
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            yield browser
            browser.close()
    
    @pytest.fixture(scope="function")
    def page(self, browser: Browser, mcp_client: MCPClient):
        """Create new page with MCP integration"""
        context = browser.new_context(
            viewport={'width': 1280, 'height': 720},
            user_agent='Playwright MCP Test Agent'
        )
        page = context.new_page()
        
        # Initialize MCP tools for this page
        mcp_tools = PlaywrightMCPTools(page, mcp_client)
        page.mcp_tools = mcp_tools
        
        yield page
        page.close()
        context.close()
    
    def test_ai_enhanced_navigation(self, page: Page):
        """Test AI-enhanced page navigation using MCP"""
        page.goto("https://httpbin.org/html")
        
        # Use MCP to analyze page structure
        page_analysis = page.mcp_tools.analyze_page_structure()
        assert page_analysis["has_headings"]
        assert page_analysis["interactive_elements"] > 0
        
        # AI-assisted element detection
        main_heading = page.mcp_tools.find_element_by_description("main page heading")
        expect(page.locator(main_heading["selector"])).to_contain_text("Herman Melville")
    
    def test_intelligent_form_filling(self, page: Page):
        """Test intelligent form filling with MCP assistance"""
        page.goto("https://httpbin.org/forms/post")
        
        # Use MCP to identify form fields intelligently
        form_analysis = page.mcp_tools.analyze_form_structure()
        
        # AI-assisted form filling
        test_data = {
            "name": "John Doe",
            "phone": "555-1234",
            "email": "john.doe@example.com",
            "size": "medium"
        }
        
        for field_type, value in test_data.items():
            field_info = page.mcp_tools.find_form_field(field_type, form_analysis)
            if field_info["type"] == "radio":
                page.click(field_info["selector"])
            else:
                page.fill(field_info["selector"], value)
        
        # Submit form
        page.click('input[type="submit"]')
        
        # Verify submission with AI assistance
        response_data = page.mcp_tools.extract_response_data()
        assert response_data["form"]["custname"] == "John Doe"
    
    def test_accessibility_validation(self, page: Page):
        """Test accessibility validation using MCP AI analysis"""
        page.goto("https://httpbin.org/html")
        
        # Run AI-powered accessibility analysis
        accessibility_report = page.mcp_tools.analyze_accessibility()
        
        # Verify accessibility standards
        assert accessibility_report["has_alt_text_for_images"]
        assert accessibility_report["heading_structure_valid"]
        assert accessibility_report["color_contrast_ratio"] >= 4.5
        
        # Check for common accessibility issues
        issues = accessibility_report["issues"]
        assert len(issues) == 0, f"Accessibility issues found: {issues}"
    
    def test_performance_analysis(self, page: Page):
        """Test performance analysis with MCP intelligence"""
        # Start performance monitoring
        page.mcp_tools.start_performance_monitoring()
        
        page.goto("https://httpbin.org/html")
        
        # Get AI-analyzed performance metrics
        performance_report = page.mcp_tools.get_performance_analysis()
        
        # Verify performance thresholds
        assert performance_report["page_load_time"] < 3000  # 3 seconds
        assert performance_report["first_contentful_paint"] < 1500  # 1.5 seconds
        assert performance_report["largest_contentful_paint"] < 2500  # 2.5 seconds
        
        # AI suggestions for performance improvements
        suggestions = performance_report["optimization_suggestions"]
        assert isinstance(suggestions, list)
    
    def test_visual_regression_detection(self, page: Page):
        """Test visual regression detection using MCP AI"""
        page.goto("https://httpbin.org/html")
        
        # Take baseline screenshot
        baseline_path = "screenshots/baseline.png"
        page.screenshot(path=baseline_path)
        
        # Use MCP to analyze visual differences
        visual_analysis = page.mcp_tools.compare_visual_state(baseline_path)
        
        # Verify no significant visual changes
        assert visual_analysis["similarity_score"] > 0.95
        assert len(visual_analysis["detected_differences"]) == 0
    
    def test_dynamic_content_validation(self, page: Page):
        """Test dynamic content validation with AI assistance"""
        page.goto("https://httpbin.org/json")
        
        # Extract and validate JSON content with AI
        json_analysis = page.mcp_tools.analyze_json_content()
        
        # AI-powered content validation
        assert json_analysis["is_valid_json"]
        assert json_analysis["structure_complexity"] == "simple"
        assert "slideshow" in json_analysis["detected_keys"]
        
        # Validate specific content patterns
        content_validation = page.mcp_tools.validate_content_patterns([
            "slideshow data structure",
            "author information",
            "title field"
        ])
        
        for pattern, result in content_validation.items():
            assert result["found"], f"Pattern '{pattern}' not found"
    
    def test_cross_browser_ai_testing(self, mcp_client: MCPClient):
        """Test cross-browser compatibility with AI analysis"""
        browsers = ["chromium", "firefox", "webkit"]
        test_results = {}
        
        with sync_playwright() as p:
            for browser_name in browsers:
                browser = getattr(p, browser_name).launch(headless=True)
                context = browser.new_context()
                page = context.new_page()
                
                # Initialize MCP tools for each browser
                mcp_tools = PlaywrightMCPTools(page, mcp_client)
                
                page.goto("https://httpbin.org/html")
                
                # AI analysis for browser compatibility
                compatibility_report = mcp_tools.analyze_browser_compatibility()
                test_results[browser_name] = compatibility_report
                
                browser.close()
        
        # Compare AI analyses across browsers
        compatibility_analysis = mcp_client.compare_browser_results(test_results)
        
        # Verify cross-browser consistency
        assert compatibility_analysis["overall_compatibility"] > 0.9
        assert len(compatibility_analysis["critical_differences"]) == 0

# MCP Tools Implementation
class PlaywrightMCPTools:
    def __init__(self, page: Page, mcp_client: MCPClient):
        self.page = page
        self.mcp_client = mcp_client
    
    def analyze_page_structure(self):
        """Analyze page structure using AI"""
        page_html = self.page.content()
        return self.mcp_client.call_tool("analyze_page", {"html": page_html})
    
    def find_element_by_description(self, description: str):
        """Find element using natural language description"""
        page_html = self.page.content()
        return self.mcp_client.call_tool("find_element", {
            "html": page_html,
            "description": description
        })
    
    def analyze_form_structure(self):
        """Analyze form structure with AI"""
        page_html = self.page.content()
        return self.mcp_client.call_tool("analyze_form", {"html": page_html})
    
    def find_form_field(self, field_type: str, form_analysis: dict):
        """Find form field by type using AI analysis"""
        return self.mcp_client.call_tool("find_form_field", {
            "field_type": field_type,
            "form_analysis": form_analysis
        })
    
    def extract_response_data(self):
        """Extract and parse response data"""
        page_content = self.page.content()
        return self.mcp_client.call_tool("extract_data", {"content": page_content})
    
    def analyze_accessibility(self):
        """Perform AI-powered accessibility analysis"""
        page_html = self.page.content()
        return self.mcp_client.call_tool("analyze_accessibility", {"html": page_html})
    
    def start_performance_monitoring(self):
        """Start performance monitoring"""
        self.performance_start_time = self.page.evaluate("() => performance.now()")
    
    def get_performance_analysis(self):
        """Get AI-analyzed performance metrics"""
        metrics = self.page.evaluate("""() => {
            return {
                navigation: performance.getEntriesByType('navigation')[0],
                paint: performance.getEntriesByType('paint'),
                resource: performance.getEntriesByType('resource')
            };
        }""")
        return self.mcp_client.call_tool("analyze_performance", {"metrics": metrics})
    
    def compare_visual_state(self, baseline_path: str):
        """Compare visual state using AI"""
        current_screenshot = self.page.screenshot()
        return self.mcp_client.call_tool("compare_visual", {
            "baseline_path": baseline_path,
            "current_screenshot": current_screenshot
        })
    
    def analyze_json_content(self):
        """Analyze JSON content with AI"""
        content = self.page.locator("pre").text_content()
        return self.mcp_client.call_tool("analyze_json", {"content": content})
    
    def validate_content_patterns(self, patterns: list):
        """Validate content patterns using AI"""
        page_content = self.page.content()
        return self.mcp_client.call_tool("validate_patterns", {
            "content": page_content,
            "patterns": patterns
        })
    
    def analyze_browser_compatibility(self):
        """Analyze browser compatibility"""
        browser_info = self.page.evaluate("""() => {
            return {
                userAgent: navigator.userAgent,
                viewport: {
                    width: window.innerWidth,
                    height: window.innerHeight
                },
                features: {
                    localStorage: typeof Storage !== 'undefined',
                    webGL: !!window.WebGLRenderingContext,
                    webWorkers: typeof Worker !== 'undefined'
                }
            };
        }""")
        return self.mcp_client.call_tool("analyze_browser", {"browser_info": browser_info})

# MCP Client Implementation
class MCPClient:
    def __init__(self, server_url: str, protocol_version: str):
        self.server_url = server_url
        self.protocol_version = protocol_version
        self.connected = False
    
    def connect(self):
        """Connect to MCP server"""
        # Implementation would connect to actual MCP server
        self.connected = True
        print(f"Connected to MCP server at {self.server_url}")
    
    def disconnect(self):
        """Disconnect from MCP server"""
        self.connected = False
        print("Disconnected from MCP server")
    
    def call_tool(self, tool_name: str, params: dict):
        """Call MCP tool with AI assistance"""
        if not self.connected:
            raise Exception("Not connected to MCP server")
        
        # Mock implementation - in real scenario, this would call the MCP server
        mock_responses = {
            "analyze_page": {"has_headings": True, "interactive_elements": 3},
            "find_element": {"selector": "h1", "confidence": 0.95},
            "analyze_form": {"fields": ["custname", "custtel", "custemail", "size"]},
            "find_form_field": {"selector": 'input[name="custname"]', "type": "text"},
            "extract_data": {"form": {"custname": "John Doe"}},
            "analyze_accessibility": {
                "has_alt_text_for_images": True,
                "heading_structure_valid": True,
                "color_contrast_ratio": 7.2,
                "issues": []
            },
            "analyze_performance": {
                "page_load_time": 1200,
                "first_contentful_paint": 800,
                "largest_contentful_paint": 1100,
                "optimization_suggestions": ["Enable compression", "Optimize images"]
            },
            "compare_visual": {"similarity_score": 0.98, "detected_differences": []},
            "analyze_json": {
                "is_valid_json": True,
                "structure_complexity": "simple",
                "detected_keys": ["slideshow", "author", "title"]
            },
            "validate_patterns": {
                "slideshow data structure": {"found": True, "confidence": 0.9},
                "author information": {"found": True, "confidence": 0.95},
                "title field": {"found": True, "confidence": 0.88}
            },
            "analyze_browser": {"compatibility_score": 0.95, "supported_features": ["localStorage", "webGL"]}
        }
        
        return mock_responses.get(tool_name, {"error": f"Unknown tool: {tool_name}"})
    
    def compare_browser_results(self, results: dict):
        """Compare browser test results using AI"""
        return {
            "overall_compatibility": 0.92,
            "critical_differences": [],
            "minor_differences": ["Font rendering variations"]
        }

# Dependencies needed in requirements.txt:
# playwright>=1.40.0
# pytest>=7.0.0
# pytest-playwright>=0.4.0
# mcp-client>=1.0.0  # Custom MCP client library
# websockets>=11.0

# Configuration for pytest-playwright
pytest_plugins = ["playwright.pytest_plugin"]

# Run with: python -m pytest test_playwright_mcp.py --browser chromium --headed
# Or: python -m pytest test_playwright_mcp.py --browser firefox
# Or: python -m pytest test_playwright_mcp.py --browser webkit
# Or: python -m pytest test_playwright_mcp.py --mcp-server ws://localhost:8765
```''',
            'jmeter':
            '''
```xml
<!-- Sample JMeter Test Plan -->
<?xml version="1.0" encoding="UTF-8"?>
<jmeterTestPlan version="1.2">
  <hashTree>
    <TestPlan testname="API Load Test">
      <elementProp name="TestPlan.arguments" elementType="Arguments" guiclass="ArgumentsPanel">
        <collectionProp name="Arguments.arguments"/>
      </elementProp>
      <stringProp name="TestPlan.user_define_classpath"></stringProp>
      <boolProp name="TestPlan.functional_mode">false</boolProp>
      <boolProp name="TestPlan.serialize_threadgroups">false</boolProp>
    </TestPlan>
    <hashTree>
      <ThreadGroup testname="Thread Group">
        <stringProp name="ThreadGroup.num_threads">10</stringProp>
        <stringProp name="ThreadGroup.ramp_time">5</stringProp>
        <stringProp name="ThreadGroup.duration">60</stringProp>
      </ThreadGroup>
    </hashTree>
  </hashTree>
</jmeterTestPlan>

<!-- Run with: jmeter -n -t test_plan.jmx -l results.jtl -->
```''',
            # Additional Java frameworks
            'spock':
            '''
```groovy
// Sample Spock test
import spock.lang.Specification

class CalculatorSpec extends Specification {

    def "addition of two numbers"() {
        given: "a calculator"
        def calculator = new Calculator()
        
        when: "I add two numbers"
        def result = calculator.add(a, b)
        
        then: "the result is correct"
        result == expected
        
        where:
        a | b | expected
        2 | 3 | 5
        4 | 5 | 9
        0 | 0 | 0
    }
    
    def "division by zero throws exception"() {
        given:
        def calculator = new Calculator()
        
        when:
        calculator.divide(10, 0)
        
        then:
        thrown(ArithmeticException)
    }
}

// Run with: ./gradlew test
```''',
            'cucumber_java':
            '''
```gherkin
# Feature file: src/test/resources/calculator.feature
Feature: Calculator operations
  
  Scenario: Add two positive numbers
    Given I have a calculator
    When I add 15 and 20
    Then the result should be 35
```

```java
// Step definitions
import io.cucumber.java.en.*;
import static org.junit.jupiter.api.Assertions.*;

public class CalculatorSteps {
    private Calculator calculator;
    private int result;
    
    @Given("I have a calculator")
    public void i_have_a_calculator() {
        calculator = new Calculator();
    }
    
    @When("I add {int} and {int}")
    public void i_add_and(int num1, int num2) {
        result = calculator.add(num1, num2);
    }
    
    @Then("the result should be {int}")
    public void the_result_should_be(int expected) {
        assertEquals(expected, result);
    }
}

// Run with: mvn test
```''',
            'gatling':
            '''
```scala
// Sample Gatling load test
import io.gatling.core.Predef._
import io.gatling.http.Predef._
import scala.concurrent.duration._

class BasicSimulation extends Simulation {

  val httpProtocol = http
    .baseUrl("http://localhost:8080")
    .acceptHeader("text/html,application/json")
    .userAgentHeader("Gatling Load Test")

  val scn = scenario("Basic Load Test")
    .exec(http("home_page")
      .get("/"))
    .pause(1)
    .exec(http("api_endpoint")
      .get("/api/users")
      .check(status.is(200)))

  setUp(
    scn.inject(rampUsers(100) during (30 seconds))
  ).protocols(httpProtocol)
}

// Run with: mvn gatling:test
```''',
            'selenium_java':
            '''
```java
// Sample Java Selenium WebDriver Test
import org.junit.jupiter.api.*;
import org.openqa.selenium.WebDriver;
import org.openqa.selenium.chrome.ChromeDriver;
import org.openqa.selenium.chrome.ChromeOptions;
import org.openqa.selenium.By;
import org.openqa.selenium.WebElement;
import org.openqa.selenium.support.ui.WebDriverWait;
import org.openqa.selenium.support.ui.ExpectedConditions;
import org.openqa.selenium.support.PageFactory;
import org.openqa.selenium.support.FindBy;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.TimeUnit;

public class SeleniumWebDriverTest {
    private WebDriver driver;
    private WebDriverWait wait;
    
    @BeforeEach
    public void setUp() {
        // Configure Chrome options
        ChromeOptions options = new ChromeOptions();
        options.addArguments("--headless"); // Run in headless mode
        options.addArguments("--no-sandbox");
        options.addArguments("--disable-dev-shm-usage");
        options.addArguments("--disable-gpu");
        options.addArguments("--window-size=1920,1080");
        
        driver = new ChromeDriver(options);
        driver.manage().timeouts().implicitlyWait(Duration.ofSeconds(10));
        wait = new WebDriverWait(driver, Duration.ofSeconds(15));
    }
    
    @Test
    @DisplayName("Test Homepage Loading")
    public void testHomepageLoading() {
        driver.get("https://httpbin.org/html");
        
        // Verify page title
        String title = driver.getTitle();
        Assertions.assertTrue(title.contains("Herman Melville"), 
            "Page title should contain 'Herman Melville'");
        
        // Wait for and verify specific element
        WebElement heading = wait.until(
            ExpectedConditions.presenceOfElementLocated(By.tagName("h1"))
        );
        Assertions.assertTrue(heading.isDisplayed(), "H1 heading should be visible");
        
        // Verify page content
        String pageSource = driver.getPageSource();
        Assertions.assertTrue(pageSource.contains("Moby-Dick"), 
            "Page should contain 'Moby-Dick' text");
    }
    
    @Test
    @DisplayName("Test Form Interaction")
    public void testFormInteraction() {
        driver.get("https://httpbin.org/forms/post");
        
        // Fill out form fields
        WebElement customerNameField = driver.findElement(By.name("custname"));
        WebElement customerTelField = driver.findElement(By.name("custtel"));
        WebElement emailField = driver.findElement(By.name("custemail"));
        
        customerNameField.sendKeys("John Doe");
        customerTelField.sendKeys("123-456-7890");
        emailField.sendKeys("john.doe@example.com");
        
        // Select delivery option
        WebElement mediumDelivery = driver.findElement(By.xpath("//input[@value='medium']"));
        mediumDelivery.click();
        
        // Submit form
        WebElement submitButton = driver.findElement(By.xpath("//input[@type='submit']"));
        submitButton.click();
        
        // Verify form submission response
        wait.until(ExpectedConditions.urlContains("/post"));
        String currentUrl = driver.getCurrentUrl();
        Assertions.assertTrue(currentUrl.contains("/post"), 
            "Should redirect to POST endpoint after form submission");
    }
    
    @Test
    @DisplayName("Test Multiple Elements and Navigation")
    public void testMultipleElementsAndNavigation() {
        driver.get("https://httpbin.org/");
        
        // Find and verify multiple navigation links
        List<WebElement> links = driver.findElements(By.tagName("a"));
        Assertions.assertTrue(links.size() > 0, "Should have navigation links");
        
        // Test navigation to different endpoint
        WebElement jsonLink = wait.until(
            ExpectedConditions.elementToBeClickable(By.linkText("/json"))
        );
        jsonLink.click();
        
        // Verify JSON endpoint response
        wait.until(ExpectedConditions.urlContains("/json"));
        WebElement jsonResponse = driver.findElement(By.tagName("pre"));
        String jsonText = jsonResponse.getText();
        Assertions.assertTrue(jsonText.contains("{"), "Should display JSON response");
        Assertions.assertTrue(jsonText.contains("slideshow"), "Should contain slideshow data");
    }
    
    @Test
    @DisplayName("Test Browser Back and Forward Navigation")
    public void testBrowserNavigation() {
        // Navigate to first page
        driver.get("https://httpbin.org/html");
        String firstPageTitle = driver.getTitle();
        
        // Navigate to second page
        driver.get("https://httpbin.org/json");
        
        // Use browser back button
        driver.navigate().back();
        wait.until(ExpectedConditions.titleContains("Herman"));
        String backPageTitle = driver.getTitle();
        Assertions.assertEquals(firstPageTitle, backPageTitle, 
            "Back navigation should return to previous page");
        
        // Use browser forward button
        driver.navigate().forward();
        wait.until(ExpectedConditions.urlContains("/json"));
        String currentUrl = driver.getCurrentUrl();
        Assertions.assertTrue(currentUrl.contains("/json"), 
            "Forward navigation should go to JSON page");
    }
    
    @Test
    @DisplayName("Test Element States and Conditions")
    public void testElementStatesAndConditions() {
        driver.get("https://httpbin.org/forms/post");
        
        // Test element visibility
        WebElement form = driver.findElement(By.tagName("form"));
        Assertions.assertTrue(form.isDisplayed(), "Form should be visible");
        
        // Test element enablement
        WebElement submitButton = driver.findElement(By.xpath("//input[@type='submit']"));
        Assertions.assertTrue(submitButton.isEnabled(), "Submit button should be enabled");
        
        // Test text field interaction
        WebElement nameField = driver.findElement(By.name("custname"));
        nameField.clear();
        nameField.sendKeys("Test User");
        
        String fieldValue = nameField.getAttribute("value");
        Assertions.assertEquals("Test User", fieldValue, 
            "Field should contain entered text");
    }
    
    @AfterEach
    public void tearDown() {
        if (driver != null) {
            driver.quit();
        }
    }
}

// Page Object Model Example
class LoginPage {
    private WebDriver driver;
    private WebDriverWait wait;
    
    @FindBy(name = "username")
    private WebElement usernameField;
    
    @FindBy(name = "password")
    private WebElement passwordField;
    
    @FindBy(xpath = "//button[@type='submit']")
    private WebElement loginButton;
    
    @FindBy(className = "error-message")
    private WebElement errorMessage;
    
    public LoginPage(WebDriver driver) {
        this.driver = driver;
        this.wait = new WebDriverWait(driver, Duration.ofSeconds(10));
        PageFactory.initElements(driver, this);
    }
    
    public void enterUsername(String username) {
        wait.until(ExpectedConditions.visibilityOf(usernameField));
        usernameField.clear();
        usernameField.sendKeys(username);
    }
    
    public void enterPassword(String password) {
        passwordField.clear();
        passwordField.sendKeys(password);
    }
    
    public void clickLogin() {
        loginButton.click();
    }
    
    public boolean isErrorMessageDisplayed() {
        try {
            return errorMessage.isDisplayed();
        } catch (Exception e) {
            return false;
        }
    }
    
    public String getErrorMessage() {
        if (isErrorMessageDisplayed()) {
            return errorMessage.getText();
        }
        return "";
    }
}

// Data-Driven Test Example
@TestMethodOrder(OrderAnnotation.class)
class DataDrivenSeleniumTest {
    private WebDriver driver;
    
    @BeforeAll
    static void setUpClass() {
        // Set up test data or configuration
    }
    
    @ParameterizedTest
    @Order(1)
    @ValueSource(strings = {"https://httpbin.org/get", "https://httpbin.org/json", "https://httpbin.org/html"})
    @DisplayName("Test Multiple URLs Load Successfully")
    void testMultipleUrls(String url) {
        ChromeOptions options = new ChromeOptions();
        options.addArguments("--headless");
        driver = new ChromeDriver(options);
        
        try {
            driver.get(url);
            Assertions.assertNotNull(driver.getTitle(), "Page should have a title");
            Assertions.assertTrue(driver.getPageSource().length() > 0, 
                "Page should have content");
        } finally {
            driver.quit();
        }
    }
    
    @ParameterizedTest
    @Order(2)
    @CsvSource({
        "John Doe, john@example.com, 555-1234",
        "Jane Smith, jane@example.com, 555-5678",
        "Bob Johnson, bob@example.com, 555-9012"
    })
    @DisplayName("Test Form Submission with Different Data Sets")
    void testFormWithDifferentDataSets(String name, String email, String phone) {
        ChromeOptions options = new ChromeOptions();
        options.addArguments("--headless");
        driver = new ChromeDriver(options);
        
        try {
            driver.get("https://httpbin.org/forms/post");
            
            driver.findElement(By.name("custname")).sendKeys(name);
            driver.findElement(By.name("custemail")).sendKeys(email);
            driver.findElement(By.name("custtel")).sendKeys(phone);
            
            driver.findElement(By.xpath("//input[@type='submit']")).click();
            
            // Verify form submission
            WebDriverWait wait = new WebDriverWait(driver, Duration.ofSeconds(10));
            wait.until(ExpectedConditions.urlContains("/post"));
            
            String currentUrl = driver.getCurrentUrl();
            Assertions.assertTrue(currentUrl.contains("/post"), 
                "Form submission should redirect to POST endpoint");
                
        } finally {
            driver.quit();
        }
    }
}

// Run with: mvn test -Dtest=SeleniumWebDriverTest
// Or: ./gradlew test --tests SeleniumWebDriverTest
```''',
            'playwright_java':
            '''
```java
// Sample Playwright test for Java
import com.microsoft.playwright.*;
import com.microsoft.playwright.options.*;
import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;

public class PlaywrightJavaTest {
    private static Playwright playwright;
    private static Browser browser;
    private BrowserContext context;
    private Page page;
    
    @BeforeAll
    static void setUpClass() {
        playwright = Playwright.create();
        browser = playwright.chromium().launch(new BrowserType.LaunchOptions()
            .setHeadless(true)
            .setSlowMo(100));
    }
    
    @AfterAll
    static void tearDownClass() {
        if (browser != null) {
            browser.close();
        }
        if (playwright != null) {
            playwright.close();
        }
    }
    
    @BeforeEach
    void setUp() {
        context = browser.newContext(new Browser.NewContextOptions()
            .setViewportSize(1280, 720)
            .setUserAgent("Playwright Java Test Agent"));
        page = context.newPage();
    }
    
    @AfterEach
    void tearDown() {
        if (page != null) {
            page.close();
        }
        if (context != null) {
            context.close();
        }
    }
    
    @Test
    @DisplayName("Test Homepage Navigation and Content Verification")
    void testHomepageNavigation() {
        page.navigate("https://httpbin.org/html");
        
        // Verify page title
        String title = page.title();
        assertTrue(title.contains("Herman Melville"), 
            "Page title should contain 'Herman Melville'");
        
        // Verify page content
        Locator heading = page.locator("h1");
        assertNotNull(heading.textContent());
        assertTrue(heading.textContent().contains("Herman Melville"));
        
        Locator paragraph = page.locator("p").first();
        assertTrue(paragraph.textContent().contains("Moby-Dick"));
        
        // Take screenshot
        page.screenshot(new Page.ScreenshotOptions()
            .setPath(Paths.get("screenshots/homepage.png")));
    }
    
    @Test
    @DisplayName("Test Form Interaction and Submission")
    void testFormInteraction() {
        page.navigate("https://httpbin.org/forms/post");
        
        // Fill form fields
        page.fill("input[name='custname']", "John Doe");
        page.fill("input[name='custtel']", "555-1234");
        page.fill("input[name='custemail']", "john.doe@example.com");
        
        // Select radio button
        page.click("input[value='medium']");
        
        // Submit form
        page.click("input[type='submit']");
        
        // Wait for navigation and verify URL
        page.waitForURL("**/post");
        assertTrue(page.url().contains("/post"), 
            "Should redirect to POST endpoint after form submission");
        
        // Verify submitted data appears in response
        String responseContent = page.locator("pre").textContent();
        assertTrue(responseContent.contains("John Doe"));
        assertTrue(responseContent.contains("john.doe@example.com"));
    }
    
    @Test
    @DisplayName("Test API Endpoints and JSON Responses")
    void testApiRequestsAndResponses() {
        page.navigate("https://httpbin.org/json");
        
        // Verify JSON response is displayed
        String jsonContent = page.locator("pre").textContent();
        assertTrue(jsonContent.contains("slideshow"));
        assertTrue(jsonContent.contains("title"));
        
        // Navigate to different API endpoint
        page.navigate("https://httpbin.org/get");
        
        // Verify GET response structure
        String responseContent = page.locator("pre").textContent();
        assertTrue(responseContent.contains("args"));
        assertTrue(responseContent.contains("headers"));
        assertTrue(responseContent.contains("url"));
    }
    
    @Test
    @DisplayName("Test Multiple Browser Contexts for Isolation")
    void testMultipleBrowserContexts() {
        // Create first context
        BrowserContext context1 = browser.newContext();
        Page page1 = context1.newPage();
        page1.navigate("https://httpbin.org/cookies/set/session1/value1");
        
        // Create second context
        BrowserContext context2 = browser.newContext();
        Page page2 = context2.newPage();
        page2.navigate("https://httpbin.org/cookies/set/session2/value2");
        
        // Verify contexts are isolated
        page1.navigate("https://httpbin.org/cookies");
        String cookies1 = page1.locator("pre").textContent();
        assertTrue(cookies1.contains("session1"));
        assertFalse(cookies1.contains("session2"));
        
        page2.navigate("https://httpbin.org/cookies");
        String cookies2 = page2.locator("pre").textContent();
        assertTrue(cookies2.contains("session2"));
        assertFalse(cookies2.contains("session1"));
        
        context1.close();
        context2.close();
    }
    
    @Test
    @DisplayName("Test Mobile Viewport Simulation")
    void testMobileViewport() {
        BrowserContext mobileContext = browser.newContext(new Browser.NewContextOptions()
            .setViewportSize(375, 667)
            .setUserAgent("Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15"));
        
        Page mobilePage = mobileContext.newPage();
        mobilePage.navigate("https://httpbin.org/user-agent");
        
        // Verify mobile user agent
        String userAgentText = mobilePage.locator("pre").textContent();
        assertTrue(userAgentText.contains("iPhone"));
        
        mobileContext.close();
    }
    
    @Test
    @DisplayName("Test Network Request Interception and Mocking")
    void testNetworkInterception() {
        // Mock API response
        page.route("**/json", route -> {
            route.fulfill(new Route.FulfillOptions()
                .setStatus(200)
                .setContentType("application/json")
                .setBody("{\\"mocked\\": true, \\"message\\": \\"This is a mocked response\\"}"));
        });
        
        page.navigate("https://httpbin.org/json");
        
        // Verify mocked response
        String content = page.locator("pre").textContent();
        assertTrue(content.contains("mocked"));
        assertTrue(content.contains("This is a mocked response"));
    }
    
    @Test
    @DisplayName("Test File Upload Functionality")
    void testFileUpload() {
        page.navigate("https://httpbin.org/forms/post");
        
        // Create a temporary file for upload
        try {
            Path tempFile = Files.createTempFile("test", ".txt");
            Files.write(tempFile, "Test file content".getBytes());
            
            // Upload file (if file input exists)
            Locator fileInput = page.locator("input[type='file']");
            if (fileInput.count() > 0) {
                fileInput.setInputFiles(tempFile);
            }
            
            Files.deleteIfExists(tempFile);
        } catch (Exception e) {
            // File upload test skipped if no file input available
            System.out.println("File upload test skipped: " + e.getMessage());
        }
    }
    
    @ParameterizedTest
    @ValueSource(strings = {"/get", "/json", "/html", "/xml"})
    @DisplayName("Test Multiple HTTP Endpoints")
    void testHttpEndpoints(String endpoint) {
        page.navigate("https://httpbin.org" + endpoint);
        
        // Verify page loads successfully
        assertNotNull(page.title());
        
        // Verify content is present
        String pageContent = page.content();
        assertTrue(pageContent.length() > 0);
    }
    
    @Test
    @DisplayName("Test Page Performance Metrics")
    void testPagePerformanceMetrics() {
        // Navigate to page and measure load time
        long startTime = System.currentTimeMillis();
        page.navigate("https://httpbin.org/html");
        page.waitForLoadState(LoadState.NETWORKIDLE);
        long endTime = System.currentTimeMillis();
        
        long loadTime = endTime - startTime;
        System.out.println("Page load time: " + loadTime + "ms");
        
        // Assert reasonable load time (less than 10 seconds)
        assertTrue(loadTime < 10000, "Page should load within 10 seconds");
    }
    
    @Test
    @DisplayName("Test Cross-Browser Compatibility")
    void testCrossBrowserCompatibility() {
        // Test with different browsers if available
        Browser firefoxBrowser = null;
        Browser webkitBrowser = null;
        
        try {
            // Test Firefox
            firefoxBrowser = playwright.firefox().launch(new BrowserType.LaunchOptions().setHeadless(true));
            BrowserContext firefoxContext = firefoxBrowser.newContext();
            Page firefoxPage = firefoxContext.newPage();
            
            firefoxPage.navigate("https://httpbin.org/html");
            assertTrue(firefoxPage.title().contains("Herman Melville"));
            firefoxContext.close();
            
            // Test WebKit (Safari)
            webkitBrowser = playwright.webkit().launch(new BrowserType.LaunchOptions().setHeadless(true));
            BrowserContext webkitContext = webkitBrowser.newContext();
            Page webkitPage = webkitContext.newPage();
            
            webkitPage.navigate("https://httpbin.org/html");
            assertTrue(webkitPage.title().contains("Herman Melville"));
            webkitContext.close();
            
        } catch (Exception e) {
            System.out.println("Cross-browser test limited: " + e.getMessage());
        } finally {
            if (firefoxBrowser != null) firefoxBrowser.close();
            if (webkitBrowser != null) webkitBrowser.close();
        }
    }
}

// Dependencies needed in pom.xml:
/*
<dependency>
    <groupId>com.microsoft.playwright</groupId>
    <artifactId>playwright</artifactId>
    <version>1.40.0</version>
</dependency>
<dependency>
    <groupId>org.junit.jupiter</groupId>
    <artifactId>junit-jupiter</artifactId>
    <version>5.9.2</version>
    <scope>test</scope>
</dependency>
*/

// Run with: mvn test -Dtest=PlaywrightJavaTest
// Or: ./gradlew test --tests PlaywrightJavaTest
```''',
            'playwright_mcp_java':
            '''
```java
// Sample Playwright with MCP (Model Context Protocol) test for Java
import com.microsoft.playwright.*;
import com.microsoft.playwright.options.*;
import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import com.mcp.client.MCPClient;
import com.mcp.tools.PlaywrightMCPTools;

public class PlaywrightMCPJavaTest {
    private static Playwright playwright;
    private static Browser browser;
    private MCPClient mcpClient;
    
    @BeforeAll
    static void setupClass() {
        playwright = Playwright.create();
        browser = playwright.chromium().launch(new BrowserType.LaunchOptions().setHeadless(true));
    }
    
    @AfterAll
    static void teardownClass() {
        if (browser != null) {
            browser.close();
        }
        if (playwright != null) {
            playwright.close();
        }
    }
    
    @BeforeEach
    void setUp() {
        // Initialize MCP client for AI-enhanced testing
        mcpClient = new MCPClient("ws://localhost:8765", "2024-11-05");
        mcpClient.connect();
    }
    
    @AfterEach
    void tearDown() {
        if (mcpClient != null) {
            mcpClient.disconnect();
        }
    }
    
    @Test
    void testAIEnhancedNavigation() {
        BrowserContext context = browser.newContext(new Browser.NewContextOptions()
            .setViewportSize(1280, 720)
            .setUserAgent("Playwright MCP Java Test Agent"));
        
        Page page = context.newPage();
        PlaywrightMCPTools mcpTools = new PlaywrightMCPTools(page, mcpClient);
        
        page.navigate("https://httpbin.org/html");
        
        // Use MCP to analyze page structure
        Map<String, Object> pageAnalysis = mcpTools.analyzePageStructure();
        assertTrue((Boolean) pageAnalysis.get("hasHeadings"));
        assertTrue((Integer) pageAnalysis.get("interactiveElements") > 0);
        
        // AI-assisted element detection
        Map<String, Object> mainHeading = mcpTools.findElementByDescription("main page heading");
        String selector = (String) mainHeading.get("selector");
        assertThat(page.locator(selector)).containsText("Herman Melville");
        
        context.close();
    }
    
    @Test
    void testIntelligentFormFilling() {
        BrowserContext context = browser.newContext();
        Page page = context.newPage();
        PlaywrightMCPTools mcpTools = new PlaywrightMCPTools(page, mcpClient);
        
        page.navigate("https://httpbin.org/forms/post");
        
        // Use MCP to identify form fields intelligently
        Map<String, Object> formAnalysis = mcpTools.analyzeFormStructure();
        
        // AI-assisted form filling
        Map<String, String> testData = Map.of(
            "name", "John Doe",
            "phone", "555-1234",
            "email", "john.doe@example.com",
            "size", "medium"
        );
        
        for (Map.Entry<String, String> entry : testData.entrySet()) {
            Map<String, Object> fieldInfo = mcpTools.findFormField(entry.getKey(), formAnalysis);
            String fieldSelector = (String) fieldInfo.get("selector");
            String fieldType = (String) fieldInfo.get("type");
            
            if ("radio".equals(fieldType)) {
                page.click(fieldSelector);
            } else {
                page.fill(fieldSelector, entry.getValue());
            }
        }
        
        page.click("input[type=\"submit\"]");
        
        // Verify submission with AI assistance
        Map<String, Object> responseData = mcpTools.extractResponseData();
        @SuppressWarnings("unchecked")
        Map<String, Object> formData = (Map<String, Object>) responseData.get("form");
        assertEquals("John Doe", formData.get("custname"));
        
        context.close();
    }
    
    @Test
    void testAccessibilityValidation() {
        BrowserContext context = browser.newContext();
        Page page = context.newPage();
        PlaywrightMCPTools mcpTools = new PlaywrightMCPTools(page, mcpClient);
        
        page.navigate("https://httpbin.org/html");
        
        // Run AI-powered accessibility analysis
        Map<String, Object> accessibilityReport = mcpTools.analyzeAccessibility();
        
        // Verify accessibility standards
        assertTrue((Boolean) accessibilityReport.get("hasAltTextForImages"));
        assertTrue((Boolean) accessibilityReport.get("headingStructureValid"));
        assertTrue((Double) accessibilityReport.get("colorContrastRatio") >= 4.5);
        
        // Check for common accessibility issues
        @SuppressWarnings("unchecked")
        List<String> issues = (List<String>) accessibilityReport.get("issues");
        assertTrue(issues.isEmpty(), "Accessibility issues found: " + issues);
        
        context.close();
    }
    
    @Test
    void testPerformanceAnalysis() {
        BrowserContext context = browser.newContext();
        Page page = context.newPage();
        PlaywrightMCPTools mcpTools = new PlaywrightMCPTools(page, mcpClient);
        
        // Start performance monitoring
        mcpTools.startPerformanceMonitoring();
        
        page.navigate("https://httpbin.org/html");
        
        // Get AI-analyzed performance metrics
        Map<String, Object> performanceReport = mcpTools.getPerformanceAnalysis();
        
        // Verify performance thresholds
        assertTrue((Integer) performanceReport.get("pageLoadTime") < 3000); // 3 seconds
        assertTrue((Integer) performanceReport.get("firstContentfulPaint") < 1500); // 1.5 seconds
        assertTrue((Integer) performanceReport.get("largestContentfulPaint") < 2500); // 2.5 seconds
        
        // AI suggestions for performance improvements
        @SuppressWarnings("unchecked")
        List<String> suggestions = (List<String>) performanceReport.get("optimizationSuggestions");
        assertNotNull(suggestions);
        assertTrue(suggestions instanceof List);
        
        context.close();
    }
    
    @Test
    void testVisualRegressionDetection() {
        BrowserContext context = browser.newContext();
        Page page = context.newPage();
        PlaywrightMCPTools mcpTools = new PlaywrightMCPTools(page, mcpClient);
        
        page.navigate("https://httpbin.org/html");
        
        // Take baseline screenshot
        String baselinePath = "screenshots/baseline.png";
        page.screenshot(new Page.ScreenshotOptions().setPath(Paths.get(baselinePath)));
        
        // Use MCP to analyze visual differences
        Map<String, Object> visualAnalysis = mcpTools.compareVisualState(baselinePath);
        
        // Verify no significant visual changes
        assertTrue((Double) visualAnalysis.get("similarityScore") > 0.95);
        @SuppressWarnings("unchecked")
        List<String> differences = (List<String>) visualAnalysis.get("detectedDifferences");
        assertTrue(differences.isEmpty());
        
        context.close();
    }
    
    @Test
    void testCrossBrowserAITesting() {
        String[] browsers = {"chromium", "firefox", "webkit"};
        Map<String, Map<String, Object>> testResults = new HashMap<>();
        
        for (String browserName : browsers) {
            try {
                Browser testBrowser = switch (browserName) {
                    case "firefox" -> playwright.firefox().launch(new BrowserType.LaunchOptions().setHeadless(true));
                    case "webkit" -> playwright.webkit().launch(new BrowserType.LaunchOptions().setHeadless(true));
                    default -> playwright.chromium().launch(new BrowserType.LaunchOptions().setHeadless(true));
                };
                
                BrowserContext context = testBrowser.newContext();
                Page page = context.newPage();
                PlaywrightMCPTools mcpTools = new PlaywrightMCPTools(page, mcpClient);
                
                page.navigate("https://httpbin.org/html");
                
                // AI analysis for browser compatibility
                Map<String, Object> compatibilityReport = mcpTools.analyzeBrowserCompatibility();
                testResults.put(browserName, compatibilityReport);
                
                testBrowser.close();
            } catch (Exception e) {
                System.out.println("Browser " + browserName + " test limited: " + e.getMessage());
            }
        }
        
        // Compare AI analyses across browsers
        Map<String, Object> compatibilityAnalysis = mcpClient.compareBrowserResults(testResults);
        
        // Verify cross-browser consistency
        assertTrue((Double) compatibilityAnalysis.get("overallCompatibility") > 0.9);
        @SuppressWarnings("unchecked")
        List<String> criticalDifferences = (List<String>) compatibilityAnalysis.get("criticalDifferences");
        assertTrue(criticalDifferences.isEmpty());
    }
}

// MCP Tools Implementation for Java
class PlaywrightMCPTools {
    private final Page page;
    private final MCPClient mcpClient;
    private long performanceStartTime;
    
    public PlaywrightMCPTools(Page page, MCPClient mcpClient) {
        this.page = page;
        this.mcpClient = mcpClient;
    }
    
    public Map<String, Object> analyzePageStructure() {
        String pageHtml = page.content();
        Map<String, Object> params = Map.of("html", pageHtml);
        return mcpClient.callTool("analyze_page", params);
    }
    
    public Map<String, Object> findElementByDescription(String description) {
        String pageHtml = page.content();
        Map<String, Object> params = Map.of("html", pageHtml, "description", description);
        return mcpClient.callTool("find_element", params);
    }
    
    public Map<String, Object> analyzeFormStructure() {
        String pageHtml = page.content();
        Map<String, Object> params = Map.of("html", pageHtml);
        return mcpClient.callTool("analyze_form", params);
    }
    
    public Map<String, Object> findFormField(String fieldType, Map<String, Object> formAnalysis) {
        Map<String, Object> params = Map.of("fieldType", fieldType, "formAnalysis", formAnalysis);
        return mcpClient.callTool("find_form_field", params);
    }
    
    public Map<String, Object> extractResponseData() {
        String pageContent = page.content();
        Map<String, Object> params = Map.of("content", pageContent);
        return mcpClient.callTool("extract_data", params);
    }
    
    public Map<String, Object> analyzeAccessibility() {
        String pageHtml = page.content();
        Map<String, Object> params = Map.of("html", pageHtml);
        return mcpClient.callTool("analyze_accessibility", params);
    }
    
    public void startPerformanceMonitoring() {
        this.performanceStartTime = System.currentTimeMillis();
    }
    
    public Map<String, Object> getPerformanceAnalysis() {
        Object metrics = page.evaluate("""
            () => {
                return {
                    navigation: performance.getEntriesByType('navigation')[0],
                    paint: performance.getEntriesByType('paint'),
                    resource: performance.getEntriesByType('resource')
                };
            }
        """);
        Map<String, Object> params = Map.of("metrics", metrics);
        return mcpClient.callTool("analyze_performance", params);
    }
    
    public Map<String, Object> compareVisualState(String baselinePath) {
        byte[] currentScreenshot = page.screenshot();
        Map<String, Object> params = Map.of(
            "baselinePath", baselinePath, 
            "currentScreenshot", currentScreenshot
        );
        return mcpClient.callTool("compare_visual", params);
    }
    
    public Map<String, Object> analyzeBrowserCompatibility() {
        Object browserInfo = page.evaluate("""
            () => {
                return {
                    userAgent: navigator.userAgent,
                    viewport: {
                        width: window.innerWidth,
                        height: window.innerHeight
                    },
                    features: {
                        localStorage: typeof Storage !== 'undefined',
                        webGL: !!window.WebGLRenderingContext,
                        webWorkers: typeof Worker !== 'undefined'
                    }
                };
            }
        """);
        Map<String, Object> params = Map.of("browserInfo", browserInfo);
        return mcpClient.callTool("analyze_browser", params);
    }
}

// MCP Client Implementation for Java
class MCPClient {
    private final String serverUrl;
    private final String protocolVersion;
    private boolean connected = false;
    
    public MCPClient(String serverUrl, String protocolVersion) {
        this.serverUrl = serverUrl;
        this.protocolVersion = protocolVersion;
    }
    
    public void connect() {
        // Implementation would connect to actual MCP server
        this.connected = true;
        System.out.println("Connected to MCP server at " + serverUrl);
    }
    
    public void disconnect() {
        this.connected = false;
        System.out.println("Disconnected from MCP server");
    }
    
    public Map<String, Object> callTool(String toolName, Map<String, Object> params) {
        if (!connected) {
            throw new RuntimeException("Not connected to MCP server");
        }
        
        // Mock implementation - in real scenario, this would call the MCP server
        return switch (toolName) {
            case "analyze_page" -> Map.of("hasHeadings", true, "interactiveElements", 3);
            case "find_element" -> Map.of("selector", "h1", "confidence", 0.95);
            case "analyze_form" -> Map.of("fields", List.of("custname", "custtel", "custemail", "size"));
            case "find_form_field" -> Map.of("selector", "input[name=\"custname\"]", "type", "text");
            case "extract_data" -> Map.of("form", Map.of("custname", "John Doe"));
            case "analyze_accessibility" -> Map.of(
                "hasAltTextForImages", true,
                "headingStructureValid", true,
                "colorContrastRatio", 7.2,
                "issues", List.of()
            );
            case "analyze_performance" -> Map.of(
                "pageLoadTime", 1200,
                "firstContentfulPaint", 800,
                "largestContentfulPaint", 1100,
                "optimizationSuggestions", List.of("Enable compression", "Optimize images")
            );
            case "compare_visual" -> Map.of("similarityScore", 0.98, "detectedDifferences", List.of());
            case "analyze_browser" -> Map.of("compatibilityScore", 0.95, "supportedFeatures", List.of("localStorage", "webGL"));
            default -> Map.of("error", "Unknown tool: " + toolName);
        };
    }
    
    public Map<String, Object> compareBrowserResults(Map<String, Map<String, Object>> results) {
        return Map.of(
            "overallCompatibility", 0.92,
            "criticalDifferences", List.of(),
            "minorDifferences", List.of("Font rendering variations")
        );
    }
}

// Dependencies needed in pom.xml:
/*
<dependency>
    <groupId>com.microsoft.playwright</groupId>
    <artifactId>playwright</artifactId>
    <version>1.40.0</version>
</dependency>
<dependency>
    <groupId>org.junit.jupiter</groupId>
    <artifactId>junit-jupiter</artifactId>
    <version>5.9.2</version>
    <scope>test</scope>
</dependency>
<dependency>
    <groupId>com.mcp</groupId>
    <artifactId>mcp-client-java</artifactId>
    <version>1.0.0</version>
</dependency>
<dependency>
    <groupId>org.java-websocket</groupId>
    <artifactId>Java-WebSocket</artifactId>
    <version>1.5.3</version>
</dependency>
*/

// Run with: mvn test -Dtest=PlaywrightMCPJavaTest
// Or: ./gradlew test --tests PlaywrightMCPJavaTest
// Or: mvn test -Dtest=PlaywrightMCPJavaTest -Dmcp.server=ws://localhost:8765
```''',
            # Additional JavaScript frameworks
            'mocha':
            '''
```javascript
// Sample Mocha test
const assert = require('assert');
const Calculator = require('../src/calculator');

describe('Calculator', function() {
  let calculator;
  
  beforeEach(function() {
    calculator = new Calculator();
  });
  
  describe('#add()', function() {
    it('should return 4 when adding 2 + 2', function() {
      const result = calculator.add(2, 2);
      assert.strictEqual(result, 4);
    });
    
    it('should handle negative numbers', function() {
      const result = calculator.add(-1, 1);
      assert.strictEqual(result, 0);
    });
  });
  
  describe('#multiply()', function() {
    it('should return 15 when multiplying 3 * 5', function() {
      const result = calculator.multiply(3, 5);
      assert.strictEqual(result, 15);
    });
  });
});

// Run with: npm test
```''',
            'playwright':
            '''
```javascript
// Sample Playwright test
const { test, expect } = require('@playwright/test');

test.describe('Website Tests', () => {
  test('homepage loads correctly', async ({ page }) => {
    await page.goto('http://localhost:3000');
    
    await expect(page).toHaveTitle(/Welcome/);
    await expect(page.locator('h1')).toContainText('Welcome');
  });
  
  test('login functionality', async ({ page }) => {
    await page.goto('http://localhost:3000/login');
    
    await page.fill('#username', 'testuser');
    await page.fill('#password', 'password123');
    await page.click('#login-button');
    
    await expect(page).toHaveURL(/dashboard/);
    await expect(page.locator('.welcome-message')).toBeVisible();
  });
  
  test('form submission', async ({ page }) => {
    await page.goto('http://localhost:3000/contact');
    
    await page.fill('#name', 'John Doe');
    await page.fill('#email', 'john@example.com');
    await page.fill('#message', 'Test message');
    await page.click('#submit');
    
    await expect(page.locator('.success-message')).toBeVisible();
  });
});

// Run with: npx playwright test
```''',
            'playwright_mcp':
            '''
```javascript
// Sample Playwright with MCP (Model Context Protocol) test for JavaScript
const { test, expect } = require('@playwright/test');
const { MCPClient } = require('mcp-client-js');
const { PlaywrightMCPTools } = require('./mcp-tools');

// Configure MCP client
let mcpClient;

test.beforeAll(async () => {
  mcpClient = new MCPClient('ws://localhost:8765', '2024-11-05');
  await mcpClient.connect();
});

test.afterAll(async () => {
  if (mcpClient) {
    await mcpClient.disconnect();
  }
});

test.describe('AI-Enhanced Playwright Tests with MCP', () => {
  test('AI-enhanced navigation and element detection', async ({ page }) => {
    const mcpTools = new PlaywrightMCPTools(page, mcpClient);
    
    await page.goto('https://httpbin.org/html');
    
    // Use MCP to analyze page structure
    const pageAnalysis = await mcpTools.analyzePageStructure();
    expect(pageAnalysis.hasHeadings).toBe(true);
    expect(pageAnalysis.interactiveElements).toBeGreaterThan(0);
    
    // AI-assisted element detection
    const mainHeading = await mcpTools.findElementByDescription('main page heading');
    await expect(page.locator(mainHeading.selector)).toContainText('Herman Melville');
  });
  
  test('intelligent form filling with MCP assistance', async ({ page }) => {
    const mcpTools = new PlaywrightMCPTools(page, mcpClient);
    
    await page.goto('https://httpbin.org/forms/post');
    
    // Use MCP to identify form fields intelligently
    const formAnalysis = await mcpTools.analyzeFormStructure();
    
    // AI-assisted form filling
    const testData = {
      name: 'John Doe',
      phone: '555-1234',
      email: 'john.doe@example.com',
      size: 'medium'
    };
    
    for (const [fieldType, value] of Object.entries(testData)) {
      const fieldInfo = await mcpTools.findFormField(fieldType, formAnalysis);
      if (fieldInfo.type === 'radio') {
        await page.click(fieldInfo.selector);
      } else {
        await page.fill(fieldInfo.selector, value);
      }
    }
    
    await page.click('input[type="submit"]');
    
    // Verify submission with AI assistance
    const responseData = await mcpTools.extractResponseData();
    expect(responseData.form.custname).toBe('John Doe');
  });
  
  test('accessibility validation using MCP AI analysis', async ({ page }) => {
    const mcpTools = new PlaywrightMCPTools(page, mcpClient);
    
    await page.goto('https://httpbin.org/html');
    
    // Run AI-powered accessibility analysis
    const accessibilityReport = await mcpTools.analyzeAccessibility();
    
    // Verify accessibility standards
    expect(accessibilityReport.hasAltTextForImages).toBe(true);
    expect(accessibilityReport.headingStructureValid).toBe(true);
    expect(accessibilityReport.colorContrastRatio).toBeGreaterThanOrEqual(4.5);
    
    // Check for common accessibility issues
    expect(accessibilityReport.issues).toHaveLength(0);
  });
  
  test('performance analysis with MCP intelligence', async ({ page }) => {
    const mcpTools = new PlaywrightMCPTools(page, mcpClient);
    
    // Start performance monitoring
    await mcpTools.startPerformanceMonitoring();
    
    await page.goto('https://httpbin.org/html');
    
    // Get AI-analyzed performance metrics
    const performanceReport = await mcpTools.getPerformanceAnalysis();
    
    // Verify performance thresholds
    expect(performanceReport.pageLoadTime).toBeLessThan(3000); // 3 seconds
    expect(performanceReport.firstContentfulPaint).toBeLessThan(1500); // 1.5 seconds
    expect(performanceReport.largestContentfulPaint).toBeLessThan(2500); // 2.5 seconds
    
    // AI suggestions for performance improvements
    expect(Array.isArray(performanceReport.optimizationSuggestions)).toBe(true);
  });
  
  test('visual regression detection using MCP AI', async ({ page }) => {
    const mcpTools = new PlaywrightMCPTools(page, mcpClient);
    
    await page.goto('https://httpbin.org/html');
    
    // Take baseline screenshot
    const baselinePath = 'screenshots/baseline.png';
    await page.screenshot({ path: baselinePath });
    
    // Use MCP to analyze visual differences
    const visualAnalysis = await mcpTools.compareVisualState(baselinePath);
    
    // Verify no significant visual changes
    expect(visualAnalysis.similarityScore).toBeGreaterThan(0.95);
    expect(visualAnalysis.detectedDifferences).toHaveLength(0);
  });
  
  test('dynamic content validation with AI assistance', async ({ page }) => {
    const mcpTools = new PlaywrightMCPTools(page, mcpClient);
    
    await page.goto('https://httpbin.org/json');
    
    // Extract and validate JSON content with AI
    const jsonAnalysis = await mcpTools.analyzeJsonContent();
    
    // AI-powered content validation
    expect(jsonAnalysis.isValidJson).toBe(true);
    expect(jsonAnalysis.structureComplexity).toBe('simple');
    expect(jsonAnalysis.detectedKeys).toContain('slideshow');
    
    // Validate specific content patterns
    const contentValidation = await mcpTools.validateContentPatterns([
      'slideshow data structure',
      'author information',
      'title field'
    ]);
    
    for (const [pattern, result] of Object.entries(contentValidation)) {
      expect(result.found).toBe(true);
    }
  });
  
  test('cross-browser AI testing', async ({ browserName }) => {
    const mcpTools = new PlaywrightMCPTools(page, mcpClient);
    
    await page.goto('https://httpbin.org/html');
    
    // AI analysis for browser compatibility
    const compatibilityReport = await mcpTools.analyzeBrowserCompatibility();
    
    // Store results for cross-browser comparison
    test.info().attach('compatibility-report', {
      body: JSON.stringify(compatibilityReport),
      contentType: 'application/json'
    });
    
    // Verify browser-specific compatibility
    expect(compatibilityReport.compatibilityScore).toBeGreaterThan(0.8);
    expect(compatibilityReport.supportedFeatures).toContain('localStorage');
  });
  
  test('intelligent API testing with MCP', async ({ page }) => {
    const mcpTools = new PlaywrightMCPTools(page, mcpClient);
    
    await page.goto('https://httpbin.org/json');
    
    // AI-powered API response analysis
    const apiAnalysis = await mcpTools.analyzeApiResponse();
    
    // Validate API structure and content
    expect(apiAnalysis.responseType).toBe('json');
    expect(apiAnalysis.statusCode).toBe(200);
    expect(apiAnalysis.dataStructure.isValid).toBe(true);
    
    // AI-generated API test scenarios
    const testScenarios = await mcpTools.generateApiTestScenarios();
    expect(testScenarios.length).toBeGreaterThan(0);
    
    // Execute AI-suggested test cases
    for (const scenario of testScenarios) {
      const result = await mcpTools.executeTestScenario(scenario);
      expect(result.success).toBe(true);
    }
  });
});

// MCP Tools Implementation for JavaScript
class PlaywrightMCPTools {
  constructor(page, mcpClient) {
    this.page = page;
    this.mcpClient = mcpClient;
    this.performanceStartTime = null;
  }
  
  async analyzePageStructure() {
    const pageHtml = await this.page.content();
    return await this.mcpClient.callTool('analyze_page', { html: pageHtml });
  }
  
  async findElementByDescription(description) {
    const pageHtml = await this.page.content();
    return await this.mcpClient.callTool('find_element', {
      html: pageHtml,
      description: description
    });
  }
  
  async analyzeFormStructure() {
    const pageHtml = await this.page.content();
    return await this.mcpClient.callTool('analyze_form', { html: pageHtml });
  }
  
  async findFormField(fieldType, formAnalysis) {
    return await this.mcpClient.callTool('find_form_field', {
      fieldType: fieldType,
      formAnalysis: formAnalysis
    });
  }
  
  async extractResponseData() {
    const pageContent = await this.page.content();
    return await this.mcpClient.callTool('extract_data', { content: pageContent });
  }
  
  async analyzeAccessibility() {
    const pageHtml = await this.page.content();
    return await this.mcpClient.callTool('analyze_accessibility', { html: pageHtml });
  }
  
  async startPerformanceMonitoring() {
    this.performanceStartTime = await this.page.evaluate(() => performance.now());
  }
  
  async getPerformanceAnalysis() {
    const metrics = await this.page.evaluate(() => {
      return {
        navigation: performance.getEntriesByType('navigation')[0],
        paint: performance.getEntriesByType('paint'),
        resource: performance.getEntriesByType('resource')
      };
    });
    return await this.mcpClient.callTool('analyze_performance', { metrics });
  }
  
  async compareVisualState(baselinePath) {
    const currentScreenshot = await this.page.screenshot();
    return await this.mcpClient.callTool('compare_visual', {
      baselinePath: baselinePath,
      currentScreenshot: currentScreenshot
    });
  }
  
  async analyzeJsonContent() {
    const content = await this.page.locator('pre').textContent();
    return await this.mcpClient.callTool('analyze_json', { content });
  }
  
  async validateContentPatterns(patterns) {
    const pageContent = await this.page.content();
    return await this.mcpClient.callTool('validate_patterns', {
      content: pageContent,
      patterns: patterns
    });
  }
  
  async analyzeBrowserCompatibility() {
    const browserInfo = await this.page.evaluate(() => {
      return {
        userAgent: navigator.userAgent,
        viewport: {
          width: window.innerWidth,
          height: window.innerHeight
        },
        features: {
          localStorage: typeof Storage !== 'undefined',
          webGL: !!window.WebGLRenderingContext,
          webWorkers: typeof Worker !== 'undefined'
        }
      };
    });
    return await this.mcpClient.callTool('analyze_browser', { browserInfo });
  }
  
  async analyzeApiResponse() {
    const responseText = await this.page.locator('pre').textContent();
    return await this.mcpClient.callTool('analyze_api', { response: responseText });
  }
  
  async generateApiTestScenarios() {
    const pageContent = await this.page.content();
    return await this.mcpClient.callTool('generate_scenarios', { content: pageContent });
  }
  
  async executeTestScenario(scenario) {
    return await this.mcpClient.callTool('execute_scenario', { scenario });
  }
}

// MCP Client Implementation for JavaScript
class MCPClient {
  constructor(serverUrl, protocolVersion) {
    this.serverUrl = serverUrl;
    this.protocolVersion = protocolVersion;
    this.connected = false;
    this.websocket = null;
  }
  
  async connect() {
    // Implementation would connect to actual MCP server using WebSocket
    this.connected = true;
    console.log(`Connected to MCP server at ${this.serverUrl}`);
  }
  
  async disconnect() {
    this.connected = false;
    if (this.websocket) {
      this.websocket.close();
    }
    console.log('Disconnected from MCP server');
  }
  
  async callTool(toolName, params) {
    if (!this.connected) {
      throw new Error('Not connected to MCP server');
    }
    
    // Mock implementation - in real scenario, this would call the MCP server
    const mockResponses = {
      analyze_page: { hasHeadings: true, interactiveElements: 3 },
      find_element: { selector: 'h1', confidence: 0.95 },
      analyze_form: { fields: ['custname', 'custtel', 'custemail', 'size'] },
      find_form_field: { selector: 'input[name="custname"]', type: 'text' },
      extract_data: { form: { custname: 'John Doe' } },
      analyze_accessibility: {
        hasAltTextForImages: true,
        headingStructureValid: true,
        colorContrastRatio: 7.2,
        issues: []
      },
      analyze_performance: {
        pageLoadTime: 1200,
        firstContentfulPaint: 800,
        largestContentfulPaint: 1100,
        optimizationSuggestions: ['Enable compression', 'Optimize images']
      },
      compare_visual: { similarityScore: 0.98, detectedDifferences: [] },
      analyze_json: {
        isValidJson: true,
        structureComplexity: 'simple',
        detectedKeys: ['slideshow', 'author', 'title']
      },
      validate_patterns: {
        'slideshow data structure': { found: true, confidence: 0.9 },
        'author information': { found: true, confidence: 0.95 },
        'title field': { found: true, confidence: 0.88 }
      },
      analyze_browser: { compatibilityScore: 0.95, supportedFeatures: ['localStorage', 'webGL'] },
      analyze_api: { responseType: 'json', statusCode: 200, dataStructure: { isValid: true } },
      generate_scenarios: [
        { name: 'Test JSON structure', type: 'structure_validation' },
        { name: 'Test response headers', type: 'header_validation' }
      ],
      execute_scenario: { success: true, duration: 45 }
    };
    
    return mockResponses[toolName] || { error: `Unknown tool: ${toolName}` };
  }
  
  async compareBrowserResults(results) {
    return {
      overallCompatibility: 0.92,
      criticalDifferences: [],
      minorDifferences: ['Font rendering variations']
    };
  }
}

// Export classes for use in tests
module.exports = { PlaywrightMCPTools, MCPClient };

// Dependencies needed in package.json:
/*
{
  "devDependencies": {
    "@playwright/test": "^1.40.0",
    "mcp-client-js": "^1.0.0",
    "ws": "^8.14.0"
  },
  "scripts": {
    "test": "npx playwright test",
    "test:headed": "npx playwright test --headed",
    "test:debug": "npx playwright test --debug"
  }
}
*/

// Configuration in playwright.config.js:
/*
module.exports = {
  testDir: './tests',
  use: {
    baseURL: 'https://httpbin.org',
    headless: true,
    screenshot: 'only-on-failure',
    video: 'retain-on-failure'
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
    { name: 'webkit', use: { ...devices['Desktop Safari'] } }
  ]
};
*/

// Run with: npx playwright test
// Or: npx playwright test --browser chromium --headed
// Or: npx playwright test --browser firefox
// Or: npx playwright test --browser webkit
// Or: npm test -- --mcp-server ws://localhost:8765
```''',
            'artillery':
            '''
```yaml
# artillery-config.yml
config:
  target: 'http://localhost:3000'
  phases:
    - duration: 60
      arrivalRate: 10
  defaults:
    headers:
      'User-Agent': 'Artillery Load Test'

scenarios:
  - name: "Homepage and API"
    flow:
      - get:
          url: "/"
      - think: 1
      - get:
          url: "/api/users"
          capture:
            - json: "$.users[0].id"
              as: "userId"
      - get:
          url: "/api/users/{{ userId }}"
```

```bash
# Run with: artillery run artillery-config.yml
```''',
            # Additional Ruby frameworks
            'rspec':
            '''
```ruby
# Sample RSpec test
require 'rspec'
require_relative '../lib/calculator'

RSpec.describe Calculator do
  let(:calculator) { Calculator.new }
  
  describe '#add' do
    it 'adds two positive numbers' do
      expect(calculator.add(2, 3)).to eq(5)
    end
    
    it 'adds negative numbers' do
      expect(calculator.add(-1, -2)).to eq(-3)
    end
    
    it 'adds zero' do
      expect(calculator.add(5, 0)).to eq(5)
    end
  end
  
  describe '#multiply' do
    it 'multiplies two numbers' do
      expect(calculator.multiply(4, 5)).to eq(20)
    end
    
    it 'multiplies by zero' do
      expect(calculator.multiply(10, 0)).to eq(0)
    end
  end
  
  context 'when using invalid input' do
    it 'raises an error for non-numeric input' do
      expect { calculator.add('a', 'b') }.to raise_error(ArgumentError)
    end
  end
end

# Run with: bundle exec rspec
```''',
            'cucumber_ruby':
            '''
```gherkin
# features/calculator.feature
Feature: Calculator operations
  As a user
  I want to perform calculations
  So that I can solve math problems
  
  Scenario: Adding numbers
    Given I have a calculator
    When I add 10 and 15
    Then the result should be 25
    
  Scenario Outline: Multiple calculations
    Given I have a calculator
    When I add <first> and <second>
    Then the result should be <result>
    
    Examples:
      | first | second | result |
      | 1     | 2      | 3      |
      | 5     | 5      | 10     |
      | 0     | 100    | 100    |
```

```ruby
# features/step_definitions/calculator_steps.rb
Given('I have a calculator') do
  @calculator = Calculator.new
end

When('I add {int} and {int}') do |first, second|
  @result = @calculator.add(first, second)
end

Then('the result should be {int}') do |expected|
  expect(@result).to eq(expected)
end

# Run with: bundle exec cucumber
```''',
            # Additional Go frameworks
            'testify':
            '''
```go
// Sample Testify test
package main

import (
    "testing"
    "github.com/stretchr/testify/assert"
    "github.com/stretchr/testify/suite"
)

// Test using assert
func TestCalculatorAdd(t *testing.T) {
    calculator := NewCalculator()
    
    result := calculator.Add(2, 3)
    assert.Equal(t, 5, result, "Addition should work correctly")
    
    result = calculator.Add(-1, 1)
    assert.Equal(t, 0, result, "Should handle negative numbers")
}

// Test suite example
type CalculatorTestSuite struct {
    suite.Suite
    calculator *Calculator
}

func (suite *CalculatorTestSuite) SetupTest() {
    suite.calculator = NewCalculator()
}

func (suite *CalculatorTestSuite) TestMultiplication() {
    result := suite.calculator.Multiply(4, 5)
    suite.Equal(20, result)
}

func (suite *CalculatorTestSuite) TestDivision() {
    result := suite.calculator.Divide(10, 2)
    suite.Equal(5, result)
}

func TestCalculatorSuite(t *testing.T) {
    suite.Run(t, new(CalculatorTestSuite))
}

// Run with: go test
```''',
            'ginkgo':
            '''
```go
// Sample Ginkgo BDD test
package calculator_test

import (
    . "github.com/onsi/ginkgo/v2"
    . "github.com/onsi/gomega"
    "your-project/calculator"
)

var _ = Describe("Calculator", func() {
    var calc *calculator.Calculator
    
    BeforeEach(func() {
        calc = calculator.New()
    })
    
    Describe("Basic operations", func() {
        Context("When adding numbers", func() {
            It("should add positive numbers correctly", func() {
                result := calc.Add(2, 3)
                Expect(result).To(Equal(5))
            })
            
            It("should handle zero values", func() {
                result := calc.Add(0, 5)
                Expect(result).To(Equal(5))
            })
        })
        
        Context("When multiplying numbers", func() {
            It("should multiply correctly", func() {
                result := calc.Multiply(4, 6)
                Expect(result).To(Equal(24))
            })
        })
    })
    
    Describe("Edge cases", func() {
        It("should handle division by zero", func() {
            _, err := calc.Divide(10, 0)
            Expect(err).To(HaveOccurred())
        })
    })
})

// Run with: ginkgo run
```''',
            # Additional Rust frameworks
            'rstest':
            '''
```rust
// Sample RSTest
use rstest::*;

#[rstest]
#[case(2, 3, 5)]
#[case(0, 0, 0)]
#[case(-1, 1, 0)]
fn test_addition(#[case] a: i32, #[case] b: i32, #[case] expected: i32) {
    let calculator = Calculator::new();
    assert_eq!(calculator.add(a, b), expected);
}

#[rstest]
fn test_multiplication(
    #[values(2, 3, 4)] x: i32,
    #[values(5, 6)] y: i32
) {
    let calculator = Calculator::new();
    let result = calculator.multiply(x, y);
    assert_eq!(result, x * y);
}

#[fixture]
fn calculator() -> Calculator {
    Calculator::new()
}

#[rstest]
fn test_with_fixture(calculator: Calculator) {
    assert_eq!(calculator.add(1, 1), 2);
}

// Run with: cargo test
```''',
            'proptest':
            '''
```rust
// Sample PropTest (Property-based testing)
use proptest::prelude::*;

proptest! {
    #[test]
    fn test_addition_commutative(a in 0i32..1000, b in 0i32..1000) {
        let calculator = Calculator::new();
        prop_assert_eq!(calculator.add(a, b), calculator.add(b, a));
    }
    
    #[test]
    fn test_addition_identity(a in 0i32..1000) {
        let calculator = Calculator::new();
        prop_assert_eq!(calculator.add(a, 0), a);
    }
    
    #[test]
    fn test_multiplication_by_zero(a in any::<i32>()) {
        let calculator = Calculator::new();
        prop_assert_eq!(calculator.multiply(a, 0), 0);
    }
}

// Run with: cargo test
```''',
            # .NET frameworks
            'mstest':
            '''
```csharp
// Sample MSTest
using Microsoft.VisualStudio.TestTools.UnitTesting;

[TestClass]
public class CalculatorTests
{
    [TestMethod]
    public void TestAddition()
    {
        var calculator = new Calculator();
        Assert.AreEqual(4, calculator.Add(2, 2));
    }
    
    [TestMethod]
    public void TestSubtraction()
    {
        var calculator = new Calculator();
        Assert.AreEqual(3, calculator.Subtract(5, 2));
    }
}

// Run with: dotnet test
```''',
            'nunit':
            '''
```csharp
// Sample NUnit test
using NUnit.Framework;

[TestFixture]
public class CalculatorTests
{
    [Test]
    public void Add_TwoNumbers_ReturnsSum()
    {
        var calculator = new Calculator();
        Assert.That(calculator.Add(3, 4), Is.EqualTo(7));
    }
    
    [Test]
    public void Divide_ByZero_ThrowsException()
    {
        var calculator = new Calculator();
        Assert.Throws<DivideByZeroException>(() => calculator.Divide(10, 0));
    }
}

// Run with: dotnet test
```''',
            'xunit':
            '''
```csharp
// Sample xUnit.NET test
using Xunit;

public class CalculatorTests
{
    [Fact]
    public void Add_TwoNumbers_ReturnsCorrectSum()
    {
        var calculator = new Calculator();
        Assert.Equal(8, calculator.Add(3, 5));
    }
    
    [Theory]
    [InlineData(1, 2, 3)]
    [InlineData(5, 10, 15)]
    [InlineData(-1, 1, 0)]
    public void Add_MultipleValues_ReturnsCorrectSum(int a, int b, int expected)
    {
        var calculator = new Calculator();
        Assert.Equal(expected, calculator.Add(a, b));
    }
}

// Run with: dotnet test
```''',
            'specflow':
            '''
```gherkin
# Feature file: Calculator.feature
Feature: Calculator Operations
    As a user
    I want to perform calculations
    So that I can solve math problems

Scenario: Add two numbers
    Given I have a calculator
    When I add 5 and 3
    Then the result should be 8
```

```csharp
// Step definitions
[Binding]
public class CalculatorSteps
{
    private Calculator calculator;
    private int result;

    [Given(@"I have a calculator")]
    public void GivenIHaveACalculator()
    {
        calculator = new Calculator();
    }

    [When(@"I add (.*) and (.*)")]
    public void WhenIAddAnd(int num1, int num2)
    {
        result = calculator.Add(num1, num2);
    }

    [Then(@"the result should be (.*)")]
    public void ThenTheResultShouldBe(int expected)
    {
        Assert.AreEqual(expected, result);
    }
}

// Run with: dotnet test
```''',
            # JavaScript frameworks
            'jasmine':
            '''
```javascript
// Sample Jasmine test
describe('Calculator', function() {
  let calculator;
  
  beforeEach(function() {
    calculator = new Calculator();
  });
  
  describe('addition', function() {
    it('should add two positive numbers', function() {
      expect(calculator.add(2, 3)).toBe(5);
    });
    
    it('should handle negative numbers', function() {
      expect(calculator.add(-1, 1)).toBe(0);
    });
  });
  
  describe('multiplication', function() {
    it('should multiply two numbers', function() {
      expect(calculator.multiply(4, 5)).toBe(20);
    });
    
    it('should handle zero', function() {
      expect(calculator.multiply(10, 0)).toBe(0);
    });
  });
});

// Run with: jasmine or npm test
```''',
            'k6':
            '''
```javascript
// Sample k6 load test
import http from 'k6/http';
import { check, sleep } from 'k6';

export let options = {
  vus: 10, // 10 virtual users
  duration: '30s',
};

export default function () {
  let response = http.get('http://localhost:8080/api/users');
  
  check(response, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
  });
  
  sleep(1);
}

// Run with: k6 run script.js
```''',
            # Ruby frameworks
            'minitest':
            '''
```ruby
# Sample Minitest
require 'minitest/autorun'
require_relative '../lib/calculator'

class CalculatorTest < Minitest::Test
  def setup
    @calculator = Calculator.new
  end
  
  def test_addition
    assert_equal 5, @calculator.add(2, 3)
  end
  
  def test_subtraction
    assert_equal 2, @calculator.subtract(5, 3)
  end
  
  def test_multiplication
    assert_equal 12, @calculator.multiply(3, 4)
  end
  
  def test_division_by_zero
    assert_raises(ZeroDivisionError) do
      @calculator.divide(10, 0)
    end
  end
end

// Run with: ruby test_calculator.rb
```''',
            'capybara':
            '''
```ruby
# Sample Capybara Web Testing
require 'capybara/rspec'
require 'selenium-webdriver'

Capybara.configure do |config|
  config.default_driver = :selenium_chrome
  config.app_host = 'http://localhost:3000'
end

RSpec.describe 'Web Application', type: :feature do
  it 'loads the homepage' do
    visit '/'
    expect(page).to have_content('Welcome')
    expect(page).to have_title('My App')
  end
  
  it 'allows user login' do
    visit '/login'
    
    fill_in 'Username', with: 'testuser'
    fill_in 'Password', with: 'password123'
    click_button 'Login'
    
    expect(page).to have_content('Dashboard')
    expect(current_path).to eq('/dashboard')
  end
  
  it 'performs form submission' do
    visit '/contact'
    
    fill_in 'Name', with: 'John Doe'
    fill_in 'Email', with: 'john@example.com'
    fill_in 'Message', with: 'Test message'
    click_button 'Submit'
    
    expect(page).to have_content('Thank you')
  end
end

// Run with: bundle exec rspec
```''',
            # Rust frameworks
            'cucumber_rust':
            '''
```rust
// Sample Cucumber Rust BDD
use cucumber::{given, then, when, World};

#[derive(Debug, Default, World)]
pub struct CalculatorWorld {
    calculator: Calculator,
    result: Option<i32>,
}

#[given("I have a calculator")]
fn i_have_a_calculator(world: &mut CalculatorWorld) {
    world.calculator = Calculator::new();
}

#[when(regex = r"^I add (\d+) and (\d+)$")]
fn i_add_numbers(world: &mut CalculatorWorld, a: i32, b: i32) {
    world.result = Some(world.calculator.add(a, b));
}

#[then(regex = r"^the result should be (\d+)$")]
fn the_result_should_be(world: &mut CalculatorWorld, expected: i32) {
    assert_eq!(world.result.unwrap(), expected);
}

// Run with: cargo test --features cucumber
```''',
            'tokio_test':
            '''
```rust
// Sample Tokio Test (Async Testing)
use tokio::test;
use std::time::Duration;

#[tokio::test]
async fn test_async_calculation() {
    let calculator = AsyncCalculator::new();
    
    let result = calculator.add_async(2, 3).await;
    assert_eq!(result, 5);
}

#[tokio::test]
async fn test_concurrent_calculations() {
    let calculator = AsyncCalculator::new();
    
    let tasks = vec![
        calculator.add_async(1, 2),
        calculator.add_async(3, 4),
        calculator.add_async(5, 6),
    ];
    
    let results = futures::future::join_all(tasks).await;
    assert_eq!(results, vec![3, 7, 11]);
}

// Run with: cargo test
```''',

            'selenium_dotnet':
            '''
```csharp
// Sample Selenium .NET Web Test
using OpenQA.Selenium;
using OpenQA.Selenium.Chrome;
using NUnit.Framework;
using System;

[TestFixture]
public class WebAutomationTests
{
    private IWebDriver driver;

    [SetUp]
    public void Setup()
    {
        var options = new ChromeOptions();
        options.AddArguments("--headless", "--no-sandbox", "--disable-dev-shm-usage");
        driver = new ChromeDriver(options);
        driver.Manage().Timeouts().ImplicitWait = TimeSpan.FromSeconds(10);
    }

    [Test]
    public void TestLoginPage()
    {
        driver.Navigate().GoToUrl("http://localhost:3000/login");
        
        var usernameField = driver.FindElement(By.Id("username"));
        var passwordField = driver.FindElement(By.Id("password"));
        var loginButton = driver.FindElement(By.Id("login-btn"));
        
        usernameField.SendKeys("testuser");
        passwordField.SendKeys("password123");
        loginButton.Click();
        
        var welcomeMessage = driver.FindElement(By.ClassName("welcome"));
        Assert.That(welcomeMessage.Text, Does.Contain("Welcome"));
    }

    [TearDown]
    public void TearDown()
    {
        driver?.Quit();
    }
}

// Run with: dotnet test
```''',
            'selenium_dotnet_advanced': '''
```csharp
// Comprehensive Selenium .NET Web Automation and Performance Testing
using OpenQA.Selenium;
using OpenQA.Selenium.Chrome;
using OpenQA.Selenium.Support.UI;
using OpenQA.Selenium.Support.Events;
using OpenQA.Selenium.Interactions;
using NUnit.Framework;
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Drawing;
using System.Threading;
using System.Threading.Tasks;
using System.Linq;

[TestFixture]
public class AdvancedWebAutomationTests
{
    private IWebDriver _driver;
    private WebDriverWait _wait;
    private EventFiringWebDriver _eventDriver;
    private List<double> _pageLoadTimes;
    private Stopwatch _testStopwatch;

    [OneTimeSetUp]
    public void OneTimeSetUp()
    {
        _pageLoadTimes = new List<double>();
    }

    [SetUp]
    public void Setup()
    {
        var options = new ChromeOptions();
        options.AddArguments("--headless", "--no-sandbox", "--disable-dev-shm-usage");
        options.AddArguments("--disable-extensions", "--disable-plugins");
        options.AddArguments("--window-size=1920,1080");
        options.AddUserProfilePreference("profile.default_content_setting_values.notifications", 2);
        
        _driver = new ChromeDriver(options);
        _driver.Manage().Timeouts().ImplicitWait = TimeSpan.FromSeconds(10);
        _driver.Manage().Timeouts().PageLoad = TimeSpan.FromSeconds(30);
        
        // Event-driven WebDriver for logging
        _eventDriver = new EventFiringWebDriver(_driver);
        _eventDriver.Navigating += (sender, e) => Console.WriteLine($"Navigating to: {e.Url}");
        _eventDriver.Navigated += (sender, e) => Console.WriteLine($"Navigated to: {e.Url}");
        _eventDriver.ElementClicking += (sender, e) => Console.WriteLine($"Clicking element: {e.Element.TagName}");
        
        _wait = new WebDriverWait(_driver, TimeSpan.FromSeconds(10));
        _testStopwatch = Stopwatch.StartNew();
    }

    [Test]
    [Category("Web Automation")]
    public void TestCompleteUserJourney()
    {
        var journeyStopwatch = Stopwatch.StartNew();
        
        // Step 1: Homepage
        _driver.Navigate().GoToUrl("http://localhost:3000");
        _wait.Until(driver => driver.Title.Length > 0);
        
        var homepageTime = journeyStopwatch.ElapsedMilliseconds;
        Assert.That(_driver.Title, Is.Not.Empty, "Homepage should have a title");
        
        // Step 2: Navigation and Login
        var loginLink = _wait.Until(ExpectedConditions.ElementToBeClickable(By.LinkText("Login")));
        loginLink.Click();
        
        var loginPageTime = journeyStopwatch.ElapsedMilliseconds - homepageTime;
        
        // Step 3: Authentication
        var usernameField = _wait.Until(ExpectedConditions.ElementIsVisible(By.Id("username")));
        var passwordField = _driver.FindElement(By.Id("password"));
        var loginButton = _driver.FindElement(By.Id("login-btn"));
        
        usernameField.Clear();
        usernameField.SendKeys("testuser@example.com");
        passwordField.Clear();
        passwordField.SendKeys("securePassword123");
        
        loginButton.Click();
        
        // Step 4: Verify successful login
        var dashboardElement = _wait.Until(ExpectedConditions.ElementIsVisible(By.ClassName("dashboard")));
        var loginTime = journeyStopwatch.ElapsedMilliseconds - homepageTime - loginPageTime;
        
        Assert.That(dashboardElement.Displayed, Is.True, "Dashboard should be visible after login");
        Assert.That(_driver.Url, Does.Contain("dashboard"), "Should redirect to dashboard");
        
        journeyStopwatch.Stop();
        
        // Performance assertions
        Assert.That(homepageTime, Is.LessThan(3000), $"Homepage load should be under 3s. Actual: {homepageTime}ms");
        Assert.That(loginPageTime, Is.LessThan(2000), $"Login page load should be under 2s. Actual: {loginPageTime}ms");
        Assert.That(loginTime, Is.LessThan(5000), $"Login process should be under 5s. Actual: {loginTime}ms");
        
        _pageLoadTimes.Add(journeyStopwatch.ElapsedMilliseconds);
        
        Console.WriteLine($"User Journey Performance:");
        Console.WriteLine($"Homepage Load: {homepageTime}ms");
        Console.WriteLine($"Login Page Load: {loginPageTime}ms");
        Console.WriteLine($"Login Process: {loginTime}ms");
        Console.WriteLine($"Total Journey: {journeyStopwatch.ElapsedMilliseconds}ms");
    }

    [Test]
    [Category("Performance")]
    public void TestPageLoadPerformance()
    {
        var urls = new[]
        {
            "http://localhost:3000/",
            "http://localhost:3000/products",
            "http://localhost:3000/about",
            "http://localhost:3000/contact"
        };
        
        var loadTimes = new Dictionary<string, double>();
        
        foreach (var url in urls)
        {
            var stopwatch = Stopwatch.StartNew();
            
            _driver.Navigate().GoToUrl(url);
            _wait.Until(driver => ((IJavaScriptExecutor)driver)
                .ExecuteScript("return document.readyState").Equals("complete"));
            
            stopwatch.Stop();
            loadTimes[url] = stopwatch.ElapsedMilliseconds;
            
            // Take screenshot for visual verification
            var screenshot = ((ITakesScreenshot)_driver).GetScreenshot();
            var filename = $"page_load_{Path.GetFileName(url)}_{DateTime.Now:yyyyMMdd_HHmmss}.png";
            screenshot.SaveAsFile(filename, ScreenshotImageFormat.Png);
            
            Assert.That(stopwatch.ElapsedMilliseconds, Is.LessThan(5000),
                $"Page {url} should load within 5 seconds. Actual: {stopwatch.ElapsedMilliseconds}ms");
        }
        
        var averageLoadTime = loadTimes.Values.Average();
        var maxLoadTime = loadTimes.Values.Max();
        
        Console.WriteLine($"Page Load Performance Results:");
        foreach (var kvp in loadTimes)
        {
            Console.WriteLine($"{kvp.Key}: {kvp.Value}ms");
        }
        Console.WriteLine($"Average Load Time: {averageLoadTime:F2}ms");
        Console.WriteLine($"Maximum Load Time: {maxLoadTime:F2}ms");
        
        TestContext.WriteLine($"LOAD_TIMES: {string.Join(",", loadTimes.Values)}");
    }

    [Test]
    [Category("Responsive Testing")]
    public void TestResponsiveDesign()
    {
        var deviceSizes = new Dictionary<string, Size>
        {
            {"Mobile", new Size(375, 667)},
            {"Tablet", new Size(768, 1024)},
            {"Desktop", new Size(1920, 1080)},
            {"Large Desktop", new Size(2560, 1440)}
        };
        
        _driver.Navigate().GoToUrl("http://localhost:3000");
        
        foreach (var device in deviceSizes)
        {
            _driver.Manage().Window.Size = device.Value;
            Thread.Sleep(1000); // Allow time for responsive changes
            
            // Check navigation visibility
            var navigation = _driver.FindElement(By.ClassName("navigation"));
            Assert.That(navigation.Displayed, Is.True, $"Navigation should be visible on {device.Key}");
            
            // Take screenshot for each device size
            var screenshot = ((ITakesScreenshot)_driver).GetScreenshot();
            var filename = $"responsive_{device.Key}_{DateTime.Now:yyyyMMdd_HHmmss}.png";
            screenshot.SaveAsFile(filename, ScreenshotImageFormat.Png);
            
            Console.WriteLine($"Responsive test completed for {device.Key}: {device.Value.Width}x{device.Value.Height}");
        }
    }

    [Test]
    [Category("Form Testing")]
    public void TestFormValidationAndSubmission()
    {
        _driver.Navigate().GoToUrl("http://localhost:3000/contact");
        
        var form = _wait.Until(ExpectedConditions.ElementIsVisible(By.Id("contact-form")));
        var nameField = _driver.FindElement(By.Id("name"));
        var emailField = _driver.FindElement(By.Id("email"));
        var messageField = _driver.FindElement(By.Id("message"));
        var submitButton = _driver.FindElement(By.Id("submit-btn"));
        
        // Test empty form validation
        submitButton.Click();
        
        var nameError = _wait.Until(ExpectedConditions.ElementIsVisible(By.Id("name-error")));
        Assert.That(nameError.Text, Does.Contain("required"), "Name field should show required error");
        
        // Test invalid email validation
        nameField.SendKeys("John Doe");
        emailField.SendKeys("invalid-email");
        submitButton.Click();
        
        var emailError = _wait.Until(ExpectedConditions.ElementIsVisible(By.Id("email-error")));
        Assert.That(emailError.Text, Does.Contain("valid"), "Email field should show validation error");
        
        // Test successful submission
        emailField.Clear();
        emailField.SendKeys("john.doe@example.com");
        messageField.SendKeys("This is a test message from automated testing.");
        
        var submitStopwatch = Stopwatch.StartNew();
        submitButton.Click();
        
        var successMessage = _wait.Until(ExpectedConditions.ElementIsVisible(By.ClassName("success-message")));
        submitStopwatch.Stop();
        
        Assert.That(successMessage.Text, Does.Contain("thank you"), "Success message should be displayed");
        Assert.That(submitStopwatch.ElapsedMilliseconds, Is.LessThan(3000),
            $"Form submission should complete within 3 seconds. Actual: {submitStopwatch.ElapsedMilliseconds}ms");
        
        Console.WriteLine($"Form submission completed in {submitStopwatch.ElapsedMilliseconds}ms");
    }

    [Test]
    [Category("JavaScript Testing")]
    public void TestJavaScriptInteractions()
    {
        _driver.Navigate().GoToUrl("http://localhost:3000/interactive");
        
        var jsExecutor = (IJavaScriptExecutor)_driver;
        
        // Test dynamic content loading
        var loadButton = _wait.Until(ExpectedConditions.ElementToBeClickable(By.Id("load-content")));
        loadButton.Click();
        
        _wait.Until(ExpectedConditions.ElementIsVisible(By.Id("dynamic-content")));
        
        // Execute JavaScript to get page performance metrics
        var performanceData = jsExecutor.ExecuteScript(@"
            return {
                loadTime: performance.timing.loadEventEnd - performance.timing.navigationStart,
                domContentLoaded: performance.timing.domContentLoadedEventEnd - performance.timing.navigationStart,
                firstPaint: performance.getEntriesByType('paint')[0]?.startTime || 0
            };
        ");
        
        Console.WriteLine($"JavaScript Performance Metrics: {performanceData}");
        
        // Test scroll behavior
        jsExecutor.ExecuteScript("window.scrollTo(0, document.body.scrollHeight);");
        Thread.Sleep(1000);
        
        var scrollPosition = (long)jsExecutor.ExecuteScript("return window.pageYOffset;");
        Assert.That(scrollPosition, Is.GreaterThan(0), "Page should scroll to bottom");
        
        // Test AJAX calls
        var ajaxButton = _driver.FindElement(By.Id("ajax-call"));
        ajaxButton.Click();
        
        _wait.Until(driver => (bool)jsExecutor.ExecuteScript("return jQuery.active == 0"));
        
        var ajaxResult = _driver.FindElement(By.Id("ajax-result"));
        Assert.That(ajaxResult.Text, Is.Not.Empty, "AJAX call should return data");
    }

    [Test]
    [Category("Cross-Browser")]
    [TestCase("Chrome")]
    [TestCase("Firefox")]
    public void TestCrossBrowserCompatibility(string browserName)
    {
        // This test would run with different browser configurations
        _driver.Navigate().GoToUrl("http://localhost:3000");
        
        var title = _driver.Title;
        var bodyText = _driver.FindElement(By.TagName("body")).Text;
        
        Assert.That(title, Is.Not.Empty, $"Title should not be empty in {browserName}");
        Assert.That(bodyText, Is.Not.Empty, $"Body content should not be empty in {browserName}");
        
        Console.WriteLine($"Cross-browser test passed for {browserName}");
        TestContext.WriteLine($"BROWSER_TEST: {browserName},PASSED,{title}");
    }

    [Test]
    [Category("Accessibility")]
    public void TestAccessibilityFeatures()
    {
        _driver.Navigate().GoToUrl("http://localhost:3000");
        
        // Check for alt text on images
        var images = _driver.FindElements(By.TagName("img"));
        foreach (var img in images)
        {
            var altText = img.GetAttribute("alt");
            Assert.That(altText, Is.Not.Null.And.Not.Empty,
                $"Image should have alt text: {img.GetAttribute("src")}");
        }
        
        // Check for proper heading structure
        var headings = _driver.FindElements(By.CssSelector("h1, h2, h3, h4, h5, h6"));
        Assert.That(headings.Count, Is.GreaterThan(0), "Page should have proper heading structure");
        
        // Check for form labels
        var inputs = _driver.FindElements(By.TagName("input"));
        foreach (var input in inputs.Where(i => i.GetAttribute("type") != "hidden"))
        {
            var id = input.GetAttribute("id");
            if (!string.IsNullOrEmpty(id))
            {
                var label = _driver.FindElements(By.CssSelector($"label[for='{id}']"));
                Assert.That(label.Count, Is.GreaterThan(0),
                    $"Input field {id} should have associated label");
            }
        }
        
        Console.WriteLine($"Accessibility checks completed. Found {images.Count} images, {headings.Count} headings, {inputs.Count} inputs");
    }

    [TearDown]
    public void TearDown()
    {
        _testStopwatch?.Stop();
        Console.WriteLine($"Test execution time: {_testStopwatch?.ElapsedMilliseconds}ms");
        
        _eventDriver?.Dispose();
        _driver?.Quit();
    }

    [OneTimeTearDown]
    public void OneTimeTearDown()
    {
        if (_pageLoadTimes.Any())
        {
            Console.WriteLine($"\\nOverall Performance Summary:");
            Console.WriteLine($"Tests Run: {_pageLoadTimes.Count}");
            Console.WriteLine($"Average Load Time: {_pageLoadTimes.Average():F2}ms");
            Console.WriteLine($"Best Load Time: {_pageLoadTimes.Min():F2}ms");
            Console.WriteLine($"Worst Load Time: {_pageLoadTimes.Max():F2}ms");
        }
    }
}

// Process Instructions:
// 1. Add Selenium dependencies to .csproj:
//    <PackageReference Include="Selenium.WebDriver" Version="4.15.0" />
//    <PackageReference Include="Selenium.WebDriver.ChromeDriver" Version="118.0.5993.7000" />
//    <PackageReference Include="Selenium.Support" Version="4.15.0" />
//    <PackageReference Include="NUnit" Version="3.13.3" />
//    <PackageReference Include="NUnit3TestAdapter" Version="4.5.0" />
//
// 2. Configure test settings in runsettings:
//    <TestRunParameters>
//      <Parameter name="BaseUrl" value="http://localhost:3000" />
//      <Parameter name="Browser" value="Chrome" />
//      <Parameter name="Headless" value="true" />
//    </TestRunParameters>
//
// 3. Install ChromeDriver:
//    dotnet add package Selenium.WebDriver.ChromeDriver
//    Or download from: https://chromedriver.chromium.org/
//
// 4. Run Selenium tests:
//    dotnet test --filter Category=WebAutomation
//    dotnet test --filter Category=Performance
//    dotnet test --filter Category=Accessibility
//
// 5. Generate test reports with screenshots:
//    dotnet test --logger html --results-directory TestResults
//    dotnet test --collect:"XPlat Code Coverage"
//
// 6. Best practices:
//    - Use Page Object Model for larger test suites
//    - Implement explicit waits instead of Thread.Sleep
//    - Take screenshots on test failures
//    - Run tests in parallel with caution
//    - Use headless mode for CI/CD pipelines
//    - Implement retry mechanisms for flaky tests
```''',
            # Enhanced Ruby non-functional frameworks with comprehensive samples
            'ruby_jmeter': '''
```ruby
# Comprehensive Ruby JMeter Load Testing Suite
require 'ruby-jmeter'
require 'csv'
require 'json'

# Test Configuration
class LoadTestConfig
  DOMAIN = 'localhost'
  PORT = 3000
  PROTOCOL = 'http'
  BASE_URL = "#{PROTOCOL}://#{DOMAIN}:#{PORT}"
  
  # User scenarios
  LIGHT_LOAD = { threads: 10, ramp_time: 30, duration: 60 }
  MEDIUM_LOAD = { threads: 50, ramp_time: 60, duration: 120 }
  HEAVY_LOAD = { threads: 100, ramp_time: 90, duration: 180 }
  SPIKE_LOAD = { threads: 200, ramp_time: 10, duration: 60 }
end

# Test 1: Basic Website Load Testing
puts "Running Basic Website Load Test..."

test do
  threads LoadTestConfig::MEDIUM_LOAD do
    defaults domain: LoadTestConfig::DOMAIN, 
             port: LoadTestConfig::PORT, 
             protocol: LoadTestConfig::PROTOCOL
    
    # Homepage Load Test
    visit name: 'Homepage', url: '/' do
      assert 'status' => 200
      assert 'response_time' => 2000
      extract name: 'csrf_token', regex: 'csrf_token" value="([^"]+)"'
    end
    
    # Navigation Performance
    visit name: 'Products Page', url: '/products' do
      assert 'status' => 200
      assert 'response_time' => 3000
      assert 'response_data' => 'Products'
    end
    
    # Search Functionality
    visit name: 'Search', url: '/search', 
          fill_in: { q: 'test product', category: 'electronics' } do
      assert 'status' => 200
      assert 'response_time' => 2500
    end
    
    # User think time (realistic user behavior)
    think_time 2000, 5000
    
    # API Endpoint Testing
    visit name: 'API Users', url: '/api/users',
          method: 'GET',
          headers: { 'Accept' => 'application/json' } do
      assert 'status' => 200
      assert 'response_time' => 1500
      assert 'response_data' => '"users"'
    end
    
    # Contact Form Submission
    visit name: 'Contact Form', url: '/contact',
          method: 'POST',
          raw_body: {
            name: 'Test User',
            email: 'test@example.com',
            message: 'Load testing message'
          }.to_json,
          headers: { 'Content-Type' => 'application/json' } do
      assert 'status' => 201
      assert 'response_time' => 3000
    end
  end
end.run(
  path: './jmeter/',
  file: 'website_load_test.jmx',
  log: true,
  jtl: 'website_results.jtl'
)

# Test 2: API Stress Testing
puts "Running API Stress Test..."

test do
  threads LoadTestConfig::HEAVY_LOAD do
    defaults domain: LoadTestConfig::DOMAIN,
             port: LoadTestConfig::PORT,
             protocol: LoadTestConfig::PROTOCOL
    
    # Authentication Endpoint
    visit name: 'Login API', url: '/api/auth/login',
          method: 'POST',
          raw_body: {
            username: 'testuser',
            password: 'password123'
          }.to_json,
          headers: { 'Content-Type' => 'application/json' } do
      assert 'status' => 200
      assert 'response_time' => 2000
      extract name: 'auth_token', regex: '"token":"([^"]+)"'
    end
    
    # Authenticated API Calls
    visit name: 'User Profile', url: '/api/user/profile',
          headers: { 
            'Authorization' => 'Bearer ${auth_token}',
            'Accept' => 'application/json'
          } do
      assert 'status' => 200
      assert 'response_time' => 1000
    end
    
    # Data Creation API
    visit name: 'Create Record', url: '/api/records',
          method: 'POST',
          raw_body: {
            title: 'Test Record #{__threadNum}',
            content: 'Performance test data',
            timestamp: Time.now.iso8601
          }.to_json,
          headers: { 
            'Authorization' => 'Bearer ${auth_token}',
            'Content-Type' => 'application/json'
          } do
      assert 'status' => 201
      assert 'response_time' => 2500
      extract name: 'record_id', regex: '"id":([0-9]+)'
    end
    
    # Data Retrieval API
    visit name: 'Get Record', url: '/api/records/${record_id}',
          headers: { 
            'Authorization' => 'Bearer ${auth_token}',
            'Accept' => 'application/json'
          } do
      assert 'status' => 200
      assert 'response_time' => 800
    end
    
    # Data Update API
    visit name: 'Update Record', url: '/api/records/${record_id}',
          method: 'PUT',
          raw_body: {
            title: 'Updated Test Record #{__threadNum}',
            content: 'Updated performance test data'
          }.to_json,
          headers: { 
            'Authorization' => 'Bearer ${auth_token}',
            'Content-Type' => 'application/json'
          } do
      assert 'status' => 200
      assert 'response_time' => 1500
    end
    
    think_time 1000, 3000
  end
end.run(
  path: './jmeter/',
  file: 'api_stress_test.jmx',
  log: true,
  jtl: 'api_results.jtl'
)

# Test 3: Database Load Testing
puts "Running Database Load Test..."

test do
  threads LoadTestConfig::LIGHT_LOAD do
    defaults domain: LoadTestConfig::DOMAIN,
             port: LoadTestConfig::PORT,
             protocol: LoadTestConfig::PROTOCOL
    
    # Database query endpoints
    visit name: 'Users List', url: '/api/users',
          parameters: { limit: 100, offset: 0 } do
      assert 'status' => 200
      assert 'response_time' => 2000
    end
    
    visit name: 'User Search', url: '/api/users/search',
          parameters: { q: 'john', fields: 'name,email' } do
      assert 'status' => 200
      assert 'response_time' => 1500
    end
    
    visit name: 'Analytics Data', url: '/api/analytics/daily',
          parameters: { 
            start_date: (Date.today - 30).iso8601,
            end_date: Date.today.iso8601
          } do
      assert 'status' => 200
      assert 'response_time' => 5000
    end
    
    think_time 2000
  end
end.run(
  path: './jmeter/',
  file: 'database_load_test.jmx',
  log: true,
  jtl: 'database_results.jtl'
)

# Test 4: Spike Testing
puts "Running Spike Test..."

test do
  threads LoadTestConfig::SPIKE_LOAD do
    defaults domain: LoadTestConfig::DOMAIN,
             port: LoadTestConfig::PORT,
             protocol: LoadTestConfig::PROTOCOL
    
    visit name: 'Homepage Spike', url: '/' do
      assert 'status' => 200
      assert 'response_time' => 5000  # More lenient for spike conditions
    end
    
    visit name: 'API Spike', url: '/api/health' do
      assert 'status' => 200
      assert 'response_time' => 3000
    end
  end
end.run(
  path: './jmeter/',
  file: 'spike_test.jmx',
  log: true,
  jtl: 'spike_results.jtl'
)

# Results Analysis
puts "\\nGenerating Performance Report..."

# Custom reporting functionality
class PerformanceReporter
  def self.generate_report
    results_files = ['website_results.jtl', 'api_results.jtl', 'database_results.jtl', 'spike_results.jtl']
    
    puts "\\n" + "="*50
    puts "PERFORMANCE TEST RESULTS SUMMARY"
    puts "="*50
    
    results_files.each do |file|
      if File.exist?(file)
        puts "\\nAnalyzing #{file}..."
        # In a real implementation, you would parse the JTL file
        puts "- Test completed successfully"
        puts "- Results saved to #{file}"
      end
    end
    
    puts "\\nTest execution completed at: #{Time.now}"
    puts "JMeter GUI available at: http://localhost:3000/jmeter-results"
    puts "="*50
  end
end

PerformanceReporter.generate_report

# Process Instructions:
# 1. Install Ruby JMeter gem:
#    gem install ruby-jmeter
#    gem install csv json
#
# 2. Install JMeter (required for execution):
#    # macOS
#    brew install jmeter
#    
#    # Ubuntu/Debian
#    sudo apt-get install jmeter
#    
#    # Manual installation
#    Download from: https://jmeter.apache.org/download_jmeter.cgi
#
# 3. Set up directory structure:
#    mkdir -p jmeter/results
#    mkdir -p jmeter/test-plans
#
# 4. Run performance tests:
#    ruby load_test.rb
#    ruby api_stress_test.rb
#    ruby spike_test.rb
#
# 5. View results:
#    # JMeter GUI mode
#    jmeter -t website_load_test.jmx
#    
#    # Command line mode
#    jmeter -n -t website_load_test.jmx -l results.jtl
#
# 6. Generate HTML reports:
#    jmeter -g results.jtl -o html-report/
#
# 7. Monitor system resources:
#    top -p $(pgrep -f jmeter)
#    iostat -x 1
#    vmstat 1
#
# 8. Best practices:
#    - Start with light load and gradually increase
#    - Monitor server resources during tests
#    - Use realistic test data
#    - Implement proper think times
#    - Run tests from multiple machines for higher loads
#    - Analyze bottlenecks in application logs
```''',
            'capybara_performance': '''
```ruby
# Comprehensive Capybara Performance and Web Testing Suite
require 'capybara/rspec'
require 'selenium-webdriver'
require 'benchmark'
require 'memory_profiler'
require 'csv'
require 'json'

# Configure Capybara for performance testing
Capybara.configure do |config|
  config.default_driver = :selenium_chrome_headless
  config.app_host = 'http://localhost:3000'
  config.default_max_wait_time = 10
  config.ignore_hidden_elements = true
  config.automatic_reload = false
end

# Performance testing configuration
class PerformanceConfig
  PERFORMANCE_THRESHOLDS = {
    page_load: 3.0,      # seconds
    form_submit: 2.0,    # seconds
    ajax_request: 1.5,   # seconds
    navigation: 1.0      # seconds
  }.freeze
  
  ITERATIONS = {
    light_test: 3,
    medium_test: 10,
    heavy_test: 25
  }.freeze
end

# Custom performance matchers
RSpec::Matchers.define :load_within do |expected_time|
  match do |actual_time|
    actual_time <= expected_time
  end
  
  failure_message do |actual_time|
    "Expected to load within #{expected_time}s, but took #{actual_time.round(3)}s"
  end
end

RSpec.describe 'Web Performance Tests', type: :feature do
  let(:performance_results) { [] }
  
  before(:each) do
    # Clear browser cache and cookies
    page.driver.browser.manage.delete_all_cookies
    page.driver.browser.manage.clear_local_storage if page.driver.browser.respond_to?(:clear_local_storage)
  end
  
  after(:all) do
    # Generate performance report
    generate_performance_report(performance_results) if performance_results.any?
  end

  describe 'Page Load Performance' do
    it 'measures homepage load times across multiple iterations' do
      load_times = []
      
      PerformanceConfig::ITERATIONS[:medium_test].times do |iteration|
        time = Benchmark.realtime do
          visit '/'
          expect(page).to have_content('Welcome')
        end
        
        load_times << time
        performance_results << {
          test: 'homepage_load',
          iteration: iteration + 1,
          time: time,
          timestamp: Time.now
        }
        
        # Take screenshot for visual verification
        page.save_screenshot("homepage_load_#{iteration + 1}.png")
      end
      
      average_time = load_times.sum / load_times.size
      max_time = load_times.max
      min_time = load_times.min
      
      expect(average_time).to load_within(PerformanceConfig::PERFORMANCE_THRESHOLDS[:page_load])
      expect(max_time).to be < (PerformanceConfig::PERFORMANCE_THRESHOLDS[:page_load] * 1.5)
      
      puts "\\nHomepage Load Performance:"
      puts "Average: #{average_time.round(3)}s"
      puts "Min: #{min_time.round(3)}s"
      puts "Max: #{max_time.round(3)}s"
      puts "Standard Deviation: #{calculate_standard_deviation(load_times).round(3)}s"
    end

    it 'tests page load performance across different pages' do
      pages_to_test = [
        { path: '/', name: 'Homepage', expected_content: 'Welcome' },
        { path: '/products', name: 'Products', expected_content: 'Products' },
        { path: '/about', name: 'About', expected_content: 'About Us' },
        { path: '/contact', name: 'Contact', expected_content: 'Contact' }
      ]
      
      page_performance = {}
      
      pages_to_test.each do |page_info|
        times = []
        
        3.times do |iteration|
          time = Benchmark.realtime do
            visit page_info[:path]
            expect(page).to have_content(page_info[:expected_content])
          end
          times << time
        end
        
        average_time = times.sum / times.size
        page_performance[page_info[:name]] = {
          average: average_time,
          times: times,
          path: page_info[:path]
        }
        
        expect(average_time).to load_within(PerformanceConfig::PERFORMANCE_THRESHOLDS[:page_load])
        
        performance_results << {
          test: 'page_load_comparison',
          page: page_info[:name],
          path: page_info[:path],
          average_time: average_time,
          times: times
        }
      end
      
      puts "\\nPage Load Comparison:"
      page_performance.each do |name, data|
        puts "#{name} (#{data[:path]}): #{data[:average].round(3)}s avg"
      end
    end
  end

  describe 'Form Performance Testing' do
    it 'measures form submission performance with validation' do
      visit '/contact'
      
      # Test empty form submission (validation errors)
      validation_time = Benchmark.realtime do
        click_button 'Submit'
        expect(page).to have_css('.error', wait: 5)
      end
      
      expect(validation_time).to load_within(1.0)
      
      # Test successful form submission
      fill_in 'Name', with: 'Performance Test User'
      fill_in 'Email', with: 'perf.test@example.com'
      fill_in 'Message', with: 'This is a performance test message with sufficient content to simulate real user input.'
      
      submission_time = Benchmark.realtime do
        click_button 'Submit'
        expect(page).to have_content('Thank you')
      end
      
      expect(submission_time).to load_within(PerformanceConfig::PERFORMANCE_THRESHOLDS[:form_submit])
      
      performance_results << {
        test: 'form_submission',
        validation_time: validation_time,
        submission_time: submission_time
      }
      
      puts "\\nForm Performance:"
      puts "Validation Error Display: #{validation_time.round(3)}s"
      puts "Successful Submission: #{submission_time.round(3)}s"
    end

    it 'tests complex form interactions with dynamic fields' do
      visit '/registration'
      
      # Test dynamic field loading
      dynamic_load_time = Benchmark.realtime do
        select 'Business', from: 'Account Type'
        expect(page).to have_field('Company Name', wait: 3)
      end
      
      # Test form auto-save functionality
      fill_in 'First Name', with: 'John'
      fill_in 'Last Name', with: 'Doe'
      fill_in 'Email', with: 'john.doe@example.com'
      
      auto_save_time = Benchmark.realtime do
        find('#first-name').send_keys(' ')  # Trigger auto-save
        expect(page).to have_content('Saved', wait: 2)
      end
      
      expect(dynamic_load_time).to load_within(1.0)
      expect(auto_save_time).to load_within(1.5)
      
      performance_results << {
        test: 'dynamic_form',
        dynamic_load_time: dynamic_load_time,
        auto_save_time: auto_save_time
      }
    end
  end

  describe 'AJAX and JavaScript Performance' do
    it 'measures AJAX request performance' do
      visit '/dashboard'
      
      ajax_times = []
      
      5.times do |i|
        time = Benchmark.realtime do
          click_button 'Load Data'
          expect(page).to have_css('.data-loaded', wait: 5)
        end
        ajax_times << time
        
        # Reset for next iteration
        page.evaluate_script('$(".data-loaded").removeClass("data-loaded")')
      end
      
      average_ajax_time = ajax_times.sum / ajax_times.size
      expect(average_ajax_time).to load_within(PerformanceConfig::PERFORMANCE_THRESHOLDS[:ajax_request])
      
      performance_results << {
        test: 'ajax_requests',
        times: ajax_times,
        average: average_ajax_time
      }
      
      puts "\\nAJAX Performance:"
      puts "Average Request Time: #{average_ajax_time.round(3)}s"
      puts "Fastest Request: #{ajax_times.min.round(3)}s"
      puts "Slowest Request: #{ajax_times.max.round(3)}s"
    end

    it 'tests JavaScript-heavy page interactions' do
      visit '/interactive'
      
      # Test infinite scroll performance
      scroll_time = Benchmark.realtime do
        page.execute_script('window.scrollTo(0, document.body.scrollHeight)')
        expect(page).to have_css('.new-content', wait: 3)
      end
      
      # Test modal dialog performance
      modal_time = Benchmark.realtime do
        click_button 'Open Modal'
        expect(page).to have_css('.modal.show', wait: 2)
        click_button 'Close'
        expect(page).not_to have_css('.modal.show', wait: 2)
      end
      
      # Test drag and drop performance
      drag_drop_time = Benchmark.realtime do
        source = find('.draggable-item')
        target = find('.drop-zone')
        source.drag_to(target)
        expect(page).to have_content('Item dropped', wait: 2)
      end
      
      expect(scroll_time).to load_within(2.0)
      expect(modal_time).to load_within(1.0)
      expect(drag_drop_time).to load_within(1.5)
      
      performance_results << {
        test: 'javascript_interactions',
        scroll_time: scroll_time,
        modal_time: modal_time,
        drag_drop_time: drag_drop_time
      }
    end
  end

  describe 'Memory Usage and Resource Performance' do
    it 'monitors memory usage during testing' do
      initial_memory = get_browser_memory_usage
      
      # Perform memory-intensive operations
      visit '/'
      10.times do |i|
        visit "/products?page=#{i + 1}"
        expect(page).to have_content('Products')
      end
      
      final_memory = get_browser_memory_usage
      memory_increase = final_memory - initial_memory
      
      # Memory increase should be reasonable (less than 100MB)
      expect(memory_increase).to be < 100 * 1024 * 1024
      
      performance_results << {
        test: 'memory_usage',
        initial_memory: initial_memory,
        final_memory: final_memory,
        memory_increase: memory_increase
      }
      
      puts "\\nMemory Usage:"
      puts "Initial: #{(initial_memory / 1024 / 1024).round(2)}MB"
      puts "Final: #{(final_memory / 1024 / 1024).round(2)}MB"
      puts "Increase: #{(memory_increase / 1024 / 1024).round(2)}MB"
    end

    it 'tests resource loading performance' do
      # Clear browser cache
      page.driver.browser.manage.delete_all_cookies
      
      resource_times = {}
      
      # Test with cold cache
      cold_cache_time = Benchmark.realtime do
        visit '/'
        expect(page).to have_content('Welcome')
      end
      resource_times[:cold_cache] = cold_cache_time
      
      # Test with warm cache
      warm_cache_time = Benchmark.realtime do
        visit '/'
        expect(page).to have_content('Welcome')
      end
      resource_times[:warm_cache] = warm_cache_time
      
      # Test resource-heavy page
      heavy_page_time = Benchmark.realtime do
        visit '/gallery'  # Assuming this page has many images
        expect(page).to have_css('img', count: 10, wait: 10)
      end
      resource_times[:heavy_page] = heavy_page_time
      
      expect(cold_cache_time).to load_within(5.0)
      expect(warm_cache_time).to load_within(2.0)
      expect(heavy_page_time).to load_within(8.0)
      
      performance_results << {
        test: 'resource_loading',
        times: resource_times
      }
      
      puts "\\nResource Loading Performance:"
      resource_times.each do |type, time|
        puts "#{type.to_s.gsub('_', ' ').capitalize}: #{time.round(3)}s"
      end
    end
  end

  describe 'Responsive Design Performance' do
    it 'tests performance across different viewport sizes' do
      viewports = [
        { name: 'Mobile', width: 375, height: 667 },
        { name: 'Tablet', width: 768, height: 1024 },
        { name: 'Desktop', width: 1920, height: 1080 }
      ]
      
      viewport_performance = {}
      
      viewports.each do |viewport|
        page.driver.browser.manage.window.resize_to(viewport[:width], viewport[:height])
        
        load_time = Benchmark.realtime do
          visit '/'
          expect(page).to have_content('Welcome')
        end
        
        viewport_performance[viewport[:name]] = load_time
        
        # Take screenshot for visual verification
        page.save_screenshot("responsive_#{viewport[:name].downcase}.png")
        
        expect(load_time).to load_within(PerformanceConfig::PERFORMANCE_THRESHOLDS[:page_load])
      end
      
      performance_results << {
        test: 'responsive_performance',
        viewport_times: viewport_performance
      }
      
      puts "\\nResponsive Performance:"
      viewport_performance.each do |name, time|
        puts "#{name}: #{time.round(3)}s"
      end
    end
  end

  private

  def calculate_standard_deviation(values)
    mean = values.sum / values.size
    variance = values.map { |v| (v - mean) ** 2 }.sum / values.size
    Math.sqrt(variance)
  end

  def get_browser_memory_usage
    # Get memory usage from browser performance API
    memory_info = page.evaluate_script(
      'performance.memory ? performance.memory.usedJSHeapSize : 0'
    )
    memory_info || 0
  end

  def generate_performance_report(results)
    puts "\\n" + "="*60
    puts "CAPYBARA PERFORMANCE TEST REPORT"
    puts "="*60
    puts "Generated at: #{Time.now}"
    puts "Total tests: #{results.size}"
    
    # Group results by test type
    grouped_results = results.group_by { |r| r[:test] }
    
    grouped_results.each do |test_type, test_results|
      puts "\\n#{test_type.upcase.gsub('_', ' ')}:"
      puts "-" * 40
      
      case test_type
      when 'homepage_load'
        times = test_results.map { |r| r[:time] }
        puts "Iterations: #{times.size}"
        puts "Average: #{(times.sum / times.size).round(3)}s"
        puts "Min: #{times.min.round(3)}s"
        puts "Max: #{times.max.round(3)}s"
        puts "Std Dev: #{calculate_standard_deviation(times).round(3)}s"
      when 'ajax_requests'
        test_results.each do |result|
          puts "Average AJAX time: #{result[:average].round(3)}s"
          puts "Request count: #{result[:times].size}"
        end
      when 'form_submission'
        test_results.each do |result|
          puts "Validation time: #{result[:validation_time].round(3)}s"
          puts "Submission time: #{result[:submission_time].round(3)}s"
        end
      end
    end
    
    # Save detailed results to CSV
    CSV.open('capybara_performance_results.csv', 'w') do |csv|
      csv << ['Timestamp', 'Test Type', 'Metric', 'Value']
      results.each do |result|
        result.each do |key, value|
          next if [:test, :timestamp].include?(key)
          csv << [result[:timestamp] || Time.now, result[:test], key, value]
        end
      end
    end
    
    puts "\\nDetailed results saved to: capybara_performance_results.csv"
    puts "="*60
  end
end

# Process Instructions:
# 1. Install required gems:
#    gem install rspec
#    gem install capybara
#    gem install selenium-webdriver
#    gem install memory_profiler
#
# 2. Install ChromeDriver:
#    # macOS
#    brew install chromedriver
#    
#    # Ubuntu/Debian  
#    sudo apt-get install chromium-chromedriver
#
# 3. Configure RSpec (create .rspec file):
#    --require spec_helper
#    --format documentation
#    --color
#
# 4. Create spec_helper.rb:
#    require 'capybara/rspec'
#    require 'selenium-webdriver'
#    
#    RSpec.configure do |config|
#      config.include Capybara::DSL
#    end
#
# 5. Run performance tests:
#    rspec spec/performance/
#    rspec spec/performance/ --format html --out performance_report.html
#
# 6. Run specific test categories:
#    rspec spec/performance/ --tag performance
#    rspec spec/performance/ --tag memory
#
# 7. Generate detailed reports:
#    rspec spec/performance/ --format json --out performance_results.json
#    rspec spec/performance/ --format progress --format html --out report.html
#
# 8. Monitor system resources:
#    top -p $(pgrep -f chrome)
#    ps aux | grep chrome
#
# 9. Best practices:
#    - Run tests in headless mode for CI/CD
#    - Use realistic test data and user scenarios
#    - Clear browser state between tests
#    - Take screenshots for visual verification
```''',
            # .NET NUnit Performance Framework
            'nunit_perf': '''
```csharp
// Comprehensive NUnit Performance Testing Framework
using NUnit.Framework;
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

[TestFixture]
public class PerformanceTests
{
    private const int PERFORMANCE_ITERATIONS = 100;
    private const double CPU_THRESHOLD_MS = 1000.0;
    
    [Test]
    [Category("Performance")]
    public void CPU_IntensiveOperation_Performance()
    {
        var results = new List<double>();
        
        for (int i = 0; i < PERFORMANCE_ITERATIONS; i++)
        {
            var stopwatch = Stopwatch.StartNew();
            PerformCPUIntensiveTask(1000);
            stopwatch.Stop();
            results.Add(stopwatch.Elapsed.TotalMilliseconds);
        }
        
        var average = results.Average();
        Assert.That(average, Is.LessThan(CPU_THRESHOLD_MS));
        
        Console.WriteLine($"Average CPU Performance: {average:F2}ms");
    }
    
    private void PerformCPUIntensiveTask(int iterations)
    {
        var result = 0.0;
        for (int i = 0; i < iterations; i++)
        {
            result += Math.Sqrt(i) * Math.Sin(i) * Math.Cos(i);
        }
    }
}

// Run with: dotnet test --filter Category=Performance
```''',
            'playwright_dotnet':
            '''
```csharp
// Sample Playwright test for .NET
using Microsoft.Playwright;
using Microsoft.Playwright.NUnit;
using NUnit.Framework;
using System.Text.RegularExpressions;

namespace PlaywrightTests
{
    [TestFixture]
    public class PlaywrightDotNetTests : PageTest
    {
        private IBrowser? _browser;
        private IBrowserContext? _context;
        
        [OneTimeSetUp]
        public async Task OneTimeSetUp()
        {
            // Initialize Playwright
            var playwright = await Playwright.CreateAsync();
            _browser = await playwright.Chromium.LaunchAsync(new BrowserTypeLaunchOptions
            {
                Headless = true,
                SlowMo = 100
            });
        }
        
        [SetUp]
        public async Task SetUp()
        {
            // Create new context for each test
            _context = await _browser!.NewContextAsync(new BrowserNewContextOptions
            {
                ViewportSize = new ViewportSize { Width = 1280, Height = 720 },
                UserAgent = "Playwright .NET Test Agent"
            });
            
            Page = await _context.NewPageAsync();
        }
        
        [TearDown]
        public async Task TearDown()
        {
            await Page?.CloseAsync()!;
            await _context?.CloseAsync()!;
        }
        
        [OneTimeTearDown]
        public async Task OneTimeTearDown()
        {
            await _browser?.CloseAsync()!;
        }
        
        [Test]
        [Category("Navigation")]
        public async Task TestHomepageNavigationAndContentVerification()
        {
            await Page.GotoAsync("https://httpbin.org/html");
            
            // Verify page title
            var title = await Page.TitleAsync();
            Assert.That(title, Does.Contain("Herman Melville"), 
                "Page title should contain 'Herman Melville'");
            
            // Verify page content
            await Expect(Page.Locator("h1")).ToContainTextAsync("Herman Melville");
            await Expect(Page.Locator("p").First).ToContainTextAsync("Moby-Dick");
            
            // Take screenshot
            await Page.ScreenshotAsync(new PageScreenshotOptions
            {
                Path = "screenshots/homepage.png"
            });
        }
        
        [Test]
        [Category("Forms")]
        public async Task TestFormInteractionAndSubmission()
        {
            await Page.GotoAsync("https://httpbin.org/forms/post");
            
            // Fill form fields
            await Page.FillAsync("input[name='custname']", "John Doe");
            await Page.FillAsync("input[name='custtel']", "555-1234");
            await Page.FillAsync("input[name='custemail']", "john.doe@example.com");
            
            // Select radio button
            await Page.ClickAsync("input[value='medium']");
            
            // Submit form
            await Page.ClickAsync("input[type='submit']");
            
            // Wait for navigation and verify URL
            await Page.WaitForURLAsync("**/post");
            Assert.That(Page.Url, Does.Contain("/post"), 
                "Should redirect to POST endpoint after form submission");
            
            // Verify submitted data appears in response
            var responseContent = await Page.Locator("pre").TextContentAsync();
            Assert.That(responseContent, Does.Contain("John Doe"));
            Assert.That(responseContent, Does.Contain("john.doe@example.com"));
        }
        
        [Test]
        [Category("API")]
        public async Task TestApiEndpointsAndJsonResponses()
        {
            await Page.GotoAsync("https://httpbin.org/json");
            
            // Verify JSON response is displayed
            var jsonContent = await Page.Locator("pre").TextContentAsync();
            Assert.That(jsonContent, Does.Contain("slideshow"));
            Assert.That(jsonContent, Does.Contain("title"));
            
            // Navigate to different API endpoint
            await Page.GotoAsync("https://httpbin.org/get");
            
            // Verify GET response structure
            var responseContent = await Page.Locator("pre").TextContentAsync();
            Assert.That(responseContent, Does.Contain("args"));
            Assert.That(responseContent, Does.Contain("headers"));
            Assert.That(responseContent, Does.Contain("url"));
        }
        
        [Test]
        [Category("Context")]
        public async Task TestMultipleBrowserContextsForIsolation()
        {
            // Create first context
            var context1 = await _browser!.NewContextAsync();
            var page1 = await context1.NewPageAsync();
            await page1.GotoAsync("https://httpbin.org/cookies/set/session1/value1");
            
            // Create second context
            var context2 = await _browser.NewContextAsync();
            var page2 = await context2.NewPageAsync();
            await page2.GotoAsync("https://httpbin.org/cookies/set/session2/value2");
            
            // Verify contexts are isolated
            await page1.GotoAsync("https://httpbin.org/cookies");
            var cookies1 = await page1.Locator("pre").TextContentAsync();
            Assert.That(cookies1, Does.Contain("session1"));
            Assert.That(cookies1, Does.Not.Contain("session2"));
            
            await page2.GotoAsync("https://httpbin.org/cookies");
            var cookies2 = await page2.Locator("pre").TextContentAsync();
            Assert.That(cookies2, Does.Contain("session2"));
            Assert.That(cookies2, Does.Not.Contain("session1"));
            
            await context1.CloseAsync();
            await context2.CloseAsync();
        }
        
        [Test]
        [Category("Network")]
        public async Task TestNetworkRequestInterceptionAndMocking()
        {
            // Mock API response
            await Page.RouteAsync("**/json", async route =>
            {
                await route.FulfillAsync(new RouteFulfillOptions
                {
                    Status = 200,
                    ContentType = "application/json",
                    Body = "{\\"mocked\\": true, \\"message\\": \\"This is a mocked response\\"}"
                });
            });
            
            await Page.GotoAsync("https://httpbin.org/json");
            
            // Verify mocked response
            var content = await Page.Locator("pre").TextContentAsync();
            Assert.That(content, Does.Contain("mocked"));
            Assert.That(content, Does.Contain("This is a mocked response"));
        }
        
        [Test]
        [Category("Performance")]
        public async Task TestPagePerformanceMetrics()
        {
            // Navigate to page and measure load time
            var stopwatch = System.Diagnostics.Stopwatch.StartNew();
            await Page.GotoAsync("https://httpbin.org/html");
            await Page.WaitForLoadStateAsync(LoadState.NetworkIdle);
            stopwatch.Stop();
            
            var loadTime = stopwatch.ElapsedMilliseconds;
            Console.WriteLine($"Page load time: {loadTime}ms");
            
            // Assert reasonable load time (less than 10 seconds)
            Assert.That(loadTime, Is.LessThan(10000), "Page should load within 10 seconds");
        }
        
        [Test]
        [Category("Assertions")]
        public async Task TestAdvancedAssertionsAndWaits()
        {
            await Page.GotoAsync("https://httpbin.org/html");
            
            // Test various assertion types
            await Expect(Page).ToHaveTitleAsync(new Regex(".*Herman.*"));
            await Expect(Page.Locator("h1")).ToBeVisibleAsync();
            await Expect(Page.Locator("h1")).ToHaveTextAsync(new Regex("Herman Melville"));
            
            // Test waiting for conditions
            await Page.WaitForSelectorAsync("p");
            await Page.WaitForFunctionAsync("() => document.readyState === 'complete'");
            
            // Test element state assertions
            var heading = Page.Locator("h1");
            await Expect(heading).ToBeVisibleAsync();
            await Expect(heading).ToBeEnabledAsync();
            await Expect(heading).ToHaveCountAsync(1);
        }
    }
}

// Dependencies needed in .csproj:
/*
<PackageReference Include="Microsoft.Playwright" Version="1.40.0" />
<PackageReference Include="Microsoft.Playwright.NUnit" Version="1.40.0" />
<PackageReference Include="NUnit" Version="3.13.3" />
<PackageReference Include="NUnit3TestAdapter" Version="4.5.0" />
<PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.7.2" />
*/

// Run with: dotnet test
// Or: dotnet test --filter Category=Navigation
// Or: dotnet test --filter Category=Forms
```''',
            # Swift frameworks
            'xctest': '''
```swift
// Sample XCTest
import XCTest

class CalculatorTests: XCTestCase {
    var calculator: Calculator!
    
    override func setUp() {
        super.setUp()
        calculator = Calculator()
    }
    
    func testAddition() {
        let result = calculator.add(2, 3)
        XCTAssertEqual(result, 5)
    }
    
    func testSubtraction() {
        let result = calculator.subtract(5, 2)
        XCTAssertEqual(result, 3)
    }
}

// Run with: swift test
```''',
            'quick_nimble': '''
```swift
// Sample Quick & Nimble BDD
import Quick
import Nimble

class CalculatorSpec: QuickSpec {
    override func spec() {
        describe("Calculator") {
            var calculator: Calculator!
            
            beforeEach {
                calculator = Calculator()
            }
            
            context("when adding numbers") {
                it("should return the correct sum") {
                    expect(calculator.add(2, 3)).to(equal(5))
                }
                
                it("should handle negative numbers") {
                    expect(calculator.add(-1, 1)).to(equal(0))
                }
            }
            
            context("when multiplying numbers") {
                it("should return the correct product") {
                    expect(calculator.multiply(4, 5)).to(equal(20))
                }
            }
        }
    }
}

// Run with: swift test
```''',
            'swiftcheck': '''
```swift
// Sample SwiftCheck Property Testing
import SwiftCheck

class PropertyTests: XCTestCase {
    func testAdditionCommutative() {
        property("Addition is commutative") <- forAll { (a: Int, b: Int) in
            let calculator = Calculator()
            return calculator.add(a, b) == calculator.add(b, a)
        }
    }
    
    func testAdditionAssociative() {
        property("Addition is associative") <- forAll { (a: Int, b: Int, c: Int) in
            let calculator = Calculator()
            let left = calculator.add(calculator.add(a, b), c)
            let right = calculator.add(a, calculator.add(b, c))
            return left == right
        }
    }
}

// Run with: swift test
```''',
            'xctest_performance': '''
```swift
// Sample XCTest Performance Testing
import XCTest

class PerformanceTests: XCTestCase {
    func testPerformanceExample() {
        measure {
            // Performance test code
            let calculator = Calculator()
            for i in 0..<1000 {
                _ = calculator.add(i, i + 1)
            }
        }
    }
    
    func testMemoryPerformance() {
        measure(metrics: [XCTMemoryMetric()]) {
            var array = [Int]()
            for i in 0..<10000 {
                array.append(i)
            }
        }
    }
}

// Run with: swift test
```''',
            'swift_benchmark': '''
```swift
// Sample Swift Benchmark
import Benchmark

let benchmarks = {
    Benchmark("Addition Performance") { benchmark in
        let calculator = Calculator()
        benchmark.startMeasurement()
        
        for _ in 0..<benchmark.scaledIterations {
            _ = calculator.add(42, 24)
        }
    }
    
    Benchmark("Array Operations") { benchmark in
        var array = [Int]()
        benchmark.startMeasurement()
        
        for i in 0..<benchmark.scaledIterations {
            array.append(i)
        }
    }
}

// Run with: swift run -c release
```''',
            # Kotlin frameworks
            'spek': '''
```kotlin
// Sample Spek BDD Framework
import org.spekframework.spek2.Spek
import org.spekframework.spek2.style.specification.describe
import kotlin.test.assertEquals

object CalculatorSpec : Spek({
    describe("Calculator") {
        val calculator = Calculator()
        
        describe("addition") {
            it("should return correct sum") {
                val result = calculator.add(2, 3)
                assertEquals(5, result)
            }
            
            it("should handle negative numbers") {
                val result = calculator.add(-1, 1)
                assertEquals(0, result)
            }
        }
        
        describe("multiplication") {
            it("should return correct product") {
                val result = calculator.multiply(4, 5)
                assertEquals(20, result)
            }
        }
    }
})

// Run with: ./gradlew test
```''',
            'gatling_kotlin': '''
```kotlin
// Sample Gatling Load Testing
import io.gatling.javaapi.core.*
import io.gatling.javaapi.http.*
import io.gatling.javaapi.core.CoreDsl.*
import io.gatling.javaapi.http.HttpDsl.*

class BasicSimulation : Simulation() {
    
    val httpProtocol = http
        .baseUrl("http://localhost:8080")
        .acceptHeader("application/json")
        .userAgentHeader("Gatling Load Test")
    
    val scn = scenario("Basic Load Test")
        .exec(
            http("home_page")
                .get("/")
                .check(status().`is`(200))
        )
        .pause(1)
        .exec(
            http("api_endpoint")
                .get("/api/users")
                .check(status().`is`(200))
        )
    
    init {
        setUp(
            scn.injectOpen(rampUsers(100).during(30))
        ).protocols(httpProtocol)
    }
}

// Run with: ./gradlew gatlingRun
```''',
            'mockk': '''
```kotlin
// Sample MockK Testing
import io.mockk.*
import org.junit.jupiter.api.Test
import kotlin.test.assertEquals

class UserServiceTest {
    
    @Test
    fun `should return user when found`() {
        // Given
        val userRepository = mockk<UserRepository>()
        val userService = UserService(userRepository)
        val expectedUser = User(1, "John Doe")
        
        every { userRepository.findById(1) } returns expectedUser
        
        // When
        val result = userService.getUser(1)
        
        // Then
        assertEquals(expectedUser, result)
        verify { userRepository.findById(1) }
    }
    
    @Test
    fun `should handle user not found`() {
        // Given
        val userRepository = mockk<UserRepository>()
        val userService = UserService(userRepository)
        
        every { userRepository.findById(any()) } returns null
        
        // When & Then
        assertThrows<UserNotFoundException> {
            userService.getUser(999)
        }
    }
}

// Run with: ./gradlew test
```''',
            'kotlinx_benchmark': '''
```kotlin
// Sample Kotlinx Benchmark
import kotlinx.benchmark.*

@State(Scope.Benchmark)
@BenchmarkMode(Mode.AverageTime)
@OutputTimeUnit(BenchmarkTimeUnit.MILLISECONDS)
class CalculatorBenchmark {
    
    private val calculator = Calculator()
    
    @Benchmark
    fun benchmarkAddition(): Int {
        return calculator.add(42, 24)
    }
    
    @Benchmark
    @Param("100", "1000", "10000")
    fun benchmarkLoop(size: Int): Int {
        var sum = 0
        repeat(size) {
            sum += calculator.add(it, it + 1)
        }
        return sum
    }
    
    @Benchmark
    fun benchmarkCollectionOperations(): List<Int> {
        return (1..1000).map { calculator.multiply(it, 2) }
    }
}

// Run with: ./gradlew benchmark
```''',
            # PHP frameworks
            'phpunit': '''
```php
<?php
// Sample PHPUnit Test
use PHPUnit\Framework\TestCase;

class CalculatorTest extends TestCase
{
    private $calculator;

    protected function setUp(): void
    {
        $this->calculator = new Calculator();
    }

    public function testAddition()
    {
        $result = $this->calculator->add(2, 3);
        $this->assertEquals(5, $result);
    }

    public function testSubtraction()
    {
        $result = $this->calculator->subtract(5, 2);
        $this->assertEquals(3, $result);
    }

    public function testDivisionByZero()
    {
        $this->expectException(DivisionByZeroError::class);
        $this->calculator->divide(10, 0);
    }

    /**
     * @dataProvider additionProvider
     */
    public function testAdditionWithDataProvider($a, $b, $expected)
    {
        $result = $this->calculator->add($a, $b);
        $this->assertEquals($expected, $result);
    }

    public function additionProvider()
    {
        return [
            [1, 2, 3],
            [5, 5, 10],
            [-1, 1, 0]
        ];
    }
}

// Run with: ./vendor/bin/phpunit
```''',
            'codeception': '''
```php
<?php
// Sample Codeception Acceptance Test
class UserRegistrationCest
{
    public function _before(AcceptanceTester $I)
    {
        $I->amOnPage('/register');
    }

    public function tryToRegisterUser(AcceptanceTester $I)
    {
        $I->see('Register');
        $I->fillField('name', 'John Doe');
        $I->fillField('email', 'john@example.com');
        $I->fillField('password', 'password123');
        $I->fillField('password_confirmation', 'password123');
        $I->click('Register');
        
        $I->see('Welcome, John Doe!');
        $I->seeInCurrentUrl('/dashboard');
    }

    public function tryToRegisterWithInvalidEmail(AcceptanceTester $I)
    {
        $I->fillField('name', 'John Doe');
        $I->fillField('email', 'invalid-email');
        $I->fillField('password', 'password123');
        $I->fillField('password_confirmation', 'password123');
        $I->click('Register');
        
        $I->see('Please enter a valid email address');
    }
}

// Unit Test Example
class CalculatorTest extends \\Codeception\\Test\\Unit
{
    protected function _before()
    {
        $this->calculator = new Calculator();
    }

    public function testAddition()
    {
        $result = $this->calculator->add(2, 3);
        $this->assertEquals(5, $result);
    }

    public function testComplexCalculation()
    {
        $result = $this->calculator->add(
            $this->calculator->multiply(2, 3),
            $this->calculator->subtract(10, 5)
        );
        $this->assertEquals(11, $result); // (2*3) + (10-5) = 11
    }
}

// Run with: ./vendor/bin/codecept run
```''',
            'behat': '''
```gherkin
# features/calculator.feature
Feature: Calculator operations
  As a user
  I need to perform basic mathematical operations
  So that I can calculate results accurately

  Background:
    Given I have a calculator

  Scenario: Adding two positive numbers
    When I add 15 and 20
    Then the result should be 35

  Scenario: Subtracting numbers
    When I subtract 5 from 10
    Then the result should be 5

  Scenario Outline: Multiple additions
    When I add <first> and <second>
    Then the result should be <result>

    Examples:
      | first | second | result |
      | 1     | 2      | 3      |
      | 5     | 5      | 10     |
      | -1    | 1      | 0      |

  Scenario: Division by zero
    When I try to divide 10 by 0
    Then I should see an error "Division by zero is not allowed"
```

```php
<?php
// features/bootstrap/CalculatorContext.php
use Behat\Behat\Context\Context;
use PHPUnit\Framework\Assert;

class CalculatorContext implements Context
{
    private $calculator;
    private $result;
    private $error;

    /**
     * @Given I have a calculator
     */
    public function iHaveACalculator()
    {
        $this->calculator = new Calculator();
    }

    /**
     * @When I add :arg1 and :arg2
     */
    public function iAddAnd($arg1, $arg2)
    {
        $this->result = $this->calculator->add($arg1, $arg2);
    }

    /**
     * @When I subtract :arg2 from :arg1
     */
    public function iSubtractFrom($arg1, $arg2)
    {
        $this->result = $this->calculator->subtract($arg1, $arg2);
    }

    /**
     * @When I try to divide :arg1 by :arg2
     */
    public function iTryToDivideBy($arg1, $arg2)
    {
        try {
            $this->result = $this->calculator->divide($arg1, $arg2);
        } catch (Exception $e) {
            $this->error = $e->getMessage();
        }
    }

    /**
     * @Then the result should be :arg1
     */
    public function theResultShouldBe($arg1)
    {
        Assert::assertEquals($arg1, $this->result);
    }

    /**
     * @Then I should see an error :arg1
     */
    public function iShouldSeeAnError($arg1)
    {
        Assert::assertEquals($arg1, $this->error);
    }
}

// Run with: ./vendor/bin/behat
```''',
            'pest': '''
```php
<?php
// Sample Pest PHP Tests

use function Pest\Laravel\get;
use function Pest\Laravel\post;

// Basic unit test
test('calculator can add numbers', function () {
    $calculator = new Calculator();
    
    expect($calculator->add(2, 3))->toBe(5);
    expect($calculator->add(-1, 1))->toBe(0);
    expect($calculator->add(0, 0))->toBe(0);
});

// Test with datasets
test('calculator addition with multiple inputs', function ($a, $b, $expected) {
    $calculator = new Calculator();
    expect($calculator->add($a, $b))->toBe($expected);
})->with([
    [1, 2, 3],
    [5, 5, 10],
    [10, -5, 5],
    [-3, -7, -10]
]);

// Feature test
describe('User Registration', function () {
    beforeEach(function () {
        $this->user = User::factory()->make();
    });

    test('user can register with valid data', function () {
        post('/register', [
            'name' => $this->user->name,
            'email' => $this->user->email,
            'password' => 'password123',
            'password_confirmation' => 'password123'
        ])->assertRedirect('/dashboard');
        
        expect(User::where('email', $this->user->email)->exists())->toBeTrue();
    });

    test('user cannot register with invalid email', function () {
        post('/register', [
            'name' => $this->user->name,
            'email' => 'invalid-email',
            'password' => 'password123',
            'password_confirmation' => 'password123'
        ])->assertSessionHasErrors(['email']);
    });
});

// Higher-order tests
test('calculator operations')
    ->expect(fn() => new Calculator())
    ->toHaveMethod('add')
    ->toHaveMethod('subtract')
    ->toHaveMethod('multiply')
    ->toHaveMethod('divide');

// Performance test
test('large calculation performance', function () {
    $calculator = new Calculator();
    
    $start = microtime(true);
    
    for ($i = 0; $i < 10000; $i++) {
        $calculator->add($i, $i + 1);
    }
    
    $executionTime = microtime(true) - $start;
    
    expect($executionTime)->toBeLessThan(1.0); // Should complete in less than 1 second
});

// Run with: ./vendor/bin/pest
```''',
            'jmeter_php': '''
```php
<?php
// Sample PHP JMeter Integration
class JMeterTestPlan
{
    private $testPlan;
    
    public function __construct()
    {
        $this->testPlan = [
            'TestPlan' => [
                'hashTree' => []
            ]
        ];
    }
    
    public function createLoadTest($baseUrl, $endpoints, $users = 10, $rampUp = 5, $duration = 60)
    {
        $threadGroup = [
            'ThreadGroup' => [
                'stringProp' => [
                    ['name' => 'ThreadGroup.num_threads', 'value' => $users],
                    ['name' => 'ThreadGroup.ramp_time', 'value' => $rampUp],
                    ['name' => 'ThreadGroup.duration', 'value' => $duration]
                ],
                'hashTree' => []
            ]
        ];
        
        // Add HTTP Config
        $httpConfig = [
            'ConfigTestElement' => [
                'stringProp' => [
                    ['name' => 'HTTPSampler.domain', 'value' => parse_url($baseUrl, PHP_URL_HOST)],
                    ['name' => 'HTTPSampler.port', 'value' => parse_url($baseUrl, PHP_URL_PORT) ?: '80'],
                    ['name' => 'HTTPSampler.protocol', 'value' => parse_url($baseUrl, PHP_URL_SCHEME)]
                ]
            ]
        ];
        
        $threadGroup['ThreadGroup']['hashTree'][] = $httpConfig;
        
        // Add HTTP requests
        foreach ($endpoints as $endpoint) {
            $httpSampler = [
                'HTTPSamplerProxy' => [
                    'stringProp' => [
                        ['name' => 'HTTPSampler.path', 'value' => $endpoint['path']],
                        ['name' => 'HTTPSampler.method', 'value' => $endpoint['method']],
                    ],
                    'hashTree' => []
                ]
            ];
            
            // Add assertions
            if (isset($endpoint['assertions'])) {
                foreach ($endpoint['assertions'] as $assertion) {
                    $responseAssertion = [
                        'ResponseAssertion' => [
                            'stringProp' => [
                                ['name' => 'Assertion.test_field', 'value' => 'Assertion.response_code'],
                                ['name' => 'Assertion.test_type', 'value' => '8'],
                                ['name' => 'Assertion.test_string', 'value' => $assertion['expected']]
                            ]
                        ]
                    ];
                    $httpSampler['HTTPSamplerProxy']['hashTree'][] = $responseAssertion;
                }
            }
            
            $threadGroup['ThreadGroup']['hashTree'][] = $httpSampler;
        }
        
        $this->testPlan['TestPlan']['hashTree'][] = $threadGroup;
        
        return $this;
    }
    
    public function generateJMX()
    {
        $xml = new SimpleXMLElement('<?xml version="1.0" encoding="UTF-8"?><jmeterTestPlan version="1.2"></jmeterTestPlan>');
        $this->arrayToXml($this->testPlan, $xml);
        return $xml->asXML();
    }
    
    private function arrayToXml($array, $xml)
    {
        foreach ($array as $key => $value) {
            if (is_array($value)) {
                $subnode = $xml->addChild($key);
                $this->arrayToXml($value, $subnode);
            } else {
                $xml->addChild($key, htmlspecialchars($value));
            }
        }
    }
    
    public function runTest($jmxFile)
    {
        $command = "jmeter -n -t {$jmxFile} -l results.jtl -e -o report/";
        $output = shell_exec($command);
        return $output;
    }
}

// Usage Example
$jmeter = new JMeterTestPlan();

$endpoints = [
    [
        'path' => '/api/users',
        'method' => 'GET',
        'assertions' => [
            ['expected' => '200']
        ]
    ],
    [
        'path' => '/api/products',
        'method' => 'GET',
        'assertions' => [
            ['expected' => '200']
        ]
    ]
];

$testPlan = $jmeter->createLoadTest('http://localhost:8080', $endpoints, 50, 10, 120);
$jmxContent = $testPlan->generateJMX();

file_put_contents('load_test.jmx', $jmxContent);

// Run the test
$results = $jmeter->runTest('load_test.jmx');
echo $results;

// Parse results
class JMeterResultsParser
{
    public function parseResults($jtlFile)
    {
        $results = [];
        $handle = fopen($jtlFile, 'r');
        
        while (($data = fgetcsv($handle)) !== FALSE) {
            $results[] = [
                'timestamp' => $data[0],
                'elapsed' => $data[1],
                'label' => $data[2],
                'responseCode' => $data[3],
                'success' => $data[7] === 'true'
            ];
        }
        
        fclose($handle);
        return $results;
    }
    
    public function generateReport($results)
    {
        $totalRequests = count($results);
        $successfulRequests = count(array_filter($results, fn($r) => $r['success']));
        $avgResponseTime = array_sum(array_column($results, 'elapsed')) / $totalRequests;
        
        return [
            'total_requests' => $totalRequests,
            'successful_requests' => $successfulRequests,
            'success_rate' => ($successfulRequests / $totalRequests) * 100,
            'average_response_time' => $avgResponseTime
        ];
    }
}

// Run with: php jmeter_test.php
```''',
            'blackfire': '''
```php
<?php
// Sample Blackfire Performance Testing

use Blackfire\Client;
use Blackfire\ClientConfiguration;

class BlackfirePerformanceTest
{
    private $blackfire;
    
    public function __construct()
    {
        $config = new ClientConfiguration();
        $this->blackfire = new Client($config);
    }
    
    public function profileCalculatorPerformance()
    {
        // Create a probe
        $probe = $this->blackfire->createProbe();
        
        // Start profiling
        $probe->enable();
        
        // Code to profile
        $calculator = new Calculator();
        
        // Perform intensive calculations
        for ($i = 0; $i < 10000; $i++) {
            $result = $calculator->add($i, $i * 2);
            $result = $calculator->multiply($result, 3);
            $result = $calculator->divide($result, 2);
        }
        
        // Stop profiling
        $probe->close();
        
        return $probe;
    }
    
    public function profileDatabaseOperations()
    {
        $probe = $this->blackfire->createProbe();
        $probe->enable();
        
        // Database operations to profile
        $pdo = new PDO('sqlite::memory:');
        $pdo->exec('CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT)');
        
        // Insert performance test
        $stmt = $pdo->prepare('INSERT INTO users (name, email) VALUES (?, ?)');
        
        for ($i = 0; $i < 1000; $i++) {
            $stmt->execute(["User $i", "user$i@example.com"]);
        }
        
        // Query performance test
        $stmt = $pdo->prepare('SELECT * FROM users WHERE id = ?');
        for ($i = 1; $i <= 100; $i++) {
            $stmt->execute([$i]);
            $user = $stmt->fetch();
        }
        
        $probe->close();
        return $probe;
    }
    
    public function profileWebRequests()
    {
        $probe = $this->blackfire->createProbe();
        $probe->enable();
        
        // HTTP requests performance
        $urls = [
            'http://httpbin.org/get',
            'http://httpbin.org/post',
            'http://httpbin.org/delay/1'
        ];
        
        foreach ($urls as $url) {
            $response = file_get_contents($url, false, stream_context_create([
                'http' => [
                    'method' => 'GET',
                    'timeout' => 30
                ]
            ]));
        }
        
        $probe->close();
        return $probe;
    }
    
    public function analyzePerformance($probe)
    {
        $profile = $probe->getProfile();
        
        return [
            'memory_peak' => $profile->getMemoryPeak(),
            'cpu_time' => $profile->getCpuTime(),
            'wall_time' => $profile->getWallTime(),
            'io_time' => $profile->getIoTime(),
            'network_time' => $profile->getNetworkTime()
        ];
    }
    
    public function createPerformanceBudget()
    {
        return [
            'main' => [
                'wall_time' => '<= 2s',
                'cpu_time' => '<= 1.5s',
                'memory' => '<= 10MB',
                'network_accesses' => '<= 5'
            ],
            'calculator' => [
                'wall_time' => '<= 500ms',
                'cpu_time' => '<= 300ms',
                'memory' => '<= 2MB'
            ]
        ];
    }
}

// PHPUnit Integration
class BlackfirePerformanceTestCase extends PHPUnit\Framework\TestCase
{
    private $blackfire;
    
    protected function setUp(): void
    {
        $this->blackfire = new BlackfirePerformanceTest();
    }
    
    public function testCalculatorPerformance()
    {
        $probe = $this->blackfire->profileCalculatorPerformance();
        $metrics = $this->blackfire->analyzePerformance($probe);
        
        // Assert performance thresholds
        $this->assertLessThan(500000, $metrics['wall_time']); // 500ms in microseconds
        $this->assertLessThan(2 * 1024 * 1024, $metrics['memory_peak']); // 2MB
        
        echo "Performance Metrics:\\n";
        echo "Wall Time: " . ($metrics['wall_time'] / 1000) . "ms\\n";
        echo "CPU Time: " . ($metrics['cpu_time'] / 1000) . "ms\\n";
        echo "Memory Peak: " . ($metrics['memory_peak'] / 1024 / 1024) . "MB\\n";
    }
    
    public function testDatabasePerformance()
    {
        $probe = $this->blackfire->profileDatabaseOperations();
        $metrics = $this->blackfire->analyzePerformance($probe);
        
        // Database performance assertions
        $this->assertLessThan(1000000, $metrics['wall_time']); // 1s
        $this->assertLessThan(5 * 1024 * 1024, $metrics['memory_peak']); // 5MB
    }
    
    /**
     * @group performance
     * @group web
     */
    public function testWebRequestsPerformance()
    {
        $probe = $this->blackfire->profileWebRequests();
        $metrics = $this->blackfire->analyzePerformance($probe);
        
        // Network performance assertions
        $this->assertLessThan(5000000, $metrics['wall_time']); // 5s
        $this->assertGreaterThan(0, $metrics['network_time']);
        
        echo "Network Performance:\\n";
        echo "Total Time: " . ($metrics['wall_time'] / 1000) . "ms\\n";
        echo "Network Time: " . ($metrics['network_time'] / 1000) . "ms\\n";
        echo "IO Time: " . ($metrics['io_time'] / 1000) . "ms\\n";
    }
}

/*
## Setup Instructions for PHP Performance Testing

### 1. Install Blackfire
```bash
# Install Blackfire CLI
curl -OLsS https://packages.blackfire.io/gpg.key | sudo apt-key add -
echo "deb http://packages.blackfire.io/debian any main" | sudo tee /etc/apt/sources.list.d/blackfire.list
sudo apt-get update
sudo apt-get install blackfire-agent blackfire-php

# Configure Blackfire
blackfire config
```

### 2. Install Dependencies
```bash
composer require blackfire/php-sdk
composer require --dev phpunit/phpunit
```

### 3. Run Performance Tests
```bash
# Run specific performance tests
./vendor/bin/phpunit --group performance

# Run with Blackfire profiling
blackfire run php performance_test.php

# Generate performance report
blackfire curl http://localhost:8080/api/test
```

### 4. Best Practices
- Set performance budgets for critical operations
- Profile both development and production environments
- Monitor database query performance
- Track memory usage and CPU time
- Use assertions to enforce performance thresholds
- Generate automated performance reports
*/

// Run with: ./vendor/bin/phpunit or blackfire run php blackfire_test.php
```''',
            # Python performance and security frameworks
            'selenium_performance': '''
```python
# Sample Selenium Performance Testing
import time
import statistics
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import pytest
import psutil
import os

class SeleniumPerformanceTest:
    def __init__(self, headless=True, max_workers=5):
        self.headless = headless
        self.max_workers = max_workers
        self.performance_metrics = []
        
    def setup_driver(self):
        """Setup Chrome driver with performance monitoring"""
        chrome_options = Options()
        if self.headless:
            chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        
        # Performance logging
        chrome_options.add_argument('--enable-logging')
        chrome_options.add_argument('--log-level=0')
        chrome_options.set_capability('goog:loggingPrefs', {'performance': 'ALL'})
        
        return webdriver.Chrome(options=chrome_options)
    
    def measure_page_load_time(self, url, iterations=10):
        """Measure page load performance"""
        load_times = []
        
        for i in range(iterations):
            driver = self.setup_driver()
            try:
                start_time = time.time()
                driver.get(url)
                WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.TAG_NAME, "body"))
                )
                end_time = time.time()
                
                load_time = (end_time - start_time) * 1000  # Convert to milliseconds
                load_times.append(load_time)
                
                # Collect performance logs
                logs = driver.get_log('performance')
                self._analyze_performance_logs(logs)
                
            finally:
                driver.quit()
        
        return {
            'average_load_time': statistics.mean(load_times),
            'median_load_time': statistics.median(load_times),
            'min_load_time': min(load_times),
            'max_load_time': max(load_times),
            'std_deviation': statistics.stdev(load_times) if len(load_times) > 1 else 0,
            'all_times': load_times
        }
    
    def concurrent_user_simulation(self, url, num_users=5, duration=30):
        """Simulate concurrent users for load testing"""
        results = []
        
        def user_session(user_id):
            session_metrics = {
                'user_id': user_id,
                'page_loads': 0,
                'errors': 0,
                'total_time': 0,
                'memory_usage': []
            }
            
            driver = self.setup_driver()
            start_time = time.time()
            
            try:
                while (time.time() - start_time) < duration:
                    try:
                        load_start = time.time()
                        driver.get(url)
                        WebDriverWait(driver, 10).until(
                            EC.presence_of_element_located((By.TAG_NAME, "body"))
                        )
                        load_end = time.time()
                        
                        session_metrics['page_loads'] += 1
                        session_metrics['total_time'] += (load_end - load_start)
                        
                        # Monitor memory usage
                        process = psutil.Process(os.getpid())
                        memory_mb = process.memory_info().rss / 1024 / 1024
                        session_metrics['memory_usage'].append(memory_mb)
                        
                        time.sleep(1)  # Brief pause between requests
                        
                    except Exception as e:
                        session_metrics['errors'] += 1
                        print(f"User {user_id} error: {str(e)}")
                        
            finally:
                driver.quit()
                
            return session_metrics
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_user = {
                executor.submit(user_session, i): i 
                for i in range(num_users)
            }
            
            for future in as_completed(future_to_user):
                user_id = future_to_user[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    print(f"User {user_id} failed: {str(e)}")
        
        return self._analyze_concurrent_results(results)
    
    def _analyze_performance_logs(self, logs):
        """Analyze Chrome performance logs"""
        for log in logs:
            message = log.get('message', {})
            if isinstance(message, dict):
                method = message.get('method', '')
                params = message.get('params', {})
                
                if method == 'Network.responseReceived':
                    response = params.get('response', {})
                    timing = response.get('timing', {})
                    if timing:
                        self.performance_metrics.append({
                            'type': 'network_timing',
                            'url': response.get('url'),
                            'timing': timing
                        })
    
    def _analyze_concurrent_results(self, results):
        """Analyze concurrent user test results"""
        total_page_loads = sum(r['page_loads'] for r in results)
        total_errors = sum(r['errors'] for r in results)
        avg_load_time = statistics.mean([
            r['total_time'] / r['page_loads'] if r['page_loads'] > 0 else 0 
            for r in results
        ])
        
        all_memory_usage = []
        for r in results:
            all_memory_usage.extend(r['memory_usage'])
        
        return {
            'total_users': len(results),
            'total_page_loads': total_page_loads,
            'total_errors': total_errors,
            'error_rate': (total_errors / total_page_loads * 100) if total_page_loads > 0 else 0,
            'average_load_time': avg_load_time,
            'peak_memory_usage': max(all_memory_usage) if all_memory_usage else 0,
            'average_memory_usage': statistics.mean(all_memory_usage) if all_memory_usage else 0
        }

# PyTest integration
class TestSeleniumPerformance:
    def setup_method(self):
        self.performance_tester = SeleniumPerformanceTest(headless=True)
    
    def test_homepage_load_performance(self):
        """Test homepage loading performance"""
        results = self.performance_tester.measure_page_load_time(
            'https://httpbin.org/html', iterations=5
        )
        
        # Performance assertions
        assert results['average_load_time'] < 3000, f"Average load time too high: {results['average_load_time']}ms"
        assert results['max_load_time'] < 5000, f"Max load time too high: {results['max_load_time']}ms"
        
        print(f"Performance Results: {results}")
    
    def test_concurrent_user_load(self):
        """Test concurrent user simulation"""
        results = self.performance_tester.concurrent_user_simulation(
            'https://httpbin.org/html',
            num_users=3,
            duration=10
        )
        
        assert results['error_rate'] < 5, f"Error rate too high: {results['error_rate']}%"
        assert results['average_load_time'] < 2.0, "Average load time under concurrent load too high"
        
        print(f"Concurrent Load Results: {results}")

# Run with: pytest test_selenium_performance.py -v
```''',
            'security_templates': '''
```python
# Sample Security Test Templates
import requests
import re
import time
import hashlib
import base64
import json
from urllib.parse import urljoin, urlparse
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
import pytest

class SecurityTestSuite:
    def __init__(self, base_url):
        self.base_url = base_url
        self.session = requests.Session()
        self.vulnerabilities_found = []
        
    def setup_driver(self):
        """Setup headless Chrome driver for security testing"""
        chrome_options = Options()
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--ignore-certificate-errors')
        return webdriver.Chrome(options=chrome_options)

    def test_sql_injection(self, endpoint, parameters):
        """Test for SQL injection vulnerabilities"""
        sql_payloads = [
            "' OR '1'='1",
            "' OR '1'='1' --",
            "' OR '1'='1' /*",
            "'; DROP TABLE users; --",
            "' UNION SELECT NULL, username, password FROM users --",
            "1' AND (SELECT COUNT(*) FROM information_schema.tables)>0 AND '1'='1"
        ]
        
        vulnerabilities = []
        
        for payload in sql_payloads:
            for param in parameters:
                test_params = parameters.copy()
                test_params[param] = payload
                
                try:
                    response = self.session.get(
                        urljoin(self.base_url, endpoint),
                        params=test_params,
                        timeout=10
                    )
                    
                    # Check for SQL error messages
                    error_patterns = [
                        r"mysql_fetch_array\\(\\)",
                        r"ORA-\\d{5}",
                        r"Microsoft.*ODBC.*SQL Server",
                        r"PostgreSQL.*ERROR",
                        r"Warning.*mysql_.*",
                        r"valid MySQL result",
                        r"SQL syntax.*MySQL",
                        r"Warning.*\\Wmysql_query\\(\\)"
                    ]
                    
                    for pattern in error_patterns:
                        if re.search(pattern, response.text, re.IGNORECASE):
                            vulnerabilities.append({
                                'type': 'SQL Injection',
                                'endpoint': endpoint,
                                'parameter': param,
                                'payload': payload,
                                'evidence': pattern
                            })
                            break
                            
                except requests.RequestException as e:
                    print(f"Request failed for {endpoint}: {str(e)}")
        
        return vulnerabilities

    def test_xss_vulnerabilities(self, endpoint, parameters):
        """Test for Cross-Site Scripting vulnerabilities"""
        xss_payloads = [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "javascript:alert('XSS')",
            "<svg onload=alert('XSS')>",
            "';alert('XSS');//",
            "\"><script>alert('XSS')</script>",
            "<iframe src=javascript:alert('XSS')></iframe>"
        ]
        
        vulnerabilities = []
        
        for payload in xss_payloads:
            for param in parameters:
                test_params = parameters.copy()
                test_params[param] = payload
                
                try:
                    response = self.session.get(
                        urljoin(self.base_url, endpoint),
                        params=test_params,
                        timeout=10
                    )
                    
                    # Check if payload is reflected in response
                    if payload in response.text:
                        vulnerabilities.append({
                            'type': 'Reflected XSS',
                            'endpoint': endpoint,
                            'parameter': param,
                            'payload': payload,
                            'evidence': 'Payload reflected in response'
                        })
                        
                except requests.RequestException as e:
                    print(f"Request failed for {endpoint}: {str(e)}")
        
        return vulnerabilities

    def test_authentication_bypass(self, login_endpoint):
        """Test for authentication bypass vulnerabilities"""
        bypass_attempts = [
            {'username': "admin'--", 'password': 'anything'},
            {'username': "admin'/*", 'password': 'anything'},
            {'username': "' or 1=1--", 'password': 'anything'},
            {'username': "admin", 'password': "' or '1'='1"},
            {'username': "admin", 'password': "password' OR '1'='1"},
        ]
        
        vulnerabilities = []
        
        for attempt in bypass_attempts:
            try:
                response = self.session.post(
                    urljoin(self.base_url, login_endpoint),
                    data=attempt,
                    timeout=10
                )
                
                # Check for successful login indicators
                success_indicators = [
                    'dashboard', 'welcome', 'logout', 'profile',
                    'admin panel', 'user panel'
                ]
                
                response_lower = response.text.lower()
                for indicator in success_indicators:
                    if indicator in response_lower and response.status_code == 200:
                        vulnerabilities.append({
                            'type': 'Authentication Bypass',
                            'endpoint': login_endpoint,
                            'method': 'SQL Injection',
                            'payload': attempt,
                            'evidence': f'Found success indicator: {indicator}'
                        })
                        break
                        
            except requests.RequestException as e:
                print(f"Authentication test failed: {str(e)}")
        
        return vulnerabilities

    def test_security_headers(self):
        """Test for security headers"""
        try:
            response = self.session.get(self.base_url, timeout=10)
            headers = response.headers
            
            missing_headers = []
            
            security_headers = {
                'X-Content-Type-Options': 'nosniff',
                'X-Frame-Options': ['DENY', 'SAMEORIGIN'],
                'X-XSS-Protection': '1; mode=block',
                'Strict-Transport-Security': 'max-age=',
                'Content-Security-Policy': 'default-src',
                'Referrer-Policy': 'no-referrer'
            }
            
            for header, expected_values in security_headers.items():
                if header not in headers:
                    missing_headers.append({
                        'type': 'Missing Security Header',
                        'header': header,
                        'recommendation': f'Add {header} header'
                    })
                elif isinstance(expected_values, list):
                    if not any(val in headers[header] for val in expected_values):
                        missing_headers.append({
                            'type': 'Weak Security Header',
                            'header': header,
                            'current_value': headers[header],
                            'recommendation': f'Set {header} to one of: {expected_values}'
                        })
                elif expected_values not in headers[header]:
                    missing_headers.append({
                        'type': 'Weak Security Header',
                        'header': header,
                        'current_value': headers[header],
                        'recommendation': f'Ensure {header} contains "{expected_values}"'
                    })
            
            return missing_headers
            
        except requests.RequestException as e:
            return [{'type': 'Connection Error', 'error': str(e)}]

    def generate_security_report(self):
        """Generate comprehensive security report"""
        report = {
            'target': self.base_url,
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'vulnerabilities': self.vulnerabilities_found,
            'recommendations': []
        }
        
        # Add recommendations based on vulnerabilities found
        vuln_types = [v['type'] for v in self.vulnerabilities_found]
        
        if 'SQL Injection' in vuln_types:
            report['recommendations'].append('Implement parameterized queries and input validation')
        
        if 'Reflected XSS' in vuln_types:
            report['recommendations'].append('Implement proper output encoding and CSP headers')
        
        if 'Authentication Bypass' in vuln_types:
            report['recommendations'].append('Review authentication logic and implement proper access controls')
        
        return report

# PyTest integration
class TestWebApplicationSecurity:
    def setup_method(self):
        self.security_tester = SecurityTestSuite('https://httpbin.org')
    
    def test_sql_injection_vulnerabilities(self):
        """Test for SQL injection vulnerabilities"""
        vulnerabilities = self.security_tester.test_sql_injection(
            '/get', {'q': 'test', 'id': '1'}
        )
        
        assert len(vulnerabilities) == 0, f"SQL Injection vulnerabilities found: {vulnerabilities}"
    
    def test_xss_vulnerabilities(self):
        """Test for XSS vulnerabilities"""
        vulnerabilities = self.security_tester.test_xss_vulnerabilities(
            '/get', {'input': 'test'}
        )
        
        # httpbin.org reflects input, so this might fail - adjust for your app
        print(f"XSS test results: {vulnerabilities}")
    
    def test_security_headers(self):
        """Test for security headers"""
        missing_headers = self.security_tester.test_security_headers()
        
        # Print findings but don't fail test for demo purposes
        if missing_headers:
            print(f"Security header issues: {missing_headers}")

# Run standalone security scan
def run_security_scan(target_url):
    """Run comprehensive security scan"""
    print(f"Starting security scan for: {target_url}")
    
    scanner = SecurityTestSuite(target_url)
    
    # Run all security tests
    print("Testing for SQL Injection...")
    sql_vulns = scanner.test_sql_injection('/search', {'q': 'test'})
    scanner.vulnerabilities_found.extend(sql_vulns)
    
    print("Testing for XSS...")
    xss_vulns = scanner.test_xss_vulnerabilities('/search', {'q': 'test'})
    scanner.vulnerabilities_found.extend(xss_vulns)
    
    print("Testing security headers...")
    header_issues = scanner.test_security_headers()
    scanner.vulnerabilities_found.extend(header_issues)
    
    # Generate report
    report = scanner.generate_security_report()
    
    print("\\n" + "="*50)
    print("SECURITY SCAN REPORT")
    print("="*50)
    print(f"Target: {report['target']}")
    print(f"Scan Date: {report['timestamp']}")
    print(f"Vulnerabilities Found: {len(report['vulnerabilities'])}")
    
    for vuln in report['vulnerabilities']:
        print(f"\\n[{vuln['type']}]")
        for key, value in vuln.items():
            if key != 'type':
                print(f"  {key}: {value}")
    
    if report['recommendations']:
        print("\\nRECOMMENDATIONS:")
        for rec in report['recommendations']:
            print(f"- {rec}")
    
    return report

if __name__ == "__main__":
    run_security_scan('https://httpbin.org')

# Run with: pytest test_security.py -v
```'''
        }

        return samples.get(framework, f'```\n# Add your {framework} test code here\n```')

    def _generate_language_specific_installation(self, language):
        installations = {
            'python':
            '''1. Clone or extract this project
2. Install Python 3.8+ or higher
3. Install required dependencies:

```bash
pip install -r requirements.txt
```

4. Optional: Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
pip install -r requirements.txt
```''',
            'java':
            '''1. Clone or extract this project
2. Install Java 11+ or higher
3. Install Maven or Gradle
4. Install dependencies:

For Maven:
```bash
mvn clean install
```

For Gradle:
```bash
./gradlew build
```''',
            'dotnet':
            '''1. Clone or extract this project
2. Install .NET 6.0+ or higher
3. Restore dependencies:

```bash
dotnet restore
```

4. Build the project:
```bash
dotnet build
```''',
            'javascript':
            '''1. Clone or extract this project
2. Install Node.js 14+ or higher
3. Install dependencies:

```bash
npm install
# or
yarn install
```''',
            'ruby':
            '''1. Clone or extract this project
2. Install Ruby 2.7+ or higher
3. Install Bundler and dependencies:

```bash
gem install bundler
bundle install
```''',
            'go':
            '''1. Clone or extract this project
2. Install Go 1.16+ or higher
3. Initialize module and install dependencies:

```bash
go mod tidy
```''',
            'rust':
            '''1. Clone or extract this project
2. Install Rust and Cargo
3. Build the project:

```bash
cargo build
```''',
            'php':
            '''1. Clone or extract this project
2. Install PHP 7.4+ or higher
3. Install Composer and dependencies:

```bash
composer install
```''',
            'kotlin':
            '''1. Clone or extract this project
2. Install Java 11+ or higher
3. Install Gradle
4. Build the project:

```bash
./gradlew build
```''',
            'swift':
            '''1. Clone or extract this project
2. Install Xcode or Swift command line tools
3. Build the project:

```bash
swift build
```'''
        }
        
        return installations.get(language, '''1. Clone or extract this project
2. Install the required runtime for your language
3. Install dependencies according to your package manager
4. Follow language-specific setup instructions''')

    def get_language_basic_files(self, language):
        """Get basic project files for each language"""
        basic_files = {
            'python': {
                'requirements.txt': '''pytest>=7.0.0
selenium>=4.0.0
requests>=2.25.0
''',
                'setup.py': '''from setuptools import setup, find_packages

setup(
    name="test-automation-framework",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "pytest>=7.0.0",
        "selenium>=4.0.0",
        "requests>=2.25.0"
    ]
)
''',
                '.gitignore': '''__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg
MANIFEST
.pytest_cache/
.coverage
htmlcov/
.tox/
.venv/
env/
venv/
ENV/
env.bak/
venv.bak/
'''
            },
            'java': {
                'pom.xml': '''<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    
    <groupId>com.example</groupId>
    <artifactId>test-automation-framework</artifactId>
    <version>1.0.0</version>
    <packaging>jar</packaging>
    
    <properties>
        <maven.compiler.source>11</maven.compiler.source>
        <maven.compiler.target>11</maven.compiler.target>
        <junit.version>5.8.2</junit.version>
        <selenium.version>4.5.0</selenium.version>
    </properties>
    
    <dependencies>
        <dependency>
            <groupId>org.junit.jupiter</groupId>
            <artifactId>junit-jupiter</artifactId>
            <version>${junit.version}</version>
            <scope>test</scope>
        </dependency>
        <dependency>
            <groupId>org.selenium</groupId>
            <artifactId>selenium-java</artifactId>
            <version>${selenium.version}</version>
        </dependency>
    </dependencies>
</project>
''',
                '.gitignore': '''target/
!.mvn/wrapper/maven-wrapper.jar
!**/src/main/**/target/
!**/src/test/**/target/

### IntelliJ IDEA ###
.idea/
*.iws
*.iml
*.ipr

### Eclipse ###
.apt_generated
.classpath
.factorypath
.project
.settings
.springBeans
.sts4-cache

### NetBeans ###
/nbproject/private/
/nbbuild/
/dist/
/nbdist/
/.nb-gradle/
build/
!**/src/main/**/build/
!**/src/test/**/build/

### VS Code ###
.vscode/

### Mac OS ###
.DS_Store
'''
            },
            'dotnet': {
                'TestFramework.csproj': '''<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <TargetFramework>net6.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
    <IsPackable>false</IsPackable>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.3.2" />
    <PackageReference Include="NUnit" Version="3.13.3" />
    <PackageReference Include="NUnit3TestAdapter" Version="4.2.1" />
    <PackageReference Include="NUnit.Analyzers" Version="3.3.0" />
    <PackageReference Include="coverlet.collector" Version="3.1.2" />
    <PackageReference Include="Selenium.WebDriver" Version="4.5.1" />
    <PackageReference Include="Selenium.WebDriver.ChromeDriver" Version="106.0.5249.6100" />
  </ItemGroup>

</Project>
''',
                '.gitignore': '''## Ignore Visual Studio temporary files, build results, and
## files generated by popular Visual Studio add-ons.
##
## Get latest from https://github.com/github/gitignore/blob/master/VisualStudio.gitignore

# User-specific files
*.rsuser
*.suo
*.user
*.userosscache
*.sln.docstates

# User-specific files (MonoDevelop/Xamarin Studio)
*.userprefs

# Mono auto generated files
mono_crash.*

# Build results
[Dd]ebug/
[Dd]ebugPublic/
[Rr]elease/
[Rr]eleases/
x64/
x86/
[Ww][Ii][Nn]32/
[Aa][Rr][Mm]/
[Aa][Rr][Mm]64/
bld/
[Bb]in/
[Oo]bj/
[Ll]og/
[Ll]ogs/

# Visual Studio 2015/2017 cache/options directory
.vs/
# Uncomment if you have tasks that create the project's static files in wwwroot
#wwwroot/

# Visual Studio 2017 auto generated files
Generated\ Files/

# MSTest test Results
[Tt]est[Rr]esult*/
[Bb]uild[Ll]og.*

# NUnit
*.VisualState.xml
TestResult.xml
nunit-*.xml

# Build Results of an ATL Project
[Dd]ebugPS/
[Rr]eleasePS/
dlldata.c

# Benchmark Results
BenchmarkDotNet.Artifacts/

# .NET Core
project.lock.json
project.fragment.lock.json
artifacts/

# ASP.NET Scaffolding
ScaffoldingReadMe.txt

# StyleCop
StyleCopReport.xml

# Files built by Visual Studio
*_i.c
*_p.c
*_h.h
*.ilk
*.meta
*.obj
*.iobj
*.pch
*.pdb
*.ipdb
*.pgc
*.pgd
*.rsp
*.sbr
*.tlb
*.tli
*.tlh
*.tmp
*.tmp_proj
*_wpftmp.csproj
*.log
*.vspscc
*.vssscc
.builds
*.pidb
*.svclog
*.scc

# Chutzpah Test files
_Chutzpah*

# Visual C++ cache files
ipch/
*.aps
*.ncb
*.opendb
*.opensdf
*.sdf
*.cachefile
*.VC.db
*.VC.VC.opendb

# Visual Studio profiler
*.psess
*.vsp
*.vspx
*.sap

# Visual Studio Trace Files
*.e2e

# TFS 2012 Local Workspace
$tf/

# Guidance Automation Toolkit
*.gpState

# ReSharper is a .NET coding add-in
_ReSharper*/
*.[Rr]e[Ss]harper
*.DotSettings.user

# TeamCity is a build add-in
_TeamCity*

# DotCover is a Code Coverage Tool
*.dotCover

# AxoCover is a Code Coverage Tool
.axoCover/*
!.axoCover/settings.json

# Coverlet is a free, cross platform Code Coverage Tool
coverage*.json
coverage*.xml
coverage*.info

# Visual Studio code coverage results
*.coverage
*.coveragexml

# NCrunch
_NCrunch_*
.*crunch*.local.xml
nCrunchTemp_*

# MightyMoose
*.mm.*
AutoTest.Net/

# Web workbench (sass)
.sass-cache/

# Installshield output folder
[Ee]xpress/

# DocProject is a documentation generator add-in
DocProject/buildhelp/
DocProject/Help/*.HxT
DocProject/Help/*.HxC
DocProject/Help/*.hhc
DocProject/Help/*.hhk
DocProject/Help/*.hhp
DocProject/Help/Html2
DocProject/Help/html

# Click-Once directory
publish/

# Publish Web Output
*.[Pp]ublish.xml
*.azurePubxml
# Note: Comment the next line if you want to checkin your web deploy settings,
# but database connection strings (with potential passwords) will be unencrypted
*.pubxml
*.publishproj

# Microsoft Azure Web App publish settings. Comment the next line if you want to
# checkin your Azure Web App publish settings, but sensitive information contained
# in these files may be unencrypted
*.azurePubxml

# Microsoft Azure Build Output
csx/
*.build.csdef

# Microsoft Azure Emulator
ecf/
rcf/

# Windows Store app package directories and files
AppPackages/
BundleArtifacts/
Package.StoreAssociation.xml
_pkginfo.txt
*.appx
*.appxbundle
*.appxupload

# Visual Studio cache files
# files ending in .cache can be ignored
*.[Cc]ache
# but keep track of directories ending in .cache
!?*.[Cc]ache/

# Others
ClientBin/
~$*
*~
*.dbmdl
*.dbproj.schemaview
*.jfm
*.pfx
*.publishsettings
orleans.codegen.cs

# Including strong name files can present a security risk
# (https://github.com/github/gitignore/blob/master/VisualStudio.gitignore#L14)
#*.snk

# Since there are multiple workflows, uncomment the next line to ignore bower_components
# (https://github.com/github/gitignore/blob/master/VisualStudio.gitignore#L108)
#bower_components/

# RIA/Silverlight projects
Generated_Code/

# Backup & report files from converting an old project file
# to a newer Visual Studio version. Backup files are not needed,
# because we have git ;-)
_UpgradeReport_Files/
Backup*/
UpgradeLog*.XML
UpgradeLog*.htm
CConvertReport.xml

# SQL Server files
*.mdf
*.ldf
*.ndf

# Business Intelligence projects
*.rdl.data
*.bim.layout
*.bim_*.settings
*.rptproj.rsuser
*- [Bb]ackup.rdl
*- [Bb]ackup ([0-9]).rdl
*- [Bb]ackup ([0-9][0-9]).rdl

# Microsoft Fakes
FakesAssemblies/

# GhostDoc plugin setting file
*.GhostDoc.xml

# Node.js Tools for Visual Studio
.ntvs_analysis.dat
node_modules/

# Visual Studio 6 build log
*.plg

# Visual Studio 6 workspace options file
*.opt

# Visual Studio 6 auto-generated workspace file (contains which files were open etc.)
*.vbw

# Visual Studio LightSwitch build output
**/*.HTMLClient/GeneratedArtifacts
**/*.DesktopClient/GeneratedArtifacts
**/*.DesktopClient/ModelManifest.xml
**/*.Server/GeneratedArtifacts
**/*.Server/ModelManifest.xml
_Pvt_Extensions

# Paket dependency manager
.paket/paket.exe
paket-files/

# FAKE - F# Make
.fake/

# CodeRush personal settings
.cr/personal

# Python Tools for Visual Studio (PTVS)
__pycache__/
*.pyc

# Cake - Uncomment if you are using it
# tools/**
# !tools/packages.config

# Tabs Studio
*.tss

# Telerik's JustMock configuration file
*.jmconfig

# BizTalk build output
*.btp.cs
*.btm.cs
*.odx.cs
*.xsd.cs

# OpenCover UI analysis results
OpenCover/

# Azure Stream Analytics local run output
ASALocalRun/

# MSBuild Binary and Structured Log
*.binlog

# NVidia Nsight GPU debugger configuration file
*.nvuser

# MFractors (Xamarin productivity tool) working folder
.mfractor/

# Local History for Visual Studio
.localhistory/

# BeatPulse healthcheck temp database
healthchecksdb

# Backup folder for Package Reference Convert tool in Visual Studio 2017
MigrationBackup/

# Ionide (cross platform F# VS Code tools) working folder
.ionide/

# Fody - auto-generated XML schema
FodyWeavers.xsd
'''
            },
            'javascript': {
                'package.json': '''{
  "name": "test-automation-framework",
  "version": "1.0.0",
  "description": "Test automation framework",
  "main": "index.js",
  "scripts": {
    "test": "jest",
    "test:watch": "jest --watch",
    "test:coverage": "jest --coverage"
  },
  "devDependencies": {
    "jest": "^29.0.0",
    "selenium-webdriver": "^4.5.0",
    "@testing-library/jest-dom": "^5.16.0"
  },
  "keywords": ["testing", "automation", "javascript"],
  "author": "",
  "license": "MIT"
}
''',
                '.gitignore': '''# Logs
logs
*.log
npm-debug.log*
yarn-debug.log*
yarn-error.log*
lerna-debug.log*

# Diagnostic reports (https://nodejs.org/api/report.html)
report.[0-9]*.[0-9]*.[0-9]*.[0-9]*.json

# Runtime data
pids
*.pid
*.seed
*.pid.lock

# Directory for instrumented libs generated by jscoverage/JSCover
lib-cov

# Coverage directory used by tools like istanbul
coverage
*.lcov

# nyc test coverage
.nyc_output

# Grunt intermediate storage (https://gruntjs.com/creating-plugins#storing-task-files)
.grunt

# Bower dependency directory (https://bower.io/)
bower_components

# node-waf configuration
.lock-wscript

# Compiled binary addons (https://nodejs.org/api/addons.html)
build/Release

# Dependency directories
node_modules/
jspm_packages/

# TypeScript v1 declaration files
typings/

# TypeScript cache
*.tsbuildinfo

# Optional npm cache directory
.npm

# Optional eslint cache
.eslintcache

# Microbundle cache
.rpt2_cache/
.rts2_cache_cjs/
.rts2_cache_es/
.rts2_cache_umd/

# Optional REPL history
.node_repl_history

# Output of 'npm pack'
*.tgz

# Yarn Integrity file
.yarn-integrity

# dotenv environment variables file
.env
.env.test

# parcel-bundler cache (https://parceljs.org/)
.cache
.parcel-cache

# Next.js build output
.next

# Nuxt.js build / generate output
.nuxt
dist

# Gatsby files
.cache/
# Comment in the public line in if your project uses Gatsby and *not* Next.js
# https://nextjs.org/blog/next-9-1#public-directory-support
# public

# vuepress build output
.vuepress/dist

# Serverless directories
.serverless/

# FuseBox cache
.fusebox/

# DynamoDB Local files
.dynamodb/

# TernJS port file
.tern-port
'''
            },
            'ruby': {
                'Gemfile': '''source 'https://rubygems.org'

gem 'rspec', '~> 3.11'
gem 'selenium-webdriver', '~> 4.5'
gem 'capybara', '~> 3.37'
gem 'ruby-jmeter', '~> 3.1'

group :development, :test do
  gem 'pry'
  gem 'rubocop'
end
''',
                '.gitignore': '''*.gem
*.rbc
/.config
/coverage/
/InstalledFiles
/pkg/
/spec/reports/
/spec/examples.txt
/test/tmp/
/test/version_tmp/
/tmp/

# Used by dotenv library to load environment variables.
# .env

# Ignore Byebug command history file.
.byebug_history

## Specific to RubyMotion:
.dat*
.repl_history
build/
*.bridgesupport
build-iPhoneOS/
build-iPhoneSimulator/

## Specific to RubyMotion (use of CocoaPods):
#
# We recommend against adding the Pods directory to your .gitignore. However
# you should judge for yourself, the pros and cons are mentioned at:
# https://guides.cocoapods.org/using/using-cocoapods.html#should-i-check-the-pods-directory-into-source-control
#
# vendor/Pods/

## Documentation cache and generated files:
/.yardoc/
/_yardoc/
/doc/
/rdoc/

## Environment normalization:
/.bundle/
/vendor/bundle
/lib/bundler/man/

# for a library or gem, you might want to ignore these files since the code is
# intended to run in multiple environments; otherwise, check them in:
# Gemfile.lock
# .ruby-version
# .ruby-gemset

# unless supporting rvm < 1.11.0 or doing something fancy, ignore this:
.rvmrc

# Used by RSpec
.rspec_status
'''
            },
            'go': {
                'go.mod': '''module test-automation-framework

go 1.19

require (
    github.com/stretchr/testify v1.8.0
    github.com/tebeka/selenium v0.9.9
)
''',
                '.gitignore': '''# Binaries for programs and plugins
*.exe
*.exe~
*.dll
*.so
*.dylib

# Test binary, built with `go test -c`
*.test

# Output of the go coverage tool, specifically when used with LiteIDE
*.out

# Dependency directories (remove the comment below to include it)
# vendor/

# Go workspace file
go.work
'''
            },
            'rust': {
                'Cargo.toml': '''[package]
name = "test-automation-framework"
version = "0.1.0"
edition = "2021"

[dependencies]
tokio = { version = "1.0", features = ["full"] }
serde = { version = "1.0", features = ["derive"] }
reqwest = { version = "0.11", features = ["json"] }

[dev-dependencies]
tokio-test = "0.4"
criterion = "0.4"
''',
                '.gitignore': '''/target
Cargo.lock
**/*.rs.bk
*.pdb
'''
            },
            'php': {
                'composer.json': '''{
    "name": "test-automation/framework",
    "description": "Test automation framework for PHP",
    "type": "project",
    "require-dev": {
        "phpunit/phpunit": "^9.5",
        "codeception/codeception": "^5.0",
        "behat/behat": "^3.10"
    },
    "autoload": {
        "psr-4": {
            "TestFramework\\\\": "src/"
        }
    },
    "autoload-dev": {
        "psr-4": {
            "TestFramework\\\\Tests\\\\": "tests/"
        }
    }
}
''',
                '.gitignore': '''vendor/
.phpunit.cache
.env
.DS_Store
Thumbs.db
*.log
'''
            },
            'kotlin': {
                'build.gradle.kts': '''plugins {
    kotlin("jvm") version "1.7.20"
    application
}

group = "com.example"
version = "1.0.0"

repositories {
    mavenCentral()
}

dependencies {
    testImplementation(kotlin("test"))
    testImplementation("org.junit.jupiter:junit-jupiter:5.8.2")
    testImplementation("org.seleniumhq.selenium:selenium-java:4.5.0")
    testImplementation("io.kotest:kotest-runner-junit5:5.5.0")
}

tasks.test {
    useJUnitPlatform()
}

kotlin {
    jvmToolchain(11)
}

application {
    mainClass.set("MainKt")
}
''',
                'settings.gradle.kts': '''rootProject.name = "test-automation-framework"
''',
                '.gitignore': '''.gradle
**/build/
!src/**/build/

# Ignore Gradle GUI config
gradle-app.setting

# Avoid ignoring Gradle wrapper jar file (.jar files are usually ignored)
!gradle-wrapper.jar

# Cache of project
.gradletasknamecache

# Eclipse Gradle plugin generated files
# Eclipse Core
.project
# JDT-specific (Eclipse Java Development Tools)
.classpath

# IDEA
.idea/
*.iml
*.ipr
*.iws

# macOS
.DS_Store

# Windows
Thumbs.db
ehthumbs.db
Desktop.ini
'''
            },
            'swift': {
                'Package.swift': '''// swift-tools-version: 5.7
import PackageDescription

let package = Package(
    name: "TestAutomationFramework",
    platforms: [
        .macOS(.v10_15),
        .iOS(.v13)
    ],
    products: [
        .library(
            name: "TestAutomationFramework",
            targets: ["TestAutomationFramework"]),
    ],
    dependencies: [
        .package(url: "https://github.com/Quick/Quick.git", from: "5.0.0"),
        .package(url: "https://github.com/Quick/Nimble.git", from: "10.0.0"),
    ],
    targets: [
        .target(
            name: "TestAutomationFramework",
            dependencies: []),
        .testTarget(
            name: "TestAutomationFrameworkTests",
            dependencies: ["TestAutomationFramework", "Quick", "Nimble"]),
    ]
)
''',
                '.gitignore': '''# Xcode
#
# gitignore contributors: remember to update Global/Xcode.gitignore, Objective-C.gitignore & Swift.gitignore

## User settings
xcuserdata/

## compatibility with Xcode 8 and earlier (ignoring not required starting Xcode 9)
*.xcscmblueprint
*.xccheckout

## compatibility with Xcode 3 and earlier (ignoring not required starting Xcode 4)
build/
DerivedData/
*.moved-aside
*.pbxuser
!default.pbxuser
*.mode1v3
!default.mode1v3
*.mode2v3
!default.mode2v3
*.perspectivev3
!default.perspectivev3

## Obj-C/Swift specific
*.hmap

## App packaging
*.ipa
*.dSYM.zip
*.dSYM

## Playgrounds
timeline.xctimeline
playground.xcworkspace

# Swift Package Manager
#
# Add this line if you want to avoid checking in source code from Swift Package Manager dependencies.
# Packages/
# Package.pins
# Package.resolved
# *.xcodeproj
#
# Xcode automatically generates this directory with a .xcworkspacedata file and xcuserdata
# hence it is not needed unless you have added a package configuration file to your project
# .swiftpm

.build/

# CocoaPods
#
# We recommend against adding the Pods directory to your .gitignore. However
# you should judge for yourself, the pros and cons are mentioned at:
# https://guides.cocoapods.org/using/using-cocoapods.html#should-i-check-the-pods-directory-into-source-control
#
# Pods/
#
# Add this line if you want to avoid checking in source code from the CocoaPods pods directory.
# Pods/**/*.swift

# Carthage
#
# Add this line if you want to avoid checking in source code from Carthage dependencies.
# Carthage/Checkouts

Carthage/Build/

# Accio dependency management
Dependencies/
.accio/

# fastlane
#
# It is recommended to not store the screenshots in the git repo.
# Instead, use fastlane to re-generate the screenshots whenever they are needed.
# For more information about the recommended setup visit:
# https://docs.fastlane.tools/best-practices/source-control/#source-control

fastlane/report.xml
fastlane/Preview.html
fastlane/screenshots/**/*.png
fastlane/test_output

# Code Injection
#
# After new code Injection tools there's a generated folder /iOSInjectionProject
# https://github.com/johnno1962/injectionforxcode

iOSInjectionProject/
'''
            }
        }
        
        return basic_files.get(language, {})

    def get_frameworks_for_language(self, language):
        """Get available frameworks for a specific language"""
        return self.language_frameworks.get(language, {
            'functional': {},
            'non_functional': {}
        })

    def _generate_language_specific_usage(self, language):
        """Generate language-specific usage instructions"""
        usage_instructions = {
            'python': '''## Running Tests

### PyTest Tests
```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_example.py

# Run with coverage
pytest --cov=src tests/
```

### Robot Framework Tests
```bash
# Run Robot Framework tests
robot tests/

# Run with specific tags
robot --include smoke tests/

# Generate reports
robot --outputdir results tests/
```

### Performance Tests
```bash
# Run Locust performance tests
locust -f tests/performance/locustfile.py --host=http://localhost:8000

# Run JMeter tests
jmeter -n -t tests/performance/test_plan.jmx -l results.jtl
```''',
            'java': '''## Running Tests

### Maven Commands
```bash
# Run all tests
mvn test

# Run specific test class
mvn test -Dtest=ExampleTest

# Run with specific profile
mvn test -P integration-tests

# Generate reports
mvn surefire-report:report
```

### Gradle Commands
```bash
# Run all tests
./gradlew test

# Run specific test
./gradlew test --tests ExampleTest

# Run integration tests
./gradlew integrationTest

# Generate reports
./gradlew test jacocoTestReport
```''',
            'dotnet': '''## Running Tests

### .NET CLI Commands
```bash
# Run all tests
dotnet test

# Run with verbose output
dotnet test --verbosity normal

# Run specific test
dotnet test --filter "TestMethod=ExampleTest"

# Run with coverage
dotnet test --collect:"XPlat Code Coverage"

# Generate reports
dotnet test --logger trx --results-directory TestResults/
```

### MSTest Specific
```bash
# Run MSTest with specific category
dotnet test --filter "TestCategory=Unit"

# Run performance tests
dotnet test --filter "TestCategory=Performance"
```

### NUnit Specific
```bash
# Run NUnit with specific category
dotnet test --filter "Category=Integration"

# Generate NUnit reports
dotnet test --logger "nunit;LogFilePath=TestResults/results.xml"
```''',
            'javascript': '''## Running Tests

### Jest Commands
```bash
# Run all tests
npm test

# Run in watch mode
npm run test:watch

# Run with coverage
npm run test:coverage

# Run specific test file
npm test -- ExampleTest.js
```

### Mocha Commands
```bash
# Run all tests
npm run mocha

# Run with specific reporter
npm run mocha -- --reporter spec

# Run specific test file
npm run mocha tests/example.test.js
```

### Cypress Commands
```bash
# Open Cypress GUI
npm run cypress:open

# Run headless tests
npm run cypress:run

# Run specific spec
npm run cypress:run -- --spec "cypress/integration/example.spec.js"
```''',
            'ruby': '''## Running Tests

### RSpec Commands
```bash
# Run all tests
bundle exec rspec

# Run with verbose output
bundle exec rspec --format documentation

# Run specific test file
bundle exec rspec spec/example_spec.rb

# Run with tags
bundle exec rspec --tag performance

# Generate reports
bundle exec rspec --format html --out rspec_results.html
```

### Cucumber Commands
```bash
# Run all features
bundle exec cucumber

# Run specific feature
bundle exec cucumber features/example.feature

# Run with specific tags
bundle exec cucumber --tags @smoke
```

### Performance Tests
```bash
# Run JMeter tests
ruby tests/performance/jmeter_test.rb

# Run Capybara performance tests
bundle exec rspec spec/performance/ --tag performance
```''',
            'go': '''## Running Tests

### Go Test Commands
```bash
# Run all tests
go test ./...

# Run with verbose output
go test -v ./...

# Run specific test
go test -run TestExample

# Run benchmarks
go test -bench=.

# Run with coverage
go test -cover ./...

# Generate coverage report
go test -coverprofile=coverage.out ./...
go tool cover -html=coverage.out
```

### Testify Commands
```bash
# Run tests with testify
go test -v ./tests/

# Run specific suite
go test -v -run TestExampleSuite
```''',
            'rust': '''## Running Tests

### Cargo Test Commands
```bash
# Run all tests
cargo test

# Run with verbose output
cargo test -- --nocapture

# Run specific test
cargo test test_example

# Run benchmarks
cargo bench

# Run with coverage (requires cargo-tarpaulin)
cargo tarpaulin --out Html
```

### Integration Tests
```bash
# Run integration tests
cargo test --test integration_test

# Run all tests including ignored
cargo test -- --ignored
```''',
            'php': '''## Running Tests

### PHPUnit Commands
```bash
# Run all tests
composer test

# Run with verbose output
./vendor/bin/phpunit --verbose

# Run specific test file
./vendor/bin/phpunit tests/ExampleTest.php

# Run with coverage
./vendor/bin/phpunit --coverage-html coverage/
```

### Codeception Commands
```bash
# Run all tests
./vendor/bin/codecept run

# Run specific suite
./vendor/bin/codecept run unit

# Run with debug output
./vendor/bin/codecept run --debug
```

### Behat Commands
```bash
# Run all features
./vendor/bin/behat

# Run specific feature
./vendor/bin/behat features/example.feature

# Run with specific profile
./vendor/bin/behat --profile=chrome
```''',
            'kotlin': '''## Running Tests

### Gradle Commands
```bash
# Run all tests
./gradlew test

# Run with verbose output
./gradlew test --info

# Run specific test class
./gradlew test --tests ExampleTest

# Run Kotest tests
./gradlew test --tests "*KotestExample*"

# Generate reports
./gradlew test jacocoTestReport
```

### Spek Framework
```bash
# Run Spek tests
./gradlew test --tests "*Spec"

# Run with specific engine
./gradlew test -Dkotest.engine=spek2
```

### Performance Tests
```bash
# Run benchmarks
./gradlew benchmark

# Run Gatling tests
./gradlew gatlingRun
```''',
            'swift': '''## Running Tests

### Swift Package Manager
```bash
# Run all tests
swift test

# Run with verbose output
swift test --verbose

# Run specific test
swift test --filter ExampleTests

# Generate code coverage
swift test --enable-code-coverage
```

### Xcode Commands
```bash
# Run tests from command line
xcodebuild test -scheme YourScheme -destination 'platform=iOS Simulator,name=iPhone 14'

# Run performance tests
xcodebuild test -scheme YourScheme -destination 'platform=iOS Simulator,name=iPhone 14' -only-testing:YourTargetTests/PerformanceTests
```

### Quick & Nimble
```bash
# Run Quick tests
swift test --filter "QuickSpec"

# Run with specific behavior
swift test --filter "describe"
```'''
        }
        
        return usage_instructions.get(language, '''## Running Tests

Follow the standard testing commands for your chosen language and frameworks.
Refer to the framework documentation for specific usage instructions.''')

    def _generate_requirements(self, language, frameworks):
        """Generate requirements/dependencies file content"""
        return "# Dependencies will be managed by the package manager\n# See the project configuration files for details"

    def _generate_helpers(self, language):
        """Generate helper utilities"""
        return "# Helper utilities can be added here\n# Common functions and utilities for test automation"

    def _generate_functional_test(self, framework, language):
        """Generate functional test sample"""
        return f"# Functional test sample for {framework}\n# Add your functional tests here"

    def _generate_conftest(self):
        """Generate conftest.py for pytest"""
        return "# pytest configuration\n# Add fixtures and test configuration here"

    def _generate_non_functional_test(self, framework, language):
        """Generate non-functional test sample"""
        return f"# Non-functional test sample for {framework}\n# Add your performance/load tests here"

    def _generate_base_page(self):
        """Generate base page object"""
        return "# Base page object class\n# Common page object functionality"

    def _generate_login_page(self):
        """Generate login page object"""
        return "# Login page object\n# Login page specific functionality"

    def _generate_github_workflow(self):
        """Generate GitHub Actions workflow"""
        return "# GitHub Actions CI/CD workflow\n# Automated testing pipeline"

    def _generate_jenkinsfile(self):
        """Generate Jenkinsfile"""
        return "# Jenkins pipeline configuration\n# CI/CD pipeline for Jenkins"

    def _generate_dockerfile(self):
        """Generate Dockerfile"""
        return "# Docker configuration\n# Container setup for the test environment"

    def _generate_docker_compose(self):
        """Generate docker-compose.yml"""
        return "# Docker Compose configuration\n# Multi-container test environment setup"
    
    def _add_reporting_files(self, project_files, language, reporting_framework):
        """Add reporting framework specific files and configurations"""
        if reporting_framework == 'allure':
            self._add_allure_configuration(project_files, language)
        elif reporting_framework == 'extent':
            self._add_extent_configuration(project_files, language)
    
    def _add_reporting_structure(self, project_files, language, reporting_framework):
        """Add reporting folder structure and sample reports"""
        if reporting_framework == 'allure':
            # Create Allure reports directory structure
            project_files['reports/allure-results/.gitkeep'] = ''
            project_files['reports/allure-report/.gitkeep'] = ''
            
            # Add Allure report generation script
            if language == 'python':
                project_files['generate_allure_report.py'] = '''#!/usr/bin/env python3
"""
Allure Report Generation Script
Generates beautiful HTML reports from test results
"""

import os
import subprocess
import sys
from pathlib import Path

def generate_allure_report():
    """Generate Allure HTML report from test results"""
    results_dir = Path('reports/allure-results')
    report_dir = Path('reports/allure-report')
    
    if not results_dir.exists():
        print("❌ No test results found. Run tests first with: pytest")
        return False
    
    # Check if allure command is available
    try:
        subprocess.run(['allure', '--version'], capture_output=True, check=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Allure command not found. Install with:")
        print("   npm install -g allure-commandline")
        print("   Or download from: https://docs.qameta.io/allure/#_installing_a_commandline")
        return False
    
    try:
        # Generate report
        print("🔄 Generating Allure report...")
        subprocess.run([
            'allure', 'generate', str(results_dir), 
            '--output', str(report_dir), 
            '--clean'
        ], check=True)
        
        print(f"✅ Report generated successfully at: {report_dir}")
        print(f"🌐 Open report with: allure serve {results_dir}")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to generate report: {e}")
        return False

if __name__ == "__main__":
    generate_allure_report()
'''
                
            elif language == 'java':
                project_files['generate-allure-report.sh'] = '''#!/bin/bash
# Allure Report Generation Script for Java/Maven projects

RESULTS_DIR="target/allure-results"
REPORT_DIR="reports/allure-report"

echo "🔄 Generating Allure report..."

# Check if test results exist
if [ ! -d "$RESULTS_DIR" ]; then
    echo "❌ No test results found. Run tests first with: mvn test"
    exit 1
fi

# Check if allure command is available
if ! command -v allure &> /dev/null; then
    echo "❌ Allure command not found. Install with:"
    echo "   npm install -g allure-commandline"
    echo "   Or download from: https://docs.qameta.io/allure/#_installing_a_commandline"
    exit 1
fi

# Generate report
allure generate "$RESULTS_DIR" --output "$REPORT_DIR" --clean

if [ $? -eq 0 ]; then
    echo "✅ Report generated successfully at: $REPORT_DIR"
    echo "🌐 Open report with: allure serve $RESULTS_DIR"
else
    echo "❌ Failed to generate report"
    exit 1
fi
'''
                
        elif reporting_framework == 'extent':
            # Create Extent reports directory structure
            project_files['reports/extent-reports/.gitkeep'] = ''
            project_files['reports/screenshots/.gitkeep'] = ''
            
            # Add Extent report utilities
            if language == 'python':
                project_files['utils/extent_manager.py'] = '''"""
Extent Reports Manager for Python
Provides utilities for generating beautiful HTML test reports
"""

import os
from datetime import datetime
from pathlib import Path


class ExtentManager:
    """Manage Extent Reports configuration and utilities"""
    
    def __init__(self):
        self.reports_dir = Path('reports/extent-reports')
        self.screenshots_dir = Path('reports/screenshots')
        self.ensure_directories()
    
    def ensure_directories(self):
        """Create necessary directories for reports"""
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)
    
    def get_report_path(self, test_name=None):
        """Get path for HTML report file"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        if test_name:
            filename = f"{test_name}_{timestamp}.html"
        else:
            filename = f"test_report_{timestamp}.html"
        return self.reports_dir / filename
    
    def get_screenshot_path(self, test_name, step_name=None):
        """Get path for screenshot file"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        if step_name:
            filename = f"{test_name}_{step_name}_{timestamp}.png"
        else:
            filename = f"{test_name}_{timestamp}.png"
        return self.screenshots_dir / filename
    
    def cleanup_old_reports(self, days=7):
        """Remove reports older than specified days"""
        import time
        current_time = time.time()
        cutoff_time = current_time - (days * 24 * 60 * 60)
        
        for report_file in self.reports_dir.glob('*.html'):
            if report_file.stat().st_mtime < cutoff_time:
                report_file.unlink()
                print(f"Removed old report: {report_file.name}")
        
        for screenshot in self.screenshots_dir.glob('*.png'):
            if screenshot.stat().st_mtime < cutoff_time:
                screenshot.unlink()
                print(f"Removed old screenshot: {screenshot.name}")


# Global instance
extent_manager = ExtentManager()
'''
                
            elif language == 'java':
                project_files['src/main/java/utils/ExtentManager.java'] = '''package utils;

import com.aventstack.extentreports.ExtentReports;
import com.aventstack.extentreports.ExtentTest;
import com.aventstack.extentreports.reporter.ExtentSparkReporter;
import com.aventstack.extentreports.reporter.configuration.Theme;

import java.io.File;
import java.text.SimpleDateFormat;
import java.util.Date;

/**
 * Extent Reports Manager for Java
 * Provides utilities for generating beautiful HTML test reports
 */
public class ExtentManager {
    private static ExtentReports extent;
    private static String reportPath;
    
    /**
     * Initialize Extent Reports
     */
    public static ExtentReports getInstance() {
        if (extent == null) {
            createInstance();
        }
        return extent;
    }
    
    /**
     * Create ExtentReports instance
     */
    private static void createInstance() {
        String timestamp = new SimpleDateFormat("yyyyMMdd_HHmmss").format(new Date());
        reportPath = "reports/extent-reports/TestReport_" + timestamp + ".html";
        
        // Ensure reports directory exists
        new File("reports/extent-reports").mkdirs();
        new File("reports/screenshots").mkdirs();
        
        ExtentSparkReporter sparkReporter = new ExtentSparkReporter(reportPath);
        sparkReporter.config().setTheme(Theme.DARK);
        sparkReporter.config().setReportName("Test Automation Report");
        sparkReporter.config().setDocumentTitle("Test Results");
        
        extent = new ExtentReports();
        extent.attachReporter(sparkReporter);
        extent.setSystemInfo("OS", System.getProperty("os.name"));
        extent.setSystemInfo("Java Version", System.getProperty("java.version"));
        extent.setSystemInfo("User", System.getProperty("user.name"));
    }
    
    /**
     * Get screenshot path for test
     */
    public static String getScreenshotPath(String testName) {
        String timestamp = new SimpleDateFormat("yyyyMMdd_HHmmss").format(new Date());
        return "reports/screenshots/" + testName + "_" + timestamp + ".png";
    }
    
    /**
     * Flush reports
     */
    public static void flush() {
        if (extent != null) {
            extent.flush();
            System.out.println("✅ Extent Report generated: " + reportPath);
        }
    }
}
'''
    
    def _add_allure_configuration(self, project_files, language):
        """Add Allure reporting configuration"""
        if language == 'python':
            # Add allure-pytest to requirements
            current_requirements = project_files.get('requirements.txt', '')
            if 'allure-pytest' not in current_requirements:
                project_files['requirements.txt'] = current_requirements + 'allure-pytest>=2.12.0\n'
            
            # Add pytest.ini with allure configuration
            project_files['pytest.ini'] = '''[tool:pytest]
addopts = --alluredir=reports/allure-results --clean-alluredir
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
markers =
    smoke: smoke tests
    regression: regression tests
    functional: functional tests
    performance: performance tests
'''
            
            # Add allure properties
            project_files['allure.properties'] = '''allure.results.directory=reports/allure-results
allure.link.issue.pattern=https://example.com/issue/{}
allure.link.tms.pattern=https://example.com/tms/{}
'''
        
        elif language == 'java':
            # Update pom.xml to include Allure
            current_pom = project_files.get('pom.xml', '')
            if 'allure' not in current_pom:
                allure_plugin = '''
        <plugin>
            <groupId>io.qameta.allure</groupId>
            <artifactId>allure-maven</artifactId>
            <version>2.12.0</version>
        </plugin>'''
                # Insert before closing </plugins> tag
                project_files['pom.xml'] = current_pom.replace('</plugins>', allure_plugin + '\n    </plugins>')
            
            # Add allure.properties
            project_files['src/test/resources/allure.properties'] = '''allure.results.directory=target/allure-results
allure.link.issue.pattern=https://example.com/issue/{}
allure.link.tms.pattern=https://example.com/tms/{}
'''
        
        elif language == 'dotnet':
            # Add Allure.NUnit package reference
            current_csproj = project_files.get('TestFramework.csproj', '')
            if 'Allure.NUnit' not in current_csproj:
                allure_package = '''    <PackageReference Include="Allure.NUnit" Version="2.9.5.1" />'''
                project_files['TestFramework.csproj'] = current_csproj.replace('  </ItemGroup>', allure_package + '\n  </ItemGroup>')
            
            # Add allure configuration
            project_files['allureConfig.json'] = '''{
  "allure": {
    "directory": "allure-results",
    "links": [
      "https://example.com/issue/{issue}",
      "https://example.com/tms/{tms}"
    ]
  }
}'''
    
    def _add_extent_configuration(self, project_files, language):
        """Add Extent Reports configuration"""
        if language == 'python':
            # Add pytest-html for extent-like reporting
            current_requirements = project_files.get('requirements.txt', '')
            if 'pytest-html' not in current_requirements:
                project_files['requirements.txt'] = current_requirements + 'pytest-html>=3.1.0\nextentreports>=1.0.0\n'
            
            # Add pytest configuration for HTML reports
            project_files['pytest.ini'] = '''[tool:pytest]
addopts = --html=reports/extent-report.html --self-contained-html
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
markers =
    smoke: smoke tests
    regression: regression tests
    functional: functional tests
    performance: performance tests
'''
        
        elif language == 'java':
            # Update pom.xml to include ExtentReports
            current_pom = project_files.get('pom.xml', '')
            if 'extentreports' not in current_pom:
                extent_dependency = '''        <dependency>
            <groupId>com.aventstack</groupId>
            <artifactId>extentreports</artifactId>
            <version>5.0.9</version>
        </dependency>'''
                # Insert before closing </dependencies> tag
                project_files['pom.xml'] = current_pom.replace('    </dependencies>', extent_dependency + '\n    </dependencies>')
            
            # Add ExtentReports configuration
            project_files['src/test/resources/extent-config.xml'] = '''<?xml version="1.0" encoding="UTF-8"?>
<extentreports>
    <configuration>
        <theme>dark</theme>
        <encoding>UTF-8</encoding>
        <protocol>https</protocol>
        <title>Test Automation Report</title>
        <reportName>Test Results</reportName>
        <timeStampFormat>MMM dd, yyyy HH:mm:ss</timeStampFormat>
    </configuration>
</extentreports>'''
        
        elif language == 'dotnet':
            # Add ExtentReports package reference
            current_csproj = project_files.get('TestFramework.csproj', '')
            if 'ExtentReports' not in current_csproj:
                extent_package = '''    <PackageReference Include="ExtentReports" Version="4.1.0" />'''
                project_files['TestFramework.csproj'] = current_csproj.replace('  </ItemGroup>', extent_package + '\n  </ItemGroup>')
            
            # Add extent configuration
            project_files['extent-config.xml'] = '''<?xml version="1.0" encoding="UTF-8"?>
<extentreports>
    <configuration>
        <theme>dark</theme>
        <encoding>UTF-8</encoding>
        <protocol>https</protocol>
        <title>Test Automation Report</title>
        <reportName>Test Results</reportName>
        <timeStampFormat>MMM dd, yyyy HH:mm:ss</timeStampFormat>
    </configuration>
</extentreports>'''
