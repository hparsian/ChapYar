

/**
 * Order four arbitrary points as [top-left, top-right, bottom-right, bottom-left]
 * by sorting them by angle around their centroid, then rotating so the corner
 * with the smallest x+y (closest to the top-left) comes first.
 */
export function orderQuad(points         )       {
  if (points.length !== 4) {
    throw new Error(`orderQuad expects 4 points, got ${points.length}`);
  }
  const cx = (points[0] .x + points[1] .x + points[2] .x + points[3] .x) / 4;
  const cy = (points[0] .y + points[1] .y + points[2] .y + points[3] .y) / 4;
  const sorted = [...points].sort(
    (a, b) => Math.atan2(a.y - cy, a.x - cx) - Math.atan2(b.y - cy, b.x - cx),
  );
  let start = 0;
  let best = Infinity;
  for (let i = 0; i < 4; i++) {
    const s = sorted[i] .x + sorted[i] .y;
    if (s < best) {
      best = s;
      start = i;
    }
  }
  return [
    sorted[start] ,
    sorted[(start + 1) % 4] ,
    sorted[(start + 2) % 4] ,
    sorted[(start + 3) % 4] ,
  ];
}

/** Signed area via the shoelace formula; positive for the TL,TR,BR,BL winding. */
export function quadArea(quad      )         {
  let sum = 0;
  for (let i = 0; i < 4; i++) {
    const a = quad[i] ;
    const b = quad[(i + 1) % 4] ;
    sum += a.x * b.y - b.x * a.y;
  }
  return Math.abs(sum) / 2;
}

export function quadCentroid(quad      )        {
  return {
    x: (quad[0].x + quad[1].x + quad[2].x + quad[3].x) / 4,
    y: (quad[0].y + quad[1].y + quad[2].y + quad[3].y) / 4,
  };
}

/** True when all cross products around the quad share a sign (no self-intersection, no reflex corner). */
export function isConvex(quad      )          {
  let sign = 0;
  for (let i = 0; i < 4; i++) {
    const a = quad[i] ;
    const b = quad[(i + 1) % 4] ;
    const c = quad[(i + 2) % 4] ;
    const cross = (b.x - a.x) * (c.y - b.y) - (b.y - a.y) * (c.x - b.x);
    if (cross === 0) return false;
    const s = Math.sign(cross);
    if (sign === 0) sign = s;
    else if (s !== sign) return false;
  }
  return true;
}

export function edgeLengths(quad      )                                   {
  const d = (a       , b       ) => Math.hypot(b.x - a.x, b.y - a.y);
  return [
    d(quad[0], quad[1]),
    d(quad[1], quad[2]),
    d(quad[2], quad[3]),
    d(quad[3], quad[0]),
  ];
}

export function lerpPoint(a       , b       , t        )        {
  return { x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t };
}

/** Bilinear interpolation inside a quad: u across the top/bottom edges, v down the sides. */
export function quadBilinear(quad      , u        , v        )        {
  const top = lerpPoint(quad[0], quad[1], u);
  const bottom = lerpPoint(quad[3], quad[2], u);
  return lerpPoint(top, bottom, v);
}







/**
 * Mapping from source-video pixels to the displayed CSS box of a video element
 * rendered with `object-fit: cover` (uniform scale to fill, centered crop).
 */
export function coverTransform(
  videoW        ,
  videoH        ,
  viewW        ,
  viewH        ,
)                {
  const scale = Math.max(viewW / videoW, viewH / videoH);
  return {
    scale,
    offsetX: (viewW - videoW * scale) / 2,
    offsetY: (viewH - videoH * scale) / 2,
  };
}

export function applyViewTransform(t               , p       )        {
  return { x: p.x * t.scale + t.offsetX, y: p.y * t.scale + t.offsetY };
}

export function mapQuadToView(t               , quad      )       {
  return [
    applyViewTransform(t, quad[0]),
    applyViewTransform(t, quad[1]),
    applyViewTransform(t, quad[2]),
    applyViewTransform(t, quad[3]),
  ];
}

