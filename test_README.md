# FAQ回答API テストガイド

このディレクトリには、FAQ回答APIのテスト用スクリプトが含まれています。

## 📁 ファイル構成

- `test_api.py` - 包括的なAPIテストスクリプト（詳細版）
- `simple_test.py` - シンプルなAPIテストスクリプト（軽量版）

## 🚀 前提条件

1. **APIサーバーが起動していること**
   ```bash
   # APIサーバーを起動
   cd /path/to/your/api
   python main.py
   ```

2. **必要なPythonパッケージ**
   ```bash
   pip install requests
   ```

## 📋 テストスクリプトの使い方

### 1. 包括的テストスクリプト (`test_api.py`)

最も詳細なテスト機能を提供するスクリプトです。

#### 基本的な使い方

```bash
# デフォルト設定で全テストを実行
python test_api.py

# カスタムURLでテスト実行
python test_api.py --url http://localhost:8000

# 対話的テストのみ実行
python test_api.py --interactive

# 基本テストをスキップして対話的テストのみ実行
python test_api.py --skip-basic --interactive

# テスト結果をファイルに保存
python test_api.py --save-results test_results.json
```

#### 実行されるテスト項目

1. **接続テスト** - APIサーバーへの接続確認
2. **ヘルスチェック** - `/health` エンドポイントのテスト
3. **ルートエンドポイント** - `/` エンドポイントのテスト
4. **FAQ一覧取得** - `/faqs` エンドポイントのテスト
5. **FAQ検索** - `/faqs/search` エンドポイントのテスト
6. **質問回答** - `/answer` エンドポイントのテスト
7. **設定関連** - `/config` と `/config/reload` のテスト
8. **情報取得** - `/info` エンドポイントのテスト
9. **エラーハンドリング** - 不正なリクエストのテスト
10. **複数質問テスト** - 様々な質問パターンのテスト

#### 対話的テスト機能

対話的テストでは、実際に質問を入力してAPIの回答を確認できます：

```bash
python test_api.py --interactive
```

実行例：
```
=== 対話的テスト ===
質問を入力してください: インターホンの工事について教えてください

🤖 回答を生成中...

📝 回答: インターホンの工事は通常、以下の手順で行われます...
📋 参考FAQ ID: faq_001
❓ 参考質問: インターホン工事の流れは？
⏱️  応答時間: 1.23秒
```

### 2. シンプルテストスクリプト (`simple_test.py`)

軽量で基本的な機能のみをテストするスクリプトです。

#### 基本的な使い方

```bash
# 基本テストを実行
python simple_test.py

# カスタムURLでテスト実行
python simple_test.py --url http://localhost:8000

# 対話的テストのみ実行
python simple_test.py --interactive
```

#### 実行されるテスト項目

1. **API接続テスト** - サーバーへの接続確認
2. **ヘルスチェック** - 基本的なヘルスチェック
3. **FAQ取得** - FAQ一覧の取得
4. **質問回答** - 基本的な質問回答テスト

## 🔧 コマンドラインオプション

### test_api.py のオプション

| オプション | 説明 | デフォルト値 |
|-----------|------|-------------|
| `--url` | APIのベースURL | `http://localhost:8000` |
| `--interactive` | 対話的テストのみ実行 | `False` |
| `--save-results` | テスト結果を保存するファイル名 | 自動生成 |
| `--skip-basic` | 基本テストをスキップ | `False` |

### simple_test.py のオプション

| オプション | 説明 | デフォルト値 |
|-----------|------|-------------|
| `--url` | APIのベースURL | `http://localhost:8000` |
| `--interactive` | 対話的テストのみ実行 | `False` |

## 📊 テスト結果の例

### 成功時の出力例

```
=== FAQ回答APIテスト開始 ===
API URL: http://localhost:8000
開始時刻: 2024-01-15 14:30:00
--------------------------------------------------
✅ 接続テスト: APIサーバーに接続できました
✅ ヘルスチェック: 状態: healthy
✅ ルートエンドポイント: API: FAQ回答API
✅ FAQ一覧取得: 50件のFAQを取得
✅ FAQ検索: '工事'で12件の結果
✅ 設定情報取得: 設定情報を取得
✅ 設定再読み込み: 設定を再読み込みしました
✅ 情報取得: API: FAQ回答API v1.0.0
✅ エラーハンドリング: 空の質問: 適切にエラーを検出
✅ エラーハンドリング: 空の検索キーワード: 適切にエラーを検出

=== 質問回答テスト ===
✅ 質問回答: インターホンの工事について教えてください...: 回答: インターホンの工事は...
✅ 質問回答: 工事の日程変更はできますか？...: 回答: 工事の日程変更は...
✅ 質問回答: 立会いは必要ですか？...: 回答: 立会いについて...
✅ 質問回答: 工事時間はどのくらいですか？...: 回答: 工事時間は...
✅ 質問回答: 騒音はどのくらいの音がするのか？...: 回答: 騒音について...

==================================================
📊 テスト結果: 15/15 成功
🎉 全てのテストが成功しました！
```

### 失敗時の出力例

```
❌ 接続テスト: 接続エラー: Connection refused
❌ APIサーバーに接続できません。サーバーが起動しているか確認してください。
```

## 🛠️ トラブルシューティング

### よくある問題と解決方法

#### 1. 接続エラーが発生する場合

```bash
❌ 接続テスト: 接続エラー: Connection refused
```

**解決方法：**
- APIサーバーが起動しているか確認
- ポート番号が正しいか確認
- ファイアウォールの設定を確認

#### 2. タイムアウトエラーが発生する場合

```bash
❌ 接続テスト: 接続エラー: timeout
```

**解決方法：**
- ネットワーク接続を確認
- APIサーバーの応答時間を確認
- 必要に応じてタイムアウト時間を調整

#### 3. HTTP 500エラーが発生する場合

```bash
❌ 質問回答: HTTP 500
```

**解決方法：**
- APIサーバーのログを確認
- サーバー側のエラーを修正
- 設定ファイルの確認

### デバッグ用のコマンド

```bash
# 詳細なログを確認
python test_api.py --url http://localhost:8000

# 特定のテストのみ実行（対話的テスト）
python test_api.py --interactive

# テスト結果を保存して後で分析
python test_api.py --save-results debug_results.json
```

## 📝 テスト結果の保存

テスト結果はJSON形式で保存できます：

```bash
python test_api.py --save-results my_test_results.json
```

保存される情報：
- テスト実行時刻
- 各テストの結果（成功/失敗）
- エラーメッセージ
- 応答データ

## 🔄 CI/CDでの使用

### GitHub Actionsでの使用例

```yaml
name: API Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.8
    - name: Install dependencies
      run: |
        pip install requests
    - name: Start API server
      run: |
        cd api_v2
        python main.py &
        sleep 10
    - name: Run tests
      run: |
        cd api_v2
        python test_api.py --url http://localhost:8000
```

## 📚 追加情報

- **API仕様**: APIの詳細な仕様については、メインのREADMEファイルを参照してください
- **設定**: APIの設定方法については、`config/` ディレクトリを参照してください
- **ログ**: テスト実行時のログは、APIサーバーのログファイルで確認できます

## 🤝 貢献

テストスクリプトの改善や新しいテストケースの追加を歓迎します。プルリクエストを送信する前に、以下の点を確認してください：

1. 既存のテストが正常に動作すること
2. 新しいテストケースが適切に動作すること
3. ドキュメントが更新されていること
