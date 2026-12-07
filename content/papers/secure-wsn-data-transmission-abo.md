---
title: Secure data transmission in wireless networking through node deployment and Artificial Bird optimized deep learning network
slug: secure-wsn-data-transmission-abo
authors: Luqman, Mohammad; Faridi, Arman Rasool
year: 2024
type: article
venue: Telecommunication Systems
volume: 87
issue: 4
pages: 1067-1086
doi: 10.1007/s11235-024-01225-3
publisher: Springer
issn: 1018-4864
keywords: Wireless sensor networks; Data transmission; Node deployment; Advanced Encryption Standard; Artificial Bird Optimization
open_access: yes
description: A secure routing model for wireless sensor networks that combines adaptive clustering, a deep CNN for duty-cycle control, a modified AES cipher and Artificial Bird Optimization.
---
## The problem

A wireless sensor network (WSN) is a set of small battery-powered nodes that sense their surroundings and forward readings over radio links. These nodes are often deployed in open and unattended places. This makes them easy to tamper with and their traffic easy to manipulate. Many routing protocols exist for WSNs yet keeping routing secure while also saving energy is still an open problem. A scheme that adds strong security but drains the batteries quickly is of little use in practice.

## Our approach

We developed ABO-mAES-DCNN, a model that handles node deployment, duty cycling, encryption and routing together.

- **Clustering.** Regional clustering with adaptive region partitioning selects the cluster heads. The partitions adjust dynamically so that nodes stay evenly spread across the field.
- **Duty-cycle management.** A deep convolutional neural network (CNN) identifies the state of each node and adaptively chooses its scheduling mode.
- **Encryption.** Once the node state is known a modified Advanced Encryption Standard (mAES) algorithm secures the data.
- **Routing.** Artificial Bird Optimization (ABO) selects the best path and helps keep energy consumption low.

## Results

With 100 nodes the model reported 14 alive nodes, a delay of 0.01 ms, energy of 0.41 J and a throughput of 0.55 bps. With 200 nodes it kept 115 nodes alive with a delay of 0.01 ms, energy of 0.35 J and a throughput of 0.47 bps. In both settings it performed better than the existing techniques we compared it with.

## Why it matters

The work treats security and energy as one design problem rather than two separate ones. This is what sensor deployments in agriculture, industry and environmental monitoring need. Their nodes must protect data for as long as their batteries last.
