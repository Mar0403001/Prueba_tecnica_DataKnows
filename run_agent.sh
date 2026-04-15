#!/bin/bash
export PYTHONPATH=/app
streamlit run agent/app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless=true