#!/bin/bash
PYTHONPATH=$(pwd)/src uv run -m src.main "$@"
