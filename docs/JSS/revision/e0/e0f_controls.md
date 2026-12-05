# E0f: BM25 vs Graph retrieval controls

Issues: 50. Recomputed rankings match the saved control scores on 50/50 issues.
Top-5 identical on 50/50 issues (by construction: the graph ordering puts the two-hop slice of the five BM25 seeds first, in BM25 order, and the seeds are BM25 ranks 1-5).
Rankings differ somewhere on 50/50 issues; the first differing rank is 6 at the earliest (median 44).
File Top-1: BM25 20/50, Graph 20/50; MRR BM25 0.5466, Graph 0.5469.
Issues whose patch-file rank differs between the controls: 3.
