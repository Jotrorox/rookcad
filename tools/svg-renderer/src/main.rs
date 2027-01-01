// Local static SVG compositor for artwork that needs fonts, CSS, filters,
// references, clipping or colour separation. The editor keeps only the
// resulting polygon geometry. No browser, script engine or URL loader.
mod assets;
mod trace;
use resvg::{tiny_skia, usvg};
use std::io::{self, Read, Write};
use std::sync::atomic::{AtomicBool, Ordering};
use trace::Rings;

const MAX_BYTES: usize = 8 * 1024 * 1024;
const LONG_SIDE: f32 = 3072.0;
type SvgResult<T> = Result<T, &'static str>;

#[derive(Clone, Copy, PartialEq, Debug)]
enum Ink {
    All,
    Dark,
    Light,
    Colour([u8; 3]),
}

impl Ink {
    fn parse(name: &str) -> SvgResult<Self> {
        Ok(match name {
            "all" => Self::All,
            "dark" => Self::Dark,
            "light" => Self::Light,
            _ if name.len() == 7
                && name.starts_with('#')
                && name[1..].bytes().all(|b| b.is_ascii_hexdigit()) =>
            {
                let rgb = u32::from_str_radix(&name[1..], 16).map_err(|_| "Invalid colour")?;
                Self::Colour([(rgb >> 16) as u8, (rgb >> 8) as u8, rgb as u8])
            }
            _ => return Err("Unknown ink selection"),
        })
    }

    fn includes(&self, rgb: [u8; 3], alpha: u8, threshold: u32) -> bool {
        if *self == Self::All {
            return alpha as u32 * 100 >= threshold * 255;
        }
        if alpha < 128 {
            return false;
        }
        let [r, g, b] = rgb.map(u32::from);
        let light = 2126 * r + 7152 * g + 722 * b >= threshold * 25500;
        match self {
            Self::Dark => !light,
            Self::Light => light,
            Self::Colour(target) => {
                if threshold == 1 {
                    return rgb == *target;
                }
                // A percentage of the RGB cube's maximum distance.
                let distance2: u32 = rgb
                    .into_iter()
                    .zip(target)
                    .map(|(v, t)| (v.abs_diff(*t) as u32).pow(2))
                    .sum();
                distance2 * 10000 <= 3 * 255 * 255 * threshold.pow(2)
            }
            Self::All => unreachable!(),
        }
    }
}

fn fonts() -> usvg::fontdb::Database {
    let mut db = usvg::fontdb::Database::new();
    db.load_system_fonts();
    let choose = |names: &[&str]| {
        names
            .iter()
            .find(|name| {
                db.faces()
                    .any(|face| face.families.iter().any(|(family, _)| family == **name))
            })
            .map(|s| s.to_string())
            .or_else(|| db.faces().next().map(|f| f.families[0].0.clone()))
            .unwrap_or_default()
    };
    let sans = choose(&[
        "Helvetica",
        "Arial",
        "DejaVu Sans",
        "Liberation Sans",
        "Noto Sans",
    ]);
    let serif = choose(&[
        "Times New Roman",
        "Times",
        "DejaVu Serif",
        "Liberation Serif",
    ]);
    let mono = choose(&[
        "Menlo",
        "Courier New",
        "DejaVu Sans Mono",
        "Liberation Mono",
    ]);
    db.set_sans_serif_family(sans);
    db.set_serif_family(serif);
    db.set_monospace_family(mono);
    db
}

