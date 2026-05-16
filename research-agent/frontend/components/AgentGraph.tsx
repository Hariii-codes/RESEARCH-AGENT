'use client';

import React, { useEffect, useState } from 'react';
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  Node,
  Edge,
  NodeTypes,
  Position,
} from 'reactflow';
import 'reactflow/dist/style.css';
import { ResearchNode, ResearchEdge } from '@/lib/types';

// Custom node component
const CustomNode: React.FC<{ data: ResearchNode['data'] }> = ({ data }) => {
  const getStatusColor = () => {
    switch (data.status) {
      case 'running':
        return 'bg-blue-500 border-blue-400 animate-pulse';
      case 'done':
        return 'bg-green-500 border-green-400';
      case 'error':
        return 'bg-red-500 border-red-400';
      default:
        return 'bg-gray-700 border-gray-600';
    }
  };

  return (
    <div className={`px-4 py-2 rounded-lg border-2 shadow-lg ${getStatusColor()} min-w-[140px] text-center`}>
      <div className="font-semibold text-white text-sm">{data.label}</div>
      {data.message && (
        <div className="text-xs text-gray-200 mt-1 truncate">{data.message}</div>
      )}
    </div>
  );
};

const nodeTypes: NodeTypes = {
  custom: CustomNode,
};

interface AgentGraphProps {
  events: Array<{ node: string; status: string; message?: string }>;
}

export default function AgentGraph({ events }: AgentGraphProps) {
  const [nodes, setNodes] = useState<ResearchNode[]>([]);
  const [edges, setEdges] = useState<ResearchEdge[]>([]);

  useEffect(() => {
    // Define node positions
    const nodePositions: Record<string, { x: number; y: number }> = {
      planner_node: { x: 250, y: 0 },
      search_node: { x: 250, y: 150 },
      extractor_node: { x: 250, y: 300 },
      synthesizer_node: { x: 250, y: 450 },
      critic_node: { x: 250, y: 600 },
      reporter_node: { x: 250, y: 750 },
    };

    // Create initial nodes
    const initialNodes: ResearchNode[] = [
      {
        id: 'planner_node',
        type: 'custom',
        data: { label: 'Planner', status: 'idle' },
        position: nodePositions.planner_node,
      },
      {
        id: 'search_node',
        type: 'custom',
        data: { label: 'Search', status: 'idle' },
        position: nodePositions.search_node,
      },
      {
        id: 'extractor_node',
        type: 'custom',
        data: { label: 'Extractor', status: 'idle' },
        position: nodePositions.extractor_node,
      },
      {
        id: 'synthesizer_node',
        type: 'custom',
        data: { label: 'Synthesizer', status: 'idle' },
        position: nodePositions.synthesizer_node,
      },
      {
        id: 'critic_node',
        type: 'custom',
        data: { label: 'Critic', status: 'idle' },
        position: nodePositions.critic_node,
      },
      {
        id: 'reporter_node',
        type: 'custom',
        data: { label: 'Reporter', status: 'idle' },
        position: nodePositions.reporter_node,
      },
    ];

    // Create edges
    const initialEdges: ResearchEdge[] = [
      // Linear flow
      { id: 'e1', source: 'planner_node', target: 'search_node' },
      { id: 'e2', source: 'search_node', target: 'extractor_node' },
      { id: 'e3', source: 'extractor_node', target: 'synthesizer_node' },
      { id: 'e4', source: 'synthesizer_node', target: 'critic_node' },
      { id: 'e5', source: 'critic_node', target: 'reporter_node' },
      // Re-plan edge (dashed)
      {
        id: 'e6',
        source: 'critic_node',
        target: 'planner_node',
        type: 'straight',
        animated: false,
        style: { strokeDasharray: '5,5', stroke: '#f59e0b' },
        label: 're-plan',
      },
    ];

    setNodes(initialNodes);
    setEdges(initialEdges);
  }, []);

  // Update node statuses based on events
  useEffect(() => {
    if (events.length === 0) return;

    setNodes((prevNodes) =>
      prevNodes.map((node) => {
        // Find the most recent event for this node
        const relevantEvents = events.filter((e) => e.node === node.id);
        if (relevantEvents.length === 0) return node;

        const latestEvent = relevantEvents[relevantEvents.length - 1];
        return {
          ...node,
          data: {
            ...node.data,
            status: latestEvent.status as 'idle' | 'running' | 'done' | 'error',
            message: latestEvent.message,
          },
        };
      })
    );
  }, [events]);

  return (
    <div className="w-full h-full">
      <ReactFlow
        nodes={nodes as Node[]}
        edges={edges as Edge[]}
        nodeTypes={nodeTypes}
        fitView
        attributionPosition="bottom-left"
      >
        <Background />
        <Controls />
        <MiniMap
          nodeColor={(node) => {
            const status = (node.data as { status: string }).status;
            switch (status) {
              case 'running': return '#3b82f6';
              case 'done': return '#22c55e';
              case 'error': return '#ef4444';
              default: return '#374151';
            }
          }}
        />
      </ReactFlow>
    </div>
  );
}
