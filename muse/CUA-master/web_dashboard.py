#!/usr/bin/env python3
"""
LangGraph System Web Dashboard
A beautiful web interface to showcase and interact with the unified LangGraph application
"""

import asyncio
import logging
import os
import time
import threading
from datetime import datetime
from typing import Dict, List
from concurrent.futures import ThreadPoolExecutor

from flask import Flask, render_template, request, jsonify, session
from flask_socketio import SocketIO, emit
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import the main application
from main_app import UnifiedLangGraphApp

# Import MCP manager
try:
    from mcp_manager import MCPManager
    mcp_manager = MCPManager()
    logger.info("MCP Manager v2 initialized for web dashboard")
except ImportError as e:
    logger.warning(f"MCP Manager could not be imported: {e}")
    mcp_manager = None
except Exception as e:
    logger.error(f"Error initializing MCP Manager: {e}")
    mcp_manager = None

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global storage for app instances (in production, use Redis or similar)
app_instances: Dict[str, UnifiedLangGraphApp] = {}
conversation_histories: Dict[str, List[Dict]] = {}
session_last_activity: Dict[str, datetime] = {}

# Global async event loop and executor for handling async operations
_async_loop = None
_async_thread = None
_executor = ThreadPoolExecutor(max_workers=4)

# In-memory store for predefined and custom MCP server configurations
# This would be in a database in a real application
MCP_SERVER_DEFINITIONS = {
    "blender": {
        "name": "Blender",
        "description": "3D modeling and animation with Blender integration",
        "category": "3D",
        "icon": "fas fa-cube",
        "predefined": True,
        "config": {
            "transport": "stdio",
            "command": "uvx",
            "args": ["blender-mcp"]
        }
    },
    "freecad": {
        "name": "FreeCAD",
        "description": "Open-source 3D parametric modeler with CAD capabilities",
        "category": "3D",
        "icon": "fas fa-drafting-compass",
        "predefined": True,
        "config": {
            "transport": "stdio",
            "command": "uv",
            "args": [ "--directory",
        "/home/ayman/Documents/freecad-mcp/",
        "run",
        "freecad-mcp"]
        }
    },
    "filesystem": {
        "name": "File System",
        "description": "Read, write, and manage files and directories",
        "category": "System",
        "icon": "fas fa-folder",
        "predefined": True,
        "config": {
            "transport": "stdio",
            "command": "docker",
            "args": [
                "run",
                "-i",
                "--rm",
                "--mount", "type=bind,src=/home/ayman/Documents/demo-mcp,dst=/projects/demo-mcp",
        "mcp/filesystem",
        "/projects"
      ]
        }
    },
    "sqlite": {
        "name": "SQLite",
        "description": "Interact with SQLite databases - read, write, and query data",
        "category": "Database",
        "icon": "fas fa-database",
        "predefined": True,
        "config": {
            "transport": "stdio",
            "command": "uvx",
            "args": ["mcp-server-sqlite", "--db-path", "/tmp/example.db"]
        }
    },
    "git": {
        "name": "Git",
        "description": "Version control with Git - commit, push, pull, and manage repositories",
        "category": "Development",
        "icon": "fab fa-git-alt",
        "predefined": True,
        "config": {
            "transport": "stdio",
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-git"]
        }
    },
    "github": {
        "name": "GitHub",
        "description": "Interact with GitHub repositories, issues, and pull requests",
        "category": "Development",
        "icon": "fab fa-github",
        "predefined": True,
        "config": {
            "transport": "stdio",
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-github"]
        }
    },
    "postgres": {
        "name": "PostgreSQL",
        "description": "Connect to and interact with PostgreSQL databases",
        "category": "Database",
        "icon": "fas fa-server",
        "predefined": True,
        "config": {
            "transport": "stdio",
            "command": "uvx",
            "args": ["mcp-server-postgres"]
        }
    },
    "brave-search": {
        "name": "Brave Search",
        "description": "Web search using Brave Search API",
        "category": "Search",
        "icon": "fas fa-search",
        "predefined": True,
        "config": {
            "transport": "stdio",
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-brave-search"]
        }
    },
    "github":{
        "name": "GitHub",
        "description": "Interact with GitHub repositories, issues, and pull requests",
        "category": "Development",
        "icon": "fab fa-github",
        "predefined": True,
        "config": {
            "transport": "streamable_http",
             "url": "https://api.githubcopilot.com/mcp/",
             "headers": {
                "Authorization": f"Bearer {os.getenv('GITHUB_PAT')}"
             }
        }

    },
    "aws": {
        "name": "AWS",
        "description": "Amazon Web Services integration for cloud resources",
        "category": "Cloud",
        "icon": "fab fa-aws",
        "predefined": True,
        "config": {
            "transport": "stdio",
            "command": "uvx",
            "args": ["awslabs.cfn-mcp-server@latest"],
            "env": {
        "FASTMCP_LOG_LEVEL": "ERROR",
        # "AWS_DOCUMENTATION_PARTITION": "aws"
        "AWS_PROFILE": "default"
      },
        }
    },
    "docker": {
        "name": "Docker",
        "description": "Manage Docker containers, images, and services",
        "category": "Development",
        "icon": "fab fa-docker",
        "predefined": True,
        "config": {
            "transport": "stdio",
            "command": "uvx",
            "args": ["mcp-server-docker"]
        }
    },
    "kubernetes": {
        "name": "Kubernetes",
        "description": "Kubernetes cluster management and deployment",
        "category": "Cloud",
        "icon": "fas fa-dharmachakra",
        "predefined": True,
        "config": {
            "transport": "stdio",
            "command": "uvx",
            "args": ["mcp-server-kubernetes"]
        }
    },
    "memory": {
        "name": "Memory",
        "description": "Persistent memory for AI conversations and context",
        "category": "AI",
        "icon": "fas fa-memory",
        "predefined": True,
        "config": {
            "transport": "stdio",
            "command": "npx",
            "args": ["-y", "@modelcontextprotocol/server-memory"]
        }
    },
    # Add other predefined servers here as needed
}

