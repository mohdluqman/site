---
title: CoEDMTVideo: Collaborative Edge Computing and Optimal Ensemble Deep Q-Learning Network for Distributed Model Training in IoT Video Stream Environments
slug: coedmtvideo-edge-video-training
authors: Ansari, Shaharyar Alam; Luqman, Mohammad; Wajid, Mohd Anas; Wajid, Mohammad Saif; Ahmad, Shahnawaz
year: 2026
type: article
venue: International Journal of Fuzzy Systems
status: early access
doi: 10.1007/s40815-025-02197-5
publisher: Springer Nature
issn: 1562-2479
keywords: Collaborative edge computing; IoT; Reinforcement learning; Video processing
description: A collaborative edge computing framework that trains models for IoT video streams with an ensemble deep Q-learning network to cut latency and energy use.
---
## The problem

IoT video applications use networked cameras and sensors to support real-time monitoring and decisions. They also face high latency, high energy consumption and very large volumes of video data. Traditional deep learning models are trained centrally. Raw video therefore has to travel across the network first. This adds communication delay and calls for a distributed way of training.

## Our approach

We introduced CoEDMTVideo (Collaborative Edge Distributed Model Training Video), a framework that combines collaborative edge computing with deep reinforcement learning.

- **Collaborative edge platform.** A multi-driven collaborative edge computing platform links IoT terminals, collaborative edge nodes and a central server. It adds computing capacity near the cameras and reduces network communication overhead.
- **Distributed training.** The video streaming system trains models with an Optimal Ensemble Deep Q-learning Network (OEDQNet). OEDQNet combines ensemble learning with deep Q-learning to make robust decisions in changing IoT conditions.
- **Fuzzy decision layer.** A lightweight fuzzy layer steers action selection towards choices that respect quality of service. This keeps the system stable when bandwidth and latency change.

## Results

We ran simulations with a YouTube dataset. The results showed that CoEDMTVideo improved video processing efficiency and reduced energy consumption compared with the approaches we evaluated.

## Why it matters

Moving training closer to the cameras shortens the path that video has to travel. This makes IoT video systems for real-time monitoring more responsive and less costly to run.
