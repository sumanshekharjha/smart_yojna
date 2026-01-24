from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging
import os
from pathlib import Path
from dotenv import load_dotenv

from brain import ChatBot 
from blockchain import BlockchainVerification

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Government Schemes AI Chatbot",
    description="AI-powered chatbot with blockchain verification",
    version="2.0.0"
)

# CORS middleware
allowed_origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:8000,http://localhost:8000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
    allow_credentials=True,
)

# Serve static files (Frontend)
frontend_path = Path(__file__).parent.parent / "Frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path), html=True), name="frontend")
    logger.info(f"📁 Serving frontend from: {frontend_path}")

# Initialize bot and blockchain
bot = ChatBot()
blockchain = BlockchainVerification()

class UserQuery(BaseModel):
    user_id: str
    message: str

class TransactionQuery(BaseModel):
    tx_hash: str

@app.on_event("startup")
async def startup_event():
    """Initialize system on startup"""
    logger.info("=" * 60)
    logger.info("🚀 System Starting...")
    logger.info("=" * 60)
    logger.info("✅ AI Brain: Ready")
    logger.info("✅ Blockchain: Initialized")
    
    # Verify blockchain integrity
    if blockchain.verify_chain_integrity():
        logger.info("✅ Blockchain: Integrity Verified")
    
    chain_info = blockchain.get_chain_info()
    logger.info(f"📊 Blockchain Stats:")
    logger.info(f"   - Network: {chain_info['network']}")
    logger.info(f"   - Blocks: {chain_info['blocks']}")
    logger.info(f"   - Transactions: {chain_info['confirmed_transactions']}")
    logger.info("=" * 60)

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "Government Schemes AI Chatbot",
        "version": "2.0.0",
        "blockchain": blockchain.get_chain_info()
    }

@app.post("/chat")
async def chat_endpoint(query: UserQuery):
    """Main chat endpoint with blockchain verification"""
    try:
        user_id = query.user_id
        user_text = query.message

        logger.info(f"📨 Message from {user_id}: {user_text[:50]}...")

        # Get AI response
        ai_response = bot.get_response(user_id, user_text)

        # Verify on blockchain
        verification_msg = blockchain.verify_interaction(user_id, ai_response)

        logger.info(f"✅ Response sent to {user_id}")

        return {
            "reply": ai_response,
            "verification": verification_msg,
            "timestamp": blockchain.chain[-1]['timestamp'] if blockchain.chain else None
        }

    except Exception as e:
        logger.error(f"❌ Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/blockchain/info")
async def blockchain_info():
    """Get blockchain statistics"""
    try:
        info = blockchain.get_chain_info()
        return {
            "success": True,
            "data": info
        }
    except Exception as e:
        logger.error(f"Error getting blockchain info: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/blockchain/transaction")
async def get_transaction(query: TransactionQuery):
    """Look up a transaction by hash"""
    try:
        tx = blockchain.get_transaction(query.tx_hash)
        
        if tx:
            return {
                "success": True,
                "data": tx
            }
        else:
            raise HTTPException(status_code=404, detail="Transaction not found")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving transaction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/blockchain/user/{user_id}")
async def get_user_history(user_id: str):
    """Get all blockchain transactions for a user"""
    try:
        history = blockchain.get_user_history(user_id)
        
        return {
            "success": True,
            "user_id": user_id,
            "transaction_count": len(history),
            "transactions": history
        }
        
    except Exception as e:
        logger.error(f"Error retrieving user history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/blockchain/verify")
async def verify_blockchain():
    """Verify entire blockchain integrity"""
    try:
        is_valid = blockchain.verify_chain_integrity()
        
        return {
            "success": True,
            "blockchain_valid": is_valid,
            "message": "Blockchain integrity verified" if is_valid else "Blockchain integrity compromised"
        }
        
    except Exception as e:
        logger.error(f"Error verifying blockchain: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_stats():
    """Get overall system statistics"""
    try:
        chain_info = blockchain.get_chain_info()
        
        return {
            "success": True,
            "stats": {
                "total_users": len(bot.user_sessions),
                "active_sessions": len(bot.user_sessions),
                "blockchain": chain_info,
                "schemes_loaded": len(bot.df) if not bot.df.empty else 0
            }
        }
        
    except Exception as e:
        logger.error(f"Error getting stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    logger.info("🔥 Starting server...")
    host = os.getenv("SERVER_HOST", "0.0.0.0")
    port = int(os.getenv("SERVER_PORT", 8000))
    reload = False
    
    logger.info(f"🌐 Server will listen on {host}:{port}")
    logger.info(f"📝 Environment: {os.getenv('ENVIRONMENT', 'development')}")
    
    uvicorn.run(
        "server:app", 
        host=host, 
        port=port, 
        reload=reload,
        log_level="info"
    )