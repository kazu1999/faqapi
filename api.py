#!/usr/bin/env python3
"""
FAQ回答API
ユーザーの質問を受け取り、OpenAIモデルを使用して回答を返すRESTful API
"""

import os
import uvicorn
from typing import Dict, Optional
from pydantic import BaseModel
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from full_faq import FullFAQSystem
from config_manager import ConfigManager

# 環境変数を読み込み
load_dotenv()

# 設定管理クラスを初期化
config_manager = ConfigManager()

# API設定を取得
api_config = config_manager.get_api_config()

# FastAPIアプリケーションの初期化
app = FastAPI(
    title=api_config.get("title", "FAQ回答API"),
    description=api_config.get("description", "ユーザーの質問を受け取り、FAQデータベースから適切な回答を返すAPI"),
    version=api_config.get("version", "1.0.0")
)

# CORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 本番環境では適切なオリジンを指定してください
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# FAQシステムの初期化
try:
    faq_system = FullFAQSystem()
    print("✅ FAQシステムが正常に初期化されました")
except Exception as e:
    print(f"❌ FAQシステムの初期化に失敗しました: {e}")
    faq_system = None

# リクエストモデル
class QuestionRequest(BaseModel):
    question: str
    model: Optional[str] = None
    config_file: Optional[str] = "config.yaml"

# レスポンスモデル
class AnswerResponse(BaseModel):
    answer: str
    source_id: Optional[str] = None
    confidence: float
    source_question: Optional[str] = None
    success: bool
    message: Optional[str] = None

@app.get("/")
async def root():
    """APIのルートエンドポイント"""
    return {
        "message": api_config.get("title", "FAQ回答API"),
        "version": api_config.get("version", "1.0.0"),
        "status": "running",
        "endpoints": {
            "/": "このヘルプメッセージ",
            "/health": "ヘルスチェック",
            "/answer": "質問に回答（POST）",
            "/faqs": "FAQ一覧取得（GET）",
            "/config": "設定情報取得（GET）",
            "/docs": "APIドキュメント"
        }
    }

@app.get("/health")
async def health_check():
    """ヘルスチェックエンドポイント"""
    if faq_system is None:
        raise HTTPException(status_code=503, detail="FAQシステムが利用できません")
    
    return {
        "status": "healthy",
        "faq_system": "available",
        "openai_api": "configured" if os.getenv("OPENAI_API_KEY") else "not_configured",
        "config_loaded": True
    }

@app.post("/answer", response_model=AnswerResponse)
async def get_answer(request: QuestionRequest):
    """
    ユーザーの質問に回答を返す
    
    Args:
        request: 質問リクエスト
        
    Returns:
        回答情報
    """
    if faq_system is None:
        raise HTTPException(status_code=503, detail="FAQシステムが利用できません")
    
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="質問が空です")
    
    try:
        # モデルが指定されている場合は新しいシステムを作成
        if request.model and request.model != faq_system.model:
            temp_system = FullFAQSystem(model=request.model, config_file=request.config_file)
            result = temp_system.answer_question(request.question)
        else:
            result = faq_system.answer_question(request.question)
        
        return AnswerResponse(
            answer=result["answer"],
            source_id=result.get("source_id"),
            confidence=result.get("confidence", 0.0),
            source_question=result.get("source_question"),
            success=True
        )
        
    except Exception as e:
        return AnswerResponse(
            answer="",
            confidence=0.0,
            success=False,
            message=f"エラーが発生しました: {str(e)}"
        )

@app.get("/faqs")
async def get_faqs():
    """
    FAQ一覧を取得
    
    Returns:
        FAQのリスト
    """
    if faq_system is None:
        raise HTTPException(status_code=503, detail="FAQシステムが利用できません")
    
    try:
        faqs = faq_system.extract_faqs_from_url()
        return {
            "success": True,
            "count": len(faqs),
            "faqs": faqs
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"FAQ取得エラー: {str(e)}")

@app.get("/faqs/search")
async def search_faqs(keyword: str):
    """
    キーワードでFAQを検索
    
    Args:
        keyword: 検索キーワード
        
    Returns:
        マッチしたFAQのリスト
    """
    if faq_system is None:
        raise HTTPException(status_code=503, detail="FAQシステムが利用できません")
    
    if not keyword.strip():
        raise HTTPException(status_code=400, detail="検索キーワードが空です")
    
    try:
        faqs = faq_system.extract_faqs_from_url()
        results = []
        keyword_lower = keyword.lower()
        
        for faq in faqs:
            question = faq.get("question", "").lower()
            answer = faq.get("answer", "").lower()
            
            if keyword_lower in question or keyword_lower in answer:
                results.append(faq)
        
        return {
            "success": True,
            "keyword": keyword,
            "count": len(results),
            "results": results
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"検索エラー: {str(e)}")

@app.get("/config")
async def get_config():
    """
    設定情報を取得
    
    Returns:
        現在の設定情報
    """
    try:
        openai_config = config_manager.get_openai_config()
        faq_config = config_manager.get_faq_config()
        system_prompt_config = config_manager.get_system_prompt_config()
        
        return {
            "success": True,
            "openai": {
                "default_model": openai_config.get("default_model"),
                "max_tokens": openai_config.get("max_tokens"),
                "temperature": openai_config.get("temperature")
            },
            "faq": {
                "default_url": faq_config.get("default_url"),
                "timeout": faq_config.get("timeout")
            },
            "system_prompt": {
                "role": system_prompt_config.get("role"),
                "rules_count": len(system_prompt_config.get("rules", []))
            },
            "api": api_config
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"設定取得エラー: {str(e)}")

@app.get("/config/reload")
async def reload_config():
    """
    設定ファイルを再読み込み
    
    Returns:
        再読み込み結果
    """
    try:
        success = config_manager.reload_config()
        if success:
            return {
                "success": True,
                "message": "設定を再読み込みしました"
            }
        else:
            raise HTTPException(status_code=500, detail="設定の再読み込みに失敗しました")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"設定再読み込みエラー: {str(e)}")

@app.get("/info")
async def get_info():
    """
    API情報を取得
    
    Returns:
        APIの設定情報
    """
    return {
        "api_name": api_config.get("title", "FAQ回答API"),
        "version": api_config.get("version", "1.0.0"),
        "default_model": faq_system.model if faq_system else None,
        "faq_url": faq_system.default_url if faq_system else None,
        "openai_configured": bool(os.getenv("OPENAI_API_KEY")),
        "config_file": config_manager.config_file
    }

if __name__ == "__main__":
    # 開発サーバーの起動
    host = api_config.get("host", "0.0.0.0")
    port = api_config.get("port", 8000)
    
    uvicorn.run(
        "api:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    ) 