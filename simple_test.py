#!/usr/bin/env python3
"""
シンプルなAPIテストスクリプト
基本的な機能のみをテストする軽量版
"""

import requests
import json
import sys

def test_api_connection(base_url="http://localhost:8000"):
    """API接続テスト"""
    print("🔍 API接続テスト...")
    try:
        response = requests.get(f"{base_url}/", timeout=5)
        if response.status_code == 200:
            print("✅ APIサーバーに接続できました")
            return True
        else:
            print(f"❌ 接続失敗: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 接続エラー: {e}")
        return False

def test_health_check(base_url="http://localhost:8000"):
    """ヘルスチェックテスト"""
    print("\n🔍 ヘルスチェックテスト...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ ヘルスチェック成功: {data.get('status', 'unknown')}")
            return True
        else:
            print(f"❌ ヘルスチェック失敗: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ ヘルスチェックエラー: {e}")
        return False

def test_answer_question(question, base_url="http://localhost:8000"):
    """質問回答テスト"""
    print(f"\n🔍 質問回答テスト: {question[:30]}...")
    try:
        response = requests.post(
            f"{base_url}/answer",
            json={"question": question},
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                answer = data.get('answer', '')[:100] + "..." if len(data.get('answer', '')) > 100 else data.get('answer', '')
                print(f"✅ 回答成功: {answer}")
                return True
            else:
                print(f"❌ 回答失敗: {data.get('message', 'Unknown error')}")
                return False
        else:
            print(f"❌ リクエスト失敗: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ 回答エラー: {e}")
        return False

def test_get_faqs(base_url="http://localhost:8000"):
    """FAQ取得テスト"""
    print("\n🔍 FAQ取得テスト...")
    try:
        response = requests.get(f"{base_url}/faqs")
        if response.status_code == 200:
            data = response.json()
            count = data.get('count', 0)
            print(f"✅ FAQ取得成功: {count}件")
            return True
        else:
            print(f"❌ FAQ取得失敗: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ FAQ取得エラー: {e}")
        return False

def interactive_test(base_url="http://localhost:8000"):
    """対話的テスト"""
    print("\n=== 対話的テスト ===")
    print("質問を入力してください（終了: quit）")
    
    while True:
        try:
            question = input("\n質問: ").strip()
            
            if question.lower() in ['quit', 'exit', '終了']:
                break
            
            if not question:
                print("質問を入力してください。")
                continue
            
            response = requests.post(
                f"{base_url}/answer",
                json={"question": question},
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    print(f"回答: {data['answer']}")
                else:
                    print(f"エラー: {data.get('message', 'Unknown error')}")
            else:
                print(f"リクエスト失敗: HTTP {response.status_code}")
                
        except KeyboardInterrupt:
            print("\nテストを終了します")
            break
        except Exception as e:
            print(f"エラー: {e}")

def main():
    """メイン関数"""
    import argparse
    
    parser = argparse.ArgumentParser(description="シンプルなAPIテスト")
    parser.add_argument("--url", default="http://localhost:8000", help="APIのベースURL")
    parser.add_argument("--interactive", action="store_true", help="対話的テストのみ実行")
    
    args = parser.parse_args()
    
    if args.interactive:
        # 対話的テストのみ
        if test_api_connection(args.url):
            interactive_test(args.url)
        else:
            print("❌ APIサーバーに接続できません")
            sys.exit(1)
    else:
        # 基本テスト
        print("=== シンプルAPIテスト ===")
        
        # 接続テスト
        if not test_api_connection(args.url):
            print("❌ APIサーバーに接続できません。サーバーが起動しているか確認してください。")
            sys.exit(1)
        
        # 基本機能テスト
        tests = [
            test_health_check,
            test_get_faqs,
            lambda: test_answer_question("インターホンの工事について教えてください", args.url),
            lambda: test_answer_question("工事の日程変更はできますか？", args.url)
        ]
        
        passed = 0
        total = len(tests)
        
        for test in tests:
            if test():
                passed += 1
        
        print(f"\n📊 テスト結果: {passed}/{total} 成功")
        
        if passed == total:
            print("🎉 全てのテストが成功しました！")
            
            # 対話的テストのオプション
            choice = input("\n対話的テストを実行しますか？ (y/n): ").strip().lower()
            if choice in ['y', 'yes', 'はい']:
                interactive_test(args.url)
        else:
            print("❌ 一部のテストが失敗しました")

if __name__ == "__main__":
    main() 