#!/usr/bin/env python3
"""
Base Contract Monitor
Watches for newly deployed contracts on Base mainnet
"""

import os
import time
import json
from web3 import Web3
from datetime import datetime

# Base RPC endpoint
RPC_URL = os.getenv("BASE_RPC_URL", "https://mainnet.base.org")

def connect_base():
    """Connect to Base RPC"""
    w3 = Web3(Web3.HTTPProvider(RPC_URL))
    if not w3.is_connected():
        raise Exception("Failed to connect to Base RPC")
    return w3

def get_new_contracts(w3, block_number):
    """Scan block for new contract deployments"""
    block = w3.eth.get_block(block_number, full_transactions=True)
    contracts = []
    
    for tx in block['transactions']:
        # Contract deployment: 'to' address is None
        if tx['to'] is None:
            receipt = w3.eth.get_transaction_receipt(tx['hash'])
            if receipt['contractAddress']:
                contracts.append({
                    'address': receipt['contractAddress'],
                    'deployer': tx['from'],
                    'tx_hash': tx['hash'].hex(),
                    'block': block_number,
                    'timestamp': block['timestamp']
                })
    
    return contracts

def monitor_loop():
    """Main monitoring loop"""
    print("🔍 Starting Base contract monitor...")
    w3 = connect_base()
    print(f"✅ Connected to Base (Chain ID: {w3.eth.chain_id})")
    
    # Start from latest block
    last_block = w3.eth.block_number
    print(f"📍 Starting from block {last_block}")
    
    while True:
        try:
            current_block = w3.eth.block_number
            
            # Process new blocks
            for block_num in range(last_block + 1, current_block + 1):
                print(f"\n🔎 Scanning block {block_num}...")
                contracts = get_new_contracts(w3, block_num)
                
                if contracts:
                    print(f"🆕 Found {len(contracts)} new contract(s):")
                    for c in contracts:
                        print(f"  • {c['address']} (deployer: {c['deployer'][:10]}...)")
                        # TODO: Queue for security scan
                
                last_block = block_num
            
            # Wait before checking again (Base: ~2 sec block time)
            time.sleep(5)
            
        except KeyboardInterrupt:
            print("\n👋 Shutting down monitor...")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            time.sleep(10)  # Wait before retry

if __name__ == "__main__":
    monitor_loop()
