![pythonVersion](https://img.shields.io/badge/python-3.12-blue.svg)

# Unsold Cargo Dashboard

This project is a Streamlit application that allows users to interact with datasets.

## Set up Your Local Environment

```
nix-shell
```

**Known issue**: When setting up your local environment for the very first time with `nix-shell`, it starts `poetry shell` and doesn't execute the subsequent commands. You need to run `nix-shell` again to activate the pre-commit hook. After that, running `nix-shell` once is sufficient to start your local environment.

## Run Tests

```
pytest
```

## Run the Streamlit Application in the Local Environment

```
streamlit run src/kpler/ui/home.py
```

## Run the Streamlit Application in a Container

Build the Docker image for the application:

```
docker build \
  --target ui \
  --tag tmp \
  -f docker/app/Dockerfile \
  .
```

Run the Docker container:

```
docker run -p 127.0.0.1:8080:8080 tmp
```
