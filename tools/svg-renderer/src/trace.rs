// Trace the boundary of the selected ink. Each oriented unit edge has
// ink on its right. At diagonal contacts always take the right turn, so
// adjacent islands do not become a self-touching contour.
type Vertex = (i32, i32);
const MAX_EDGES: usize = 65536;
const MAX_BOUNDARY: usize = 1_000_000;
pub type Rings = Vec<Vec<(u16, u16)>>;

fn squared(p: Vertex, q: Vertex) -> f64 {
    ((p.0 - q.0).pow(2) + (p.1 - q.1).pow(2)) as f64
}

fn segment_distance2(p: Vertex, a: Vertex, b: Vertex) -> f64 {
    let (u, v) = ((b.0 - a.0) as f64, (b.1 - a.1) as f64);
    let (x, y) = ((p.0 - a.0) as f64, (p.1 - a.1) as f64);
    let t = ((u * x + v * y) / (u * u + v * v).max(1.0)).clamp(0.0, 1.0);
    (x - t * u).powi(2) + (y - t * v).powi(2)
}

// Iterative Ramer-Douglas-Peucker. A tolerance just over a pixel removes
// the staircase along a long diagonal. Keep very small islands and holes.
fn simplify(points: &[Vertex], budget: &mut usize) -> Option<Vec<Vertex>> {
    let mut keep = vec![false; points.len()];
    let far = (1..points.len() - 1).max_by_key(|i| squared(points[0], points[*i]) as u64)?;
    keep[0] = true;
    keep[far] = true;
    let mut pending = vec![(0, far), (far, points.len() - 1)];
    let epsilon = if squared(points[0], points[far]) < 64.0 {
        0.24
    } else {
        1.12
    };
    while let Some((a, b)) = pending.pop() {
        *budget = budget.checked_sub(b - a)?;
        let mut candidate = None;
        let mut distance = epsilon;
        for i in a + 1..b {
            let d = segment_distance2(points[i], points[a], points[b]);
            if d > distance {
                distance = d;
                candidate = Some(i);
            }
        }
        if let Some(i) = candidate {
            keep[i] = true;
            pending.extend([(a, i), (i, b)]);
        }
    }
    let ring: Vec<_> = points
        .iter()
        .zip(keep)
        .filter_map(|(&p, k)| k.then_some(p))
        .collect();
    if ring.len() >= 3 {
        Some(ring)
    } else {
        Some(points[..points.len() - 1].to_vec())
    }
}

pub fn contours(width: usize, height: usize, mask: &[bool]) -> Option<Rings> {
    let stride = width + 1;
    let mut next = vec![0u8; stride * (height + 1)];
    let mut boundary = 0;
    for y in 0..height {
        for x in 0..width {
            let i = y * width + x;
            if !mask[i] {
                continue;
            }
            let p = y * stride + x;
            if y == 0 || !mask[i - width] {
                next[p] |= 1;
                boundary += 1;
            }
            if x + 1 == width || !mask[i + 1] {
                next[p + 1] |= 2;
                boundary += 1;
            }
            if y + 1 == height || !mask[i + width] {
                next[p + 1 + stride] |= 4;
                boundary += 1;
            }
            if x == 0 || !mask[i - 1] {
                next[p + stride] |= 8;
                boundary += 1;
            }
        }
    }
    if boundary > MAX_BOUNDARY {
        return None;
    }
    let mut rings = vec![];
    let mut edges = 0;
    let mut budget = 32_000_000;
    for start in 0..next.len() {
        while next[start] != 0 {
            let mut points = vec![];
            let mut p = start;
            let mut dir = next[p].trailing_zeros() as u8;
            loop {
                boundary = boundary.checked_sub(1)?;
                points.push(((p % stride) as i32, (p / stride) as i32));
                next[p] &= !(1 << dir);
                p = match dir {
                    0 => p + 1,
                    1 => p + stride,
                    2 => p - 1,
                    _ => p - stride,
                };
                if p == start {
                    break;
                }
                let right = (dir + 1) % 4;
                dir = if next[p] & (1 << right) != 0 {
                    right
                } else {
                    next[p].trailing_zeros() as u8
                };
                if dir >= 4 {
                    return None;
                }
            }
            points.push(points[0]);
            let ring = simplify(&points, &mut budget)?;
            edges += ring.len();
            if edges > MAX_EDGES {
                return None;
            }
            let unit = |v: i32, size: usize| ((v as usize * 65535 + size / 2) / size) as u16;
            rings.push(
                ring.into_iter()
                    .map(|(x, y)| (unit(x, width), unit(y, height)))
                    .collect(),
            );
        }
    }
    Some(rings)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn holes_touching_islands_and_viewport_edges() {
        let mask = [
            true, true, true, false, true, false, true, false, true, true, true, false, false,
            false, false, true,
        ];
        let rings = contours(4, 4, &mask).unwrap();
        assert_eq!(rings.len(), 3);
        assert!(rings.iter().all(|r| r.len() == 4));
        assert!(rings[0].contains(&(0, 0)));
        assert!(rings[2].contains(&(65535, 65535)));
    }
    #[test]
    fn diagonals_reduce_to_straight_sides() {
        let mask: Vec<_> = (0..256 * 256).map(|p| p % 256 <= p / 256).collect();
        let rings = contours(256, 256, &mask).unwrap();
        assert_eq!(rings.len(), 1);
        assert_eq!(rings[0].len(), 3);
    }
}
