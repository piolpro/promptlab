# promptlab

Versioned prompt regression testing and snapshot comparison for local OpenAI-compatible model servers.

![CI](https://github.com/piolpro/promptlab/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

`promptlab` treats prompts as testable artifacts. It renders versioned prompt cases, runs them against local OpenAI-compatible servers and compares responses with exact, regex or snapshot expectations.

## Features

- Prompt templates with `{{variable}}` substitution
- JSONL prompt cases and deterministic generation settings
- Exact, contains, regex and snapshot comparison
- Unified diffs for changed model output
- CI-friendly regression exit codes

## Install

```bash
pip install .
```

For development, clone the repository and run it directly:

```bash
python -m pip install -e .
```

## Quick start

```bash
promptlab run cases.jsonl --base-url http://127.0.0.1:8080/v1 --model local --output results.json
promptlab diff baseline.json results.json
```

## Test

```bash
python -m unittest discover -s tests -v
```

The core library uses only the Python standard library unless explicitly documented otherwise.

## License

MIT. See [LICENSE](LICENSE).
