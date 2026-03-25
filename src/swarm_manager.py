import asyncio
from dataclasses import dataclass
from typing import Dict, Set, Optional
import time

@dataclass
class Node:
    id: str
    last_heartbeat: float
    address: str
    capabilities: Set[str]
    status: str = 'active'

class SwarmManager:
    def __init__(self, heartbeat_interval: int = 30):
        self.nodes: Dict[str, Node] = {}
        self.heartbeat_interval = heartbeat_interval
        self.leader_id: Optional[str] = None

    async def register_node(self, node_id: str, address: str, capabilities: Set[str]) -> None:
        self.nodes[node_id] = Node(
            id=node_id,
            last_heartbeat=time.time(),
            address=address,
            capabilities=capabilities
        )
        await self._rebalance_mesh()

    async def heartbeat(self, node_id: str) -> None:
        if node_id in self.nodes:
            self.nodes[node_id].last_heartbeat = time.time()
        else:
            raise ValueError(f'Unknown node {node_id}')

    async def _rebalance_mesh(self) -> None:
        # Remove stale nodes
        current_time = time.time()
        stale_nodes = [
            node_id for node_id, node in self.nodes.items()
            if current_time - node.last_heartbeat > self.heartbeat_interval * 2
        ]
        
        for node_id in stale_nodes:
            self.nodes[node_id].status = 'inactive'

        # Select new leader if needed
        if not self.leader_id or self.leader_id in stale_nodes:
            active_nodes = [n for n in self.nodes.values() if n.status == 'active']
            if active_nodes:
                self.leader_id = max(active_nodes, key=lambda x: len(x.capabilities)).id

    async def get_node_status(self, node_id: str) -> dict:
        if node_id not in self.nodes:
            raise ValueError(f'Unknown node {node_id}')
        
        node = self.nodes[node_id]
        return {
            'id': node.id,
            'status': node.status,
            'capabilities': list(node.capabilities),
            'is_leader': node.id == self.leader_id,
            'last_heartbeat': node.last_heartbeat
        }

    async def get_mesh_status(self) -> dict:
        return {
            'total_nodes': len(self.nodes),
            'active_nodes': len([n for n in self.nodes.values() if n.status == 'active']),
            'leader_id': self.leader_id,
            'nodes': [
                await self.get_node_status(node_id) for node_id in self.nodes
            ]
        }

    async def monitor_mesh(self):
        while True:
            await self._rebalance_mesh()
            await asyncio.sleep(self.heartbeat_interval)
