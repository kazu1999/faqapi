#!/usr/bin/env python3
"""
FAQ回答APIのテストスクリプト
包括的なAPIテスト機能を提供
"""

import requests
import json
import time
import sys
import os
from typing import Dict, List, Any
from datetime import datetime

class APITester:
    def __init__(self, base_url: str = "http://localhost:8000"):
        """
        APIテスターの初期化
        
        Args:
            base_url: APIのベースURL
        """
        self.base_url = base_url
        self.session = requests.Session()
        self.test_results = []
        
    def log_test(self, test_name: str, success: bool, message: str = "", data: Any = None):
        """テスト結果を記録"""
        result = {
            "test_name": test_name,
            "success": success,
            "message": message,
            "data": data,
            "timestamp": datetime.now().isoformat()
        }
        self.test_results.append(result)
        
        status = "✅" if success else "❌"
        print(f"{status} {test_name}: {message}")
        
        return success
    
    def test_connection(self) -> bool:
        """APIサーバーへの接続テスト"""
        try:
            response = self.session.get(f"{self.base_url}/", timeout=5)
            if response.status_code == 200:
                return self.log_test("接続テスト", True, "APIサーバーに接続できました")
            else:
                return self.log_test("接続テスト", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.log_test("接続テスト", False, f"接続エラー: {e}")
    
    def test_health_check(self) -> bool:
        """ヘルスチェックのテスト"""
        try:
            response = self.session.get(f"{self.base_url}/health")
            if response.status_code == 200:
                data = response.json()
                return self.log_test("ヘルスチェック", True, f"状態: {data.get('status', 'unknown')}")
            else:
                return self.log_test("ヘルスチェック", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.log_test("ヘルスチェック", False, f"エラー: {e}")
    
    def test_root_endpoint(self) -> bool:
        """ルートエンドポイントのテスト"""
        try:
            response = self.session.get(f"{self.base_url}/")
            if response.status_code == 200:
                data = response.json()
                return self.log_test("ルートエンドポイント", True, f"API: {data.get('message', 'unknown')}")
            else:
                return self.log_test("ルートエンドポイント", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.log_test("ルートエンドポイント", False, f"エラー: {e}")
    
    def test_get_faqs(self) -> bool:
        """FAQ一覧取得のテスト"""
        try:
            response = self.session.get(f"{self.base_url}/faqs")
            if response.status_code == 200:
                data = response.json()
                count = data.get('count', 0)
                return self.log_test("FAQ一覧取得", True, f"{count}件のFAQを取得")
            else:
                return self.log_test("FAQ一覧取得", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.log_test("FAQ一覧取得", False, f"エラー: {e}")
    
    def test_search_faqs(self) -> bool:
        """FAQ検索のテスト"""
        try:
            response = self.session.get(f"{self.base_url}/faqs/search?keyword=工事")
            if response.status_code == 200:
                data = response.json()
                count = data.get('count', 0)
                return self.log_test("FAQ検索", True, f"'工事'で{count}件の結果")
            else:
                return self.log_test("FAQ検索", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.log_test("FAQ検索", False, f"エラー: {e}")
    
    def test_answer_question(self, question: str) -> bool:
        """質問回答のテスト"""
        try:
            payload = {"question": question}
            response = self.session.post(
                f"{self.base_url}/answer",
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    answer = data.get('answer', '')[:100] + "..." if len(data.get('answer', '')) > 100 else data.get('answer', '')
                    return self.log_test(f"質問回答: {question[:30]}...", True, f"回答: {answer}")
                else:
                    return self.log_test(f"質問回答: {question[:30]}...", False, data.get('message', 'Unknown error'))
            else:
                return self.log_test(f"質問回答: {question[:30]}...", False, f"HTTP {response.status_code}")
                
        except Exception as e:
            return self.log_test(f"質問回答: {question[:30]}...", False, f"エラー: {e}")
    
    def test_config_endpoints(self) -> bool:
        """設定関連エンドポイントのテスト"""
        results = []
        
        # 設定情報取得
        try:
            response = self.session.get(f"{self.base_url}/config")
            if response.status_code == 200:
                data = response.json()
                results.append(self.log_test("設定情報取得", True, "設定情報を取得"))
            else:
                results.append(self.log_test("設定情報取得", False, f"HTTP {response.status_code}"))
        except Exception as e:
            results.append(self.log_test("設定情報取得", False, f"エラー: {e}"))
        
        # 設定再読み込み
        try:
            response = self.session.get(f"{self.base_url}/config/reload")
            if response.status_code == 200:
                data = response.json()
                results.append(self.log_test("設定再読み込み", True, data.get('message', '設定を再読み込み')))
            else:
                results.append(self.log_test("設定再読み込み", False, f"HTTP {response.status_code}"))
        except Exception as e:
            results.append(self.log_test("設定再読み込み", False, f"エラー: {e}"))
        
        return all(results)
    
    def test_info_endpoint(self) -> bool:
        """情報エンドポイントのテスト"""
        try:
            response = self.session.get(f"{self.base_url}/info")
            if response.status_code == 200:
                data = response.json()
                return self.log_test("情報取得", True, f"API: {data.get('api_name', 'unknown')} v{data.get('version', 'unknown')}")
            else:
                return self.log_test("情報取得", False, f"HTTP {response.status_code}")
        except Exception as e:
            return self.log_test("情報取得", False, f"エラー: {e}")
    
    def test_error_handling(self) -> bool:
        """エラーハンドリングのテスト"""
        results = []
        
        # 空の質問
        try:
            response = self.session.post(
                f"{self.base_url}/answer",
                json={"question": ""},
                headers={"Content-Type": "application/json"}
            )
            if response.status_code == 400:
                results.append(self.log_test("エラーハンドリング: 空の質問", True, "適切にエラーを検出"))
            else:
                results.append(self.log_test("エラーハンドリング: 空の質問", False, f"期待される400エラーが発生しませんでした: {response.status_code}"))
        except Exception as e:
            results.append(self.log_test("エラーハンドリング: 空の質問", False, f"エラー: {e}"))
        
        # 無効な検索キーワード
        try:
            response = self.session.get(f"{self.base_url}/faqs/search?keyword=")
            if response.status_code == 400:
                results.append(self.log_test("エラーハンドリング: 空の検索キーワード", True, "適切にエラーを検出"))
            else:
                results.append(self.log_test("エラーハンドリング: 空の検索キーワード", False, f"期待される400エラーが発生しませんでした: {response.status_code}"))
        except Exception as e:
            results.append(self.log_test("エラーハンドリング: 空の検索キーワード", False, f"エラー: {e}"))
        
        return all(results)
    
    def test_multiple_questions(self) -> bool:
        """複数の質問をテスト"""
        test_questions = [
            "インターホンの工事について教えてください",
            "工事の日程変更はできますか？",
            "立会いは必要ですか？",
            "工事時間はどのくらいですか？",
            "騒音はどのくらいの音がするのか？"
        ]
        
        results = []
        for question in test_questions:
            results.append(self.test_answer_question(question))
            time.sleep(1)  # APIレート制限を避けるため
        
        return all(results)
    
    def run_all_tests(self) -> Dict[str, Any]:
        """全てのテストを実行"""
        print("=== FAQ回答APIテスト開始 ===")
        print(f"API URL: {self.base_url}")
        print(f"開始時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("-" * 50)
        
        # 接続テスト
        if not self.test_connection():
            print("❌ APIサーバーに接続できません。サーバーが起動しているか確認してください。")
            return {"success": False, "message": "接続失敗"}
        
        # 基本テスト
        basic_tests = [
            self.test_health_check,
            self.test_root_endpoint,
            self.test_get_faqs,
            self.test_search_faqs,
            self.test_config_endpoints,
            self.test_info_endpoint,
            self.test_error_handling
        ]
        
        for test in basic_tests:
            test()
            time.sleep(0.5)  # APIレート制限を避けるため
        
        # 質問回答テスト
        print("\n=== 質問回答テスト ===")
        self.test_multiple_questions()
        
        # 結果集計
        total_tests = len(self.test_results)
        successful_tests = sum(1 for result in self.test_results if result['success'])
        
        print("\n" + "=" * 50)
        print(f"📊 テスト結果: {successful_tests}/{total_tests} 成功")
        
        if successful_tests == total_tests:
            print("🎉 全てのテストが成功しました！")
        else:
            print("❌ 一部のテストが失敗しました。")
            failed_tests = [result for result in self.test_results if not result['success']]
            print("\n失敗したテスト:")
            for test in failed_tests:
                print(f"  - {test['test_name']}: {test['message']}")
        
        return {
            "success": successful_tests == total_tests,
            "total": total_tests,
            "passed": successful_tests,
            "failed": total_tests - successful_tests,
            "results": self.test_results
        }
    
    def interactive_test(self):
        """対話的なテスト"""
        print("\n=== 対話的テスト ===")
        print("実際に質問を試してみましょう")
        print("終了するには 'quit' または 'exit' を入力してください")
        
        while True:
            try:
                question = input("\n質問を入力してください: ").strip()
                
                if question.lower() in ['quit', 'exit', '終了']:
                    break
                
                if not question:
                    print("質問を入力してください。")
                    continue
                
                print("🤖 回答を生成中...")
                start_time = time.time()
                
                response = self.session.post(
                    f"{self.base_url}/answer",
                    json={"question": question},
                    headers={"Content-Type": "application/json"}
                )
                
                end_time = time.time()
                
                if response.status_code == 200:
                    data = response.json()
                    if data.get('success'):
                        print(f"\n📝 回答: {data['answer']}")
                        if data.get('source_id'):
                            print(f"📋 参考FAQ ID: {data['source_id']}")
                        if data.get('source_question'):
                            print(f"❓ 参考質問: {data['source_question']}")
                        print(f"⏱️  応答時間: {end_time - start_time:.2f}秒")
                    else:
                        print(f"❌ エラー: {data.get('message', 'Unknown error')}")
                else:
                    print(f"❌ リクエスト失敗: HTTP {response.status_code}")
                    
            except KeyboardInterrupt:
                print("\n\nテストを終了します")
                break
            except Exception as e:
                print(f"❌ エラー: {e}")
    
    def save_test_results(self, filename: str = None):
        """テスト結果をファイルに保存"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"api_test_results_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump({
                    "test_summary": {
                        "total": len(self.test_results),
                        "passed": sum(1 for r in self.test_results if r['success']),
                        "failed": sum(1 for r in self.test_results if not r['success']),
                        "timestamp": datetime.now().isoformat()
                    },
                    "results": self.test_results
                }, f, ensure_ascii=False, indent=2)
            
            print(f"💾 テスト結果を保存しました: {filename}")
            
        except Exception as e:
            print(f"❌ テスト結果の保存に失敗しました: {e}")


def main():
    """メイン関数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="FAQ回答APIのテストスクリプト")
    parser.add_argument("--url", default="http://localhost:8000", help="APIのベースURL")
    parser.add_argument("--interactive", action="store_true", help="対話的テストを実行")
    parser.add_argument("--save-results", help="テスト結果を保存するファイル名")
    parser.add_argument("--skip-basic", action="store_true", help="基本テストをスキップ")
    
    args = parser.parse_args()
    
    # APIテスターを初期化
    tester = APITester(args.url)
    
    if args.interactive:
        # 対話的テストのみ実行
        tester.interactive_test()
    else:
        # 全テスト実行
        if not args.skip_basic:
            result = tester.run_all_tests()
            
            # 対話的テストのオプション
            if result['success']:
                choice = input("\n対話的テストを実行しますか？ (y/n): ").strip().lower()
                if choice in ['y', 'yes', 'はい']:
                    tester.interactive_test()
            
            # 結果を保存
            if args.save_results or result['success']:
                tester.save_test_results(args.save_results)
        else:
            tester.interactive_test()


if __name__ == "__main__":
    main()
