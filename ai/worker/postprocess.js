
import { isConvex, orderQuad } from '../geometry/quad.js';






// Scratch buffers reused across frames, sized on first use.
let visited                    = null;
let stack                    = null;

/**
 * Decode a DocAligner heatmap tensor (1,4,H,W) into four corner points in
 * frame pixel coordinates. Per channel: binarize at `threshold`, find the
 * largest 4-connected blob (iterative flood fill), take its weighted centroid.
 * Returns corners: null unless all four channels produce a point and the
 * resulting quad is convex.
 */
export function decodeHeatmap(
  heatmap              ,
  dims                   ,
  frameWidth        ,
  frameHeight        ,
  threshold        ,
)                 {
  const [, channels, h, w] = dims                                    ;
  const plane = h * w;
  if (visited === null || visited.length < plane) {
    visited = new Uint8Array(plane);
    stack = new Int32Array(plane);
  }

  const points          = [];
  const confidences           = [];

  for (let c = 0; c < Math.min(channels, 4); c++) {
    const base = c * plane;
    visited.fill(0);
    let bestMass = 0;
    let bestX = -1;
    let bestY = -1;
    let peak = 0;

    for (let start = 0; start < plane; start++) {
      const v = heatmap[base + start] ;
      if (v > peak) peak = v;
      if (v < threshold || visited[start]) continue;

      // Flood-fill this blob, accumulating an intensity-weighted centroid.
      let top = 0;
      stack [top++] = start;
      visited[start] = 1;
      let mass = 0;
      let sumX = 0;
      let sumY = 0;
      while (top > 0) {
        const idx = stack [--top] ;
        const val = heatmap[base + idx] ;
        const x = idx % w;
        const y = (idx / w) | 0;
        mass += val;
        sumX += x * val;
        sumY += y * val;
        if (x > 0 && !visited[idx - 1] && heatmap[base + idx - 1]  >= threshold) {
          visited[idx - 1] = 1;
          stack [top++] = idx - 1;
        }
        if (x < w - 1 && !visited[idx + 1] && heatmap[base + idx + 1]  >= threshold) {
          visited[idx + 1] = 1;
          stack [top++] = idx + 1;
        }
        if (y > 0 && !visited[idx - w] && heatmap[base + idx - w]  >= threshold) {
          visited[idx - w] = 1;
          stack [top++] = idx - w;
        }
        if (y < h - 1 && !visited[idx + w] && heatmap[base + idx + w]  >= threshold) {
          visited[idx + w] = 1;
          stack [top++] = idx + w;
        }
      }
      if (mass > bestMass) {
        bestMass = mass;
        bestX = sumX / mass;
        bestY = sumY / mass;
      }
    }

    confidences.push(peak);
    if (bestMass === 0) continue;
    // +0.5 centers the sample in its heatmap cell before scaling up.
    points.push({
      x: ((bestX + 0.5) / w) * frameWidth,
      y: ((bestY + 0.5) / h) * frameHeight,
    });
  }

  if (points.length !== 4) return { corners: null, confidences };
  const quad = orderQuad(points);
  if (!isConvex(quad)) return { corners: null, confidences };
  return { corners: quad, confidences };
}

