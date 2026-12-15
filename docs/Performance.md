# Toddy 0.7.5 performance checks

Compared commit e7c6141b9e4d with the v0.7.5 release at 926b76cb0a93. Both benchmarks used the same PC and Rust Zen 3 target. Each time is the median of 60 samples from three runs with alternating order. Negative percentages indicate less CPU time.

Texture tests use the same input and output addresses and check output equality. History and key rows time 100,000 operations. Queue tests use the extracted admission functions with synthetic in-memory queues, mock requests and a sequence checksum. They include queue recycling and exclude disk I/O, decompression, GPU work and lock contention. The queue count is independent of CPU worker count.

These results do not predict gameplay FPS or latency. No gameplay capture was made.

| Workload | v0.7.5 (µs) | Toddy (µs) | Time change |
|---|---:|---:|---:|
| linear64_tile | 0.3003 | 0.1598 | -46.8% |
| linear64_detile | 0.3262 | 0.1623 | -50.2% |
| linear128_tile | 1.0520 | 1.0580 | +0.6% |
| linear128_detile | 1.0656 | 1.0613 | -0.4% |
| linear128_detile_16B | 1.2722 | 1.2751 | +0.2% |
| linear128_detile_32B | 1.0657 | 1.0639 | -0.2% |
| linear128_detile_48B | 1.1935 | 1.1362 | -4.8% |
| linear1080p_tile | 154.0650 | 154.9333 | +0.6% |
| linear1080p_detile | 154.8433 | 154.8483 | +0.0% |
| tail_tile | 15.4450 | 2.8743 | -81.4% |
| tail_detile | 14.5095 | 2.0313 | -86.0% |
| history_100k | 28100.2000 | 15591.1500 | -44.5% |
| keys_100k | 22564.8500 | 22456.1500 | -0.5% |
| lanes1 | 0.0775 | 0.0642 | -17.2% |
| lanes2 | 0.0902 | 0.0777 | -13.8% |
| lanes4 | 0.1128 | 0.0995 | -11.8% |
| lanes8 | 0.1590 | 0.1418 | -10.8% |
