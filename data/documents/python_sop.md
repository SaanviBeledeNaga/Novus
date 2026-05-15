# Python Development SOP

## Code Style
- Follow PEP 8 guidelines
- Use Black for auto-formatting: `black .`
- Use isort for imports: `isort .`
- Type hints required for all public functions
- Docstrings required for all classes and public methods

## Virtual Environments
```bash
python -m venv .venv
source .venv/bin/activate      # Linux/Mac
.venv\Scripts\activate.bat   # Windows
pip install -r requirements.txt
```

## Testing
```bash
pytest tests/ -v
pytest tests/ --cov=src --cov-report=html
```

## Logging Best Practices
```python
import logging
logger = logging.getLogger(__name__)

# Good
logger.info("Processing %d items", count)
logger.error("Failed to connect: %s", exc)

# Bad
print(f"Processing {count} items")
logger.info(f"Processing {count} items")  # f-strings defer evaluation
```

## Exception Handling
```python
# Always catch specific exceptions
try:
    result = risky_operation()
except ValueError as exc:
    logger.error("Invalid value: %s", exc)
    raise
except ConnectionError as exc:
    logger.error("Connection failed: %s", exc)
    raise RuntimeError("Service unavailable") from exc
```

## Performance
- Use generators for large datasets
- Profile with cProfile: `python -m cProfile -s cumtime script.py`
- Use numpy/pandas for numerical operations
- Async I/O for network and disk operations

## Security
- Never hardcode credentials — use environment variables
- Validate all external input with Pydantic or marshmallow
- Use parameterized queries for database operations
- Keep dependencies updated: `pip-audit`
