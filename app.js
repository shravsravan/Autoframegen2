// Testing Framework Generator JavaScript

// Framework configurations by language
const languageFrameworks = {
    python: {
        functional: {
            pytest: 'PyTest',
            unittest: 'unittest',
            robotframework: 'Robot Framework',
            behave: 'Behave (BDD)',
            playwright_python: 'Playwright',
            playwright_mcp: 'Playwright with MCP (Model Context Protocol)'
        },
        non_functional: {
            locust: 'Locust (Load Testing)',
            jmeter: 'JMeter (Performance Testing)',
            selenium_performance: 'Selenium Performance Testing',
            security_templates: 'Security Test Templates'
        }
    },
    java: {
        functional: {
            junit: 'JUnit 5',
            testng: 'TestNG',
            spock: 'Spock Framework',
            cucumber_java: 'Cucumber (BDD)',
            playwright_java: 'Playwright',
            playwright_mcp_java: 'Playwright with MCP (Model Context Protocol)'
        },
        non_functional: {
            jmeter: 'Apache JMeter',
            gatling: 'Gatling',
            selenium_java: 'Selenium WebDriver'
        }
    },
    dotnet: {
        functional: {
            mstest: 'MSTest',
            nunit: 'NUnit',
            xunit: 'xUnit.net',
            specflow: 'SpecFlow (BDD)',
            playwright_dotnet: 'Playwright'
        },
        non_functional: {
            nunit_perf: 'NUnit Performance',
            selenium_dotnet: 'Selenium .NET'
        }
    },
    javascript: {
        functional: {
            jest: 'Jest',
            mocha: 'Mocha',
            jasmine: 'Jasmine',
            cypress: 'Cypress',
            playwright: 'Playwright',
            playwright_mcp: 'Playwright with MCP (Model Context Protocol)'
        },
        non_functional: {
            artillery: 'Artillery',
            k6: 'k6 Performance Testing'
        }
    },
    ruby: {
        functional: {
            rspec: 'RSpec',
            minitest: 'Minitest',
            cucumber_ruby: 'Cucumber (BDD)'
        },
        non_functional: {
            ruby_jmeter: 'Ruby JMeter',
            capybara_performance: 'Capybara Performance'
        }
    },
    go: {
        functional: {
            go_test: 'Go Testing Package',
            ginkgo: 'Ginkgo BDD',
            testify: 'Testify'
        },
        non_functional: {
            vegeta: 'Vegeta Load Testing'
        }
    },
    rust: {
        functional: {
            cargo_test: 'Cargo Test (Built-in)',
            rstest: 'RSTest',
            proptest: 'PropTest (Property Testing)',
            cucumber_rust: 'Cucumber Rust (BDD)'
        },
        non_functional: {
            criterion: 'Criterion (Benchmarking)',
            tokio_test: 'Tokio Test (Async Testing)'
        }
    },
    php: {
        functional: {
            phpunit: 'PHPUnit',
            codeception: 'Codeception',
            behat: 'Behat (BDD)',
            pest: 'Pest PHP'
        },
        non_functional: {
            jmeter_php: 'Apache JMeter',
            blackfire: 'Blackfire Performance Testing'
        }
    },
    kotlin: {
        functional: {
            junit_kotlin: 'JUnit 5 (Kotlin)',
            kotest: 'Kotest',
            spek: 'Spek Framework',
            mockk: 'MockK Testing'
        },
        non_functional: {
            gatling_kotlin: 'Gatling (Kotlin)',
            kotlinx_benchmark: 'Kotlinx Benchmark'
        }
    },
    swift: {
        functional: {
            xctest: 'XCTest (Built-in)',
            quick_nimble: 'Quick & Nimble',
            swiftcheck: 'SwiftCheck (Property Testing)'
        },
        non_functional: {
            xctest_performance: 'XCTest Performance Testing',
            swift_benchmark: 'Swift Benchmark'
        }
    }
};




// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
});

function initializeEventListeners() {
    // Language selection change
    document.getElementById('language').addEventListener('change', function() {
        const selectedLanguage = this.value;
        if (selectedLanguage) {
            updateFrameworkOptions(selectedLanguage);
            showSections();
        } else {
            hideSections();
        }
    });

    // Form submission
    document.getElementById('frameworkForm').addEventListener('submit', function(e) {
        e.preventDefault();
        generateProject();
    });

    // Download button
    document.getElementById('downloadBtn').addEventListener('click', function() {
        downloadProject();
    });


}

function updateFrameworkOptions(language) {
    const frameworks = languageFrameworks[language];
    if (!frameworks) return;

    // Update functional frameworks
    const functionalDiv = document.getElementById('functionalFrameworks');
    functionalDiv.innerHTML = '';
    
    for (const [key, value] of Object.entries(frameworks.functional)) {
        const checkboxDiv = document.createElement('div');
        checkboxDiv.className = 'form-check framework-option';
        checkboxDiv.innerHTML = `
            <input class="form-check-input" type="checkbox" id="func_${key}" name="functional_frameworks" value="${key}">
            <label class="form-check-label" for="func_${key}">
                ${value}
            </label>
        `;
        functionalDiv.appendChild(checkboxDiv);
    }

    // Update non-functional frameworks
    const nonFunctionalDiv = document.getElementById('nonFunctionalFrameworks');
    nonFunctionalDiv.innerHTML = '';
    
    for (const [key, value] of Object.entries(frameworks.non_functional)) {
        const checkboxDiv = document.createElement('div');
        checkboxDiv.className = 'form-check framework-option';
        checkboxDiv.innerHTML = `
            <input class="form-check-input" type="checkbox" id="nonfunc_${key}" name="non_functional_frameworks" value="${key}">
            <label class="form-check-label" for="nonfunc_${key}">
                ${value}
            </label>
        `;
        nonFunctionalDiv.appendChild(checkboxDiv);
    }
}

