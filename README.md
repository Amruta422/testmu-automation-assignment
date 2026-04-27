# TestMu Automation Assignment

Python Selenium tests for Amazon.com device shopping flows.

## Scenarios covered

- Test Case 1: Search Amazon for an iPhone, add the first priced result to the cart, and print the device price.
- Test Case 2: Search Amazon for a Galaxy device, add the first priced result to the cart, and print the device price.
- Parallel execution: both tests can run at the same time with `pytest-xdist`.
- Bonus: tests can run on LambdaTest Cloud by setting environment variables.

## Prerequisites

- Python 3.10+
- Google Chrome installed for local execution

Selenium Manager is included with Selenium 4 and downloads/uses the matching ChromeDriver automatically.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS/Linux, activate the virtual environment with:

```bash
source .venv/bin/activate
```

## Run locally in parallel

```bash
pytest -n 2 -s
```

The `-n 2` option runs the iPhone and Galaxy tests in parallel. The `-s` option allows the product names and prices to print to the console.

Optional headless mode:

```bash
$env:HEADLESS="true"
pytest -n 2 -s
```

On macOS/Linux:

```bash
HEADLESS=true pytest -n 2 -s
```

## Run on LambdaTest Cloud

Create a LambdaTest account, then set these environment variables:

```bash
$env:LT_USERNAME="your_lambdatest_username"
$env:LT_ACCESS_KEY="your_lambdatest_access_key"
$env:USE_LAMBDATEST="true"
pytest -n 2 -s
```

Optional LambdaTest settings:

```bash
$env:LT_PLATFORM="Windows 11"
$env:LT_BROWSER_VERSION="latest"
$env:LT_BUILD="Amazon parallel Selenium tests"
```

On macOS/Linux:

```bash
export LT_USERNAME="your_lambdatest_username"
export LT_ACCESS_KEY="your_lambdatest_access_key"
export USE_LAMBDATEST="true"
pytest -n 2 -s
```

## Notes

These are live tests against Amazon.com. Amazon may occasionally show a CAPTCHA, location prompt, unavailable item, or other anti-bot page. The tests fail fast with a clear message if a CAPTCHA is shown.
