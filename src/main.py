import os
import sys
import time

from dsoe.core import SwarmManager
from dsoe.protocols import DecentralizedGovernanceProtocol
from dsoe.agents import ScrapingAgent

def main():
    """Main entry point for the Decentralized Swarm Orchestration Engine."""
    # Initialize the SwarmManager
    swarm_manager = SwarmManager()

    # Deploy a decentralized governance protocol
    governance_protocol = DecentralizedGovernanceProtocol(swarm_manager)
    governance_protocol.start()

    # Deploy a scraping swarm
    scraping_swarm = swarm_manager.create_swarm(ScrapingAgent, size=100)
    scraping_swarm.start()

    # Monitor and coordinate the swarm
    while True:
        swarm_manager.monitor()
        time.sleep(5)

if __name__ == "__main__":
    main()