def start_async_loop():
    """Start a dedicated async event loop in a separate thread."""
    global _async_loop, _async_thread

    def run_loop():
        global _async_loop
        _async_loop = asyncio.new_event_loop()
        asyncio.set_event_loop(_async_loop)
        try:
            _async_loop.run_forever()
        finally:
            _async_loop.close()

    _async_thread = threading.Thread(target=run_loop, daemon=True)
    _async_thread.start()

    # Wait for the loop to be ready
    while _async_loop is None:
        time.sleep(0.01)

def run_async_task(coro):
    """Run an async coroutine in the dedicated event loop."""
    if _async_loop is None:
        start_async_loop()

    future = asyncio.run_coroutine_threadsafe(coro, _async_loop)
    return future.result(timeout=60)  # 60 second timeout

# Start the async loop when the module is imported
start_async_loop()

def cleanup_old_sessions():
    """Clean up sessions that haven't been active for more than 1 hour."""
    try:
        current_time = datetime.now()
        sessions_to_remove = []

        for session_id, last_activity in session_last_activity.items():
            if (current_time - last_activity).total_seconds() > 3600:  # 1 hour
                sessions_to_remove.append(session_id)

        for session_id in sessions_to_remove:
            if session_id in app_instances:
                del app_instances[session_id]
            if session_id in conversation_histories:
                del conversation_histories[session_id]
            if session_id in session_last_activity:
                del session_last_activity[session_id]

        if sessions_to_remove:
            logger.info(f"Cleaned up {len(sessions_to_remove)} inactive sessions")

    except Exception as e:
        logger.error(f"Error cleaning up sessions: {e}")

def get_or_create_session():
    """Get or create a session ID and corresponding app instance."""
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
        session['created_at'] = datetime.now().isoformat()

    session_id = session['session_id']

    # Update last activity
    session_last_activity[session_id] = datetime.now()

    if session_id not in app_instances:
        try:
            app_instances[session_id] = UnifiedLangGraphApp(session_id=session_id, mcp_manager=mcp_manager)
            conversation_histories[session_id] = []
            logger.info(f"Created new app instance for session: {session_id}")
        except Exception as e:
            logger.error(f"Error creating app instance: {e}")
            # Return a default session if creation fails
            session_id = "default"
            if session_id not in app_instances:
                app_instances[session_id] = UnifiedLangGraphApp(session_id=session_id, mcp_manager=mcp_manager)
                conversation_histories[session_id] = []

    # Periodic cleanup (every 100 requests)
    if len(session_last_activity) % 100 == 0:
        cleanup_old_sessions()

    return session_id, app_instances[session_id]

