---
title: A Smart IoT-Based System for Early Prediction of Parkinson’s Disease Using Swarm-Assisted Convolutional Neural Networks
slug: parkinsons-prediction-swarm-cnn
authors: Ansari, Shaharyar Alam; Luqman, Mohammad; Ali, Savir; Singh, Prabhishek; Diwakar, Manoj; Bijalwan, Anchit
year: 2026
type: article
venue: International Journal of Computational Intelligence Systems
volume: 19
issue: 1
article_no: 4
doi: 10.1007/s44196-025-01102-0
publisher: Springer Nature
issn: 1875-6891
keywords: Disease diagnosis and classification; Evolutionary network; Healthcare systems; Hybrid models; Predator-prey; Swarm-based CNN
open_access: yes
description: An IoT, fog and cloud model that pairs an evolutionary deep belief network with a swarm-assisted CNN-LSTM classifier to predict Parkinson's disease early with 99.14% accuracy.
---
## The problem

Connected health devices produce a growing stream of patient data. Automated healthcare systems must classify this data accurately to support diagnosis. The data is large and varied and often contains redundant records, which makes training difficult and lowers accuracy. Hybrid models that combine convolutional neural networks (CNNs), long short-term memory (LSTM) networks and support vector machines have been applied to diseases such as Parkinson's disease. Their performance depends heavily on how their kernels and hyperparameters are chosen.

## Our approach

We proposed an IoT-based model in which patient data flows through IoT, fog and cloud layers.

- **Feature learning.** An evolutionary deep belief network (EDBN) collects and processes the health data. Unlike a conventional deep belief network it first tunes its learning parameters with an adaptive predator-prey optimisation algorithm. This lets it extract relevant features at a lower computational cost.
- **Classification.** A hybrid classifier combines a CNN, an LSTM network and a swarm-based deep feature self-organiser (SDFSO) to classify the disease.
- **Training stability.** Dropout normalisation and hyperparameter optimisation prevent overfitting and improve convergence.

## Results

On publicly available medical datasets the EDBN with CNN-LSTM-SDFSO model reached an accuracy of 99.14%. It also achieved a sensitivity of 97.8%, a specificity of 99.08%, a precision of 97.8%, a recall of 99.08% and an F1-score of 99.7%. These results were better than those of the traditional methods we compared it with.

## Why it matters

Parkinson's disease is easier to manage when it is caught early. Because the model runs across IoT, fog and cloud layers it can support real-time screening close to the patient, which is useful where healthcare resources are stretched.
