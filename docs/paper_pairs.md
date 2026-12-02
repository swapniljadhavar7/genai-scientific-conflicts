# Paper pairs

## Pair 1: Recommender systems (replication failure)
- **A:** X. He, L. Liao, H. Zhang, L. Nie, X. Hu, T.-S. Chua. *Neural Collaborative Filtering.* WWW 2017. arXiv:1708.05031. PDF: https://arxiv.org/pdf/1708.05031
- **B:** S. Rendle, W. Krichene, L. Zhang, J. Anderson. *Neural Collaborative Filtering vs. Matrix Factorization Revisited.* RecSys 2020. arXiv:2005.09683. PDF: https://arxiv.org/pdf/2005.09683
- **Disagreement:** A claims that replacing the dot product with an MLP-learned similarity (NCF/NeuMF) significantly beats matrix factorization. B re-runs A's experiments on the same datasets with the same protocol, and finds that a properly tuned dot product beats both MLP and NeuMF.

## Pair 2: Cosmology (methodological disagreement)
- **A:** A. G. Riess, S. Casertano, W. Yuan, L. M. Macri, D. Scolnic. *Large Magellanic Cloud Cepheid Standards Provide a 1% Foundation for the Determination of the Hubble Constant and Stronger Evidence for Physics Beyond ΛCDM.* ApJ 876, 85 (2019). doi:10.3847/1538-4357/ab1422. PDF: https://arxiv.org/pdf/1903.07603
- **B:** W. L. Freedman et al. *The Carnegie-Chicago Hubble Program. VIII. An Independent Determination of the Hubble Constant Based on the Tip of the Red Giant Branch.* ApJ 882, 34 (2019). doi:10.3847/1538-4357/ab2f73. PDF: https://arxiv.org/pdf/1907.05922
- **Disagreement:** A Cepheid-calibrated distance ladder gives H0 = 74.03 ± 1.42 km/s/Mpc, 4.4σ from Planck, which A treats as evidence of new physics. A TRGB-calibrated ladder gives 69.8 ± 0.8 ± 1.7, consistent with Planck. B argues that systematics in the local distance scale must be resolved before new physics is invoked.

## Pair 3: Deep learning / pruning (definition or scope mismatch)
- **A:** J. Frankle, M. Carbin. *The Lottery Ticket Hypothesis: Finding Sparse, Trainable Neural Networks.* ICLR 2019. arXiv:1803.03635. PDF: https://arxiv.org/pdf/1803.03635
- **B:** Z. Liu, M. Sun, T. Zhou, G. Huang, T. Darrell. *Rethinking the Value of Network Pruning.* ICLR 2019. arXiv:1810.05270. PDF: https://arxiv.org/pdf/1810.05270
- **Disagreement:** A finds that pruned subnetworks need their original initialization ("winning tickets"). B finds that, at the standard learning rate of 0.1 and with structured pruning on large networks, the winning-ticket initialization is no better than random initialization. A itself reports that it finds no winning tickets for VGG-19/ResNet-18 at learning rate 0.1 without warmup. The two papers therefore mostly differ in the conditions they test.

## How the pairs were found
I looked for papers that explicitly re-evaluate or respond to an earlier result:
1. the reproducibility debate in recommender systems (Dacrema et al. 2019 → Rendle et al. 2020, which re-runs NCF);
2. the "Hubble tension" literature, where the SH0ES and CCHP teams measure the same constant with different distance indicators;
3. ICLR 2019 papers on pruning, where Liu et al. include a dedicated section that re-tests the Lottery Ticket Hypothesis.

The pairs were chosen to cover three different conflict types and two disciplines.