fn render(source: &str, side: f32) -> SvgResult<tiny_skia::Pixmap> {
    let source = source.trim_start_matches('\u{feff}').trim();
    let wrapped;
    let xml =
        if source.starts_with("<svg") || source.starts_with("<?") || source.starts_with("<!--") {
            source
        } else {
            wrapped = format!("<svg xmlns='http://www.w3.org/2000/svg'>{source}</svg>");
            &wrapped
        };
    let doc = roxmltree::Document::parse_with_options(
        xml,
        roxmltree::ParsingOptions {
            allow_dtd: false,
            nodes_limit: 250_000,
            ..Default::default()
        },
    )
    .map_err(|_| "Invalid SVG or unsupported document type")?;
    if doc.root_element().tag_name().name() != "svg" {
        return Err("Expected SVG artwork");
    }
    let ids: std::collections::HashSet<_> = doc
        .descendants()
        .filter_map(|n| n.attribute("id"))
        .collect();
    for node in doc.descendants().filter(|n| n.is_element()) {
        let tag = node.tag_name().name();
        if matches!(
            tag,
            "script" | "foreignObject" | "animate" | "animateMotion" | "animateTransform" | "set"
        ) {
            return Err("Only static SVG artwork is supported");
        }
        for attr in node.attributes() {
            if attr.name() == "href" && tag != "a" {
                let href = attr.value().trim();
                if let Some(id) = href.strip_prefix('#') {
                    if id.is_empty() || !ids.contains(id) {
                        return Err("Missing SVG reference");
                    }
                } else if !(matches!(tag, "image" | "feImage") && href.starts_with("data:image/")) {
                    return Err("Embed images and references in the SVG");
                }
            }
        }
    }
    let missing = AtomicBool::new(false);
    let load = usvg::ImageHrefResolver::default_data_resolver();
    let fonts = usvg::FontdbResolver::new(fonts);
    let resolvers = usvg::Resolvers {
        font: &fonts,
        image_href: usvg::ImageHrefResolver {
            resolve_string: Box::new(|_, _, _| None),
            resolve_data: Box::new(|mime, data, opt, resolvers| {
                let value = load(mime, data, opt, resolvers);
                if value.is_none() {
                    missing.store(true, Ordering::Relaxed);
                }
                value
            }),
        },
    };
    let options = usvg::Options {
        max_depth: 128,
        ..Default::default()
    };
    let tree = usvg::Tree::from_xmltree(&doc, &options, &resolvers)
        .map_err(|_| "Could not lay out SVG")?;
    if missing.load(Ordering::Relaxed) {
        return Err("Invalid embedded image");
    }
    let size = tree.size();
    let scale = side / size.width().max(size.height());
    if !scale.is_finite() || scale <= 0.0 {
        return Err("Invalid SVG dimensions");
    }
    let width = (scale * size.width()).round().max(1.0) as u32;
    let height = (scale * size.height()).round().max(1.0) as u32;
    let mut pixels =
        tiny_skia::Pixmap::new(width, height).ok_or("Cannot allocate the SVG preview")?;
    let fit = tiny_skia::Transform::from_scale(
        width as f32 / size.width(),
        height as f32 / size.height(),
    );
    resvg::render(&tree, fit, &mut pixels.as_mut());
    Ok(pixels)
}

// Quantise only the palette histogram. Actual separations use the original
// rendered colours. Use a real sample, not the centre of its colour bin.
fn separate(pixels: &tiny_skia::Pixmap, ink: Ink, threshold: u32) -> SvgResult<(Vec<u32>, Rings)> {
    let mut colours = vec![(0u32, 0u32); 32768];
    let mut mask = Vec::with_capacity(pixels.pixels().len());
    for pixel in pixels.pixels() {
        let p = pixel.demultiply();
        let rgb = [p.red(), p.green(), p.blue()];
        mask.push(ink.includes(rgb, p.alpha(), threshold));
        if p.alpha() >= 128 {
            let bin = ((rgb[0] as usize >> 3) << 10)
                | ((rgb[1] as usize >> 3) << 5)
                | (rgb[2] as usize >> 3);
            let item = &mut colours[bin];
            item.0 += 1;
            if item.0 == 1 || p.alpha() == 255 {
                item.1 = u32::from_be_bytes([0, rgb[0], rgb[1], rgb[2]]);
            }
        }
    }
    colours.retain(|v| v.0 > 0);
    colours.sort_unstable_by(|a, b| b.cmp(a));
    let mut palette = Vec::<u32>::new();
    for (_, colour) in colours {
        if palette.iter().all(|c| {
            c.to_be_bytes()
                .into_iter()
                .zip(colour.to_be_bytes())
                .any(|(u, v)| u.abs_diff(v) > 28)
        }) {
            palette.push(colour);
            if palette.len() == 8 {
                break;
            }
        }
    }
    let rings = trace::contours(pixels.width() as usize, pixels.height() as usize, &mask)
        .ok_or("Artwork exceeds the contour budget")?;
    Ok((palette, rings))
}

