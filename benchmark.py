"""Run from a full Toddy checkout with Python 3.10+, Git and Rust. Writes CSV to stdout."""
from pathlib import Path
import subprocess
import tempfile

BASE = "0585b4086b34ce767e0e2e16274ddab240ceba9a"
TODDY = "3cc11c831f00261e0ac9384831e4b81b195fceb7"
PREVIOUS = "3eb9fdd617cb6aa40196ac714ed869315e4cb7ae"


def source(rev, path):
    return subprocess.check_output(["git", "show", f"{rev}:crates/{path}"]).decode()


def pipeline(rev):
    src = source(rev, "larp-gpu/src/pipeline/make.rs")
    parts = ["use std::collections::HashSet;"]
    for name in ["quad_key", "with_quad_key", "drawn_history"]:
        if name == "with_quad_key" and rev == BASE:
            continue
        start = src.index("\nfn " + name) + 1
        parts.append("pub " + src[start:src.index("\n}", start) + 2])
    return "\n".join(parts)


HARNESS = r"""
#![allow(dead_code)]
mod vodka;
mod previous;
mod toddy;
mod old;
mod new;
use std::{collections::HashSet, hint::black_box, time::Instant};

fn sample(label: &str, n: usize, mut run: impl FnMut(usize)) {
    for i in 0..24 {
        let mut ns = [0.0; 2];
        for j in [i % 2, 1 - i % 2] {
            let start = Instant::now();
            run(j);
            ns[j] = start.elapsed().as_nanos() as f64 / n as f64;
        }
        if i >= 4 { println!("{label},{},{n},{:.3},{:.3}", i-3, ns[0], ns[1]); }
    }
}

// Fix page offsets independently of the heap allocator. Both builds
// use the exact same input and output addresses in each comparison.
fn at_offset(buf: &mut [u8], len: usize, offset: usize) -> &mut [u8] {
    let start = offset.wrapping_sub(buf.as_ptr() as usize) & 4095;
    &mut buf[start..start + len]
}

macro_rules! texture {
    ($name:literal,$w:literal,$h:literal,$mips:literal,$sw:ident,$n:literal) => {{
        macro_rules! layout {
            ($module:ident) => {{
                use $module::*;
                Layout::new(&Desc { dimension: Dimension::Tex2d, width:$w, height:$h,
                    depth:1, mips:$mips, element_bytes:4, block:1, samples:1,
                    swizzle:Swizzle::$sw }).unwrap()
            }}
        }
        let (a,b) = (layout!(vodka),layout!(toddy));
        let level = if $mips == 1 {0} else {a.first_tail_mip};
        assert_eq!(a.first_tail_mip,b.first_tail_mip);
        assert_eq!(a.size,b.size);
        let m = &a.mips[level as usize];
        let pitch = m.width as usize * 4;
        let size = a.size as usize;
        let len = pitch * m.height as usize;
        let mut source = vec![0; len + 4096];
        let rows = at_offset(&mut source, len, 0);
        for (i, byte) in rows.iter_mut().enumerate() {
            *byte = (i ^ (i >> 8) ^ (i >> 16)) as u8;
        }
        let mut tiled = vec![0; size + 4096];
        let x = at_offset(&mut tiled, size, 0);
        a.tile(x,level,0,rows,pitch,0).unwrap();
        let expected = x.to_vec();
        x.fill(0);
        b.tile(x,level,0,rows,pitch,0).unwrap();
        assert_eq!(x, expected.as_slice());
        sample(concat!($name,"_tile"),$n, |which| {
            if which == 0 {
                for _ in 0..$n { a.tile(black_box(x),level,0,black_box(rows),pitch,0).unwrap(); }
            } else {
                for _ in 0..$n { b.tile(black_box(x),level,0,black_box(rows),pitch,0).unwrap(); }
            }
        });
        let mut out = vec![0; len + 4096];
        let offsets: &[usize] = if $w == 128 { &[0, 16, 32, 48] } else { &[0] };
        for &delta in offsets {
            let dest = at_offset(&mut out, len, delta);
            let label = if delta == 0 { concat!($name,"_detile").to_owned() }
                else { format!("{}_detile_{}B", $name, delta) };
            dest.fill(0);
            a.detile(x,level,0,dest,pitch,0).unwrap();
            assert_eq!(dest,rows);
            dest.fill(0);
            b.detile(x,level,0,dest,pitch,0).unwrap();
            assert_eq!(dest,rows);
            sample(&label,$n, |which| {
                if which == 0 {
                    for _ in 0..$n { a.detile(black_box(x),level,0,black_box(dest),pitch,0).unwrap(); }
                } else {
                    for _ in 0..$n { b.detile(black_box(x),level,0,black_box(dest),pitch,0).unwrap(); }
                }
            });
            if delta == 16 {
                let c = layout!(previous);
                dest.fill(0);
                c.detile(x,level,0,dest,pitch,0).unwrap();
                assert_eq!(dest,rows);
                sample("previous_vs_fixed_16B",1000, |which| {
                    if which == 0 {
                        for _ in 0..1000 { c.detile(black_box(x),level,0,black_box(dest),pitch,0).unwrap(); }
                    } else {
                        for _ in 0..1000 { b.detile(black_box(x),level,0,black_box(dest),pitch,0).unwrap(); }
                    }
                });
            }
        }
    }}
}
fn main() {
    println!("case,round,iterations,baseline_ns,toddy_ns");
    texture!("linear64",64,64,1,LINEAR,30000);
    texture!("linear128",128,128,1,LINEAR,5000);
    texture!("linear1080p",1920,1080,1,LINEAR,30);
    texture!("tail",4096,4096,13,SW_64KB_S,1000);
    let keys:Vec<_>=(0..100000).map(|i|format!("{i:032x}")).collect();
    let drawn:HashSet<_>=keys.iter().step_by(20).map(|k|old::quad_key(k)).collect();
    let quads:HashSet<_>=keys.iter().step_by(17).cloned().collect();
    for k in &keys {
        assert_eq!(old::drawn_history(k,&drawn,&quads),new::drawn_history(k,&drawn,&quads));
        assert_eq!(old::quad_key(k),new::quad_key(k));
    }
    sample("history_100k",1, |which| {
        let f = [old::drawn_history, new::drawn_history][which];
        for k in &keys { black_box(f(k,&drawn,&quads)); }
    });
    sample("keys_100k",1, |which| {
        let f = [old::quad_key, new::quad_key][which];
        for k in &keys { black_box(f(k)); }
    });
}
"""

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    src = root / "src"
    src.mkdir()
    (root / "Cargo.toml").write_text("""[workspace]
[package]
name="toddy-bench"
version="0.1.0"
edition="2024"
[dependencies]
blake3="=1.8.7"
""", encoding="utf-8")
    (src / "previous.rs").write_text(source(PREVIOUS, "larp-formats/src/texture.rs"), encoding="utf-8")
    for rev, tex, pipe in [(BASE, "vodka", "old"), (TODDY, "toddy", "new")]:
        (src / f"{tex}.rs").write_text(source(rev, "larp-formats/src/texture.rs"), encoding="utf-8")
        (src / f"{pipe}.rs").write_text(pipeline(rev), encoding="utf-8")
    (src / "main.rs").write_text(HARNESS, encoding="utf-8")
    subprocess.run(["cargo", "run", "--release", "--offline", "--manifest-path",
                    str(root / "Cargo.toml")], check=True)
