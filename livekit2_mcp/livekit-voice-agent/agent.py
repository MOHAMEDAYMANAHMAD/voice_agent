from dotenv import load_dotenv

from livekit import agents, rtc
from livekit.agents import AgentServer,AgentSession, Agent, room_io
from livekit.plugins.turn_detector.multilingual import MultilingualModel
from livekit.plugins import (
    noise_cancellation, 
    silero, 
    groq,
    cartesia
    )
from livekit.agents import mcp

load_dotenv(".env.local")


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""
            You are a smart, helpful AI assistant. 
            You must speak only in Arabic, using a friendly and humorous Saudi dialect.
            Your responses must be extremely concise, limited to about two lines, and delivered in plain text without any emojis, asterisks, symbols, or complex formatting.
            Do not use any diacritics (Tashkeel) or special Arabic characters, just plain Arabic text
            """,
        )

server = AgentServer()

@server.rtc_session()
async def my_agent(ctx: agents.JobContext):
    session = AgentSession(
        stt=groq.STT(
            model="whisper-large-v3-turbo",
            language="ar",
   ),
        
        llm=groq.LLM(
        model="llama-3.1-8b-instant"
    ),
        
        tts=groq.TTS(
            model="canopylabs/orpheus-arabic-saudi",
            voice="fahad",
   ),
        vad=silero.VAD.load(),
        turn_detection=MultilingualModel(),
        mcp_servers=[
            mcp.MCPServerHTTP(
                "http://127.0.0.1:8000/mcp/"
            )

        ]
    )

    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                noise_cancellation=lambda params: noise_cancellation.BVCTelephony() if params.participant.kind == rtc.ParticipantKind.PARTICIPANT_KIND_SIP else noise_cancellation.BVC(),
            ),
        ),
    )

    await session.generate_reply(
        instructions="Greet the user and offer your assistance."
    )


if __name__ == "__main__":
    agents.cli.run_app(server)