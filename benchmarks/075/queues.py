from pathlib import Path
import subprocess
src='crates/larp-hle/src/modules/dstorage.rs'
def extract(rev,fn):
 s=subprocess.check_output(['git','show',rev+':'+src]).decode()
 a=s.index('fn '+fn+'(')
 return s[a:s.index('\n    }\n' if fn=='start_read' else '\n}\n',a)]+ '\n}\n'
s="""#![allow(dead_code)]
use std::{collections::{HashMap,VecDeque,BTreeMap},hint::black_box,time::{Instant,Duration}};
const COST:[u64;4]=[1000,100,10,1];
const MAX_HOL_BYPASS:usize=4;
const MEMORY_SOURCE:u32=1;
const ZLIB:u32=2;
const BCPACK:u32=4;
mod scratch{pub const RETAIN_CAP:usize=65536;}
mod stats{pub fn capped_start(){} pub fn capped_probe(){} pub fn refused(){} pub fn bypassed(_:usize){}}
#[derive(Clone)] struct Request {options:u32,source_size:u32,destination_size:u32}
impl Request {fn address_destination(&self)->Option<(usize,usize)>{None}}
#[derive(Clone)] struct Submission {stamp:u64,at:Instant}
#[derive(Default,Clone)] struct Lane {class:usize,clock:u64,reads:VecDeque<(u64,Request,Submission,Option<usize>)>,running:BTreeMap<u64,Option<(usize,usize)>>,bypasses:usize}
#[derive(Default,Clone)] struct Lanes {lanes:HashMap<u64,Lane>,clock:[u64;4],lane_now:[u64;4],staging:u64,staged:u64,now:u64,starved:bool}
struct Job{lane:u64,seq:u64,burst:bool,request:Request,into:Option<usize>,staging:u64,queued:u64,boost:bool}
"""+extract('HEAD','staging_bytes')+'impl Lanes {\n'+extract('926b76cb0a93','start_read').replace('fn start_read','fn baseline')+extract('HEAD','start_read')+'}\n'+"""
fn make(n:u64)->Lanes {
 let mut l=Lanes{staging:64<<20,..Default::default()};
 let at=Instant::now();
 for i in 0..n {
 let q=l.lanes.entry(i).or_default();
 q.class=(i%4) as usize;
 for j in 0..32 {q.reads.push_back((j*n+i,Request{options:ZLIB,source_size:1<<20,destination_size:2<<20},Submission{at,stamp:0},None));}
 }
 l
}
fn run(l:&mut Lanes,f:fn(&mut Lanes,bool)->Option<Job>)->(f64,u64){
 let mut checksum=0u64;let start=Instant::now();
 for _ in 0..200000 {
 let j=black_box(f(black_box(l),false).unwrap());
 checksum=checksum.wrapping_mul(31).wrapping_add(j.seq);
 l.staged-=j.staging;
 let q=l.lanes.get_mut(&j.lane).unwrap();
 q.running.remove(&j.seq);
 q.reads.push_back((j.seq,j.request,Submission{at:start,stamp:0},None));
 }
 (start.elapsed().as_nanos() as f64/200000.,checksum)
}
fn main(){
 for n in [1,2,4,8]{
 let l=make(n);
 for i in 0..22{
 let mut v=[(0.,0);2];
 for j in [i%2,1-i%2] {v[j]=run(&mut l.clone(),[Lanes::baseline,Lanes::start_read][j]);}
 assert_eq!(v[0].1,v[1].1);
 if i>=2{println!("lanes{n},{},200000,{:.3},{:.3}",i-1,v[0].0,v[1].0);}
 }
 }
}
"""
Path('scheduler075.rs').write_bytes(s.encode())
