---
title: Deep Learning Enabled Secure IoT Module for Smart Agriculture in Diverse Environmental Conditions
slug: secure-iot-smart-agriculture
authors: Ansari, Shaharyar Alam; Ali, Salman; Luqman, Mohammad; Ahmad, Shahnawaz
year: 2025
type: conference
venue: CSNT 2025
booktitle: Proceedings of the 2025 IEEE 14th International Conference on Communication Systems and Network Technologies (CSNT)
location: Bhopal, India
pages: 94-99
doi: 10.1109/CSNT64827.2025.10967952
publisher: IEEE
isbn: 9798331531935
keywords: Smart agriculture; Internet of Things; Recurrent neural network; Data security
description: An IoT monitoring module for precision farming that analyses sensor data with a recurrent neural network and secures it with a Caesar-substitution and improved elliptic curve cipher.
---
## The problem

Precision farming depends on knowing field conditions as they change. IoT sensors can report these conditions in real time and AI models can turn the readings into decisions. The data still has to reach the cloud safely. Farm deployments also need encryption that is fast enough for low-power devices.

## Our approach

We designed an intelligent IoT-enabled monitoring system that works in three stages.

1. **Sensing.** Environmental sensors collect the parameters that matter for precision farming.
2. **Analysis.** A recurrent neural network (RNN) classifies the collected data to produce useful insights.
3. **Secure transmission.** Data sent to the cloud is encrypted with a scheme that combines a substitution-Caesar cipher with improved elliptic curve cryptography (IECC).

## Results

The system classified the data with 99.64% accuracy. The encryption scheme took 0.3904 ms on average to encrypt and 0.1102 ms to decrypt. It was faster than the existing models we compared it with and offered stronger security.

## Why it matters

Farmers gain little from smart sensors if the data is unreliable or exposed. A module that analyses data accurately and protects it quickly makes secure smart agriculture practical across varied environmental conditions.
