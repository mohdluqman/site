---
title: MA-AXGB: A Secure and Efficient Attention-Enabled Auto-Encoder-Based XGBoost Ensemble Model for UTI Prediction in IoT-Fog Healthcare Network
slug: ma-axgb-uti-prediction
authors: Agrawal, Arun Prakash; Raj, Gaurav; Ansari, Shaharyar Alam; Verma, Abhishek Singh; Luqman, Mohammad
year: 2026
type: article
venue: Concurrency and Computation: Practice and Experience
volume: 38
issue: 12
article_no: e70763
doi: 10.1002/cpe.70763
publisher: Wiley
issn: 1532-0626
keywords: Urinary tract infection; Fog computing; Internet of Things; Machine learning; Health data
description: A secure IoT-fog model that predicts urinary tract infections with an attention-enabled autoencoder and XGBoost and protects patient data with biometric authentication.
---
## The problem

Urinary tract infections (UTIs) are among the most common health problems. Left untreated they can damage the kidneys and other organs. Early prediction therefore matters. IoT-fog computing makes it easier to collect and process health data close to the patient. Earlier work in this area left three problems open: secure access to and storage of the data, poor feature selection and inaccurate predictions.

## Our approach

We proposed MA-AXGB, a Multi-head Attention-enabled Auto-encoder-based XGBoost model for UTI prediction in IoT-fog environments.

- **Feature refinement.** An autoencoder compresses the health features and keeps the ones that matter most.
- **Attention.** A multi-head attention mechanism focuses the model on the factors that are most important for UTIs.
- **Classification.** An XGBoost classifier improves accuracy and limits overfitting through its ensemble of decision trees.
- **Security.** Biometric authentication protects stored data and allows access only to authorised users within the IoT-fog network.

## Results

We tested the model on two benchmark datasets. On the Urinary Tract Infection in Tanzania dataset it reached 97.75% accuracy, 98.52% sensitivity and 96.31% specificity. On the Urinary Tract Infection in the Emergency Department dataset it reached 96.96% accuracy, 97.79% sensitivity and 95.40% specificity.

## Why it matters

Health prediction systems are only useful if patients can trust them with their data. MA-AXGB places accurate prediction and access control in the same pipeline rather than treating security as an afterthought.
