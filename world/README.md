# ArcEngine World Data

This directory contains the world graph used by ArcEngine.

## Files

### world.json
The primary world graph file. Contains all nodes, characters, story arcs, and 
branching choices.

## Editing the World

You can add new nodes by editing `world.json` directly. Each node must follow the 
ArcEngine world graph specification.

## Recommended Workflow

1. Create characters first
2. Add story arcs that connect characters
3. Add locations and events as needed
4. Link nodes with choices
5. Test traversal in the Gradio UI

ArcEngine worlds grow organically. Start small and expand as needed.
