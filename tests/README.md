# Test Directory Structure

This directory contains all test suites for the Neatify application.

## Structure

```
tests/
├── unit/                   # Unit tests
│   ├── test_scan_engine.py
│   ├── test_similarity.py
│   └── test_cluster_manager.py
├── integration/            # Integration tests
│   ├── test_cli.py
│   └── test_api.py
├── fixtures/               # Test data and fixtures
│   └── sample_directories/
├── conftest.py            # Pytest configuration
└── README.md
```

## Running Tests

```bash
# Install test dependencies
pip install pytest pytest-cov

# Run all tests
pytest

# Run with coverage
pytest --cov=backend --cov=shared

# Run specific test file
pytest tests/unit/test_scan_engine.py

# Run with verbose output
pytest -v
```

## Test Categories

### Unit Tests
- Individual component testing
- Mock external dependencies
- Fast execution

### Integration Tests
- End-to-end workflow testing
- Real file system operations
- API endpoint testing

### Performance Tests
- Large directory scanning
- Memory usage monitoring
- Response time validation

## Test Data

The `fixtures/` directory contains sample directory structures for testing:
- Small directory (< 100 files)
- Medium directory (1K-10K files)  
- Large directory (> 10K files)
- Edge cases (special characters, deep nesting)

## Writing Tests

Example test structure:

```python
import pytest
from backend.core.scan_engine import FolderScanner

def test_scan_simple_directory():
    # Arrange
    scanner = FolderScanner(config)
    
    # Act
    result = scanner.scan_directory("test_path")
    
    # Assert
    assert result.total_items > 0
```

Tests will be implemented in Phase 4 of the project.