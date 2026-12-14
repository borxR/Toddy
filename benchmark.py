"""Run from a full Toddy checkout with Python 3.10+, Git and Rust. Writes CSV to stdout."""
from pathlib import Path
import subprocess
import tempfile

BASE = "0585b4086b34ce767e0e2e16274ddab240ceba9a"
TODDY = "3eb9fdd617cb6aa40196ac714ed869315e4cb7ae"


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
mod toddy;
mod old;
mod new;
use std::{collections::HashSet, hint::black_box, time::Instant};

fn sample(label: &str, n: usize, mut a: impl FnMut(), mut b: impl FnMut()) {
    let funcs: [&mut dyn FnMut(); 2] = [&mut a, &mut b];
    for i in 0..24 {
        let mut ns = [0.0; 2];
        for j in [i % 2, 1 - i % 2] {
            let start = Instant::now();
            for _ in 0..n { funcs[j](); }
            ns[j] = start.elapsed().as_nanos() as f64 / n as f64;
        }
        if i >= 4 { println!("{label},{},{n},{:.3},{:.3}", i-3, ns[0], ns[1]); }
    }
}

fn pattern(n: usize) -> Vec<u8> {
    (0..n).map(|i| (i ^ (i >> 8) ^ (i >> 16)) as u8).collect()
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
        let rows = pattern(pitch * m.height as usize);
        eprintln!("{} level {} {}x{}", $name, level, m.width, m.height);
        let mut x = vec![0; a.size as usize];
        let mut y = x.clone();
        a.tile(&mut x,level,0,&rows,pitch,0).unwrap();
        b.tile(&mut y,level,0,&rows,pitch,0).unwrap();
        assert!(x == y);
        sample(concat!($name,"_tile"),$n,
            || a.tile(black_box(&mut x),level,0,black_box(&rows),pitch,0).unwrap(),
            || b.tile(black_box(&mut y),level,0,black_box(&rows),pitch,0).unwrap());
        let mut u = vec![0; rows.len()];
        let mut v = u.clone();
        a.detile(&x,level,0,&mut u,pitch,0).unwrap();
        b.detile(&x,level,0,&mut v,pitch,0).unwrap();
        assert!(u == rows && v == rows);
        sample(concat!($name,"_detile"),$n,
            || a.detile(black_box(&x),level,0,black_box(&mut u),pitch,0).unwrap(),
            || b.detile(black_box(&x),level,0,black_box(&mut v),pitch,0).unwrap());
    }}
}
fn main() {
    println!("case,round,iterations,vodka_ns,toddy_ns");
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
    sample("history_100k",1,
        || for k in &keys { black_box(old::drawn_history(k,&drawn,&quads)); },
        || for k in &keys { black_box(new::drawn_history(k,&drawn,&quads)); });
    sample("keys_100k",1,
        || for k in &keys { black_box(old::quad_key(k)); },
        || for k in &keys { black_box(new::quad_key(k)); });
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
    for rev, tex, pipe in [(BASE, "vodka", "old"), (TODDY, "toddy", "new")]:
        (src / f"{tex}.rs").write_text(source(rev, "larp-formats/src/texture.rs"), encoding="utf-8")
        (src / f"{pipe}.rs").write_text(pipeline(rev), encoding="utf-8")
    (src / "main.rs").write_text(HARNESS, encoding="utf-8")
    subprocess.run(["cargo", "run", "--release", "--offline", "--manifest-path",
                    str(root / "Cargo.toml")], check=True)
