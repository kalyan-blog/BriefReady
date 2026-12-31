import { api } from './client';
import type { SealedLiveQuery } from '@neon/realtime/client';

type Feed =
  | { enabled: false }
  | { enabled: true; url: string; query: SealedLiveQuery<{ id: string; revision: number }> };
export function followProjects(refresh: () => void, status: (value: string) => void) {
  let disposed = false;
  let stop = () => {};
  async function start() {
    const feed = await api<Feed>('/project-feed');
    if (disposed || !feed.enabled) return;
    const { createRealtimeClient } = await import('@neon/realtime/client');
    if (disposed) return;
    const client = createRealtimeClient({ url: feed.url });
    const initial = feed.query;
    const sub = client.subscribe(initial);
    let last = '';
    let timer: ReturnType<typeof setTimeout>;
    function schedule(expiresAt: number) {
      timer = setTimeout(
        async () => {
          try {
            const next = await api<Feed>('/project-feed');
            if (disposed) return;
            if (!next.enabled || next.query.queryFingerprint !== initial.queryFingerprint)
              throw new Error();
            await sub.renew(next.query);
            if (!disposed) schedule(next.query.expiresAt);
          } catch {
            stop();
            if (!disposed) status('Live updates paused. Reload to reconnect.');
          }
        },
        Math.max(1000, (expiresAt - Date.now()) * 0.75)
      );
    }
    stop = () => {
      clearTimeout(timer);
      sub.unsubscribe();
      client.close();
    };
    schedule(feed.query.expiresAt);
    sub.onChange((snapshot) => {
      if (disposed) return;
      status(
        snapshot.status === 'live'
          ? 'Live updates connected'
          : snapshot.status === 'error'
            ? 'Live updates unavailable'
            : 'Connecting live updates…'
      );
      if (snapshot.data && snapshot.status === 'live') {
        const version = JSON.stringify(snapshot.data);
        if (version !== last) {
          last = version;
          refresh();
        }
      }
    });
  }
  void start().catch(() => {
    if (!disposed) status('Live updates unavailable');
  });
  return () => {
    disposed = true;
    stop();
  };
}
