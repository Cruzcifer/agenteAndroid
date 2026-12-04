#!/bin/sh
set -eu

# Streamlit queda detrás de Nginx; Render termina TLS/HTTPS en el borde.
streamlit run /app/dashboard.py \
  --server.address 127.0.0.1 \
  --server.port 8501 \
  --server.headless true \
  --browser.gatherUsageStats false &

exec nginx -g 'daemon off;'
