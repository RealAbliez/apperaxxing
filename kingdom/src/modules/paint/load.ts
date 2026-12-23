/** Called once during loading, before the modules' init. Owned by the paint agent: load the painted texture arrays here. */
import type { Ctx } from '../../core/types';

export async function loadPaint(_ctx: Ctx): Promise<void> { /* the flat stand-in colours stay until the painted layers exist */ }