function showSections() {
    document.getElementById('functionalSection').style.display = 'block';
    document.getElementById('nonFunctionalSection').style.display = 'block';
    document.getElementById('optionsSection').style.display = 'block';
}

function hideSections() {
    document.getElementById('functionalSection').style.display = 'none';
    document.getElementById('nonFunctionalSection').style.display = 'none';
    document.getElementById('optionsSection').style.display = 'none';
    hidePreview();
}

function generateProject() {
    const formData = collectFormData();
    
    if (!validateFormData(formData)) {
        return;
    }

    showLoading();
    
    fetch('/generate_preview', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(formData)
    })
    .then(response => response.json())
    .then(data => {
        console.log('Received data:', data); // Debug log
        hideLoading();
        if (data.success) {
            displayPreview(data);
        } else {
            showError(data.error || 'Failed to generate project');
        }
    })
    .catch(error => {
        console.error('Fetch error:', error); // Debug log
        hideLoading();
        showError('Network error: ' + error.message);
    });
}

function collectFormData() {
    const language = document.getElementById('language').value;
    const functionalFrameworks = Array.from(document.querySelectorAll('input[name="functional_frameworks"]:checked'))
        .map(cb => cb.value);
    const nonFunctionalFrameworks = Array.from(document.querySelectorAll('input[name="non_functional_frameworks"]:checked'))
        .map(cb => cb.value);
    
    return {
        language: language,
        functional_frameworks: functionalFrameworks,
        non_functional_frameworks: nonFunctionalFrameworks,
        include_readme: document.getElementById('includeReadme').checked,
        include_gitignore: document.getElementById('includeGitignore').checked,
        include_ci: document.getElementById('includeCi').checked,
        reporting_framework: document.getElementById('reportingFramework').value
    };
}

function validateFormData(data) {
    if (!data.language) {
        showError('Please select a programming language');
        return false;
    }
    
    if (data.functional_frameworks.length === 0 && data.non_functional_frameworks.length === 0) {
        showError('Please select at least one testing framework');
        return false;
    }
    
    return true;
}

function displayPreview(data) {
    displayProjectStructure(data.structure);
    displayProjectSummary(data.summary);
    showPreview();
}

function displayProjectStructure(structure) {
    const structureDiv = document.getElementById('projectStructure');
    structureDiv.innerHTML = '';
    
    function createTreeNode(item, level = 0, parentPath = '') {
        const div = document.createElement('div');
        div.className = `tree-level-${level}`;
        
        // Build full file path
        const currentPath = parentPath ? `${parentPath}/${item.name}` : item.name;
        
        if (item.type === 'folder') {
            div.innerHTML = `<span class="folder">${item.name}</span>`;
            if (item.children && item.children.length > 0) {
                item.children.forEach(child => {
                    div.appendChild(createTreeNode(child, level + 1, currentPath));
                });
            }
        } else {
            div.innerHTML = `<span class="file" onclick="openFileEditor('${currentPath}')">${item.name}</span>`;
        }
        
        return div;
    }
    
    // Handle both array and object structure formats
    if (structure) {
        if (Array.isArray(structure)) {
            structure.forEach(item => {
                structureDiv.appendChild(createTreeNode(item));
            });
        } else if (structure.type === 'folder') {
            // Single root folder structure
            structureDiv.appendChild(createTreeNode(structure));
        } else {
            console.error('Unknown structure format:', structure);
            structureDiv.innerHTML = '<p class="text-danger">Error displaying project structure</p>';
        }
    } else {
        structureDiv.innerHTML = '<p class="text-muted">No structure data available</p>';
    }
}

function displayProjectSummary(summary) {
    const summaryDiv = document.getElementById('projectSummary');
    summaryDiv.innerHTML = '';
    
    if (summary) {
        for (const [key, value] of Object.entries(summary)) {
            const itemDiv = document.createElement('div');
            itemDiv.className = 'summary-item';
            
            // Format the label for better readability
            const formattedLabel = key.replace(/_/g, ' ')
                .split(' ')
                .map(word => word.charAt(0).toUpperCase() + word.slice(1).toLowerCase())
                .join(' ');
            
            itemDiv.innerHTML = `
                <div class="summary-label">${formattedLabel}</div>
                <div>${Array.isArray(value) ? value.join(', ') : value}</div>
            `;
            summaryDiv.appendChild(itemDiv);
        }
    }
}



function downloadProject() {
    window.location.href = '/download_project';
}

function showLoading() {
    document.getElementById('loadingSection').style.display = 'block';
    document.getElementById('previewSection').style.display = 'none';
    document.getElementById('errorSection').style.display = 'none';
}

function hideLoading() {
    document.getElementById('loadingSection').style.display = 'none';
}

function showPreview() {
    document.getElementById('previewSection').style.display = 'block';
    document.getElementById('errorSection').style.display = 'none';
}

function hidePreview() {
    document.getElementById('previewSection').style.display = 'none';
}

function showError(message) {
    document.getElementById('errorMessage').textContent = message;
    document.getElementById('errorSection').style.display = 'block';
    document.getElementById('previewSection').style.display = 'none';
}

function showSuccess(message) {
    // Create a temporary success alert
    const alert = document.createElement('div');
    alert.className = 'alert alert-success alert-dismissible';
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.querySelector('.col-md-8').insertBefore(alert, document.querySelector('.col-md-8').firstChild);
    
    // Auto-dismiss after 3 seconds
    setTimeout(() => {
        if (alert.parentNode) {
            alert.remove();
        }
    }, 3000);
}