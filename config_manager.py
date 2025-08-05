#!/usr/bin/env python3
"""
設定管理クラス
YAML設定ファイルを読み込んで管理する
"""

import os
import yaml
from typing import Dict, Any, Optional
from pathlib import Path

class ConfigManager:
    def __init__(self, config_file: str = "config.yaml"):
        """
        設定管理クラスの初期化
        
        Args:
            config_file: 設定ファイルのパス
        """
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """設定ファイルを読み込み"""
        try:
            config_path = Path(self.config_file)
            if not config_path.exists():
                print(f"Warning: 設定ファイル {self.config_file} が見つかりません。デフォルト設定を使用します。")
                return self._get_default_config()
            
            with open(config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            
            print(f"✅ 設定ファイル {self.config_file} を読み込みました")
            return config
            
        except Exception as e:
            print(f"Error: 設定ファイルの読み込みに失敗しました: {e}")
            print("デフォルト設定を使用します。")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """デフォルト設定を返す"""
        return {
            "openai": {
                "default_model": "gpt-3.5-turbo",
                "max_tokens": 500,
                "temperature": 0.3
            },
            "faq": {
                "default_url": "https://www2.489501.jp/testueda/faq_nanatest.php",
                "timeout": 20
            },
            "api": {
                "host": "0.0.0.0",
                "port": 8000,
                "title": "FAQ回答API",
                "description": "ユーザーの質問を受け取り、FAQデータベースから適切な回答を返すAPI",
                "version": "1.0.0"
            },
            "system_prompt": {
                "role": "あなたは物件の修繕の日程調整を行う会社の自動電話応答です。提供されたFAQデータベースを元にして、ユーザーからの質問に答えてください。電話の応答なので余分な出力はしないでください。",
                "rules": [
                    "回答は簡潔で分かりやすく、日本語で提供してください"
                ],
                "template": "{role}\n\n回答する際は以下のルールに従ってください：\n{rules}\n\nFAQデータベース：\n{faq_data}"
            },
            "logging": {
                "level": "INFO",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        設定値を取得
        
        Args:
            key: 設定キー（ドット区切りでネストしたキーも指定可能）
            default: デフォルト値
            
        Returns:
            設定値
        """
        keys = key.split('.')
        value = self.config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def get_openai_config(self) -> Dict[str, Any]:
        """OpenAI設定を取得"""
        return self.get("openai", {})
    
    def get_faq_config(self) -> Dict[str, Any]:
        """FAQ設定を取得"""
        return self.get("faq", {})
    
    def get_api_config(self) -> Dict[str, Any]:
        """API設定を取得"""
        return self.get("api", {})
    
    def get_system_prompt_config(self) -> Dict[str, Any]:
        """システムプロンプト設定を取得"""
        return self.get("system_prompt", {})
    
    def create_system_prompt(self, faq_data: str) -> str:
        """
        システムプロンプトを作成
        
        Args:
            faq_data: FAQデータ
            
        Returns:
            フォーマットされたシステムプロンプト
        """
        prompt_config = self.get_system_prompt_config()
        role = prompt_config.get("role", "")
        rules = prompt_config.get("rules", [])
        template = prompt_config.get("template", "")
        
        # ルールを文字列に変換
        rules_text = "\n".join([f"{i+1}. {rule}" for i, rule in enumerate(rules)])
        
        # テンプレートをフォーマット
        formatted_prompt = template.format(
            role=role,
            rules=rules_text,
            faq_data=faq_data
        )
        
        return formatted_prompt
    
    def reload_config(self) -> bool:
        """
        設定ファイルを再読み込み
        
        Returns:
            成功したかどうか
        """
        try:
            self.config = self._load_config()
            return True
        except Exception as e:
            print(f"Error: 設定の再読み込みに失敗しました: {e}")
            return False
    
    def save_config(self, config_file: Optional[str] = None) -> bool:
        """
        現在の設定をファイルに保存
        
        Args:
            config_file: 保存先ファイルパス（Noneの場合は現在のファイル）
            
        Returns:
            成功したかどうか
        """
        try:
            save_path = config_file or self.config_file
            with open(save_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True, indent=2)
            
            print(f"✅ 設定を {save_path} に保存しました")
            return True
            
        except Exception as e:
            print(f"Error: 設定の保存に失敗しました: {e}")
            return False
    
    def update_config(self, key: str, value: Any) -> bool:
        """
        設定値を更新
        
        Args:
            key: 設定キー（ドット区切りでネストしたキーも指定可能）
            value: 新しい値
            
        Returns:
            成功したかどうか
        """
        try:
            keys = key.split('.')
            config = self.config
            
            # 最後のキー以外をたどる
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]
            
            # 最後のキーに値を設定
            config[keys[-1]] = value
            return True
            
        except Exception as e:
            print(f"Error: 設定の更新に失敗しました: {e}")
            return False 