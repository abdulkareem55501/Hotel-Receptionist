/**
 * useVoice Hook
 *
 * Manages voice recording and playback functionality
 */

import { useState, useRef, useCallback } from 'react';

export const useVoice = () => {
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState(null);

  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const audioContextRef = useRef(null);
  const audioPlayerRef = useRef(null);

  // Check browser support
  const checkBrowserSupport = useCallback(async () => {
    const hasMediaDevices = navigator.mediaDevices && navigator.mediaDevices.getUserMedia;
    const hasAudioContext = window.AudioContext || window.webkitAudioContext;

    return hasMediaDevices && hasAudioContext;
  }, []);

  // Start recording
  const startRecording = useCallback(async () => {
    try {
      setError(null);

      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true
        }
      });

      const MediaRecorder = window.MediaRecorder || window.webkitMediaRecorder;
      const mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'audio/webm;codecs=opus'
      });

      audioChunksRef.current = [];

      mediaRecorder.onstart = () => {
        console.log('[Voice] Recording started');
      };

      mediaRecorder.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };

      mediaRecorder.start();
      mediaRecorderRef.current = mediaRecorder;
      setIsRecording(true);

    } catch (err) {
      const errorMsg = err.name === 'NotAllowedError'
        ? 'Microphone permission denied'
        : 'Failed to start recording';
      setError(errorMsg);
      console.error('[Voice] Recording error:', err);
    }
  }, []);

  // Stop recording and return audio blob
  const stopRecording = useCallback(() => {
    return new Promise((resolve) => {
      if (!mediaRecorderRef.current) {
        resolve(null);
        return;
      }

      mediaRecorderRef.current.onstop = () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/webm' });
        audioChunksRef.current = [];

        // Stop all tracks
        mediaRecorderRef.current.stream.getTracks().forEach(track => track.stop());
        mediaRecorderRef.current = null;

        setIsRecording(false);
        console.log('[Voice] Recording stopped');
        resolve(audioBlob);
      };

      mediaRecorderRef.current.stop();
    });
  }, []);

  // Send voice to backend
  const sendVoice = useCallback(async (audioBlob, sessionId, apiUrl) => {
    if (!audioBlob) return null;

    try {
      setIsProcessing(true);
      setError(null);

      const formData = new FormData();
      formData.append('file', audioBlob, 'audio.webm');
      if (sessionId) {
        formData.append('session_id', sessionId);
      }

      const response = await fetch(`${apiUrl}/api/voice/chat`, {
        method: 'POST',
        body: formData
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || 'Voice processing failed');
      }

      const data = await response.json();
      console.log('[Voice] Processing complete:', data);

      return data;

    } catch (err) {
      setError(err.message);
      console.error('[Voice] Send error:', err);
      return null;
    } finally {
      setIsProcessing(false);
    }
  }, []);

  // Play audio response
  const playAudio = useCallback(async (base64Audio, audioType = 'mp3') => {
    try {
      if (!base64Audio) return;

      // Decode base64
      const binaryString = atob(base64Audio);
      const bytes = new Uint8Array(binaryString.length);
      for (let i = 0; i < binaryString.length; i++) {
        bytes[i] = binaryString.charCodeAt(i);
      }

      // Create blob and audio URL
      const mimeType = audioType === 'mp3' ? 'audio/mpeg' : 'audio/wav';
      const audioBlob = new Blob([bytes], { type: mimeType });
      const audioUrl = URL.createObjectURL(audioBlob);

      // Create audio player if needed
      if (!audioPlayerRef.current) {
        audioPlayerRef.current = new Audio();
      }

      audioPlayerRef.current.src = audioUrl;
      await audioPlayerRef.current.play();

      console.log('[Voice] Playing audio response');

      return new Promise((resolve) => {
        audioPlayerRef.current.onended = () => {
          URL.revokeObjectURL(audioUrl);
          resolve();
        };
      });

    } catch (err) {
      setError(err.message);
      console.error('[Voice] Playback error:', err);
    }
  }, []);

  // Stop audio playback
  const stopAudio = useCallback(() => {
    if (audioPlayerRef.current) {
      audioPlayerRef.current.pause();
      audioPlayerRef.current.currentTime = 0;
    }
  }, []);

  return {
    isRecording,
    isProcessing,
    error,
    checkBrowserSupport,
    startRecording,
    stopRecording,
    sendVoice,
    playAudio,
    stopAudio
  };
};

export default useVoice;
