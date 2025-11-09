#!/bin/bash

# Function to log messages
log() {
    echo "$(date +"%Y-%m-%d %H:%M:%S") - $1"
}

log "Starting post-creation script..."

# Install dependencies using Poetry
cd backend
poetry install --with dev --no-interaction --no-root
if [ $? -ne 0 ]; then
    log "Error: Poetry install failed."
    exit 1
fi

SETTINGS_FILE="/workspaces/container_apps_monitoring/.vscode/settings.json"
INTERPRETER_PATH="$(poetry env info --path)/bin/python"
PRE_COMMIT_PATH="$(poetry env info --path)/bin/pre-commit"

log "Interpreter path: $INTERPRETER_PATH"
log "settings file path: $SETTINGS_FILE"

# Check if the .vscode directory exists, if not, create it
if [ ! -d "/workspaces/container_apps_monitoring/.vscode" ]; then
    log "Creating .vscode directory..."
    mkdir -p "/workspaces/container_apps_monitoring/.vscode"
    if [ $? -ne 0 ]; then
        log "Error: Failed to create .vscode directory."
        exit 1
    fi
fi

# Check if the settings.json file exists
if [ ! -f "$SETTINGS_FILE" ]; then
    log "Creating settings.json file..."
    echo "{}" > $SETTINGS_FILE
    if [ $? -ne 0 ]; then
        log "Error: Failed to create settings.json file."
        exit 1
    fi
fi

# Update or add the python.defaultInterpreterPath key in settings.json
log "Updating settings.json with the interpreter path..."
if grep -q '"python.defaultInterpreterPath"' "$SETTINGS_FILE"; then
    # Key exists, update the value
    jq --arg path "${INTERPRETER_PATH}" '.["python.defaultInterpreterPath"] = $path' "$SETTINGS_FILE" > tmp.$$.json && mv tmp.$$.json "$SETTINGS_FILE"
    if [ $? -ne 0 ]; then
        log "Error: Failed to update settings.json."
        exit 1
    fi
else
    # Key does not exist, add it
    jq --arg path "${INTERPRETER_PATH}" '. + { "python.defaultInterpreterPath": $path }' "$SETTINGS_FILE" > tmp.$$.json && mv tmp.$$.json "$SETTINGS_FILE"
    if [ $? -ne 0 ]; then
        log "Error: Failed to add interpreter path to settings.json."
        exit 1
    fi
fi

# Install pre-commit
# "$PRE_COMMIT_PATH" install

# Finish the script
log "Post-creation script completed successfully."
exit 0