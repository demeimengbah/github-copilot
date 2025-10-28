# FastAPI Tests

This directory contains comprehensive tests for the Mergington High School FastAPI application.

## Test Structure

```
tests/
├── __init__.py              # Makes tests a Python package
├── conftest.py              # Pytest configuration and fixtures
├── test_app.py              # Main application endpoint tests
├── test_edge_cases.py       # Edge cases and error handling tests
└── test_performance.py      # Performance and scalability tests
```

## Test Categories

### 1. Main Application Tests (`test_app.py`)
- **Root Endpoint**: Tests redirection to static files
- **Activities Endpoint**: Tests activity data retrieval and structure
- **Signup Endpoint**: Tests user registration functionality
- **Unregister Endpoint**: Tests user unregistration functionality
- **Integration Scenarios**: Tests complete workflows

### 2. Edge Cases (`test_edge_cases.py`)
- **Edge Cases**: Boundary conditions and unusual inputs
- **Concurrency Scenarios**: Multiple operations and race conditions
- **Data Consistency**: Data integrity across operations

### 3. Performance Tests (`test_performance.py`)
- **Performance**: Response time and throughput tests
- **Scalability**: Large data sets and capacity testing
- **Memory Usage**: Memory leak detection and data structure integrity

## Running Tests

### Quick Start
```bash
# Run all tests with coverage
python -m pytest tests/ -v

# Run all tests with coverage report
python -m coverage run -m pytest tests/ -v && python -m coverage report -m
```

### Using the Test Runner Script
```bash
# Make executable (first time only)
chmod +x run_tests.sh

# Run all tests with coverage (default)
./run_tests.sh

# Run fast tests only (exclude slow tests)
./run_tests.sh fast

# Run with HTML coverage report
./run_tests.sh html-coverage

# Run specific test categories
./run_tests.sh performance
./run_tests.sh edge-cases
./run_tests.sh app

# See all options
./run_tests.sh help
```

### Manual Commands
```bash
# Run specific test files
python -m pytest tests/test_app.py -v
python -m pytest tests/test_edge_cases.py -v
python -m pytest tests/test_performance.py -v

# Run tests excluding slow tests
python -m pytest tests/ -v -m "not slow"

# Run with coverage and generate HTML report
python -m coverage run -m pytest tests/ -v
python -m coverage html
```

## Test Fixtures

The tests use several fixtures defined in `conftest.py`:

- **`client`**: FastAPI test client for making HTTP requests
- **`reset_activities`**: Resets the activities database to initial state before each test

## Test Coverage

The test suite aims for 100% code coverage of the FastAPI application. Current coverage includes:

- ✅ All API endpoints (`/`, `/activities`, `/activities/{name}/signup`, `/activities/{name}/unregister`)
- ✅ All success and error scenarios
- ✅ URL encoding and special character handling
- ✅ Data validation and consistency
- ✅ Edge cases and boundary conditions

## Test Markers

Tests can be marked with the following markers:

- `@pytest.mark.slow`: Marks tests that take longer to run

Use markers to selectively run tests:
```bash
# Run only fast tests
python -m pytest -m "not slow"

# Run only slow tests
python -m pytest -m "slow"
```

## Dependencies

The tests require the following packages (installed via `requirements.txt`):

- `pytest`: Testing framework
- `pytest-asyncio`: Async testing support
- `httpx`: HTTP client for FastAPI testing
- `coverage`: Code coverage measurement

## Test Data

Tests use the same initial activity data as the application, but each test runs in isolation with a clean state thanks to the `reset_activities` fixture.

## Continuous Integration

These tests are designed to be run in CI/CD pipelines. The test runner script provides standardized commands for different CI scenarios:

```bash
# For CI: Run fast tests only
./run_tests.sh fast

# For nightly builds: Run all tests with coverage
./run_tests.sh coverage
```

## Adding New Tests

When adding new functionality to the FastAPI application:

1. Add corresponding tests to the appropriate test file
2. Ensure tests cover both success and error scenarios
3. Update this README if new test categories are added
4. Run the full test suite to ensure no regressions

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure you're running tests from the project root directory
2. **Database State**: Tests should use the `reset_activities` fixture to ensure clean state
3. **Performance Test Failures**: Performance tests may fail on slower systems; adjust timeouts if needed

### Running Individual Tests

```bash
# Run a specific test class
python -m pytest tests/test_app.py::TestSignupEndpoint -v

# Run a specific test method
python -m pytest tests/test_app.py::TestSignupEndpoint::test_signup_for_valid_activity -v
```