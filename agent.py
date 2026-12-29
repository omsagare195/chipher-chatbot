from dotenv import load_dotenv

from livekit import agents, rtc
from livekit.agents import AgentServer, AgentSession, Agent, room_io, ChatContext
from livekit.plugins import (
    noise_cancellation,
    
)
from livekit.plugins import google
from prompts import AGENT_INSTRUCTION, SESSION_INSTRUCTION
from tools import get_weather, search_web, send_email 
from mem0 import AsyncMemoryClient
from mcp_client import MCPServerSse
from mcp_client.agent_tools import MCPToolsIntegration
import os 
import json
import logging
load_dotenv()


class Assistant(Agent):
    def __init__(self , chat_ctx=None) -> None:
        super().__init__(
            instructions=AGENT_INSTRUCTION,
            llm=google.beta.realtime.RealtimeModel(
                voice="Charon",
                temperature=0.7,
        
            ),
            tools=[
                get_weather,
                search_web,
                send_email,
            ],
            chat_ctx=chat_ctx

            )

server = AgentServer()

@server.rtc_session()
async def my_agent(ctx: agents.JobContext):
    
    async def shutdown_hook(chat_ctx: ChatContext, mem0: AsyncMemoryClient, memory_str: str):
        logging.info("Shutting down session...")
        messages_formatted = []

        for item in chat_ctx.items:
          
            if not hasattr(item, 'content') or item.content is None:
                continue

            content_str = ''.join(item.content) if isinstance(item.content, list) else str(item.content)
            
            if memory_str and memory_str in content_str: continue
            if not content_str.strip(): continue

            
            if hasattr(item, 'role') and item.role in ['user', 'assistant']:
                messages_formatted.append({
                    "role": item.role,
                    "content": content_str.strip()
                })
        
        if not messages_formatted:
            return

        try:
            await mem0.add(messages_formatted, user_id='OM', output_format='v1.1')   
            logging.info("Chat context saved.")
        except Exception as e:
            logging.error(f"Failed to save memory: {e}")
    session = AgentSession(
        
        )
    

    mem0 = AsyncMemoryClient()
    user_name ='OM'

    results = await mem0.get_all(user_id=user_name)
    initial_ctx = ChatContext()
    memory_str = ''

    if results:
        memories = [
            {
                "memory": result["memory"],
                "updated_at": result["updated_at"]
            }
            for result in results
        ]
        memory_str = json.dumps(memories, indent=2)
        logging.info(f"Loaded memories for {user_name}: {memory_str}")
        initial_ctx.add_message(
            role="assistant",
            content=f"The user's name is {user_name}. and this is relevant context about him: {memory_str}"
        )
    agent = Assistant(chat_ctx=initial_ctx)

    await session.start(
        room=ctx.room,
        agent=agent,
        room_options=room_io.RoomOptions(
            video_input=True,
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=lambda params: noise_cancellation.BVCTelephony() if params.participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP else noise_cancellation.BVC(),
            ),
        ),
    )

    await ctx.connect()

    await session.generate_reply(
        instructions=SESSION_INSTRUCTION
    )

    ctx.add_shutdown_callback(lambda: shutdown_hook(session._agent.chat_ctx, mem0, memory_str))

if __name__ == "__main__":
    agents.cli.run_app(server)