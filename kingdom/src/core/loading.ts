/** Loading screen: a lantern sinks from the castle into the undercity while the real work gets done. The picture itself is in index.html. */
const PHRASES: Record<string, string> = {
  paint: 'Mixing the pigments', atmosphere: 'Painting the sky', castles: 'Raising the walls', islands: 'Lifting the islands', flora: 'Letting the ivy climb',
  undercity: 'Lighting the lanterns', vfx: 'Setting the steam loose', audio: 'Tuning the bells', build: 'Hanging the banners',
};
const TOP = 540, BOTTOM = 726;

export class LoadingScreen {
  private readonly root = document.getElementById('loading');
  private readonly thread = document.getElementById('thread');
  private readonly lantern = document.getElementById('lantern');
  private readonly status = document.getElementById('status');
  private shown = 0;

  constructor() { this.set(0, ''); }

  /** fraction 0..1; label is an asset path or a phase name. Never moves backwards. */
  set(fraction: number, label: string): void {
    this.shown = Math.max(this.shown, Math.min(1, fraction));
    this.thread?.setAttribute('stroke-dashoffset', String(1 - this.shown));
    this.lantern?.setAttribute('transform', `translate(806 ${(TOP + (BOTTOM - TOP) * this.shown + 12).toFixed(1)})`);
    const phrase = PHRASES[label.split('/')[0]], percent = Math.round(this.shown * 100);
    if (this.status && phrase) this.status.textContent = `${phrase}, ${percent} %`;
    this.root?.setAttribute('aria-valuenow', String(percent));
  }

  finish(): void {
    if (!this.root) return;
    this.root.classList.add('done');
    setTimeout(() => this.root?.remove(), 1200);
  }

  fail(message: string): void { if (this.status) this.status.textContent = message; }
}
