"""
Main analysis endpoints:
  POST /api/v1/analyze/text   - Analyze text transcript
  POST /api/v1/analyze/audio  - Analyze audio file
  POST /api/v1/analyze/batch  - Batch text analysis
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Body
from typing import Optional, List
import uuid

from app.core.auth import verify_api_key
from app.models.schemas import (
    TextAnalysisRequest, ConversationAnalysisResponse,
    ClientConfig, ErrorResponse
)
from app.services.analysis_service import analyze_text, analyze_audio

router = APIRouter()

SUPPORTED_AUDIO_TYPES = {
    "audio/wav", "audio/wave", "audio/mp3", "audio/mpeg",
    "audio/ogg", "audio/flac", "audio/m4a", "audio/mp4"
}
MAX_AUDIO_SIZE_MB = 50


@router.post(
    "/analyze/text",
    response_model=ConversationAnalysisResponse,
    summary="Analyze a text conversation transcript",
    description="Send a conversation transcript to extract insights including sentiment, intent, compliance flags, agent performance, and risk scoring."
)
async def analyze_text_endpoint(
    request: TextAnalysisRequest,
    client_id: str = Depends(verify_api_key)
):
    """
    Analyze a text conversation transcript.
    
    - **transcript**: The full conversation text (supports multi-speaker format like "Agent: ..." / "Customer: ...")
    - **conversation_id**: Optional unique ID; auto-generated if not provided
    - **client_config**: Optional business configuration; uses banking defaults if not provided
    """
    config = request.client_config or ClientConfig()
    
    try:
        result = await analyze_text(
            transcript=request.transcript,
            client_config=config,
            conversation_id=request.conversation_id,
            client_id=client_id
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post(
    "/analyze/audio",
    response_model=ConversationAnalysisResponse,
    summary="Analyze an audio call recording",
    description="Upload an audio file (WAV, MP3, OGG, FLAC). The system transcribes it using Whisper then analyzes the transcript."
)
async def analyze_audio_endpoint(
    audio_file: UploadFile = File(..., description="Audio file of the customer conversation"),
    conversation_id: Optional[str] = None,
    client_id: str = Depends(verify_api_key)
):
    """
    Analyze an audio call recording.
    
    - **audio_file**: Upload WAV/MP3/OGG/FLAC file (max 50MB)
    - **conversation_id**: Optional unique ID for tracking
    
    Requires Whisper CLI installed: `pip install openai-whisper`
    """
    # Validate file size
    audio_bytes = await audio_file.read()
    size_mb = len(audio_bytes) / (1024 * 1024)
    if size_mb > MAX_AUDIO_SIZE_MB:
        raise HTTPException(
            status_code=413,
            detail=f"Audio file too large ({size_mb:.1f}MB). Maximum allowed: {MAX_AUDIO_SIZE_MB}MB"
        )

    # Validate content type (lenient — check extension too)
    content_type = audio_file.content_type or ""
    filename = audio_file.filename or "audio.wav"
    ext = filename.rsplit(".", 1)[-1].lower()
    
    if content_type not in SUPPORTED_AUDIO_TYPES and ext not in {"wav", "mp3", "ogg", "flac", "m4a"}:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported audio format. Supported: WAV, MP3, OGG, FLAC, M4A"
        )

    config = ClientConfig()  # Use defaults; can be extended to accept config as form field

    try:
        result = await analyze_audio(
            audio_bytes=audio_bytes,
            filename=filename,
            client_config=config,
            conversation_id=conversation_id or f"AUDIO-{uuid.uuid4().hex[:8].upper()}",
            client_id=client_id
        )
        return result
    except RuntimeError as e:
        # Whisper not available
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audio analysis failed: {str(e)}")


@router.post(
    "/analyze/batch",
    response_model=List[ConversationAnalysisResponse],
    summary="Batch analyze multiple text conversations",
    description="Analyze up to 10 conversations in a single request."
)
async def analyze_batch_endpoint(
    requests: List[TextAnalysisRequest] = Body(...),
    client_id: str = Depends(verify_api_key)
):
    """
    Batch analyze multiple conversations (max 10).
    """
    if len(requests) > 10:
        raise HTTPException(status_code=400, detail="Maximum 10 conversations per batch request")
    
    results = []
    for req in requests:
        config = req.client_config or ClientConfig()
        try:
            result = await analyze_text(
                transcript=req.transcript,
                client_config=config,
                conversation_id=req.conversation_id,
                client_id=client_id
            )
            results.append(result)
        except Exception as e:
            # Return partial results; failed ones get error summary
            config_default = ClientConfig()
            result = await analyze_text(
                transcript=f"[ERROR: {str(e)}]",
                client_config=config_default,
                conversation_id=req.conversation_id,
                client_id=client_id
            )
            results.append(result)
    
    return results
