#!/bin/bash

# FastAPI Test Runner
# This script runs the test suite with various options

echo "FastAPI Test Suite Runner"
echo "========================="

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "pytest not found. Installing dependencies..."
    pip install -r requirements.txt
fi

# Function to run tests
run_tests() {
    echo "Running: $1"
    echo "Command: $2"
    echo "---"
    eval $2
    echo ""
}

# Default: Run all tests
if [ $# -eq 0 ]; then
    run_tests "All tests with coverage" "python -m coverage run -m pytest tests/ -v && python -m coverage report -m"
    exit 0
fi

# Parse arguments
case $1 in
    "fast")
        run_tests "Fast tests only (excluding slow tests)" "python -m pytest tests/ -v -m 'not slow'"
        ;;
    "coverage")
        run_tests "All tests with coverage report" "python -m coverage run -m pytest tests/ -v && python -m coverage report -m"
        ;;
    "html-coverage")
        run_tests "All tests with HTML coverage report" "python -m coverage run -m pytest tests/ -v && python -m coverage html && echo 'HTML coverage report generated in htmlcov/'"
        ;;
    "performance")
        run_tests "Performance tests only" "python -m pytest tests/test_performance.py -v"
        ;;
    "edge-cases")
        run_tests "Edge case tests only" "python -m pytest tests/test_edge_cases.py -v"
        ;;
    "app")
        run_tests "Main application tests only" "python -m pytest tests/test_app.py -v"
        ;;
    "help")
        echo "Usage: $0 [option]"
        echo ""
        echo "Options:"
        echo "  fast           Run tests excluding slow tests"
        echo "  coverage       Run all tests with coverage report"
        echo "  html-coverage  Run tests with HTML coverage report"
        echo "  performance    Run performance tests only"
        echo "  edge-cases     Run edge case tests only"
        echo "  app            Run main application tests only"
        echo "  help           Show this help message"
        echo ""
        echo "No arguments: Run all tests with coverage report"
        ;;
    *)
        echo "Unknown option: $1"
        echo "Use '$0 help' for available options"
        exit 1
        ;;
esac