# GitHub Actions CI/CD Workflows

This directory contains GitHub Actions workflows for continuous integration and deployment.

## Available Workflows

### 1. `ci.yml` (Main CI Workflow)

Comprehensive CI pipeline that runs:
- **Test Job**: Runs all unit tests with coverage reporting
- **Lint Job**: Code quality checks (flake8, black, isort, mypy)
- **Security Job**: Security scanning (safety, bandit)

**Triggers:**
- Push to `main` or `develop` branches
- Pull requests to `main` or `develop` branches

**Features:**
- Test coverage reports (XML, HTML, terminal)
- Code coverage upload to Codecov (optional)
- Code formatting checks
- Import sorting validation
- Type checking
- Security vulnerability scanning

### 2. `ci-simple.yml` (Simplified CI Workflow)

Lightweight CI pipeline focused only on running tests.

**Use this if:**
- You want faster CI runs
- You don't need linting/security checks in CI
- You run linting locally before pushing

## Environment Variables

The workflows use the following environment variables for testing:

- `APP_NAME`: Application name
- `ENV`: Environment (set to "test")
- `DEBUG`: Debug mode (set to "true")
- `SECRET_KEY`: Secret key for JWT tokens
- `ALGORITHM`: JWT algorithm (HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES`: Token expiration time
- `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`: Database configuration

**Note:** Tests use SQLite in-memory database, so these DB variables are not actually used but are required by the config.

## Coverage Reports

Coverage reports are generated in multiple formats:
- **XML**: For CI/CD integration (e.g., Codecov)
- **HTML**: Human-readable report (uploaded as artifact)
- **Terminal**: Displayed in CI logs

## Artifacts

The CI workflow uploads:
- `coverage-report`: HTML coverage report (retained for 30 days)

## Customization

### Adding More Python Versions

Edit the workflow file to test against multiple Python versions:

```yaml
strategy:
  matrix:
    python-version: ['3.10', '3.11', '3.12']
```

### Adding Database Tests

If you want to test against MySQL/PostgreSQL in CI, add a service:

```yaml
services:
  mysql:
    image: mysql:8.0
    env:
      MYSQL_ROOT_PASSWORD: testpassword
      MYSQL_DATABASE: test_db
```

### Skipping Jobs

You can skip specific jobs by adding conditions:

```yaml
- name: Run linting
  if: github.event_name == 'pull_request'
  run: ...
```

## Troubleshooting

### Tests Failing in CI but Passing Locally

1. Check Python version matches local environment
2. Verify all dependencies are in `requirements.txt`
3. Check environment variables are set correctly
4. Review test logs for specific error messages

### Coverage Not Uploading

1. Ensure `pytest-cov` is in `requirements.txt`
2. Check Codecov token is set (if using Codecov)
3. Verify coverage.xml is generated

### Linting Failing

1. Run `black .` locally to format code
2. Run `isort .` to sort imports
3. Fix flake8 warnings manually
