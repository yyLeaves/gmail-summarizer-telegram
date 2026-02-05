import json
import os

from config import CONFIG_FILE
from . import logger


class KeywordConfig:

    DEFAULT_CONFIG = {
        "keywords": [{
            "name": "LINGUIST",
            "patterns": ["LINGUIST List", "Daily Summary"],
            "from": "linguistlist@listserv.linguistlist.org",
            "enabled": True,
            "description": "LINGUIST mail list"
        }]
    }

    def __init__(self, config_file=CONFIG_FILE):
        self.config_file = config_file
        self.config = self.load_config()

    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                logger.info(f"✅ Loaded config: {self.config_file}")
                return config
            except Exception as e:
                logger.error(f"❌ Failed to load config: {e}, using default.")
                return self.DEFAULT_CONFIG
        else:
            logger.info("Did not find config file, creating default one.")
            self.save_config()
            return self.DEFAULT_CONFIG

    def save_config(self):
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            logger.info(f"✅ Saved config: {self.config_file}")
        except Exception as e:
            logger.error(f"❌ Failed to save config: {e}")

    def get_enabled_keywords(self):
        return [
            k for k in self.config.get('keywords', [])
            if k.get('enabled', True)
        ]

    def add_keyword(self, name, patterns, from_addr="", description=""):
        keyword = {
            "name": name,
            "patterns": patterns if isinstance(patterns, list) else [patterns],
            "from": from_addr,
            "enabled": True,
            "description": description
        }
        self.config['keywords'].append(keyword)
        self.save_config()
        logger.info(f"✅ Added keyword: {name}")

    def remove_keyword(self, name):
        self.config['keywords'] = [
            k for k in self.config['keywords'] if k['name'] != name
        ]
        self.save_config()
        logger.info(f"✅ Removed keyword: {name}")

    def toggle_keyword(self, name):
        for k in self.config['keywords']:
            if k['name'] == name:
                k['enabled'] = not k['enabled']
                self.save_config()
                logger.info(
                    f"✅ Keyword {name} already {'enabled' if k['enabled'] else 'disabled'}"
                )
                return

    def list_keywords(self):
        logger.info("=" * 60)
        logger.info("Keywords configured:")
        for i, k in enumerate(self.config['keywords'], 1):
            status = "✅ Enabled" if k['enabled'] else "❌ Disabled"
            logger.info(f"{i}. {k['name']} {status}")
            logger.info(f"   Desc: {k.get('description', '无')}")
            logger.info(f"   From: {k.get('from', 'Any')}")
            logger.info(f"   Patterns: {', '.join(k.get('patterns', []))}")
        logger.info("=" * 60)


def manage_keywords():
    keyword_config = KeywordConfig()

    while True:
        print("\nKeyword Management:")
        print("1. List keywords")
        print("2. Add keyword")
        print("3. Remove keyword")
        print("4. Enable/Disable keyword")
        print("5. Return to main menu")

        choice = input("\nPlease select (1-5): ").strip()

        if choice == '1':
            keyword_config.list_keywords()
        elif choice == '2':
            name = input("Keyword name: ").strip()
            patterns_str = input("Patterns (comma-separated): ").strip()
            from_addr = input("From address (optional): ").strip()
            description = input("Description: ").strip()
            keyword_config.add_keyword(
                name, [p.strip() for p in patterns_str.split(',')], from_addr,
                description)
        elif choice == '3':
            name = input("Name of keyword to remove: ").strip()
            keyword_config.remove_keyword(name)
        elif choice == '4':
            name = input("Name of keyword to toggle: ").strip()
            keyword_config.toggle_keyword(name)
        elif choice == '5':
            break
        else:
            print("❌ Invalid option")
