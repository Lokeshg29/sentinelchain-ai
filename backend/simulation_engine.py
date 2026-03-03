"""
Simulation Engine for Testing Complete Shipment Lifecycle
"""
import requests
import time
import random
from datetime import datetime
from typing import List, Dict


class SimulationEngine:
    """
    Automated simulation of shipment lifecycle for testing and demonstration
    """
    
    def __init__(self, api_base_url="http://localhost:8000"):
        self.api_base = api_base_url
        self.shipments = []
        self.session = requests.Session()
    
    def run_full_lifecycle(self, iterations=5, delay_between=3):
        """
        Simulate complete shipment lifecycle multiple times
        
        Args:
            iterations: Number of shipments to simulate
            delay_between: Seconds to wait between steps
        """
        print(f"\n{'='*60}")
        print(f"🚀 Starting Simulation: {iterations} shipments")
        print(f"{'='*60}\n")
        
        for i in range(iterations):
            print(f"\n{'─'*60}")
            print(f"📦 Simulation {i+1}/{iterations}")
            print(f"{'─'*60}")
            
            try:
                # 1. Supplier creates shipment
                shipment = self.create_shipment()
                print(f"✅ Step 1: Shipment created - {shipment['shipment_id']}")
                print(f"   Risk: {shipment['analysis']['risk_label']}")
                time.sleep(delay_between)
                
                # 2. Distributor accepts (80% chance) or rejects
                if random.random() < 0.8:
                    result = self.accept_shipment(shipment['shipment_id'])
                    print(f"✅ Step 2: Distributor accepted shipment")
                    time.sleep(delay_between)
                    
                    # 3. Carrier starts transit
                    result = self.update_status(shipment['shipment_id'], 'IN_TRANSIT')
                    print(f"🚚 Step 3: Carrier started transit")
                    print(f"   Risk: {result.get('risk_label', 'N/A')}")
                    time.sleep(delay_between)
                    
                    # 4. Random incident (20% chance)
                    if random.random() < 0.2:
                        incident = self.report_incident(shipment['shipment_id'])
                        print(f"⚠️  Step 4: Incident reported - {incident.get('incident_type')}")
                        print(f"   Risk: {incident.get('risk_label', 'N/A')}")
                        print(f"   Blockchain: {'✓' if incident.get('blockchain_logged') else '✗'}")
                        time.sleep(delay_between)
                    
                    # 5. Deliver
                    result = self.update_status(shipment['shipment_id'], 'DELIVERED')
                    print(f"📦 Step 5: Delivered successfully")
                    print(f"   Final Risk: {result.get('risk_label', 'N/A')}")
                else:
                    result = self.reject_shipment(shipment['shipment_id'])
                    print(f"❌ Step 2: Distributor rejected shipment")
                    print(f"   Reason: {result.get('reason', 'N/A')}")
                
                self.shipments.append(shipment['shipment_id'])
                
            except Exception as e:
                print(f"❌ Error in simulation {i+1}: {e}")
            
            time.sleep(delay_between)
        
        print(f"\n{'='*60}")
        print(f"✅ Simulation Complete!")
        print(f"   Total shipments: {len(self.shipments)}")
        print(f"{'='*60}\n")
        
        return self.shipments
    
    def create_shipment(self) -> Dict:
        """Create a new shipment"""
        suppliers = ["SUP001", "SUP002", "SUP003"]
        carriers = ["CAR001", "CAR002", "CAR003"]
        distributors = ["DIST001", "DIST002", "DIST003"]
        
        origins = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"]
        destinations = ["Miami", "Seattle", "Boston", "Denver", "Atlanta"]
        
        payload = {
            "supplier_id": random.choice(suppliers),
            "carrier_id": random.choice(carriers),
            "distributor_id": random.choice(distributors),
            "pickup_location": random.choice(origins),
            "delivery_location": random.choice(destinations),
            "planned_duration_hours": random.randint(24, 96),
            "billed_amount": random.randint(3000, 10000)
        }
        
        response = self.session.post(
            f"{self.api_base}/shipments/create",
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    def accept_shipment(self, shipment_id: str) -> Dict:
        """Distributor accepts shipment"""
        response = self.session.post(
            f"{self.api_base}/shipments/{shipment_id}/accept",
            headers={"X-User-Role": "distributor"}
        )
        response.raise_for_status()
        return response.json()
    
    def reject_shipment(self, shipment_id: str) -> Dict:
        """Distributor rejects shipment"""
        reasons = [
            "Quality concerns",
            "Capacity issues",
            "Pricing disagreement",
            "Timing conflict"
        ]
        
        response = self.session.post(
            f"{self.api_base}/shipments/{shipment_id}/reject",
            json={"reason": random.choice(reasons)},
            headers={"X-User-Role": "distributor"}
        )
        response.raise_for_status()
        return response.json()
    
    def update_status(self, shipment_id: str, new_status: str) -> Dict:
        """Carrier updates shipment status"""
        response = self.session.put(
            f"{self.api_base}/shipments/{shipment_id}/status",
            json={"new_status": new_status},
            headers={"X-User-Role": "carrier"}
        )
        response.raise_for_status()
        return response.json()
    
    def report_incident(self, shipment_id: str) -> Dict:
        """Report an incident"""
        incident_types = ["DELAY", "BREAKDOWN", "WEATHER", "TRAFFIC", "MECHANICAL"]
        descriptions = [
            "Vehicle breakdown on highway",
            "Severe weather delay",
            "Traffic accident causing delay",
            "Mechanical failure",
            "Road closure detour"
        ]
        
        response = self.session.post(
            f"{self.api_base}/shipments/{shipment_id}/report-incident",
            json={
                "type": random.choice(incident_types),
                "description": random.choice(descriptions)
            },
            headers={"X-User-Role": "carrier"}
        )
        response.raise_for_status()
        return response.json()
    
    def get_shipment_details(self, shipment_id: str) -> Dict:
        """Get detailed shipment information"""
        response = self.session.get(f"{self.api_base}/shipment/{shipment_id}")
        response.raise_for_status()
        return response.json()
    
    def get_recommendations(self, shipment_id: str) -> Dict:
        """Get AI recommendations for shipment"""
        response = self.session.get(
            f"{self.api_base}/shipment/{shipment_id}/recommendations"
        )
        response.raise_for_status()
        return response.json()
    
    def run_stress_test(self, num_shipments=50):
        """
        Run stress test with many concurrent shipments
        """
        print(f"\n🔥 Starting Stress Test: {num_shipments} shipments")
        print(f"{'='*60}\n")
        
        start_time = time.time()
        created = 0
        failed = 0
        
        for i in range(num_shipments):
            try:
                shipment = self.create_shipment()
                created += 1
                if (i + 1) % 10 == 0:
                    print(f"✓ Created {i+1}/{num_shipments} shipments")
            except Exception as e:
                failed += 1
                print(f"✗ Failed to create shipment {i+1}: {e}")
        
        elapsed = time.time() - start_time
        
        print(f"\n{'='*60}")
        print(f"📊 Stress Test Results:")
        print(f"   Created: {created}")
        print(f"   Failed: {failed}")
        print(f"   Time: {elapsed:.2f}s")
        print(f"   Rate: {created/elapsed:.2f} shipments/sec")
        print(f"{'='*60}\n")


def main():
    """
    Main entry point for simulation
    """
    import argparse
    
    parser = argparse.ArgumentParser(description="Supply Chain Simulation Engine")
    parser.add_argument(
        "--iterations",
        type=int,
        default=5,
        help="Number of shipments to simulate (default: 5)"
    )
    parser.add_argument(
        "--delay",
        type=int,
        default=3,
        help="Delay between steps in seconds (default: 3)"
    )
    parser.add_argument(
        "--stress",
        action="store_true",
        help="Run stress test instead of normal simulation"
    )
    parser.add_argument(
        "--stress-count",
        type=int,
        default=50,
        help="Number of shipments for stress test (default: 50)"
    )
    parser.add_argument(
        "--api-url",
        type=str,
        default="http://localhost:8000",
        help="API base URL (default: http://localhost:8000)"
    )
    
    args = parser.parse_args()
    
    sim = SimulationEngine(api_base_url=args.api_url)
    
    try:
        if args.stress:
            sim.run_stress_test(num_shipments=args.stress_count)
        else:
            sim.run_full_lifecycle(
                iterations=args.iterations,
                delay_between=args.delay
            )
    except KeyboardInterrupt:
        print("\n\n⚠️  Simulation interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Simulation failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
