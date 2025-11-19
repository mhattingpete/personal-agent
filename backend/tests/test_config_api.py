"""
Tests for configuration API endpoints.
"""

import pytest
import json
import tempfile
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestConfigAPI:
    """Test suite for configuration API endpoints."""

    @patch('app.api.config.CONFIG_FILE')
    def test_get_classification_config_defaults(self, mock_config_file):
        """Test getting classification config with defaults."""
        # Mock empty config file
        mock_config_file.exists.return_value = False

        response = client.get("/api/config/classification")

        assert response.status_code == 200
        data = response.json()
        assert data["provider"] == "agent_sdk"  # Default
        assert data["configured"] == True
        assert "Agent SDK" in data["message"]

    @patch('app.api.config.load_config')
    def test_get_classification_config_with_api_provider(self, mock_load_config):
        """Test getting classification config with API provider."""
        mock_load_config.return_value = {
            "classification_provider": "api",
            "anthropic_api_key": "sk-ant-test",
        }

        response = client.get("/api/config/classification")

        assert response.status_code == 200
        data = response.json()
        assert data["provider"] == "api"
        assert data["configured"] == True
        assert data["ready"] == True
        assert "ready" in data["message"]

    @patch('app.api.config.load_config')
    def test_get_classification_config_api_not_configured(self, mock_load_config):
        """Test getting classification config when API not configured."""
        mock_load_config.return_value = {
            "classification_provider": "api",
        }

        response = client.get("/api/config/classification")

        assert response.status_code == 200
        data = response.json()
        assert data["provider"] == "api"
        assert data["configured"] == False
        assert data["ready"] == False
        assert "requires" in data["message"]

    @patch('app.api.config.save_config')
    @patch('app.api.config.load_config')
    def test_save_classification_config_agent_sdk(self, mock_load_config, mock_save_config):
        """Test saving Agent SDK classification config."""
        mock_load_config.return_value = {}

        response = client.post(
            "/api/config/classification",
            json={
                "provider": "agent_sdk",
                "anthropic_api_key": "sk-ant-test",
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"

        # Verify save_config was called with correct data
        mock_save_config.assert_called_once()
        saved_config = mock_save_config.call_args[0][0]
        assert saved_config["classification_provider"] == "agent_sdk"
        assert saved_config["anthropic_api_key"] == "sk-ant-test"

    @patch('app.api.config.save_config')
    @patch('app.api.config.load_config')
    def test_save_classification_config_api(self, mock_load_config, mock_save_config):
        """Test saving API classification config."""
        mock_load_config.return_value = {}

        response = client.post(
            "/api/config/classification",
            json={
                "provider": "api",
                "anthropic_api_key": "sk-ant-test",
            },
        )

        assert response.status_code == 200

    def test_save_classification_config_invalid_provider(self):
        """Test saving with invalid provider."""
        response = client.post(
            "/api/config/classification",
            json={
                "provider": "invalid",
                "anthropic_api_key": "sk-ant-test",
            },
        )

        assert response.status_code == 400
        assert "Invalid provider" in response.json()["detail"]

    def test_save_classification_config_api_without_key(self):
        """Test saving API provider without API key."""
        response = client.post(
            "/api/config/classification",
            json={
                "provider": "api",
            },
        )

        assert response.status_code == 400
        assert "ANTHROPIC_API_KEY is required" in response.json()["detail"]

    @patch('app.api.config.save_config')
    @patch('app.api.config.load_config')
    def test_save_classification_config_clears_api_key_when_empty(self, mock_load_config, mock_save_config):
        """Test that empty API key is removed from config."""
        mock_load_config.return_value = {
            "anthropic_api_key": "old-key"
        }

        response = client.post(
            "/api/config/classification",
            json={
                "provider": "agent_sdk",
                # No API key provided
            },
        )

        assert response.status_code == 200

        saved_config = mock_save_config.call_args[0][0]
        assert "anthropic_api_key" not in saved_config
