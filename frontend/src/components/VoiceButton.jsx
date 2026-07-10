/**
 * Voice Recording Button Component
 *
 * Allows users to record voice messages
 */

import React, { useState, useEffect } from 'react';
import useVoice from '../hooks/useVoice';
import '../styles/VoiceButton.css';

const VoiceButton = ({ onVoiceMessage, sessionId, apiUrl, disabled = false }) => {
  const voice = useVoice();
  const [supported, setSupported] = useState(false);
  const [isListening, setIsListening] = useState(false);

  useEffect(() => {
    // Check voice support on mount
    const checkSupport = async () => {
      const isSupported = await voice.checkBrowserSupport();
      setSupported(isSupported);
      if (!isSupported) {
        console.warn('[Voice] Browser does not support voice features');
      }
    };

    checkSupport();
  }, [voice]);

  const handleVoiceStart = async () => {
    try {
      await voice.startRecording();
      setIsListening(true);
    } catch (err) {
      console.error('[Voice] Failed to start recording:', err);
    }
  };

  const handleVoiceStop = async () => {
    try {
      setIsListening(false);

      // Stop recording and get audio blob
      const audioBlob = await voice.stopRecording();
      if (!audioBlob) return;

      // Send voice to backend
      const result = await voice.sendVoice(audioBlob, sessionId, apiUrl);
      if (!result) return;

      // Play audio response if available
      if (result.response_audio) {
        await voice.playAudio(result.response_audio, result.audio_type);
      }

      // Call callback with results
      if (onVoiceMessage) {
        onVoiceMessage({
          transcribed_text: result.transcribed_text,
          response_text: result.response_text,
          has_audio: result.has_audio,
          session_id: result.session_id
        });
      }

    } catch (err) {
      console.error('[Voice] Failed to process voice:', err);
    }
  };

  if (!supported) {
    return (
      <button
        className="voice-button voice-button-disabled"
        title="Voice not supported in this browser"
        disabled={true}
      >
        <span className="voice-icon">🎤</span>
        <span className="voice-label">Not Supported</span>
      </button>
    );
  }

  return (
    <div className="voice-button-container">
      <button
        className={`voice-button ${isListening ? 'voice-button-recording' : ''}`}
        onClick={isListening ? handleVoiceStop : handleVoiceStart}
        disabled={disabled || voice.isProcessing}
        title={isListening ? 'Click to stop recording' : 'Click to start voice message'}
      >
        <span className="voice-icon">{isListening ? '🔴' : '🎤'}</span>
        <span className="voice-label">
          {voice.isProcessing ? 'Processing...' : isListening ? 'Stop' : 'Voice'}
        </span>
      </button>

      {voice.error && (
        <div className="voice-error">
          <span>⚠️ {voice.error}</span>
        </div>
      )}

      {isListening && (
        <div className="voice-recording-indicator">
          <span className="voice-pulse"></span>
          Listening...
        </div>
      )}

      {voice.isProcessing && (
        <div className="voice-processing">
          <span className="voice-spinner"></span>
          Processing your voice...
        </div>
      )}
    </div>
  );
};

export default VoiceButton;
