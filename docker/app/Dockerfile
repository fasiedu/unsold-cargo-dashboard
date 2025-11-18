ARG PYTHON_VERSION=3.12
ARG POETRY_VERSION=1.8.3

################################################################################
# Stage to get the certificate to access Kpler DBs
################################################################################
FROM alpine:3 as rds-certificates

RUN apk add --no-cache curl && cd /etc/ssl/certs && curl -fsSLO https://truststore.pki.rds.amazonaws.com/eu-west-1/eu-west-1-bundle.pem

################################################################################
# Stage get Python and set some environment variables useful for later on
################################################################################
FROM python:${PYTHON_VERSION}-slim as python-base
ARG POETRY_VERSION

# prevent creation of python .pyc files
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1
ENV PIP_NO_CACHE_DIR=off \
    PIP_DISABLE_PIP_VERSION_CHECK=on \
    PIP_DEFAULT_TIMEOUT=100
# define location of poetry in /opt
ENV POETRY_VERSION=${POETRY_VERSION} \
    POETRY_NO_INTERACTION=1 \
    POETRY_HOME="/opt/poetry"
# force poetry to generate env in $WORKING_DIR/.venv
ENV POETRY_VIRTUALENVS_IN_PROJECT=true
# define location of package and virtualenv
ENV PYSETUP_PATH="/opt/pysetup" \
    VENV_PATH="/opt/pysetup/.venv"
# prepend poetry and venv to path
ENV PATH="$POETRY_HOME/bin:$VENV_PATH/bin:$PATH"
# add source folder to python path
ENV PYTHONPATH="$PYSETUP_PATH/src"
RUN apt-get update && apt-get install -y \
    curl \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*
COPY --from=rds-certificates /etc/ssl/certs/eu-west-1-bundle.pem /etc/ssl/certs/eu-west-1-bundle.pem

################################################################################
# Stage to install Poetry and all core dependencies
################################################################################
FROM python-base as builder

# If you need to build native python modules, add build-essential
# to the list of packages below
RUN apt-get update && apt-get install -y \
    curl \
    build-essential  \
    libpq-dev  \
    && rm -rf /var/lib/apt/lists/*

# install poetry - respects $POETRY_VERSION & $POETRY_HOME
RUN curl -sSL https://install.python-poetry.org | python3 -


WORKDIR $PYSETUP_PATH
COPY poetry.lock pyproject.toml ./
RUN poetry install --without dev --no-root


################################################################################
# Stage to install UI specific dependencies and build the application
################################################################################
FROM builder as ui-builder

RUN poetry install --no-root --without dev

# install the application
COPY ./src ./src
RUN poetry install --only-root

################################################################################
# Stage to extract only relevant things from previous stage for the API, and run the API
################################################################################
FROM python-base as ui

COPY --from=ui-builder $PYSETUP_PATH $PYSETUP_PATH
WORKDIR $PYSETUP_PATH

COPY ./docker/app/streamlit_config.toml $PYSETUP_PATH/.streamlit/config.toml

CMD ["streamlit", "run", "src/kpler/ui/home.py"]
