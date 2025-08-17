"""
Framework-specific template generators for different programming languages and testing frameworks
"""
class PythonTemplate:
    @staticmethod
    def get_pytest_template():
        return {
            "src/tests/test_sample.py": """import pytest

def test_example():
    assert 1 + 1 == 2
"""
        }

class JavaTemplate:
    """Java testing framework templates"""
    
    @staticmethod
    def get_junit_template():
        return {
            'pom.xml': '''<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 
         http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    
    <groupId>com.example</groupId>
    <artifactId>test-automation</artifactId>
    <version>1.0.0</version>
    <packaging>jar</packaging>
    
    <properties>
        <maven.compiler.source>11</maven.compiler.source>
        <maven.compiler.target>11</maven.compiler.target>
        <junit.version>5.8.2</junit.version>
    </properties>
    
    <dependencies>
        <dependency>
            <groupId>org.junit.jupiter</groupId>
            <artifactId>junit-jupiter</artifactId>
            <version>${junit.version}</version>
            <scope>test</scope>
        </dependency>
    </dependencies>
</project>''',
            'src/test/java/ExampleTest.java': '''import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

public class ExampleTest {
    
    @Test
    public void testExample() {
        assertTrue(true);
    }
}'''
        }
# framework_templates.py

class DotNetTemplate:
    """C# .NET testing framework templates"""

    @staticmethod
    def get_nunit_template():
        return {
            "Tests/SampleTest.cs": """using NUnit.Framework;

namespace Framework.Tests {
    public class SampleTest {
        [Test]
        public void ExampleTest() {
            Assert.AreEqual(2, 1 + 1);
        }
    }
}
"""
        }

    @staticmethod
    def get_mstest_template():
        return {
            'TestProject.csproj': '''<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>net6.0</TargetFramework>
    <IsPackable>false</IsPackable>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.NET.Test.Sdk" Version="17.1.0" />
    <PackageReference Include="MSTest.TestAdapter" Version="2.2.8" />
    <PackageReference Include="MSTest.TestFramework" Version="2.2.8" />
  </ItemGroup>
</Project>''',
            'ExampleTest.cs': '''using Microsoft.VisualStudio.TestTools.UnitTesting;

[TestClass]
public class ExampleTest
{
    [TestMethod]
    public void TestExample()
    {
        Assert.IsTrue(true);
    }
}'''
        }


class JavaScriptTemplate:
    """JavaScript/Node.js testing framework templates"""
    
    @staticmethod
    def get_jest_template():
        return {
            'package.json': '''{
  "name": "test-automation",
  "version": "1.0.0",
  "description": "Test automation project",
  "scripts": {
    "test": "jest"
  },
  "devDependencies": {
    "jest": "^28.1.0"
  }
}''',
            'example.test.js': '''describe('Example Test Suite', () => {
  test('should pass', () => {
    expect(true).toBe(true);
  });
});'''
        }

class RubyTemplate:
    """Ruby testing framework templates"""
    
    @staticmethod
    def get_rspec_template():
        return {
            'Gemfile': '''source 'https://rubygems.org'

gem 'rspec', '~> 3.11.0'
gem 'selenium-webdriver', '~> 4.0'
''',
            'spec/example_spec.rb': '''require 'spec_helper'

describe 'Example Test' do
  it 'should pass' do
    expect(true).to be true
  end
end''',
            'spec/spec_helper.rb': '''RSpec.configure do |config|
  config.expect_with :rspec do |expectations|
    expectations.include_chain_clauses_in_custom_matcher_descriptions = true
  end
end'''
        }

class GoTemplate:
    """Go testing framework templates"""
    
    @staticmethod
    def get_testing_template():
        return {
            'go.mod': '''module test-automation

go 1.19
''',
            'example_test.go': '''package main

import "testing"

func TestExample(t *testing.T) {
    if true != true {
        t.Error("Expected true, got false")
    }
}'''
        }

class PytestTemplate:
    """Python pytest framework templates"""
    
    @staticmethod
    def get_template():
        return {
            'requirements.txt': '''pytest>=7.1.0
selenium>=4.0.0
requests>=2.28.0
''',
            'test_example.py': '''import pytest

def test_example():
    """Example test case"""
    assert True == True

def test_another_example():
    """Another example test case"""
    assert 1 + 1 == 2
''',
            'conftest.py': '''import pytest

@pytest.fixture
def sample_data():
    """Sample test fixture"""
    return {"key": "value"}
'''
        }

class UnittestTemplate:
    """Python unittest framework templates"""
    
    @staticmethod
    def get_template():
        return {
            'requirements.txt': '''selenium>=4.0.0
requests>=2.28.0
''',
            'test_example.py': '''import unittest

class TestExample(unittest.TestCase):
    
    def test_example(self):
        """Example test case"""
        self.assertTrue(True)
    
    def test_another_example(self):
        """Another example test case"""
        self.assertEqual(1 + 1, 2)

if __name__ == '__main__':
    unittest.main()
'''
        }

class PhpTemplate:
    """PHP PHPUnit testing framework templates"""

    @staticmethod
    def get_phpunit_template():
        return {
            'composer.json': '''{
    "require-dev": {
        "phpunit/phpunit": "^9.5"
    }
}''',
            'tests/ExampleTest.php': '''<?php
use PHPUnit\\Framework\\TestCase;

class ExampleTest extends TestCase {
    public function testExample() {
        $this->assertTrue(true);
    }
}
?>'''
        }

class KotlinTemplate:
    """Kotlin testing framework templates"""

    @staticmethod
    def get_junit_template():
        return {
            'build.gradle.kts': '''plugins {
    kotlin("jvm") version "1.7.10"
}

repositories {
    mavenCentral()
}

dependencies {
    testImplementation(kotlin("test"))
    testImplementation("org.junit.jupiter:junit-jupiter:5.8.2")
}

tasks.test {
    useJUnitPlatform()
}''',
            'src/test/kotlin/ExampleTest.kt': '''import org.junit.jupiter.api.Test
import kotlin.test.assertTrue

class ExampleTest {
    @Test
    fun testExample() {
        assertTrue(true)
    }
}'''
        }

class SwiftTemplate:
    """Swift XCTest framework templates"""

    @staticmethod
    def get_xctest_template():
        return {
            'Package.swift': '''// swift-tools-version:5.5
import PackageDescription

let package = Package(
    name: "TestAutomation",
    dependencies: [],
    targets: [
        .testTarget(
            name: "TestAutomationTests",
            dependencies: []),
    ]
)''',
            'Tests/TestAutomationTests/ExampleTest.swift': '''import XCTest

final class ExampleTest: XCTestCase {
    func testExample() throws {
        XCTAssertTrue(true)
    }
}'''
        }

class RustTemplate:
    """Rust testing framework templates"""

    @staticmethod
    def get_cargo_template():
        return {
            'Cargo.toml': '''[package]
name = "test_automation"
version = "0.1.0"
edition = "2021"

[dev-dependencies]''',
            'src/lib.rs': '''#[cfg(test)]
mod tests {
    #[test]
    fn test_example() {
        assert!(true);
    }
}'''
        }


# Template instances for easy import
java_template = JavaTemplate()
dotnet_template = DotNetTemplate()
javascript_template = JavaScriptTemplate()
ruby_template = RubyTemplate()
go_template = GoTemplate()
pytest_template = PytestTemplate()
unittest_template = UnittestTemplate()