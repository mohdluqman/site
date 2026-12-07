---
title: Lightweight CNN-based edge computing with hybrid chaotic encryption for secure and efficient image transmission in IoT networks
slug: lightweight-cnn-chaotic-image-encryption
authors: Afzal, Shahnwaz; Bokhari, Mohammad Ubaidullah; Luqman, Mohammad; Hanafi, Basil
year: 2026
type: article
venue: Discover Computing
volume: 29
issue: 1
article_no: 65
doi: 10.1007/s10791-026-09942-w
publisher: Springer Nature
issn: 2948-2992
keywords: Deep learning; Edge computing; IoT; Henon map; Logistic map; Histogram analysis
open_access: yes
description: A selective encryption framework in which an edge CNN decides which images are sensitive so that only those are encrypted with a fast hybrid chaotic cipher.
---
## The problem

Government organisations use IoT devices to send images to cloud services. Conventional communication methods do not guarantee that confidential images stay secure in transit. IoT devices also have limited memory, computing power and bandwidth. Encrypting every image with a heavy cipher protects the data but slows the whole system down.

## Our approach

We developed a CNN-assisted selective encryption framework for real-time image transmission in Indian government IoT environments.

- **Classification at the edge.** A lightweight convolutional neural network (CNN) runs on the edge device and labels each image as sensitive or non-sensitive.
- **Encryption only where needed.** Sensitive images are protected with a hybrid chaotic encryption scheme. The SHA-512 hash is added so that the receiver can check integrity.
- **Lower overhead.** Non-sensitive images are sent without encryption, which saves processing time and reduces latency.

## Results

The CNN classified images with 98.6% accuracy in training, 97.2% in validation and 96.8% in testing. The cipher produced a ciphertext entropy of 7.9972 and minimal correlation. Its NPCR and UACI values showed strong resistance to statistical and differential attacks. Compared with existing schemes the hybrid chaotic approach delivered about 6.23 times higher throughput and about 6.22 times lower computational latency.

## Why it matters

Selective encryption spends security effort only where it is needed. The trade-off is that protection depends on the classifier: an image wrongly labelled as non-sensitive would travel unencrypted. Classifier accuracy is therefore part of the security of the system. With a testing accuracy of 96.8% the approach offers a practical balance for real-time government IoT communication.
