# Presentation Script — Airfoil Self-Noise Prediction with Deep Learning

**Presenter:** Abhinay Sambherao (100008187)  
**Duration:** ~10 minutes  
**Slides:** `slides/airfoil_dl_presentation.pptx`

---

## Slide 1 — Title (0:00–0:30)

"Hello everyone, I’m Abhinay Sambherao. This project is about predicting airfoil self-noise — the scaled sound pressure level in decibels — using the NASA Airfoil Self-Noise dataset. The main question was not only whether a neural network can predict the noise, but whether the whole workflow is trustworthy and whether deep learning is actually justified compared with strong classical machine learning baselines."

## Slide 2 — Problem and Dataset (0:30–1:30)

"This is a supervised regression problem. The dataset has 1,503 experimental observations with five inputs: frequency, angle of attack, chord length, free-stream velocity, and suction-side displacement thickness. The target is the scaled sound pressure level in decibels.

The practical motivation is aerodynamic design screening: if we can estimate noise reasonably well, we can compare design options before running expensive wind-tunnel or CFD campaigns. But the project goal is disciplined evaluation, not just chasing the lowest error."

## Slide 3 — Data Understanding and Split (1:30–2:45)

"First I audited the data. There were no missing values and no duplicate rows. The features are on very different scales, so scaling matters for neural networks and linear models. The target is roughly symmetric between 103 and 141 dB, so I kept it in original dB units — no transform was needed.

The key finding was the structure of the data: there are 1,503 rows but only 106 unique physical configurations. Each configuration is measured at multiple frequencies. That means a random row split would leak the same physical setup into training and test.

So I used a configuration-group split: 70% train, 15% validation, 15% test, and all rows from one configuration stay in the same partition. This is harder, but it gives an honest estimate of generalisation to unseen experimental conditions. I also fit the StandardScaler on training data only."

## Slide 4 — Baselines (2:45–4:00)

"Before training any neural network, I built baselines. Task 3 required mean and median predictors. Predicting the training mean gives about 6.53 dB RMSE on validation, and the median is similar. That is the error floor.

Then I trained classical models. Ridge regression improves to 4.22 dB RMSE, which shows a linear model captures some signal. But Random Forest and Gradient Boosting are much better, around 2.54 and 2.45 dB RMSE.

This tells us two things: the relationship is nonlinear, and deep learning has a real bar to clear. A neural network is only justified if it gives meaningful value beyond these strong baselines."

## Slide 5 — Sanity Checks (4:00–5:15)

"Before hyperparameter tuning, I verified the training pipeline.

The initial loss was finite and on the right scale — about 15,116 mean squared error, which matches the scale of predicting near zero for this target. The training loss decreased clearly, so the model was learning.

I also ran a tiny-batch memorisation test: on 32 samples, the network reached about 0.73 dB RMSE. That shows the optimisation and data pipeline work.

I checked gradients — all finite and non-zero. And I confirmed preprocessing was not leaking: the scaler was fit on training data only, and validation was transformed using training statistics.

These checks are simple, but they prevent wasting time tuning a broken pipeline."

## Slide 6 — Neural Network Development (5:15–6:30)

"For the neural network, I used a dense MLP in PyTorch: standardised inputs, raw dB target, ReLU activations, linear output, Adam optimiser, MSE loss, and early stopping based on validation MSE.

I ran 8 controlled experiments. I changed one factor at a time: network size, dropout, L2 weight decay, and learning rate. The baseline was a 64-64 network. I tested smaller and larger models, regularisation, and different learning rates.

The main factors were capacity and learning rate. Regularisation had a modest effect because early stopping already limited overfitting. The best model by validation RMSE was a 128-128-64 network with learning rate 0.01, no dropout, and no L2. It reached validation RMSE 1.86 dB and MAE 1.46 dB.

The important point is the process: every change had a reason, an expectation, and a measured result."

## Slide 7 — Final Test Evaluation (6:30–7:45)

"After selecting the model on validation, I used the held-out test set once.

The mean and median predictors are around 7 dB RMSE. Ridge is 4.24. Random Forest is 3.25. Gradient Boosting is 3.15. The best neural network is 2.86 dB RMSE, with 2.11 dB MAE and R² 0.83.

So the neural network is the best model on this grouped test split. But I want to be honest: the margin over Gradient Boosting is modest, about 0.3 dB RMSE. Because this is one grouped holdout, I would not over-claim a dramatic win. The fair conclusion is that the NN is competitive and slightly better here."

## Slide 8 — Error Analysis (7:45–8:45)

"I also analysed where the model fails. Residuals are centred near zero, so there is no major global bias. But errors vary across conditions.

Some unseen configurations are harder, especially where the test setup has fewer similar examples in training. The neural network and Gradient Boosting show similar error patterns in some regions, which suggests that part of the remaining error comes from data coverage and measurement noise, not only model choice.

In practical terms, a 2 to 3 dB error is useful for screening and ranking designs, but not for certification-grade noise guarantees."

## Slide 9 — Deployment and Monitoring (8:45–9:30)

"If this model were used in practice, I would use it only for decision support in early aerodynamic design screening.

I would package the scaler and model weights together, validate input ranges, and warn when inputs are outside the training domain. Acceptable error is around 2 to 3 dB for screening; it is not acceptable as the only evidence for safety or compliance.

For monitoring, I would log inputs and predictions, track input drift and prediction drift, and evaluate against new experimental measurements when they arrive. If error grows or the operating regime changes, I would retrain and compare against baselines before promoting a new model. For critical decisions, the fallback is wind-tunnel tests or validated engineering methods."

## Slide 10 — Reflection and Key Lessons (9:30–10:00)

"So, was deep learning justified? Partly. It gave the best test result in this experiment, but the margin over Gradient Boosting was modest. The bigger result is the process.

The decisions with the most impact were the grouped split, baselines first, sanity checks, fitting preprocessing on training data only, and keeping the test set untouched.

The key lesson is the same as the project brief: a trustworthy prediction process is more valuable than a slightly better model whose behaviour is poorly understood. Thank you."

---

## Backup Q&A

**Q: Why not random split?**  
A: Because 1,503 rows come from only 106 physical configurations. Random rows would leak the same setup across splits and inflate performance.

**Q: Why no target transform?**  
A: SPL is already in decibels and roughly symmetric. Keeping dB makes MAE/RMSE directly interpretable.

**Q: Why did NN beat trees only slightly?**  
A: This is a small tabular dataset (1,503 rows). Tree ensembles are very strong in this regime; NN needs careful tuning and still may only get marginal gains.

**Q: Can we trust the test result?**  
A: It's a single grouped holdout, so there is variance. Repeated grouped CV would give a stronger estimate.

**Q: Is this deployable?**  
A: Only for screening. It needs out-of-domain checks, monitoring, and validation on new experimental regimes before real engineering use.
