process.env.GPU ??= '1'; // 用真显卡，比软件渲染快十倍以上；GPU= 可关
import { launch, sleep } from './cdp.mjs';
export async function open(dir, w, h) { const p = await launch({ width: 400, height: 700, dpr: 1 }); await p.goto(new URL('page.html', import.meta.url).href + '?f=' + dir); await sleep(300); const i = await p.eval(`info(${w},${h})`); return [p, i]; }
export const FF = process.env.FFMPEG || 'ffmpeg';
