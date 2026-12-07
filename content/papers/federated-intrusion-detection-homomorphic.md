---
title: SECURE FEDERATED INTRUSION DETECTION USING HOMOMORPHIC ENCRYPTION: A COMPARATIVE STUDY WITH ENSEMBLE LEARNING
slug: federated-intrusion-detection-homomorphic
authors: Sadaf; Zafar, Aasim; Luqman, Mohammad
year: 2026
type: article
venue: International Journal of Computer Networks and Communications
volume: 18
issue: 4
pages: 97-115
doi: 10.5121/ijcnc.2026.18406
publisher: AIRCC
issn: 0975-2293
keywords: Federated learning; Homomorphic encryption; Internet of Things; Machine learning
open_access: yes
description: A federated intrusion detection system for IoT that encrypts model updates with CKKS homomorphic encryption at a cost of only 0.15 percentage points in accuracy.
---
## The problem

The growth of the Internet of Things (IoT) has raised the demand for intrusion detection systems that spot suspicious activity while keeping data confidential. Traditional machine learning pools the data of many devices on a central server. This puts the data at risk of theft. Federated learning (FL) avoids pooling: each device trains locally and shares only model updates. Yet those updates can still be targeted by poisoning or inference attacks while they travel to the server and while they are aggregated.

## Our approach

We built a secure federated intrusion detection system that protects model updates with homomorphic encryption (HE). We used the CKKS scheme, which lets the server combine encrypted updates without decrypting them. We evaluated the framework on the CICIoT2023 dataset and compared it with classical machine learning baselines and ensemble methods.

## Results

The centralised random forest model achieved the best accuracy at 98.57%. Standard federated learning reached 79.54%. The encrypted FL with HE model reached 79.39%, which is only 0.15 percentage points below unencrypted FL.

## Why it matters

The results separate two costs that are often mixed up. Encryption itself costs almost nothing in detection accuracy. The larger gap comes from moving from centralised to federated training. Homomorphic encryption is therefore a practical way to make federated intrusion detection confidential in decentralised IoT networks. Closing the gap with centralised models remains a task for future work.