fn run() -> SvgResult<()> {
    // Limit pathological filter trees and expansion of embedded resources.
    #[cfg(unix)]
    unsafe {
        let cpu = libc::rlimit {
            rlim_cur: 10,
            rlim_max: 12,
        };
        libc::setrlimit(libc::RLIMIT_CPU, &cpu);
        #[cfg(target_os = "linux")]
        {
            let cap = 1024 * 1024 * 1024;
            libc::setrlimit(
                libc::RLIMIT_AS,
                &libc::rlimit {
                    rlim_cur: cap,
                    rlim_max: cap,
                },
            );
        }
    }
    let mut args = std::env::args().skip(1);
    let ink = Ink::parse(&args.next().ok_or("Missing ink selection")?)?;
    let threshold = args
        .next()
        .and_then(|v| v.parse::<u32>().ok())
        .filter(|v| (1..=99).contains(v))
        .ok_or("Invalid threshold")?;
    let mut source = String::new();
    io::stdin()
        .take((MAX_BYTES + 1) as u64)
        .read_to_string(&mut source)
        .map_err(|_| "Expected UTF-8 SVG")?;
    if source.len() > MAX_BYTES {
        return Err("Artwork exceeds 8 MiB");
    }
    if let Some(path) = args.next() {
        if source.contains("href") {
            source = assets::expand(&source, std::path::Path::new(&path))?;
        }
    }
    let image = render(&source, LONG_SIDE)?;
    let (palette, rings) = separate(&image, ink, threshold)?;
    // Little-endian, fixed-width header and colours, followed by counted
    // rings of 16-bit coordinate pairs in the SVG viewport.
    let mut out = b"RKS1".to_vec();
    out.extend((palette.len() as u32).to_le_bytes());
    for rgb in palette {
        out.extend(rgb.to_le_bytes());
    }
    for ring in rings {
        out.extend((ring.len() as u32).to_le_bytes());
        for (x, y) in ring {
            out.extend(x.to_le_bytes());
            out.extend(y.to_le_bytes());
        }
    }
    io::stdout()
        .write_all(&out)
        .map_err(|_| "Cannot write contours")
}

fn main() {
    if let Err(message) = run() {
        eprintln!("{message}");
        std::process::exit(2);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn separate_colour_and_tone_with_registration() {
        let image = render(
            r##"<svg viewBox="0 0 80 20"><style>rect{fill:#fff}</style>
            <rect width="80" height="20"/><circle cx="60" cy="10" r="8" fill="#060302"/>
            </svg>"##,
            320.0,
        )
        .unwrap();
        let (palette, rings) = separate(&image, Ink::Dark, 50).unwrap();
        assert_eq!(rings.len(), 1);
        assert!(rings[0].iter().all(|(x, _)| *x > 40000));
        assert!(palette.contains(&0xffffff) && palette.contains(&0x060302));
        let (_, white) = separate(&image, Ink::Colour([255; 3]), 1).unwrap();
        assert_eq!(white.len(), 2);
        let black = Ink::Colour([0; 3]);
        assert!(!black.includes([0, 1, 1], 255, 1));
        assert!(black.includes([0, 1, 1], 255, 2));
    }

    #[test]
    fn nested_viewports_patterns_and_local_symbols() {
        let image = render(
            r##"<svg viewBox="0 0 100 50">
           <defs><symbol id="disc" viewBox="0 0 10 10"><circle cx="5" cy="5" r="4"/></symbol>
           <pattern id="row" width="20" height="50" patternUnits="userSpaceOnUse">
              <use href="#disc" width="20" height="20"/>
           </pattern></defs>
           <svg x="20" y="12" width="60" height="26" viewBox="0 0 60 26">
              <rect width="60" height="26" fill="url(#row)"/>
           </svg></svg>"##,
            400.0,
        )
        .unwrap();
        let (_, rings) = separate(&image, Ink::All, 50).unwrap();
        assert_eq!(rings.len(), 3);
        assert!(rings
            .iter()
            .flatten()
            .all(|(x, _)| (13000..53000).contains(x)));
    }

    #[test]
    fn embedded_image_and_blur_follow_alpha_threshold() {
        let image = render(
            r##"<svg viewBox="0 0 100 100">
        <defs><filter id="soft" x="-60%" y="-60%" width="220%" height="220%">
        <feGaussianBlur stdDeviation="3"/></filter></defs>
        <rect x="20" y="20" width="60" height="60" filter="url(#soft)"/></svg>"##,
            256.0,
        )
        .unwrap();
        let left = |cut| {
            separate(&image, Ink::All, cut)
                .unwrap()
                .1
                .into_iter()
                .flatten()
                .map(|p| p.0)
                .min()
                .unwrap()
        };
        assert!(left(15) < left(85));
        let png = render(r#"<svg width="20" height="20"><image width="20" height="20" href="data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="/></svg>"#,64.0).unwrap();
        assert!(!separate(&png, Ink::All, 50).unwrap().1.is_empty());
    }

    #[test]
    fn only_static_embedded_inputs() {
        for s in [
            "<use href='#missing'/>",
            "<image href='file:///tmp/icon.png'/>",
            "<use href='a.svg#b'/>",
            "<script>alert(1)</script>",
            "<foreignObject/>",
            "<svg><animate attributeName='r'/></svg>",
            "<svg><g></svg>",
        ] {
            assert!(render(s, 64.0).is_err(), "{s}");
        }
    }
}