@app.route('/')
def dashboard():
    """Main dashboard page."""
    session_id, app_instance = get_or_create_session()

    # Get tool information
    tools_info = []
    for tool in app_instance.tools:
        tools_info.append({
            'name': tool.name,
            'description': tool.description,
            'args': list(tool.args.keys()) if hasattr(tool, 'args') else []
        })

    return render_template('dashboard.html',
                         session_id=session_id,
                         tools_count=len(tools_info),
                         tools=tools_info,
                         conversation_history=conversation_histories.get(session_id, []))

@app.route('/api/chat', methods=['POST'])
def chat_api():
    """API endpoint for chat interactions."""
    try:
        data = request.get_json()
        user_input = data.get('message', '').strip()

        if not user_input:
            return jsonify({'error': 'Message cannot be empty'}), 400

        session_id, app_instance = get_or_create_session()

        # Add user message to history
        user_message = {
            'type': 'user',
            'content': user_input,
            'timestamp': datetime.now().isoformat()
        }
        conversation_histories[session_id].append(user_message)

        # Process the message using the persistent event loop
        start_time = time.time()

        async def run_graph():
            """Run the graph asynchronously."""
            try:
                events = []
                async for event in app_instance.graph.astream(
                    {"messages": [("user", user_input)]},
                    {"configurable": {"thread_id": session_id}}
                ):
                    events.append(event)
                    logger.debug(f"Graph event: {list(event.keys())}")

                # Extract AI response from events
                ai_response = None
                for event in events:
                    for key, value in event.items():
                        if key == "chatbot" and "messages" in value:
                            messages = value["messages"]
                            # Look for the last AI message
                            for msg in reversed(messages):
                                if hasattr(msg, 'type') and msg.type == 'ai':
                                    ai_response = msg.content
                                    break
                                elif hasattr(msg, 'content') and hasattr(msg, '__class__') and 'AI' in msg.__class__.__name__:
                                    ai_response = msg.content
                                    break

                if ai_response:
                    logger.info(f"AI response extracted successfully: {ai_response[:100]}...")
                    return ai_response
                else:
                    logger.warning("No AI response found in graph events")
                    return "I apologize, but I couldn't generate a response at this time. Please try again."

            except Exception as e:
                logger.error(f"Error in graph execution: {e}")
                import traceback
                traceback.print_exc()
                return f"Error processing your request: {str(e)}"

        # Run the async function using the persistent event loop
        try:
            final_response = run_async_task(run_graph())
            processing_time = time.time() - start_time

            image_data = None
            response_text = final_response

            if final_response:
                # Check for markdown image and extract it
                import re
                match = re.search(r"!\[.*\]\(data:image/png;base64,([a-zA-Z0-9+/=]+)\)", final_response)
                if match:
                    image_data = match.group(1)
                    # Remove markdown from text to avoid broken image links
                    response_text = re.sub(r"!\[.*\]\(data:image/png;base64,[a-zA-Z0-9+/=]+\)", "", final_response).strip()

            if response_text and not response_text.startswith("Error"):
                # Add assistant response to history
                assistant_message = {
                    'type': 'assistant',
                    'content': response_text,
                    'image': image_data,
                    'timestamp': datetime.now().isoformat(),
                    'processing_time': round(processing_time, 2)
                }
                conversation_histories[session_id].append(assistant_message)

                return jsonify({
                    'response': response_text,
                    'image': image_data,
                    'processing_time': round(processing_time, 2),
                    'session_id': session_id
                })
            else:
                logger.warning("API: No valid response generated")
                return jsonify({'error': response_text or 'No response generated from AI model'}), 500

        except Exception as e:
            logger.error(f"Error running async task: {e}")
            return jsonify({'error': f'System error: {str(e)}'}), 500

    except Exception as e:
        logger.error(f"Error in chat API: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500

@app.route('/api/tools')
def get_tools():
    """Get information about available tools."""
    try:
        session_id, app_instance = get_or_create_session()

        tools_info = []
        for tool in app_instance.tools:
            tool_info = {
                'name': tool.name,
                'description': tool.description,
                'args': {}
            }

            # Extract argument information if available
            if hasattr(tool, 'args'):
                for arg_name, arg_info in tool.args.items():
                    tool_info['args'][arg_name] = {
                        'type': str(arg_info.get('type', 'string')),
                        'description': arg_info.get('description', ''),
                        'required': arg_info.get('required', False)
                    }

            tools_info.append(tool_info)

        return jsonify({'tools': tools_info})
    except Exception as e:
        logger.error(f"Error getting tools: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/history')
def get_history():
    """Get conversation history for the current session."""
    session_id = session.get('session_id')
    if not session_id:
        return jsonify({'history': []})

    history = conversation_histories.get(session_id, [])
    return jsonify({'history': history})

@app.route('/api/clear-history', methods=['POST'])
def clear_history():
    """Clear conversation history for the current session."""
    session_id = session.get('session_id')
    if session_id and session_id in conversation_histories:
        conversation_histories[session_id] = []
    return jsonify({'success': True})

@app.route('/api/system-info')
def system_info():
    """Get system information and statistics."""
    try:
        import psutil
        import platform

        info = {
            'platform': platform.system(),
            'platform_version': platform.version(),
            'python_version': platform.python_version(),
            'cpu_percent': psutil.cpu_percent(interval=1),
            'memory_percent': psutil.virtual_memory().percent,
            'disk_usage': psutil.disk_usage('/').percent,
            'active_sessions': len(app_instances),
            'total_conversations': sum(len(hist) for hist in conversation_histories.values()),
            'uptime': datetime.now().isoformat()
        }
        return jsonify(info)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'active_sessions': len(app_instances),
        'version': '1.0.0'
    })

