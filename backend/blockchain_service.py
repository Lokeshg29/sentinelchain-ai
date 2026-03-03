"""
Algorand Blockchain Service for Supply Chain Risk Passport
Production-ready integration with fault-tolerant design
"""

from algosdk import mnemonic, account, logic
from algosdk.v2client import algod
from algosdk.abi import Contract
from algosdk.atomic_transaction_composer import (
    AtomicTransactionComposer,
    AccountTransactionSigner,
)
import hashlib
import json
import os
from typing import Optional, Dict, Any
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class BlockchainService:
    """
    Production blockchain service for Algorand integration.
    
    Key Features:
    - Only logs HIGH risk events (risk_level == 2)
    - Fault-tolerant: blockchain failure doesn't break system
    - Optimized reads using direct box access (FREE)
    - Environment-based configuration
    """
    
    def __init__(self):
        try:
            # Configuration from environment variables
            self.app_id = int(os.getenv("ALGORAND_APP_ID", "756429726"))
            self.algod_address = os.getenv("ALGORAND_ALGOD_ADDRESS", "https://testnet-api.algonode.cloud")
            self.algod_token = os.getenv("ALGORAND_ALGOD_TOKEN", "")
            self.creator_mnemonic = os.getenv("ALGORAND_MNEMONIC")
            self.network = os.getenv("ALGORAND_NETWORK", "testnet")
            
            # Validate configuration
            if not self.creator_mnemonic:
                print("⚠️ [Blockchain] ALGORAND_MNEMONIC not set - blockchain logging disabled")
                self.enabled = False
                return
            
            # Initialize clients
            self.algod_client = algod.AlgodClient(self.algod_token, self.algod_address)
            self.app_address = logic.get_application_address(self.app_id)
            
            # Load contract spec
            self.contract = self._load_contract()
            
            # Account setup
            self.creator_sk = mnemonic.to_private_key(self.creator_mnemonic)
            self.creator_address = account.address_from_private_key(self.creator_sk)
            self.signer = AccountTransactionSigner(self.creator_sk)
            
            self.enabled = True
            print(f"✅ [Blockchain] Connected to Algorand {self.network.upper()} - App ID: {self.app_id}")
            
        except Exception as e:
            print(f"⚠️ [Blockchain] Initialization failed: {e}")
            print("[Blockchain] System will continue without blockchain logging")
            self.enabled = False
    
    def _load_contract(self) -> Contract:
        """Load ARC56 contract specification"""
        # Try multiple possible paths
        possible_paths = [
            "contracts/RiskPassportApp.arc56.json",
            "../contracts/RiskPassportApp.arc56.json",
            "../../contracts/RiskPassportApp.arc56.json"
        ]
        
        for spec_path in possible_paths:
            if os.path.exists(spec_path):
                with open(spec_path, 'r') as f:
                    arc56_spec = json.load(f)
                
                # Convert to ABI Contract
                contract_dict = {
                    "name": arc56_spec["name"],
                    "methods": [],
                    "networks": {}
                }
                
                for method in arc56_spec["methods"]:
                    if method["name"] in ["log_risk", "get_latest_risk"]:
                        abi_method = {
                            "name": method["name"],
                            "args": [{"type": arg["type"], "name": arg["name"]} for arg in method["args"]],
                            "returns": method["returns"]
                        }
                        contract_dict["methods"].append(abi_method)
                
                return Contract.from_json(json.dumps(contract_dict))
        
        raise FileNotFoundError("RiskPassportApp.arc56.json not found")
    
    @staticmethod
    def generate_shipment_hash(shipment_id: str) -> bytes:
        """Generate SHA256 hash from shipment ID"""
        return hashlib.sha256(shipment_id.encode()).digest()
    
    def should_log(self, risk_level: int) -> bool:
        """
        Determine if event should be logged to blockchain.
        ONLY HIGH risk events (risk_level == 2) are logged.
        """
        return self.enabled and risk_level == 2
    
    def log_risk(
        self,
        shipment_id: str,
        risk_level: int,
        cause_code: int
    ) -> Dict[str, Any]:
        """
        Log HIGH risk event to Algorand blockchain.
        
        Args:
            shipment_id: Unique shipment identifier
            risk_level: 0=LOW, 1=MEDIUM, 2=HIGH
            cause_code: 1-6 (see CAUSE_CODES mapping)
        
        Returns:
            Dict with blockchain logging result (fault-tolerant)
        """
        # Check if should log
        if not self.should_log(risk_level):
            return {
                'blockchain_logged': False,
                'blockchain_tx_id': None,
                'blockchain_event_count': 0,
                'explorer_url': None,
                'reason': 'Not HIGH risk or blockchain disabled'
            }
        
        try:
            # Validate inputs
            if risk_level not in [0, 1, 2]:
                raise ValueError(f"Invalid risk_level: {risk_level}")
            
            if cause_code not in [1, 2, 3, 4, 5, 6]:
                raise ValueError(f"Invalid cause_code: {cause_code}")
            
            # Generate shipment hash
            shipment_hash = self.generate_shipment_hash(shipment_id)
            
            # Create transaction
            sp = self.algod_client.suggested_params()
            atc = AtomicTransactionComposer()
            
            log_risk_method = self.contract.get_method_by_name("log_risk")
            
            atc.add_method_call(
                app_id=self.app_id,
                method=log_risk_method,
                sender=self.creator_address,
                sp=sp,
                signer=self.signer,
                method_args=[shipment_hash, risk_level, cause_code],
                boxes=[(self.app_id, shipment_hash)],
            )
            
            # Execute transaction
            result = atc.execute(self.algod_client, 4)
            tx_id = result.tx_ids[0]
            
            # Get event count from blockchain
            event_count = self._get_event_count(shipment_id)
            
            # Get explorer URL
            explorer_base = "https://testnet.algoexplorer.io" if self.network == "testnet" else "https://algoexplorer.io"
            explorer_url = f"{explorer_base}/tx/{tx_id}"
            
            print(f"✅ [Blockchain] Logged {shipment_id} | TX: {tx_id} | Risk: {risk_level}")
            
            return {
                'blockchain_logged': True,
                'blockchain_tx_id': tx_id,
                'blockchain_event_count': event_count,
                'explorer_url': explorer_url,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            # FAULT-TOLERANT: Log error but don't break system
            print(f"⚠️ [Blockchain] Failed to log {shipment_id}: {e}")
            return {
                'blockchain_logged': False,
                'blockchain_tx_id': None,
                'blockchain_event_count': 0,
                'explorer_url': None,
                'error': str(e)
            }
    
    def verify_risk(self, shipment_id: str) -> Dict[str, Any]:
        """
        Verify risk data using optimized direct box read (FREE, no transaction cost).
        
        Args:
            shipment_id: Unique shipment identifier
        
        Returns:
            Dict with risk data or not_verified status
        """
        if not self.enabled:
            return {
                'blockchain_verified': False,
                'shipment_id': shipment_id,
                'reason': 'Blockchain disabled'
            }
        
        shipment_hash = self.generate_shipment_hash(shipment_id)
        
        try:
            # Direct box read - NO TRANSACTION REQUIRED
            box_response = self.algod_client.application_box_by_name(
                self.app_id,
                shipment_hash
            )
            
            # Parse box value (24 bytes: 8 + 8 + 8)
            import base64
            box_value_b64 = box_response['value']
            box_value = base64.b64decode(box_value_b64)
            
            # Decode: [risk_level(8) | cause_code(8) | event_count(8)]
            risk_level = int.from_bytes(box_value[0:8], byteorder='big')
            cause_code = int.from_bytes(box_value[8:16], byteorder='big')
            event_count = int.from_bytes(box_value[16:24], byteorder='big')
            
            # Map to human-readable
            risk_map = {0: "LOW", 1: "MEDIUM", 2: "HIGH"}
            cause_map = {
                1: "DELAY",
                2: "ROUTE_DEVIATION",
                3: "PAYMENT_ANOMALY",
                4: "TEMP_BREACH",
                5: "VEHICLE_BREAKDOWN",
                6: "DRIVER_REST_DELAY"
            }
            
            explorer_base = "https://testnet.algoexplorer.io" if self.network == "testnet" else "https://algoexplorer.io"
            
            return {
                'blockchain_verified': True,
                'shipment_id': shipment_id,
                'risk_level': risk_level,
                'risk_level_name': risk_map.get(risk_level, "UNKNOWN"),
                'cause_code': cause_code,
                'cause_code_name': cause_map.get(cause_code, "UNKNOWN"),
                'event_count': event_count,
                'explorer_url': f"{explorer_base}/application/{self.app_id}"
            }
            
        except Exception as e:
            # Box doesn't exist - shipment not logged
            return {
                'blockchain_verified': False,
                'shipment_id': shipment_id,
                'reason': 'Not found on blockchain'
            }
    
    def _get_event_count(self, shipment_id: str) -> int:
        """Get event count for a shipment from blockchain"""
        try:
            result = self.verify_risk(shipment_id)
            return result.get('event_count', 0)
        except:
            return 0
    
    def get_stats(self) -> Dict[str, Any]:
        """Get blockchain service statistics"""
        if not self.enabled:
            return {
                'enabled': False,
                'status': 'disabled'
            }
        
        try:
            app_info = self.algod_client.application_info(self.app_id)
            account_info = self.algod_client.account_info(self.app_address)
            
            return {
                'enabled': True,
                'app_id': self.app_id,
                'app_address': self.app_address,
                'creator': app_info['params']['creator'],
                'balance': account_info['amount'] / 1_000_000,
                'network': self.network,
                'status': 'operational'
            }
        except Exception as e:
            return {
                'enabled': True,
                'app_id': self.app_id,
                'status': 'error',
                'error': str(e)
            }


# Global blockchain service instance
blockchain_service = BlockchainService()
