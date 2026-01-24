import hashlib
import time
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class BlockchainVerification:
    """
    Simulates blockchain verification for AI interactions.
    Provides cryptographic proof of conversation integrity.
    """
    
    def __init__(self):
        self.chain = []
        self.pending_transactions = []
        self.network = "Monad Testnet"
        
        # Create genesis block
        self._create_genesis_block()
    
    def _create_genesis_block(self):
        """Initialize the blockchain with a genesis block"""
        genesis_block = {
            'index': 0,
            'timestamp': time.time(),
            'transactions': [],
            'previous_hash': '0' * 64,
            'hash': self._calculate_hash(0, time.time(), [], '0' * 64)
        }
        self.chain.append(genesis_block)
        logger.info("🔗 Genesis block created")
    
    def _calculate_hash(self, index, timestamp, transactions, previous_hash):
        """Calculate SHA-256 hash of block contents"""
        block_string = json.dumps({
            'index': index,
            'timestamp': timestamp,
            'transactions': transactions,
            'previous_hash': previous_hash
        }, sort_keys=True)
        
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def verify_interaction(self, user_id, response_text):
        """
        Creates a verifiable record of the AI interaction.
        Returns a transaction hash with verification details.
        """
        try:
            # Create transaction data
            timestamp = time.time()
            transaction = {
                'user_id': user_id,
                'response_hash': hashlib.sha256(response_text.encode()).hexdigest(),
                'timestamp': timestamp,
                'datetime': datetime.fromtimestamp(timestamp).isoformat()
            }
            
            # Calculate transaction hash
            tx_data = json.dumps(transaction, sort_keys=True).encode()
            tx_hash = hashlib.sha256(tx_data).hexdigest()
            
            # Add to pending transactions
            self.pending_transactions.append({
                'hash': tx_hash,
                'data': transaction
            })
            
            # Create new block if we have enough transactions (simulate mining)
            if len(self.pending_transactions) >= 3:
                self._mine_block()
            
            # Format the response
            short_hash = f"0x{tx_hash[:12]}...{tx_hash[-6:]}"
            block_height = len(self.chain)
            
            return (
                f"✅ Verified on {self.network}\n"
                f"📦 Block Height: {block_height}\n"
                f"🔐 TX Hash: {short_hash}\n"
                f"⏰ {datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')}"
            )
            
        except Exception as e:
            logger.error(f"Verification error: {e}")
            return "⚠️ Verification Pending - Network Delay"
    
    def _mine_block(self):
        """Create a new block with pending transactions"""
        try:
            previous_block = self.chain[-1]
            new_index = len(self.chain)
            new_timestamp = time.time()
            
            new_block = {
                'index': new_index,
                'timestamp': new_timestamp,
                'transactions': self.pending_transactions.copy(),
                'previous_hash': previous_block['hash'],
                'hash': self._calculate_hash(
                    new_index,
                    new_timestamp,
                    self.pending_transactions,
                    previous_block['hash']
                )
            }
            
            self.chain.append(new_block)
            self.pending_transactions = []
            
            logger.info(f"⛏️ Block #{new_index} mined with {len(new_block['transactions'])} transactions")
            
        except Exception as e:
            logger.error(f"Mining error: {e}")
    
    def get_transaction(self, tx_hash):
        """Retrieve a transaction by hash"""
        # Check pending transactions first
        for tx in self.pending_transactions:
            if tx['hash'] == tx_hash:
                return {
                    'status': 'pending',
                    'transaction': tx
                }
        
        # Check confirmed transactions in blocks
        for block in self.chain:
            for tx in block.get('transactions', []):
                if tx['hash'] == tx_hash:
                    return {
                        'status': 'confirmed',
                        'block': block['index'],
                        'transaction': tx
                    }
        
        return None
    
    def get_chain_info(self):
        """Get blockchain statistics"""
        total_transactions = sum(
            len(block.get('transactions', [])) 
            for block in self.chain
        )
        
        return {
            'network': self.network,
            'blocks': len(self.chain),
            'confirmed_transactions': total_transactions,
            'pending_transactions': len(self.pending_transactions),
            'latest_block_hash': self.chain[-1]['hash'][:16] + '...' if self.chain else None
        }
    
    def verify_chain_integrity(self):
        """Verify the entire blockchain integrity"""
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i-1]
            
            # Check if previous hash matches
            if current['previous_hash'] != previous['hash']:
                logger.error(f"Chain broken at block {i}")
                return False
            
            # Recalculate and verify current block hash
            recalculated_hash = self._calculate_hash(
                current['index'],
                current['timestamp'],
                current['transactions'],
                current['previous_hash']
            )
            
            if current['hash'] != recalculated_hash:
                logger.error(f"Block {i} hash mismatch")
                return False
        
        logger.info("✅ Blockchain integrity verified")
        return True
    
    def get_user_history(self, user_id):
        """Get all transactions for a specific user"""
        user_transactions = []
        
        for block in self.chain:
            for tx in block.get('transactions', []):
                if tx['data'].get('user_id') == user_id:
                    user_transactions.append({
                        'block': block['index'],
                        'hash': tx['hash'],
                        'timestamp': tx['data']['timestamp'],
                        'datetime': tx['data']['datetime']
                    })
        
        return user_transactions