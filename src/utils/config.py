import json
import os
from copy import deepcopy

from utils.constants import (
    CONFIG_KEY_ATTENTION_BACKEND_CACHE,
    CONFIG_KEY_BACKEND,
    CONFIG_KEY_CUDA_VERSION,
    CONFIG_KEY_FLASH_ATTN_VERSION,
    CONFIG_DEFAULTS,
    CONFIG_KEY_LABEL,
    CONFIG_KEY_LAST_DEVICE_NAME,
    CONFIG_KEY_LANGUAGES,
    CONFIG_KEY_PYTHON_VERSION,
    CONFIG_KEY_REASON,
    CONFIG_KEY_RUNTIME_FINGERPRINT,
    CONFIG_KEY_TORCH_VERSION,
    CONFIG_KEY_VALUE,
    ATTENTION_BACKEND_FLASH_2,
    ATTENTION_BACKEND_SDPA,
)


def default_config():
    return deepcopy(CONFIG_DEFAULTS)


def normalize_languages(languages):
    normalized = []
    if not isinstance(languages, list):
        return normalized

    for entry in languages:
        if not isinstance(entry, dict):
            continue

        label = entry.get(CONFIG_KEY_LABEL)
        if not isinstance(label, str) or not label.strip():
            continue

        normalized.append(
            {
                CONFIG_KEY_LABEL: label,
                CONFIG_KEY_VALUE: entry.get(CONFIG_KEY_VALUE),
            }
        )

    return normalized


def normalize_runtime_fingerprint(fingerprint):
    if not isinstance(fingerprint, dict):
        return None

    normalized = {}
    for key in (
        CONFIG_KEY_PYTHON_VERSION,
        CONFIG_KEY_TORCH_VERSION,
        CONFIG_KEY_CUDA_VERSION,
        CONFIG_KEY_FLASH_ATTN_VERSION,
    ):
        value = fingerprint.get(key)
        if isinstance(value, str) or value is None:
            normalized[key] = value
        else:
            return None

    return normalized


def normalize_attention_backend_cache(cache):
    if not isinstance(cache, dict):
        return None

    backend = cache.get(CONFIG_KEY_BACKEND)
    if backend not in (ATTENTION_BACKEND_SDPA, ATTENTION_BACKEND_FLASH_2):
        return None

    runtime_fingerprint = normalize_runtime_fingerprint(
        cache.get(CONFIG_KEY_RUNTIME_FINGERPRINT)
    )
    if runtime_fingerprint is None:
        return None

    normalized = {
        CONFIG_KEY_BACKEND: backend,
        CONFIG_KEY_RUNTIME_FINGERPRINT: runtime_fingerprint,
    }

    reason = cache.get(CONFIG_KEY_REASON)
    if isinstance(reason, str) and reason.strip():
        normalized[CONFIG_KEY_REASON] = reason

    return normalized


def load_config(config_file):
    config = default_config()
    should_save = not os.path.exists(config_file)

    if os.path.exists(config_file):
        try:
            with open(config_file, "r", encoding="utf-8") as f:
                raw_config = json.load(f)

            if isinstance(raw_config, dict):
                last_device_name = raw_config.get(CONFIG_KEY_LAST_DEVICE_NAME)
                if isinstance(last_device_name, str) or last_device_name is None:
                    config[CONFIG_KEY_LAST_DEVICE_NAME] = last_device_name
                else:
                    should_save = True

                languages = normalize_languages(
                    raw_config.get(CONFIG_KEY_LANGUAGES))
                if languages:
                    config[CONFIG_KEY_LANGUAGES] = languages
                else:
                    should_save = True

                attention_backend_cache = normalize_attention_backend_cache(
                    raw_config.get(CONFIG_KEY_ATTENTION_BACKEND_CACHE)
                )
                if attention_backend_cache is not None:
                    config[CONFIG_KEY_ATTENTION_BACKEND_CACHE] = attention_backend_cache
                elif CONFIG_KEY_ATTENTION_BACKEND_CACHE in raw_config:
                    should_save = True
            else:
                should_save = True
        except Exception:
            should_save = True

    if should_save:
        save_config(config_file, config)

    return config


def save_config(config_file, config):
    try:
        with open(config_file, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
    except Exception:
        pass
