# FAQ回答システム

URLからFAQを自動取得して、OpenAIモデルを使用して質問に回答するシステムです。設定ファイルによる柔軟な設定管理に対応しています。

## 機能

- URLからFAQテーブルを自動抽出
- 設定ファイル（YAML）による柔軟な設定管理
- OpenAIモデルを使用したAI回答生成
- RESTful API（FastAPI）
- コマンドラインインターフェース
- システムプロンプトの設定可能化

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. OpenAI APIキーの設定

`.env`ファイルを作成し、OpenAI APIキーを設定してください：

```bash
echo "OPENAI_API_KEY=your_openai_api_key_here" > .env
```

### 3. 設定ファイルの確認

`config.yaml`ファイルが存在することを確認してください。このファイルには以下の設定が含まれています：

- OpenAI設定（モデル、トークン数、温度など）
- FAQ設定（URL、タイムアウトなど）
- API設定（ホスト、ポート、タイトルなど）
- システムプロンプト設定（役割、ルール、テンプレート）

## 使用方法

### コマンドラインでの使用

```bash
# 基本的な使用
python full_faq.py "インターホンの工事について教えてください"

# 設定ファイルを指定
python full_faq.py "工事について" --config custom_config.yaml

# モデルを指定
python full_faq.py "工事について" --model gpt-4

# FAQを保存
python full_faq.py "工事について" --save-faqs faqs.json
```

### APIサーバーの起動

```bash
# APIサーバーを起動
python api.py

# または
uvicorn api:app --host 0.0.0.0 --port 8000 --reload
```

### APIの使用

```bash
# 質問に回答
curl -X POST "http://localhost:8000/answer" \
     -H "Content-Type: application/json" \
     -d '{"question": "インターホンの工事について教えてください"}'

# 設定情報を取得
curl "http://localhost:8000/config"

# 設定を再読み込み
curl "http://localhost:8000/config/reload"
```

## 設定ファイル（config.yaml）

### システムプロンプトの設定

```yaml
system_prompt:
  role: "あなたは物件の修繕の日程調整を行う会社の自動電話応答です。提供されたFAQデータベースを元にして、ユーザーからの質問に答えてください。電話の応答なので余分な出力はしないでください。"
  
  rules:
    - "FAQデータベースに該当する質問がある場合は、その回答を提供してください"
    - "完全に一致しない場合は、最も関連性の高い回答を選択してください"
    - "複数のFAQが関連する場合は、最も適切なものを1つ選択してください"
    - "FAQデータベースに該当する回答がない場合は、「申し訳ございませんが、該当する回答が見つかりませんでした。別の方法でお問い合わせください。」と回答してください"
    - "回答は簡潔で分かりやすく、日本語で提供してください"
  
  template: |
    {role}

    回答する際は以下のルールに従ってください：
    {rules}

    FAQデータベース：
    {faq_data}
```

### OpenAI設定

```yaml
openai:
  default_model: "gpt-3.5-turbo"
  max_tokens: 500
  temperature: 0.3
```

### FAQ設定

```yaml
faq:
  default_url: "https://www2.489501.jp/testueda/faq_nanatest.php"
  timeout: 20
```

### API設定

```yaml
api:
  host: "0.0.0.0"
  port: 8000
  title: "FAQ回答API"
  description: "ユーザーの質問を受け取り、FAQデータベースから適切な回答を返すAPI"
  version: "1.0.0"
```

## 設定管理機能

### 設定の動的変更

設定ファイルを変更した後、APIエンドポイントを使用して設定を再読み込みできます：

```bash
curl "http://localhost:8000/config/reload"
```

### 設定情報の取得

現在の設定を確認できます：

```bash
curl "http://localhost:8000/config"
```

### プログラムでの設定管理

```python
from config_manager import ConfigManager

# 設定管理クラスを初期化
config = ConfigManager("config.yaml")

# 設定値を取得
model = config.get("openai.default_model")
max_tokens = config.get("openai.max_tokens", 500)

# システムプロンプトを作成
system_prompt = config.create_system_prompt(faq_data)

# 設定を更新
config.update_config("openai.temperature", 0.5)

# 設定を保存
config.save_config()
```

## ファイル構成

- `full_faq.py`: メインのFAQシステム
- `api.py`: FastAPIサーバー
- `config_manager.py`: 設定管理クラス
- `config.yaml`: 設定ファイル
- `requirements.txt`: 依存関係
- `README.md`: このファイル

## APIエンドポイント

- `GET /`: API情報
- `GET /health`: ヘルスチェック
- `POST /answer`: 質問に回答
- `GET /faqs`: FAQ一覧取得
- `GET /faqs/search`: FAQ検索
- `GET /config`: 設定情報取得
- `GET /config/reload`: 設定再読み込み
- `GET /info`: API詳細情報

## 注意事項

- OpenAI APIの使用には料金が発生します
- 設定ファイルの変更後は設定の再読み込みが必要です
- 本番環境では適切なCORS設定を行ってください
- APIキーは適切に管理し、公開リポジトリにコミットしないでください

## トラブルシューティング

### 設定ファイルが見つからない
```
Warning: 設定ファイル config.yaml が見つかりません。デフォルト設定を使用します。
```
→ `config.yaml`ファイルが正しい場所に存在するか確認してください。

### 設定の再読み込みエラー
```
500 Internal Server Error: 設定の再読み込みに失敗しました
```
→ 設定ファイルの構文エラーを確認してください。

### システムプロンプトの変更が反映されない
→ APIエンドポイント `/config/reload` を呼び出して設定を再読み込みしてください。 


## APIドキュメント

APIサーバー起動後、以下のURLで自動生成されたドキュメントを確認できます：

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc