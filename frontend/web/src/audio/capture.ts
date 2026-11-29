import type { PcmAudio } from "./wav";

export interface ProcessingReport {
  echoCancellation: boolean | null;
  noiseSuppression: boolean | null;
  autoGainControl: boolean | null;
}

export interface CaptureSession {
  report: ProcessingReport;
  level: () => number;
  seconds: () => number;
  stop: () => Promise<PcmAudio>;
}

export class CaptureError extends Error {}

function flag(value: unknown): boolean | null {
  return typeof value === "boolean" ? value : null;
}

export async function startCapture(): Promise<CaptureSession> {
  if (!("mediaDevices" in navigator) || typeof navigator.mediaDevices.getUserMedia !== "function") {
    throw new CaptureError("This browser cannot record from a microphone.");
  }
  let stream: MediaStream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: false, noiseSuppression: false, autoGainControl: false, channelCount: 1 },
    });
  } catch (error) {
    const name = error instanceof DOMException ? error.name : "";
    throw new CaptureError(name === "NotAllowedError" ? "Microphone access was refused." : "The microphone could not be opened.");
  }
  const track = stream.getAudioTracks()[0];
  const settings: Record<string, unknown> = track ? { ...track.getSettings() } : {};
  const report: ProcessingReport = {
    echoCancellation: flag(settings.echoCancellation),
    noiseSuppression: flag(settings.noiseSuppression),
    autoGainControl: flag(settings.autoGainControl),
  };
  const context = new AudioContext();
  await context.audioWorklet.addModule(`${import.meta.env.BASE_URL}worklets/recorder.js`);
  const source = context.createMediaStreamSource(stream);
  const node = new AudioWorkletNode(context, "bongolese-recorder");
  const sink = context.createGain();
  sink.gain.value = 0;
  source.connect(node).connect(sink).connect(context.destination);
  const chunks: Float32Array[] = [];
  let total = 0;
  let recentPeak = 0;
  node.port.onmessage = (event: MessageEvent<Float32Array>) => {
    chunks.push(event.data);
    total += event.data.length;
    let peak = 0;
    for (const x of event.data) peak = Math.max(peak, Math.abs(x));
    recentPeak = Math.max(peak, recentPeak * 0.97);
  };
  return {
    report,
    level: () => recentPeak,
    seconds: () => total / context.sampleRate,
    stop: async () => {
      node.port.onmessage = null;
      source.disconnect();
      node.disconnect();
      for (const t of stream.getTracks()) t.stop();
      const samples = new Float32Array(total);
      let offset = 0;
      for (const c of chunks) {
        samples.set(c, offset);
        offset += c.length;
      }
      const sampleRate = context.sampleRate;
      await context.close();
      return { sampleRate, samples };
    },
  };
}

export const DECODABLE_AUDIO = "audio/*,.m4a,.aac,.mp4,.caf,.wav,.flac,.aif,.aiff,.mp3,.ogg,.opus,.webm";

export async function decodeAudioFile(file: Blob): Promise<PcmAudio> {
  const bytes = await file.arrayBuffer();
  const context = new OfflineAudioContext(1, 1, 44100);
  const buffer = await context.decodeAudioData(bytes);
  const samples = new Float32Array(buffer.length);
  for (let c = 0; c < buffer.numberOfChannels; c++) {
    const data = buffer.getChannelData(c);
    for (let i = 0; i < data.length; i++) samples[i] = (samples[i] ?? 0) + (data[i] ?? 0) / buffer.numberOfChannels;
  }
  return { sampleRate: buffer.sampleRate, samples };
}
