---
title: GSR-C2N: Graph Feature Extracted Spar-Raven Optimized CNN Based Crypto Mining Framework
slug: gsr-c2n-crypto-mining-detection
authors: Wajid, Mohd Anas; Ansari, Shaharyar Alam; Luqman, Mohammad; Siddiqui, Mohammad Khubeb; Wajid, Mohammad Saif
year: 2025
type: article
venue: Concurrency and Computation: Practice and Experience
volume: 37
issue: 15-17
article_no: e70146
doi: 10.1002/cpe.70146
publisher: Wiley
issn: 1532-0626
keywords: Crypto mining; Blockchain; Block transaction; Convolutional neural network; Optimization
description: A graph-feature CNN framework tuned by Spar-Raven optimization that detects unauthorised crypto mining with over 96% accuracy.
---
## The problem

Cryptocurrency use has grown quickly and unauthorised crypto mining has grown with it. Hidden mining code slows systems down, raises energy use and causes financial losses for individuals and organisations. Detecting it is hard for two reasons. The model has to pick out the few features that really separate mining activity from normal activity. It also has to be tuned well. A poorly tuned detector misses attacks or raises false alarms.

## Our approach

We proposed GSR-C2N, a Graph Feature Extracted Spar-Raven Optimized Convolutional Neural Network framework for crypto mining detection.

- **Graph features.** Relevant features are extracted as graph features before classification.
- **Block transaction control.** A block transaction information controller monitors and controls the transactions of each block to keep them secure and accurate.
- **Spar-Raven optimisation.** This hybrid optimiser combines the memory and intelligence traits of the raven with the predator awareness of the spar. It searches for the best solution and adaptively tunes the hyperparameters of the CNN classifier.

## Results

We tested the model on the crypto-mining-malware dataset. With 10-fold cross-validation GSR-C2N reached an accuracy of 96.848%, a sensitivity of 96.388% and a specificity of 97.505%. With 80% of the data used for training it reached 96.413%, 96.388% and 96.633% respectively. The framework also processed data quickly and scaled well across network settings.

## Why it matters

Fast and accurate detection lets organisations stop hidden mining before it drains their computing and energy budgets. The framework is designed to be deployed across different networks in real time.
