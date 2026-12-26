#!/usr/bin/env python3
"""
Test connection to InvenTree and Telegram.

Usage:
    python test_connection.py --config ~/.hermes/config/shop-inventory.yml
"""

import argparse
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    print("Error: pyyaml not installed. Install with: pip install pyyaml")
    sys.exit(1)


def test_inventree(config):
    """Test InvenTree connection."""
    print("\n📡 Testing InvenTree connection...")
    
    inventree_config = config.get("inventree", {})
    host = inventree_config.get("host")
    api_token = inventree_config.get("api_token")
    
    if not host or not api_token:
        print("  ⚠️  InvenTree not configured. Skipping.")
        return False
    
    try:
        import requests
        
        # Test API endpoint
        response = requests.get(
            f"{host}/api/",
            headers={"Authorization": f"Token {api_token}"},
            timeout=5
        )
        
        if response.status_code == 200:
            print(f"  ✅ Connected to {host}")
            return True
        else:
            print(f"  ❌ InvenTree returned {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"  ❌ Cannot reach {host}")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def test_gmail(config):
    """Test Gmail connection."""
    print("\n📧 Testing Gmail connection...")
    
    email_config = config.get("email", {})
    creds_path = email_config.get("gmail_credentials")
    
    if not creds_path:
        print("  ⚠️  Gmail not configured. Skipping.")
        return False
    
    creds_path = Path(creds_path).expanduser()
    
    if not creds_path.exists():
        print(f"  ❌ Credentials file not found: {creds_path}")
        print("     Go to https://console.cloud.google.com/ to set up OAuth")
        return False
    
    try:
        import json
        with open(creds_path) as f:
            creds = json.load(f)
        
        if "client_id" in creds:
            print(f"  ✅ Gmail credentials found ({creds_path.name})")
            return True
        else:
            print(f"  ❌ Invalid credentials format")
            return False
            
    except Exception as e:
        print(f"  ❌ Error reading credentials: {e}")
        return False


def test_telegram(config):
    """Test Telegram connection."""
    print("\n📲 Testing Telegram connection...")
    
    telegram_config = config.get("telegram", {})
    bot_token = telegram_config.get("bot_token")
    chat_id = telegram_config.get("chat_id")
    
    if not (bot_token and chat_id):
        print("  ⚠️  Telegram not configured. Skipping.")
        return False
    
    try:
        import requests
        
        # Test bot token
        response = requests.get(
            f"https://api.telegram.org/bot{bot_token}/getMe",
            timeout=5
        )
        
        if response.status_code != 200:
            print(f"  ❌ Telegram bot token invalid")
            return False
        
        bot_info = response.json()
        if bot_info.get("ok"):
            bot_name = bot_info.get("result", {}).get("username", "bot")
            print(f"  ✅ Telegram bot connected (@{bot_name})")
            
            # Send test message
            msg_response = requests.post(
                f"https://api.telegram.org/bot{bot_token}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": "🤖 Hermes test message (you can delete this)"
                },
                timeout=5
            )
            
            if msg_response.status_code == 200:
                print(f"  ✅ Test message sent to chat {chat_id}")
                return True
            else:
                print(f"  ❌ Could not send test message (check chat_id)")
                return False
        else:
            print(f"  ❌ Telegram API error: {bot_info.get('description')}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"  ❌ Cannot reach Telegram API")
        return False
    except Exception as e:
        print(f"  ❌ Error: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Test Hermes inventory config")
    parser.add_argument(
        "--config",
        required=True,
        help="Path to config YAML"
    )
    args = parser.parse_args()
    
    try:
        with open(Path(args.config).expanduser()) as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"Error: Config file not found: {args.config}")
        sys.exit(1)
    except yaml.YAMLError as e:
        print(f"Error: Failed to parse config: {e}")
        sys.exit(1)
    
    print("\n" + "=" * 50)
    print("Testing Hermes Inventory Configuration")
    print("=" * 50)
    
    results = {
        'inventree': test_inventree(config),
        'gmail': test_gmail(config),
        'telegram': test_telegram(config),
    }
    
    print("\n" + "=" * 50)
    print("Summary:")
    print("=" * 50)
    
    for service, result in results.items():
        status = "✅" if result else "⚠️"
        print(f"{status} {service}")
    
    if all(results.values()):
        print("\n✅ All systems configured!")
        return 0
    elif any(results.values()):
        print("\n⚠️  Some systems configured. Fill in the rest in your config.")
        return 0
    else:
        print("\n❌ No systems configured. See examples/shop_config_template.yml")
        return 1


if __name__ == "__main__":
    sys.exit(main())
