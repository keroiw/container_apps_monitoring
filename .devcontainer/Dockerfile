FROM ubuntu:22.04

# Switch off debian console prompts
ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Europe/Warsaw

# Install general container binaries
RUN apt-get update && apt-get install -y \
    apt-transport-https \
    ca-certificates \
    curl \
    git \
    gnupg \
    lsb-release \
    nano \
    software-properties-common \
    tzdata \
    unzip \
    wget \
    jq \
    && rm -rf /var/lib/apt/lists/*

# Install python
RUN add-apt-repository ppa:deadsnakes/ppa -y && \
    apt-get update && apt-get install -y \
    python3.12 \
    python3.12-dev \
    python3-pip \
    python3.12-venv \
    && ln -s /usr/bin/python3.12 /usr/bin/python

# Create Vscode user
RUN useradd -m vscode

# Set the default shell to bash for the vscode user
RUN chsh -s /bin/bash vscode

# Add aliases for python and pip for the vscode user
RUN chown vscode:vscode /home/vscode/.bashrc

# Install Azure CLI
# RUN mkdir -p /etc/apt/keyrings \
#     && curl -sLS https://packages.microsoft.com/keys/microsoft.asc \
#         | gpg --dearmor \
#         | tee /etc/apt/keyrings/microsoft.gpg > /dev/null \
#     && chmod go+r /etc/apt/keyrings/microsoft.gpg \
#     && echo "Types: deb\n\
# URIs: https://packages.microsoft.com/repos/azure-cli/\n\
# Suites: jammy\n\
# Components: main\n\
# Architectures: $(dpkg --print-architecture)\n\
# Signed-by: /etc/apt/keyrings/microsoft.gpg" \
#         | tee /etc/apt/sources.list.d/azure-cli.sources \
#     && apt-get update && apt-get install -y azure-cli

# Install poetry
RUN export POETRY_HOME=/home/vscode/pypoetry \
    && curl -sSL https://install.python-poetry.org | /usr/bin/python - --version 1.8.4

# Update PATH
RUN echo "export PATH=$PATH:/home/vscode/pypoetry/bin" >> /home/vscode/.bashrc

USER vscode