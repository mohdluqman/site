---
title: Authentication of fog-assisted IoT networks using Advanced Encryption credibility approach with modified Diffie–Hellman encryption
slug: fog-iot-authentication-modified-diffie-hellman
authors: Luqman, Mohammad; Faridi, Arman Rasool
year: 2023
type: article
venue: Concurrency and Computation: Practice and Experience
volume: 35
issue: 22
article_no: e7742
doi: 10.1002/cpe.7742
publisher: Wiley
issn: 1532-0626
keywords: Authentication; Fog nodes; Cloud; Modified Diffie-Hellman algorithm; Ad-En credibility approach
description: An authentication scheme for fog-assisted IoT networks that uses a modified Diffie-Hellman exchange to keep malicious users away from data held by fog and cloud nodes.
---
## The problem

Cloud storage lets users reach their data from any device. Fog computing adds a layer of nodes between the devices and the cloud. A fog node gathers data from many edge devices at once and prepares it before passing it on to the back-end servers. This arrangement makes storage and processing more efficient. It also means that fog nodes hold data worth stealing. If an attacker can pose as a legitimate device or fog node then the privacy of the whole network is at risk. Fog-assisted Internet of Things (IoT) networks therefore need authentication that is strong but still quick enough for constrained devices.

## Our approach

We proposed the advanced encryption credibility approach (Ad-En credibility approach). It is built on a modified Diffie-Hellman algorithm and runs in four phases:

1. a setup phase;
2. an entry and identity phase;
3. a fog node entry validation phase;
4. an authentication phase.

Each phase has its own job. Together they confirm who is joining the network and detect malicious access attempts before data is exposed.

## Results

We evaluated the approach on computation time, memory use and detection rate. It needed 7 s of computation time and 8.17 MB of memory. It detected malicious attempts at a rate of 85.34%.

## Why it matters

Fog nodes are attractive because they sit close to the data. The same position makes them a natural target. A lightweight authentication step at the fog layer protects data before it ever reaches the cloud, which matters in settings such as smart homes and healthcare monitoring where IoT data is personal.
