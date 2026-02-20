# CI/CD Setup Guide

This guide explains how to set up and use the GitHub Actions CI/CD workflows for this project.

## Quick Start

The CI workflows are automatically triggered on:
- Push to `main` or `develop` branches
- Pull requests to `main` or `develop` branches

No additional setup is required! Just push your code and GitHub Actions will run the tests.

## Workflow Overview

### Main CI Workflow (`ci.yml`)

This workflow runs three jobs in parallel:

1. **Test Job** ✅
   - Runs all unit tests
   - Generates coverage reports
   - Uploads coverage artifacts

2. **Lint Job** 🔍
   - Code formatting check (black)
   - Import sorting check (isort)
   - Code quality check (flake8)
   - Type checking (mypy)

3. **Security Job** 🔒
   - Dependency vulnerability scanning (safety)
   - Code security analysis (bandit)

### Simple CI Workflow (`ci-simple.yml`)

A lightweight alternative that only runs tests. Use this if you want faster CI runs.

## Viewing CI Results

1. Go to your GitHub repository
2. Click on the "Actions" tab
3. Select a workflow run to see detailed logs
4. Download coverage reports from the artifacts section

## Local Testing

Before pushing, you can run the same checks locally:

### Run Tests
```bash
pytest -v
```

### Run Tests with Coverage
```bash
pytest --cov=app --cov-report=html
```

### Check Code Formatting
```bash
black --check app tests
```

### Format Code
```bash
black app tests
```

### Check Import Sorting
```bash
isort --check-only app tests
```

### Sort Imports
```bash
isort app tests
```

### Run Linting
```bash
flake8 app tests
```

## Fixing Common CI Issues

### Tests Failing

1. **Run tests locally first:**
   ```bash
   pytest -v
   ```

2. **Check for missing dependencies:**
   - Ensure all test dependencies are in `requirements.txt`
   - Run `pip install -r requirements.txt`

3. **Verify environment variables:**
   - Tests use SQLite, but config requires DB env vars
   - Check that all required env vars are set in the workflow

### Linting Failing

1. **Format your code:**
   ```bash
   black app tests
   isort app tests
   ```

2. **Fix flake8 warnings:**
   ```bash
   flake8 app tests
   ```
   Fix the reported issues manually.

### Coverage Too Low

1. **Check coverage locally:**
   ```bash
   pytest --cov=app --cov-report=term
   ```

2. **Add tests for uncovered code:**
   - Review the coverage report
   - Write tests for missing coverage

## Customizing CI

### Change Python Version

Edit `.github/workflows/ci.yml`:

```yaml
- name: Set up Python
  uses: actions/setup-python@v5
  with:
    python-version: '3.12'  # Change version here
```

### Test Multiple Python Versions

```yaml
strategy:
  matrix:
    python-version: ['3.10', '3.11', '3.12']
```

### Skip Jobs Conditionally

```yaml
- name: Run linting
  if: github.event_name == 'pull_request'
  run: ...
```

### Add Notifications

Add Slack/Discord/Email notifications:

```yaml
- name: Notify on failure
  if: failure()
  uses: 8398a7/action-slack@v3
  with:
    status: ${{ job.status }}
```

## Codecov Integration (Optional)

To enable Codecov coverage reporting:

1. Sign up at [codecov.io](https://codecov.io)
2. Add your repository
3. Get your Codecov token
4. Add it as a GitHub secret: `CODECOV_TOKEN`
5. The workflow will automatically upload coverage

## Security Scanning

The security job runs:
- **Safety**: Checks for known vulnerabilities in dependencies
- **Bandit**: Scans Python code for security issues

Review the reports in the Actions tab and fix any issues found.

## Best Practices

1. **Run tests locally before pushing:**
   ```bash
   pytest
   ```

2. **Fix linting issues before pushing:**
   ```bash
   black app tests
   isort app tests
   ```

3. **Keep coverage high:**
   - Aim for >80% coverage
   - Add tests for new features
   - Fix failing tests before merging

4. **Review CI results:**
   - Check CI status before merging PRs
   - Fix failing tests promptly
   - Address security warnings

## Troubleshooting

### CI Runs but Tests Don't Execute

- Check that test files are in the `tests/` directory
- Verify `pytest.ini` or `pyproject.toml` configuration
- Check workflow file syntax

### Coverage Not Generated

- Ensure `pytest-cov` is in `requirements.txt`
- Check that coverage files aren't in `.gitignore`
- Verify coverage configuration in `pyproject.toml`

### Environment Variable Errors

- Check that all required env vars are set in the workflow
- Verify variable names match your config
- Ensure no typos in variable values

## Need Help?

- Check GitHub Actions documentation: https://docs.github.com/en/actions
- Review workflow logs in the Actions tab
- Check pytest documentation: https://docs.pytest.org/
- Review this project's test documentation in `tests/README.md`
