import type { Arrangement } from "./arrange";
import type { Kit } from "./kit";

export class PhrasePlayer {
  private context: AudioContext | null = null;
  private strokeBuffers: AudioBuffer[][] = [];
  private claveBuffers: AudioBuffer[] = [];
  private sources: AudioBufferSourceNode[] = [];
  private frame = 0;
  private readonly kit: Kit;

  constructor(kit: Kit) {
    this.kit = kit;
  }

  unlock(): void {
    const session = (navigator as Navigator & { audioSession?: { type: string } }).audioSession;
    if (session) session.type = "playback";
    const context = this.ensureContext();
    const silent = context.createBuffer(1, 1, context.sampleRate);
    const source = context.createBufferSource();
    source.buffer = silent;
    source.connect(context.destination);
    source.start();
    if (context.state !== "running") void context.resume();
  }

  private ensureContext(): AudioContext {
    if (this.context && this.context.state !== "closed") return this.context;
    const context = new AudioContext({ latencyHint: "interactive" });
    const toBuffer = (samples: Float32Array): AudioBuffer => {
      const buffer = context.createBuffer(1, samples.length, this.kit.sampleRate);
      buffer.copyToChannel(new Float32Array(samples), 0);
      return buffer;
    };
    this.strokeBuffers = this.kit.strokes.map((takes) => takes.map(toBuffer));
    this.claveBuffers = this.kit.clave.map(toBuffer);
    this.context = context;
    return context;
  }

  playSound(sound: "clave" | number, take = 0): void {
    this.unlock();
    const context = this.ensureContext();
    const buffer = sound === "clave" ? this.claveBuffers[take] : this.strokeBuffers[sound]?.[take];
    if (!buffer) return;
    const source = context.createBufferSource();
    source.buffer = buffer;
    const gain = context.createGain();
    gain.gain.value = 0.8;
    source.connect(gain).connect(context.destination);
    source.start();
  }

  play(arrangement: Arrangement, onSlot: (slot: number | null) => void): void {
    this.stop();
    this.unlock();
    const context = this.ensureContext();
    const master = context.createGain();
    master.gain.value = 0.85;
    master.connect(context.destination);
    const origin = context.currentTime + 0.08;
    for (const e of arrangement.events) {
      const buffer = e.sound === "clave" ? this.claveBuffers[e.take] : this.strokeBuffers[e.sound]?.[e.take];
      if (!buffer) continue;
      const source = context.createBufferSource();
      source.buffer = buffer;
      const gain = context.createGain();
      gain.gain.value = e.gain;
      source.connect(gain).connect(master);
      source.start(origin + e.time);
      this.sources.push(source);
    }
    const times = arrangement.slotTimes;
    const tick = (): void => {
      const t = context.currentTime - origin;
      if (t > arrangement.duration) {
        onSlot(null);
        this.sources = [];
        return;
      }
      let lo = 0;
      let hi = times.length - 1;
      while (lo < hi) {
        const mid = Math.ceil((lo + hi) / 2);
        if ((times[mid] ?? 0) <= t) lo = mid;
        else hi = mid - 1;
      }
      onSlot(t >= (times[0] ?? 0) ? lo : null);
      this.frame = requestAnimationFrame(tick);
    };
    this.frame = requestAnimationFrame(tick);
  }

  stop(): void {
    cancelAnimationFrame(this.frame);
    for (const s of this.sources) {
      try {
        s.stop();
      } catch {
        continue;
      }
    }
    this.sources = [];
  }
}