@app.route('/api/export', methods=['GET'])
def export_data():
    """Export conversation data."""
    try:
        session_id = session.get('session_id')
        if not session_id or session_id not in conversation_histories:
            return jsonify({'error': 'No data to export'}), 404

        export_data = {
            'session_id': session_id,
            'export_timestamp': datetime.now().isoformat(),
            'conversation_history': conversation_histories[session_id]
        }

        return jsonify(export_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# WebSocket events for real-time communication
@socketio.on('connect')
def handle_connect():
    """Handle client connection."""
    try:
        session_id = session.get('session_id', 'anonymous')
        logger.info(f"Client connected: {session_id}")
        emit('connected', {'session_id': session_id, 'timestamp': datetime.now().isoformat()})
    except Exception as e:
        logger.error(f"Error handling connection: {e}")
        emit('error', {'message': 'Connection error occurred'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection."""
    try:
        session_id = session.get('session_id', 'anonymous')
        logger.info(f"Client disconnected: {session_id}")
    except Exception as e:
        logger.error(f"Error handling disconnection: {e}")

@socketio.on('ping')
def handle_ping():
    """Handle ping requests for connection health check."""
    emit('pong', {'timestamp': datetime.now().isoformat()})

@socketio.on('chat_message')
def handle_chat_message(data):
    """Handle real-time chat messages via WebSocket."""
    try:
        user_input = data.get('message', '').strip()
        if not user_input:
            emit('error', {'message': 'Message cannot be empty'})
            return

        session_id, app_instance = get_or_create_session()

        # Capture the current session ID for the thread
        current_sid = request.sid

        # Emit typing indicator
        emit('typing', {'typing': True})

        # Add user message to history
        user_message = {
            'type': 'user',
            'content': user_input,
            'timestamp': datetime.now().isoformat()
        }
        conversation_histories[session_id].append(user_message)

        # Process message in a separate thread to avoid blocking
        def process_message():
            try:
                start_time = time.time()

                async def run_graph():
                    """Run the graph asynchronously."""
                    try:
                        events = []
                        async for event in app_instance.graph.astream(
                            {"messages": [("user", user_input)]},
                            {"configurable": {"thread_id": session_id}}
                        ):
                            events.append(event)
                            logger.debug(f"Graph event: {list(event.keys())}")

                        # Extract AI response from events
                        ai_response = None
                        for event in events:
                            for key, value in event.items():
                                if key == "chatbot" and "messages" in value:
                                    messages = value["messages"]
                                    # Look for the last AI message
                                    for msg in reversed(messages):
                                        if hasattr(msg, 'type') and msg.type == 'ai':
                                            ai_response = msg.content
                                            break
                                        elif hasattr(msg, 'content') and hasattr(msg, '__class__') and 'AI' in msg.__class__.__name__:
                                            ai_response = msg.content
                                            break

                        if ai_response:
                            logger.info(f"AI response extracted successfully: {ai_response[:100]}...")
                            return ai_response
                        else:
                            logger.warning("No AI response found in graph events")
                            return "I apologize, but I couldn't generate a response at this time. Please try again."

                    except Exception as e:
                        logger.error(f"Error in graph execution: {e}")
                        import traceback
                        traceback.print_exc()
                        return f"Error processing your request: {str(e)}"

                # Run the async function using the persistent event loop
                try:
                    final_response = run_async_task(run_graph())
                    processing_time = time.time() - start_time

                    image_data = None
                    response_text = final_response

                    if final_response:
                        # Check for markdown image and extract it
                        import re
                        match = re.search(r"!\[.*\]\(data:image/png;base64,([a-zA-Z0-9+/=]+)\)", final_response)
                        if match:
                            image_data = match.group(1)
                            # Remove markdown from text to avoid broken image links
                            response_text = re.sub(r"!\[.*\]\(data:image/png;base64,[a-zA-Z0-9+/=]+\)", "", final_response).strip()

                    if response_text and not response_text.startswith("Error"):
                        assistant_message = {
                            'type': 'assistant',
                            'content': response_text,
                            'image': image_data,
                            'timestamp': datetime.now().isoformat(),
                            'processing_time': round(processing_time, 2)
                        }
                        conversation_histories[session_id].append(assistant_message)

                        # Use the captured session ID instead of request.sid
                        socketio.emit('chat_response', {
                            'response': response_text,
                            'image': image_data,
                            'processing_time': round(processing_time, 2),
                            'timestamp': assistant_message['timestamp']
                        }, room=current_sid)
                    else:
                        logger.warning("No valid response found in graph execution")
                        socketio.emit('error', {'message': response_text or 'No response generated from AI model'}, room=current_sid)

                except Exception as e:
                    logger.error(f"Error running async task: {e}")
                    socketio.emit('error', {'message': f'System error: {str(e)}'}, room=current_sid)

            except Exception as e:
                logger.error(f"Error processing WebSocket message: {e}")
                socketio.emit('error', {'message': str(e)}, room=current_sid)
            finally:
                # Turn off typing indicator using captured session ID
                socketio.emit('typing', {'typing': False}, room=current_sid)

        # Run in thread to avoid blocking the WebSocket
        import threading
        thread = threading.Thread(target=process_message)
        thread.daemon = True
        thread.start()

    except Exception as e:
        logger.error(f"Error in WebSocket chat: {e}")
        emit('error', {'message': str(e)})

# ===== MCP API ENDPOINTS (Updated for v2) =====

@app.route('/api/mcp/servers', methods=['GET'])
def get_mcp_servers():
    """Get list of all defined MCP servers and their connection status."""
    try:
        servers_list = []
        categories_set = set()

        for server_id, server_info in MCP_SERVER_DEFINITIONS.items():
            is_connected = False
            tools_count = 0

            if mcp_manager:
                is_connected = mcp_manager.is_connected(server_id)
                if is_connected:
                    # Count tools from this server (approximation)
                    tools_count = len(mcp_manager.get_connected_tools())

            server_data = {
                "id": server_id,
                "name": server_info["name"],
                "description": server_info["description"],
                "category": server_info["category"],
                "icon": server_info["icon"],
                "predefined": server_info.get("predefined", False),
                "status": "connected" if is_connected else "disconnected",
                "tools_count": tools_count
            }
            servers_list.append(server_data)
            categories_set.add(server_info["category"])

        return jsonify({
            'success': True,
            'servers': servers_list,
            'categories': sorted(list(categories_set))
        })
    except Exception as e:
        logger.error(f"Error getting MCP servers: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/mcp/servers/<server_id>/connect', methods=['POST'])
def connect_mcp_server(server_id):
    """Connect to an MCP server."""
    try:
        if not mcp_manager:
            return jsonify({'success': False, 'error': 'MCP Manager not available'}), 500

        if server_id not in MCP_SERVER_DEFINITIONS:
            return jsonify({'success': False, 'error': f'Server "{server_id}" not defined.'}), 404

        server_config = MCP_SERVER_DEFINITIONS[server_id]['config']
        logger.info(f"Attempting to connect to {server_id} with config: {server_config}")

        async def connect_async():
            try:
                return await mcp_manager.connect_server(server_id, server_config)
            except Exception as e:
                logger.error(f"Async connection error for {server_id}: {e}")
                raise

        try:
            success = run_async_task(connect_async())
        except Exception as e:
            logger.error(f"Failed to run async connection task for {server_id}: {e}")
            return jsonify({'success': False, 'error': f'Connection failed: {str(e)}'}), 500

        if success:
            # Refresh tools for all active sessions
            for session_id, app_instance in app_instances.items():
                try:
                    app_instance.refresh_tools()
                    logger.info(f"Refreshed tools for session {session_id} after connecting to {server_id}")
                except Exception as e:
                    logger.error(f"Error refreshing tools for session {session_id}: {e}")

            # Emit updates to connected clients
            socketio.emit('mcp_server_status', {
                'server_id': server_id,
                'status': 'connected',
                'tools_count': len(mcp_manager.get_connected_tools())
            })
            socketio.emit('tools_updated')

            return jsonify({
                'success': True,
                'message': f'Successfully connected to server {server_id}',
                'tools_count': len(mcp_manager.get_connected_tools())
            })
        else:
            return jsonify({'success': False, 'error': f'Failed to connect to server {server_id}'}), 400

    except Exception as e:
        logger.error(f"Error connecting to MCP server {server_id}: {e}", exc_info=True)
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/mcp/servers/<server_id>/disconnect', methods=['POST'])
def disconnect_mcp_server(server_id):
    """Disconnect from an MCP server."""
    try:
        if not mcp_manager:
            return jsonify({'success': False, 'error': 'MCP Manager not available'}), 500

        logger.info(f"Attempting to disconnect from {server_id}")

        async def disconnect_async():
            try:
                return await mcp_manager.disconnect_server(server_id)
            except Exception as e:
                logger.error(f"Async disconnection error for {server_id}: {e}")
                raise

        try:
            success = run_async_task(disconnect_async())
        except Exception as e:
            logger.error(f"Failed to run async disconnection task for {server_id}: {e}")
            return jsonify({'success': False, 'error': f'Disconnection failed: {str(e)}'}), 500

        if success:
            # Refresh tools for all active sessions
            for session_id, app_instance in app_instances.items():
                try:
                    app_instance.refresh_tools()
                    logger.info(f"Refreshed tools for session {session_id} after disconnecting from {server_id}")
                except Exception as e:
                    logger.error(f"Error refreshing tools for session {session_id}: {e}")

            # Emit updates to connected clients
            socketio.emit('mcp_server_status', {
                'server_id': server_id,
                'status': 'disconnected',
                'tools_count': len(mcp_manager.get_connected_tools()) if mcp_manager else 0
            })
            socketio.emit('tools_updated')

            return jsonify({
                'success': True,
                'message': f'Successfully disconnected from server {server_id}',
                'tools_count': len(mcp_manager.get_connected_tools()) if mcp_manager else 0
            })
        else:
            return jsonify({'success': False, 'error': f'Failed to disconnect from server {server_id}'}), 400

    except Exception as e:
        logger.error(f"Error disconnecting from MCP server {server_id}: {e}", exc_info=True)
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/mcp/servers', methods=['POST'])
def add_custom_mcp_server():
    """Add a custom MCP server configuration."""
    try:
        data = request.get_json()
        server_id = data.get("id")
        if not server_id:
            return jsonify({'success': False, 'error': 'Server ID is required.'}), 400

        # Validate server ID format
        import re
        if not re.match(r'^[a-zA-Z0-9_-]+$', server_id):
            return jsonify({'success': False, 'error': 'Server ID must contain only letters, numbers, underscores, and hyphens.'}), 400

        if server_id in MCP_SERVER_DEFINITIONS:
            return jsonify({'success': False, 'error': f'Server "{server_id}" already exists.'}), 400

        # Validate required fields
        name = data.get("name", "").strip()
        if not name:
            return jsonify({'success': False, 'error': 'Server name is required.'}), 400

        config = data.get("config", {})
        if not config:
            return jsonify({'success': False, 'error': 'Server configuration is required.'}), 400

        # Validate transport type
        transport = config.get("transport", "").lower()
        if transport not in ["stdio", "http"]:
            return jsonify({'success': False, 'error': 'Transport must be either "stdio" or "http".'}), 400

        # Validate transport-specific fields
        if transport == "stdio":
            if not config.get("command"):
                return jsonify({'success': False, 'error': 'Command is required for stdio transport.'}), 400
        elif transport == "http":
            if not config.get("url"):
                return jsonify({'success': False, 'error': 'URL is required for http transport.'}), 400

        MCP_SERVER_DEFINITIONS[server_id] = {
            "name": name,
            "description": data.get("description", "").strip(),
            "category": data.get("category", "Custom").strip(),
            "icon": data.get("icon", "fas fa-server").strip(),
            "predefined": False,
            "config": config
        }

        logger.info(f"Added custom MCP server: {server_id}")
        socketio.emit('mcp_servers_updated')

        return jsonify({
            'success': True,
            'message': f'Added custom server "{name}"',
            'server_id': server_id
        })

    except Exception as e:
        logger.error(f"Error adding custom MCP server: {e}", exc_info=True)
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/mcp/servers/<server_id>', methods=['DELETE'])
def remove_mcp_server(server_id):
    """Remove a custom MCP server configuration."""
    try:
        if server_id not in MCP_SERVER_DEFINITIONS:
            return jsonify({'success': False, 'error': 'Server not found'}), 404

        server_info = MCP_SERVER_DEFINITIONS[server_id]

        # Prevent removal of predefined servers
        if server_info.get("predefined", False):
            return jsonify({'success': False, 'error': 'Cannot remove predefined servers'}), 400

        # Ensure it's disconnected first
        if mcp_manager and mcp_manager.is_connected(server_id):
            try:
                logger.info(f"Disconnecting {server_id} before removal...")
                run_async_task(mcp_manager.disconnect_server(server_id))

                # Refresh tools for all active sessions
                for session_id, app_instance in app_instances.items():
                    try:
                        app_instance.refresh_tools()
                    except Exception as e:
                        logger.error(f"Error refreshing tools for session {session_id}: {e}")

            except Exception as e:
                logger.error(f"Error disconnecting server {server_id} before removal: {e}")

        del MCP_SERVER_DEFINITIONS[server_id]
        logger.info(f"Removed MCP server: {server_id}")

        socketio.emit('mcp_servers_updated')
        socketio.emit('tools_updated')

        return jsonify({
            'success': True,
            'message': f'Removed server "{server_info["name"]}"'
        })

    except Exception as e:
        logger.error(f"Error removing MCP server: {e}", exc_info=True)
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/mcp/status', methods=['GET'])
def get_mcp_status():
    """Get overall MCP system status."""
    try:
        if not mcp_manager:
            return jsonify({
                'success': True,
                'available': False,
                'error': 'MCP Manager not available'
            })

        connected_servers = mcp_manager.get_connected_servers()
        total_tools = len(mcp_manager.get_connected_tools())

        return jsonify({
            'success': True,
            'available': True,
            'connected_servers': connected_servers,
            'connected_count': len(connected_servers),
            'total_servers': len(MCP_SERVER_DEFINITIONS),
            'total_tools': total_tools
        })

    except Exception as e:
        logger.error(f"Error getting MCP status: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static/css', exist_ok=True)
    os.makedirs('static/js', exist_ok=True)

    print("🚀 Starting LangGraph System Dashboard...")
    print("📊 Dashboard URL: http://localhost:5000")
    print("🔧 Health Check: http://localhost:5000/health")
    print("🛠️  Features:")
    print("   ✅ Real-time WebSocket chat (threading issues fixed)")
    print("   ✅ Tool showcase with 17+ integrated tools")
    print("   ✅ System monitoring and analytics")
    print("   ✅ Session management with auto-cleanup")
    print("   ✅ Data export capabilities")
    print("   ✅ Responsive modern UI")
    print("🔄 Starting server...")

    # Run the Flask app with SocketIO
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)
