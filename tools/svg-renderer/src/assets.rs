// Import explicitly linked static artwork under the chosen file's directory.
// Clipboard input has no directory. In either case the renderer itself has
// no URL or filesystem resolver.
use super::{SvgResult, MAX_BYTES};
use base64::prelude::*;
use std::collections::HashMap;
use std::io::Read;
use std::path::{Component, Path};

fn resource(root: &Path, name: &str, remaining: &mut usize) -> SvgResult<Vec<u8>> {
    if name.contains([':', '\\', '?', '%']) || name.is_empty() {
        return Err("Use a relative artwork path");
    }
    let mut path = root.to_path_buf();
    for piece in Path::new(name).components() {
        match piece {
            Component::CurDir => continue,
            Component::Normal(n) => path.push(n),
            _ => return Err("Artwork must stay in the SVG folder"),
        }
        let info = path.symlink_metadata().map_err(|_| "Missing SVG asset")?;
        if info.is_symlink() || !(info.is_dir() || info.is_file()) {
            return Err("Unsupported artwork path");
        }
    }
    let mut file = std::fs::OpenOptions::new();
    file.read(true);
    #[cfg(unix)]
    {
        use std::os::unix::fs::OpenOptionsExt;
        file.custom_flags(libc::O_NOFOLLOW | libc::O_NONBLOCK);
    }
    let mut bytes = Vec::new();
    file.open(path)
        .and_then(|f| f.take(*remaining as u64 + 1).read_to_end(&mut bytes))
        .map_err(|_| "Cannot read SVG asset")?;
    *remaining = remaining
        .checked_sub(bytes.len())
        .ok_or("Linked assets exceed 8 MiB")?;
    Ok(bytes)
}

fn apply(text: &str, edits: Vec<(std::ops::Range<usize>, String)>) -> SvgResult<String> {
    let mut output = String::new();
    let mut at = 0;
    for (range, value) in edits {
        if at > range.start || output.len() + range.start - at + value.len() > 3 * MAX_BYTES {
            return Err("Excessive SVG expansion");
        }
        output.push_str(&text[at..range.start]);
        output.push_str(&value);
        at = range.end;
    }
    output.push_str(&text[at..]);
    Ok(output)
}

// Prefix a referenced icon sheet's IDs once per file, including its
// internal gradient and clip references. Keep style attributes intact.
fn symbols(source: &str, prefix: &str) -> SvgResult<String> {
    let doc = roxmltree::Document::parse(source).map_err(|_| "Invalid SVG symbol sheet")?;
    let root = doc.root_element();
    if root.tag_name().name() != "svg" {
        return Err("Expected an SVG symbol sheet");
    }
    let mut edits = vec![];
    let span = root.range();
    for node in root.descendants().filter(|n| n.is_element()) {
        for a in node.attributes() {
            let value = a.value();
            let replacement = match a.name() {
                "id" => format!("{prefix}{value}"),
                "href" if value.starts_with('#') => format!("#{prefix}{}", &value[1..]),
                "href" if !value.starts_with("data:image/") => {
                    return Err("Nested external SVG reference")
                }
                _ if value.contains("url(#") => value.replace("url(#", &format!("url(#{prefix}")),
                _ => continue,
            };
            let range = a.range_value();
            if source[range.clone()].contains('&') {
                return Err("Escaped resource identifier");
            }
            edits.push((
                range.start - span.start..range.end - span.start,
                replacement,
            ));
        }
    }
    apply(&source[span], edits)
}

pub fn expand(text: &str, source: &Path) -> SvgResult<String> {
    let doc = roxmltree::Document::parse_with_options(
        text,
        roxmltree::ParsingOptions {
            nodes_limit: 250_000,
            ..Default::default()
        },
    )
    .map_err(|_| "Invalid SVG document")?;
    let root = source.parent().ok_or("Missing source directory")?;
    let mut available = MAX_BYTES;
    let mut edits = vec![];
    let mut defs = String::new();
    let mut sheets = HashMap::<&str, String>::new();
    let mut count = 0;
    for node in doc.descendants().filter(|n| n.is_element()) {
        let tag = node.tag_name().name();
        if !matches!(tag, "image" | "feImage" | "use") {
            continue;
        }
        for a in node.attributes().filter(|a| a.name() == "href") {
            let value = a.value().trim();
            if value.starts_with('#') || value.starts_with("data:image/") {
                continue;
            }
            count += 1;
            if count > 1024 {
                return Err("Too many linked assets");
            }
            let replacement = if tag == "use" {
                let (name, id) = value.split_once('#').ok_or("Expected a symbol fragment")?;
                if !name.to_ascii_lowercase().ends_with(".svg")
                    || !id
                        .chars()
                        .all(|c| c.is_alphanumeric() || matches!(c, '-' | '_' | '.' | ':'))
                {
                    return Err("Invalid SVG symbol");
                }
                if !sheets.contains_key(name) {
                    let prefix = format!("rookcad_asset_{}_", sheets.len());
                    let data = resource(root, name, &mut available)?;
                    let sheet = std::str::from_utf8(&data).map_err(|_| "Expected UTF-8 symbols")?;
                    defs.push_str(&symbols(sheet, &prefix)?);
                    sheets.insert(name, prefix);
                }
                format!("#{}{id}", sheets[name])
            } else {
                let ext = value.rsplit('.').next().unwrap_or("").to_ascii_lowercase();
                let mime = match ext.as_str() {
                    "png" => "png",
                    "jpg" | "jpeg" => "jpeg",
                    "gif" => "gif",
                    "webp" => "webp",
                    "svg" => "svg+xml",
                    _ => return Err("Unsupported local image format"),
                };
                let bytes = resource(root, value, &mut available)?;
                format!("data:image/{mime};base64,{}", BASE64_STANDARD.encode(bytes))
            };
            edits.push((a.range_value(), replacement));
        }
    }
    if !defs.is_empty() {
        let last = doc
            .root_element()
            .last_child()
            .ok_or("Missing SVG content")?
            .range()
            .end;
        edits.push((last..last, format!("<defs>{defs}</defs>")));
    }
    apply(text, edits)
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn local_symbols_reuse_one_sheet_and_stay_scoped() {
        let base = std::env::temp_dir().join(format!("rookcad-svg-{}", std::process::id()));
        std::fs::create_dir(&base).unwrap();
        let symbol = base.join("set.svg");
        std::fs::write(&symbol,r#"<svg><symbol id="disc" viewBox="0 0 10 10"><circle cx="5" cy="5" r="4"/></symbol></svg>"#).unwrap();
        let src = base.join("main.svg");
        let text=expand(r#"<svg viewBox="0 0 100 50"><use href="set.svg#disc" width="50" height="50"/><use href="set.svg#disc" x="50" width="50" height="50"/></svg>"#,&src).unwrap();
        assert_eq!(text.matches("<symbol").count(), 1);
        let img = crate::render(&text, 256.0).unwrap();
        assert_eq!(
            crate::separate(&img, crate::Ink::All, 50).unwrap().1.len(),
            2
        );
        for outside in [
            "../other.svg",
            "/tmp/icon.svg",
            "https://example.test/other.svg",
            "file:other.svg",
        ] {
            assert!(expand(&format!(r#"<svg><image href="{outside}"/></svg>"#), &src).is_err());
        }
        std::fs::remove_file(symbol).unwrap();
        std::fs::remove_dir(base).unwrap();
    }
}
