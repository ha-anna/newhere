
FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# Install uv from the official Astral Docker image
COPY --from=ghcr.io/astral-sh/uv:0.13.10 \
    /uv /uvx /usr/local/bin/
