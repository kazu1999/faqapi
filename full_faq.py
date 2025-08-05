#!/usr/bin/env python3
"""
URLからFAQを取得して質問に答えるシステム
"""

import argparse
import json
import os
import sys
from typing import List, Dict, Optional
from urllib.parse import urlparse, parse_qs

import requests
import openai
from bs4 import BeautifulSoup
from dotenv import load_dotenv

from config_manager import ConfigManager

# 環境変数を読み込み
load_dotenv()

class FullFAQSystem:
    def __init__(self, model: str = None, default_url: str = None, config_file: str = "config.yaml"):
        """
        FullFAQシステムの初期化
        
        Args:
            model: 使用するOpenAIモデル名
            default_url: デフォルトのFAQページURL
            config_file: 設定ファイルのパス
        """
        # 設定管理クラスを初期化
        self.config_manager = ConfigManager(config_file)
        
        # 設定から値を取得（引数で指定されていない場合）
        openai_config = self.config_manager.get_openai_config()
        faq_config = self.config_manager.get_faq_config()
        
        self.model = model or openai_config.get("default_model", "gpt-3.5-turbo")
        self.default_url = default_url or faq_config.get("default_url", "https://www2.489501.jp/testueda/faq_nanatest.php")
        self.timeout = faq_config.get("timeout", 20)
        self.max_tokens = openai_config.get("max_tokens", 500)
        self.temperature = openai_config.get("temperature", 0.3)
        
        # OpenAI APIキーの設定
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        # OpenAIクライアントの初期化
        self.client = openai.OpenAI(api_key=api_key)
    
    def fetch_html(self, url: str, timeout: int = None) -> str:
        """HTMLを取得"""
        if timeout is None:
            timeout = self.timeout
            
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        }
        r = requests.get(url, headers=headers, timeout=timeout)
        r.raise_for_status()
        r.encoding = r.apparent_encoding or r.encoding
        return r.text
    
    def find_faq_table(self, soup: BeautifulSoup):
        """FAQテーブルを推定して返す。Edit(x) のボタンが入っているtableを優先。"""
        tables = soup.find_all("table")
        if not tables:
            return None
        # 一致度が高いtableを選ぶ
        best = None
        best_score = -1
        for t in tables:
            score = 0
            # Edit( 123 ); ボタン
            if t.select("input[type='button'][onclick*='Edit(']"):
                score += 3
            # <b>質問</b> らしき太字見出し
            if t.find("b"):
                score += 1
            # trが多いほどスコア加点
            trs = t.find_all("tr")
            score += min(len(trs) // 10, 3)
            if score > best_score:
                best, best_score = t, score
        return best
    
    def extract_id(self, td) -> str:
        """IDをinput[value]またはonclick='Edit( N );'から抽出。"""
        import re
        btn = td.find("input", {"type": "button"})
        if btn and btn.has_attr("value"):
            val = str(btn.get("value", "")).strip()
            return re.sub(r"\D+", "", val) or val
        # onclickから拾う
        if btn and btn.has_attr("onclick"):
            m = re.search(r"Edit\(\s*(\d+)\s*\)", btn["onclick"])
            if m:
                return m.group(1)
        # 保険：テキストから数字群を拾う（先頭の数値）
        txt = td.get_text(" ", strip=True)
        m = re.search(r"\b(\d{1,6})\b", txt)
        return m.group(1) if m else ""
    
    def get_text_with_newlines(self, tag) -> str:
        """<br>を改行としてテキスト抽出。"""
        return tag.get_text("\n", strip=True)
    
    def extract_faqs_from_url(self, url: str = None) -> List[Dict]:
        """
        URLからFAQを抽出
        
        Args:
            url: FAQページのURL（Noneの場合はデフォルトURLを使用）
            
        Returns:
            抽出されたFAQのリスト
        """
        if url is None:
            url = self.default_url
            
        try:
            print(f"URLからFAQを取得中: {url}")
            html = self.fetch_html(url)
            soup = BeautifulSoup(html, "html.parser")
            
            table = self.find_faq_table(soup)
            if not table:
                print("FAQテーブルが見つかりませんでした")
                return []
            
            rows = table.find_all("tr")
            faqs = []
            i = 0
            while i < len(rows):
                q_tr = rows[i]
                a_tr = rows[i + 1] if i + 1 < len(rows) else None
                
                q_td = q_tr.find("td")
                if not q_td:
                    i += 2
                    continue
                
                faq_id = self.extract_id(q_td)
                
                q_tag = q_td.find("b")
                question = (q_tag.get_text(strip=True) if q_tag
                            else self.get_text_with_newlines(q_td))
                
                answer = ""
                if a_tr:
                    a_td = a_tr.find("td")
                    if a_td:
                        answer = self.get_text_with_newlines(a_td)
                
                if question or answer:
                    item = {
                        "id": faq_id,
                        "question": question,
                        "answer": answer
                    }
                    # URLのクエリにcategoryがあれば付与
                    try:
                        qs = parse_qs(urlparse(url).query)
                        if "category" in qs and qs["category"]:
                            item["category"] = qs["category"][0]
                    except Exception:
                        pass
                    faqs.append(item)
                
                i += 2
            
            print(f"✅ {len(faqs)}件のFAQを抽出しました")
            return faqs
            
        except Exception as e:
            print(f"❌ FAQ抽出エラー: {e}")
            return []
    
    def _create_user_prompt(self, user_question: str) -> str:
        """ユーザープロンプトを作成"""
        return f"ユーザーの質問: {user_question}\n\n上記のFAQデータベースを元にして、ユーザーの質問に答えてください。"
    
    def get_answer_from_faqs(self, user_question: str, faqs: List[Dict]) -> Dict[str, str]:
        """
        FAQリストから質問に対する回答を取得
        
        Args:
            user_question: ユーザーの質問
            faqs: FAQのリスト
            
        Returns:
            回答情報を含む辞書
        """
        if not faqs:
            return {
                "answer": "FAQデータが取得できませんでした。",
                "source_id": None,
                "confidence": 0.0
            }
        
        # FAQデータを文字列として整形
        faq_text = ""
        for faq in faqs:
            faq_text += f"ID: {faq.get('id', 'N/A')}\n"
            faq_text += f"質問: {faq.get('question', '')}\n"
            faq_text += f"回答: {faq.get('answer', '')}\n"
            faq_text += "-" * 50 + "\n"
        
        try:
            # 設定からシステムプロンプトを作成
            system_prompt = self.config_manager.create_system_prompt(faq_text)
            
            # OpenAI APIを呼び出し
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    {
                        "role": "user",
                        "content": self._create_user_prompt(user_question)
                    }
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            answer = response.choices[0].message.content.strip()
            
            # 最も関連性の高いFAQを特定
            best_match = self._find_best_match(user_question, faqs)
            
            return {
                "answer": answer,
                "source_id": best_match.get("id") if best_match else None,
                "confidence": 0.8,
                "source_question": best_match.get("question") if best_match else None
            }
            
        except Exception as e:
            return {
                "answer": f"エラーが発生しました: {str(e)}",
                "source_id": None,
                "confidence": 0.0
            }
    
    def _find_best_match(self, user_question: str, faqs: List[Dict]) -> Optional[Dict]:
        """ユーザーの質問に最も関連性の高いFAQを見つける"""
        import re
        # キーワードベースの簡易マッチング
        user_words = set(user_question.lower().split())
        
        best_match = None
        best_score = 0
        
        for faq in faqs:
            question_words = set(faq.get("question", "").lower().split())
            answer_words = set(faq.get("answer", "").lower().split())
            
            # 質問と回答の両方でマッチング
            question_score = len(user_words.intersection(question_words))
            answer_score = len(user_words.intersection(answer_words)) * 0.5
            
            total_score = question_score + answer_score
            
            if total_score > best_score:
                best_score = total_score
                best_match = faq
        
        return best_match if best_score > 0 else None
    
    def answer_question(self, user_question: str, url: str = None) -> Dict[str, str]:
        """
        メイン関数：URLからFAQを取得して質問に回答
        
        Args:
            user_question: ユーザーの質問
            url: FAQページのURL（Noneの場合はデフォルトURLを使用）
            
        Returns:
            回答情報を含む辞書
        """
        if url is None:
            url = self.default_url
            
        print(f"🔍 質問: {user_question}")
        print(f"🌐 URL: {url}")
        
        # URLからFAQを抽出
        faqs = self.extract_faqs_from_url(url)
        
        if not faqs:
            return {
                "answer": "指定されたURLからFAQを取得できませんでした。",
                "source_id": None,
                "confidence": 0.0
            }
        
        # FAQから回答を生成
        print("🤖 AIで回答を生成中...")
        result = self.get_answer_from_faqs(user_question, faqs)
        
        return result


def main():
    """メイン関数 - コマンドラインインターフェース"""
    parser = argparse.ArgumentParser(description="FAQページから質問に回答")
    parser.add_argument("question", help="ユーザーの質問")
    parser.add_argument("--url", help="FAQページのURL（デフォルト: 設定ファイルから取得）")
    parser.add_argument("--model", help="使用するOpenAIモデル（デフォルト: 設定ファイルから取得）")
    parser.add_argument("--config", default="config.yaml", help="設定ファイルのパス")
    parser.add_argument("--save-faqs", help="抽出したFAQを保存するJSONファイルパス")
    
    args = parser.parse_args()
    
    try:
        # FullFAQシステムを初期化
        faq_system = FullFAQSystem(
            model=args.model,
            default_url=args.url,
            config_file=args.config
        )
        
        # 質問に回答
        result = faq_system.answer_question(args.question, args.url)
        
        print(f"\n📝 回答: {result['answer']}")
        if result.get('source_id'):
            print(f"📋 参考FAQ ID: {result['source_id']}")
            if result.get('source_question'):
                print(f"❓ 参考質問: {result['source_question']}")
        
        # FAQを保存する場合
        if args.save_faqs:
            faqs = faq_system.extract_faqs_from_url(args.url)
            with open(args.save_faqs, 'w', encoding='utf-8') as f:
                json.dump(faqs, f, ensure_ascii=False, indent=2)
            print(f"💾 FAQを保存しました: {args.save_faqs}")
    
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main() 