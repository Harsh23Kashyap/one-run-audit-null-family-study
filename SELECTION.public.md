# SELECTION: Yuan Tian (UCLA)

Checked 2026-12-01. Candidates come from her own publication list (https://www.ytian.info/research) plus three further papers from a private reading list. Authorship was verified from each paper's arXiv author block. Licenses were read from each repository's root listing through the GitHub contents API and, where a LICENSE file exists, from the file itself. The three reading-list papers were checked first.

Feasibility gate: authorship (UCLA professor is an author, affiliation shown), access (open PDF), artifact (code and its license), data (public, license), compute fit (CPU-only Apple laptop, free tools, no paid API, primary experiment under about an hour), scale (the effect still shows at a size this laptop can run). Substance scores: scientific value 30, centrality 25, headroom 20, scale invariance 15, application and fit 10.

## 1. Tight Privacy Audit in One Run (chosen)

- Venue and year: arXiv 2509.08704, v1 10 Sep 2025, v2 18 Sep 2026. The code README says "to appear in 2027 IEEE Symposium on Security and Privacy"; not confirmed from a venue page.
- Authors: Zihang Xiang (UCLA), Tianhao Wang (University of Virginia), Hanshen Xiao (Purdue University), Yuan Tian (UCLA), Di Wang (KAUST). Professor is author 4 of 5. Her homepage news says Zihang Xiang joined her lab.
- Open access: https://arxiv.org/abs/2509.08704v2
- Code: https://github.com/zihangxiang/tight-privacy-audit-in-one-run, commit 4d0a20a (2026-11-26). No LICENSE file in the tree; GitHub's license endpoint returns 404. Use stays in private/; public code must reimplement the method from the paper.
- Data: the mechanism audits (Gaussian, Laplace, sub-sampled Gaussian, randomized response) use synthetic canary bits and need no dataset. The DP-SGD audit uses CIFAR-10; its license was not checked because that experiment is out of scope here.
- Gate: authorship pass; access pass; artifact pass for private use only (no license); data pass; compute pass for the mechanism audits (the code needs only numpy and scipy, and the tail bound is a one-dimensional integral plus a bisection); the DP-SGD experiment (ResNet14 on CIFAR-10, the paper notes GPU memory limits) fails the CPU gate and is excluded; scale pass, since the paper's own mechanism experiments use n from 10^2 to 10^6 canaries, which is the size the method is defined at.
- Scores: value 26, centrality 22, headroom 16, scale invariance 14, fit 8. Total 86 of 100.
- Why these scores: it claims the first tight one-run audit for (eps, delta)-DP with delta > 0, a gap the two prior one-run methods left open. Headroom exists because the reported eps is a lower bound only when the mechanism lies in the searched null family (the repo docs say so, the paper does not), no experiment reports how often the bound exceeds the true eps over repeated audits, and the dashed "true eps" lines in Figures 3 and 5 sit 6 to 15 percent above the closed-form mu-GDP values at the captioned delta = 1e-5 (my reading of the plots; see READ_COVERAGE.json open questions).

## 2. What Distributions are Robust to Indiscriminate Poisoning Attacks for Linear Learners?

- Venue and year: NeurIPS 2023; arXiv 2307.01073v2 (9 Nov 2023).
- Authors: Fnu Suya (University of Virginia), Xiao Zhang (CISPA), Yuan Tian (University California Los Angeles), David Evans (University of Virginia). Professor is author 3 of 4.
- Open access: https://arxiv.org/abs/2307.01073v2
- Code: no repository link in the v2 text (searched for "github" and "available at"). The first author's GitHub account has poisoning repositories, several without a license, none confirmed as this paper's code.
- Data: MNIST digit pairs, Dogfish, Enron, Adult; public, licenses not checked.
- Gate: authorship pass; access pass; artifact fail (no official code); data pass; compute likely pass (linear SVM and logistic regression) but the attacks it explains (KKT, Min-Max, Model-Targeted) would all need reimplementing, run time unmeasured; scale pass.
- Scores: value 22, centrality 15, headroom 14, scale invariance 12, fit 5. Total 68.

## 3. Breaking the Illusion: Automated Reasoning of GDPR Consent Violations

- Venue and year: IEEE S&P 2026; arXiv 2512.22789v1 (28 Dec 2025).
- Authors: Ying Li (UCLA), Wenjun Qiu (University of Toronto), Faysal Hossain Shezan (UT Arlington), Kunlin Cai (UCLA), Michelangelo van Dam (in2it), Lisa Austin (University of Toronto), David Lie (University of Toronto), Yuan Tian (UCLA). Professor is last author, 8 of 8.
- Open access: https://arxiv.org/abs/2512.22789v1
- Code: https://github.com/UCLA-Security-and-Privacy-Lab/Cosmic; no LICENSE file at the root (.gitignore, PP_analysis, PolicyParser, README.md, ViolationReasoning, WebformExtraction).
- Data: 5,823 websites and 3,598 forms crawled by the authors; release not confirmed.
- Gate: authorship pass; access pass; artifact private only; data unclear; compute fail: an LLM-based web agent on WebArena with Playwright and OpenAIEmbeddings (paid API); scale fail: the result depends on a live crawl of thousands of sites.
- Scores: value 25, centrality 24, headroom 15, scale invariance 6, fit 10. Total 80, but it fails the gate.
- It is the closest match to the target area ("Reasoning over compliance violations").

## 4. SoK: Towards Effective Automated Vulnerability Repair

- Venue and year: USENIX Security 2025; arXiv 2501.18820v1 (31 Jan 2025).
- Authors: Ying Li (UCLA), Faysal Hossain Shezan (UT Arlington), Bomin Wei (UCLA), Gang Wang (UIUC), Yuan Tian (UCLA). Professor is last author, 5 of 5.
- Open access: https://arxiv.org/abs/2501.18820v1
- Code: no benchmark repository named in the text; it points to a project page, https://sok-avr.github.io, not checked.
- Data: several vulnerability repair datasets; licenses not checked.
- Gate: authorship pass; access pass; artifact unclear; compute fail: benchmarking repair tools, including LLM-based ones, on C, C++ and Java projects needs compile-from-source toolchains and GPUs.
- Scores: value 20, centrality 22, headroom 12, scale invariance 5, fit 7. Total 66.

## 5. Where Have You Been? A Study of Privacy Risk for Point-of-Interest Recommendation

- Venue and year: KDD 2024; arXiv 2310.18606v2 (5 Jul 2024).
- Authors: Kunlin Cai (UCLA), Jinghuai Zhang (UCLA), Zhiqing Hong (Rutgers), William Shand (UCLA), Guang Wang (Florida State), Desheng Zhang (Rutgers), Jianfeng Chi (Meta), Yuan Tian (UCLA). Professor is last author, 8 of 8.
- Open access: https://arxiv.org/abs/2310.18606v2
- Code: https://github.com/KunlinChoi/POIPrivacy; no LICENSE file at the root; repository size about 116 MB.
- Data: Foursquare and Gowalla check-in datasets; public, licenses not checked.
- Gate: authorship pass; access pass; artifact private only; data pass; compute uncertain: the attacks target trained POI recommenders (GETNext, LSTPM) whose training is GPU-oriented, CPU time unmeasured; scale partial.
- Scores: value 20, centrality 22, headroom 14, scale invariance 8, fit 6. Total 70.

## 6. BadMerging: Backdoor Attacks Against Model Merging

- Venue and year: CCS 2024; arXiv 2408.07362v2 (2 Sep 2024).
- Authors: Jinghuai Zhang (UCLA), Jianfeng Chi (Meta), Zheng Li (CISPA), Kunlin Cai (UCLA), Yang Zhang (CISPA), Yuan Tian (UCLA). Professor is last author, 6 of 6.
- Open access: https://arxiv.org/abs/2408.07362v2
- Code: https://github.com/jzhang538/BadMerging; no LICENSE file at the root.
- Data: public image classification task datasets; licenses not checked.
- Gate: authorship pass; access pass; artifact private only; compute fail: fine-tuning and merging CLIP-like ViT models.
- Scores: value 22, centrality 22, headroom 13, scale invariance 5, fit 5. Total 67.

## 7. SoK: Pitfalls in Evaluating Black-Box Attacks

- Venue and year: IEEE SaTML 2024; arXiv 2310.17534v2 (14 Feb 2024).
- Authors: Fnu Suya (University of Maryland), Anshuman Suri (University of Virginia), Tingwei Zhang (Cornell), Jingtao Hong (Columbia), Yuan Tian (UCLA), David Evans (University of Virginia). Professor is author 5 of 6.
- Open access: https://arxiv.org/abs/2310.17534v2
- Code: https://github.com/iamgroot42/blackboxsok; no LICENSE file at the root.
- Data: ImageNet and CIFAR-10 models.
- Gate: authorship pass; access pass; artifact private only; compute fail: the paper reports a GTX 1080 Ti GPU server for its attacks.
- Scores: value 18, centrality 15, headroom 12, scale invariance 6, fit 4. Total 55.

## 8. PLUE: Language Understanding Evaluation Benchmark for Privacy Policies in English

- Venue and year: ACL 2023; arXiv 2212.10011v2 (12 May 2023).
- Authors: Jianfeng Chi (Meta AI, University of Virginia), Wasi Uddin Ahmad (UCLA), Yuan Tian (UCLA), Kai-Wei Chang (UCLA). Professor is author 3 of 4.
- Open access: https://arxiv.org/abs/2212.10011v2
- Code: https://github.com/JFChi/PLUE, MIT License (LICENSE file read: "MIT License, Copyright (c) 2021 Wasi Ahmad").
- Data: several privacy-policy task datasets with their own terms; not checked.
- Gate: authorship pass; access pass; artifact pass; compute fail for the main result: continued pre-training is reported as 100k steps on Tesla V100 GPUs, about 100 hours in total; CPU fine-tuning of small models would only touch a side result.
- Scores: value 16, centrality 18, headroom 10, scale invariance 8, fit 7. Total 59.

## 9. Selective Prompt Anchoring for Code Generation (rejected: different author)

- Venue and year: ICML 2025; arXiv 2408.09121v6.
- Authors: Yuan Tian and Tianyi Zhang, Department of Computer Science, Purdue University (a purdue.edu address in the author block).
- Gate: authorship fail. Same name, different person; not on the UCLA professor's publication list. It came from the private reading list. Not scored.

## Chosen paper and why it won

Winner: "Tight Privacy Audit in One Run" (arXiv 2509.08704v2), score 86.

- It is on the private reading list, and privacy auditing of learning algorithms sits closest to "machine learning security", one of the three areas named on her homepage.
- Its primary experiments (audits of the Gaussian, Laplace, sub-sampled Gaussian and randomized response mechanisms) are numerical computations on synthetic canaries, need only pip-installable numpy and scipy, use no external data, and are not wall-clock timing studies.
- The effect it claims (lower bounds that approach the true eps as n grows, while Steinke et al. stall) shows at the paper's own scale on a CPU, so nothing has to be shrunk.
- The headroom is concrete and testable on a laptop: in-family assumption, repeated-audit coverage, and the gap between the figures' true-eps lines and the closed form.

Runner-up: "Breaking the Illusion" fits the target area best (80) but fails the gate on a paid API and a live crawl. "Where Have You Been?" (70) is the next feasible-looking option if a CPU-only training run of a POI recommender proved short, which was not measured.

Excluded experiment inside the winner: the DP-SGD audit on CIFAR-10 (Figure 6, Tables 2 and 3) needs a GPU and is not reproduced.
