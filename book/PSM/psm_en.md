# Propensity Score Matching (PSM)

**🌐 Language:** **English** | [한국어 →](/psm-ko)

Handing out a discount coupon, giving a new drug, signing up for a personal training program: everywhere we ask "if we apply this, will the outcome improve?" The surest answer comes from an experiment that splits people at random. In practice, though, what we usually have is a record of what people chose for themselves.

## 1. The trap of a simple comparison

A gym runs a three-month personal training program. Of 20 members who are overweight, 10 signed up for personal training (the training group) and 10 exercised on their own (the no-training group). After three months, this is the share of people whose BMI fell below 25, the cut-off for overweight.

BMI (body mass index) is weight in kilograms divided by the square of height in meters. It lets us compare people of different heights on the same scale, and the World Health Organization (WHO) treats a BMI of 25 or more as overweight.

|  | Training group (10) | No-training group (10) |
| --- | --- | --- |
| Reached target BMI (below 25) | 50% | 60% |

The training group's success rate is 10 percentage points lower. Does personal training actually not work?

The answer lies in who signed up. People with a higher BMI, who felt more pressure to lose weight, were more likely to sign up. The average starting BMI was 26.7 in the training group and 26.1 in the no-training group. People who started higher find it harder to get below 25, however hard they work. Someone starting at a BMI of 27.7 has to bring it down by almost 3 points, while someone at 25.3 only needs to lose 0.4. The two groups did not start from the same line.

![](fig1_en.png)

A variable like this, one that affects both "who gets the treatment" and "how the outcome turns out", is called a **confounder**. In this example, starting BMI is the confounder. When there is a confounder, the effect of training and the difference in starting points get mixed together, so a simple comparison cannot tell us what training does.

A randomized controlled trial (RCT) would not have this problem. Assigning training at random makes the starting points similar on their own. Observational data, such as gym membership records, reflect what people chose for themselves, so we have to line up the starting points ourselves. How can we do that?

```{quiz} psm-naive-confounder
:single:
:bank: PSM/quizzes.json
:lang: en
```

## 2. The propensity score

The most intuitive way to line up starting points is to compare only people with the same characteristics. A trainee who started at a BMI of 26.5 should be compared with a non-trainee who also started at 26.5.

The problem is that there is more than one characteristic. In practice we need to consider starting BMI, age, sex, usual activity level, diet, sleep and much more. Finding a partner who matches on every one of these is almost impossible. The propensity score (PS) is the way around this.

The propensity score sums up many characteristics in a single number. It is defined as follows.

> **Propensity score = the probability that a person with these characteristics receives the treatment (personal training)**

For example, a propensity score of 0.3 means "out of 10 members like this, about 3 sign up for personal training." We estimate this probability from the membership records, by looking at who signed up, with a statistical model, usually logistic regression. Logistic regression is the most common tool for predicting the probability of a yes/no event from several characteristics.

Think of two people, A and B, who both have a propensity score of 0.3. A might have a slightly higher BMI and be younger, while B has a slightly lower BMI and is older. But both have the same 30% chance of signing up.

If we gather many people like this, who actually signed up among them looks as if it were decided by drawing lots. Two groups split by drawing lots end up with similar characteristics. So comparing people with the same propensity score lets us imitate an RCT within observational data (Rosenbaum & Rubin, 1983).

There is one condition, though: every characteristic that influenced signing up must be in the records. Anything that was not recorded cannot be part of the propensity score. We come back to this condition in Section 6.

Now let's apply this idea to the gym data.

## 3. Propensity score matching (PSM)

Pairing up people with similar propensity scores and comparing them is called propensity score matching (PSM). It works in four steps.

1. **Estimate the propensity score**: work out each person's probability of signing up for personal training.
2. **Match**: for each trainee, pick the non-trainee with the closest propensity score as their partner.
3. **Check balance**: check, characteristic by characteristic, whether the matched groups really are similar. If not, go back to step 1.
4. **Estimate the effect**: compare the share reaching the target BMI in the two matched groups.

There is one rule you must keep. **Do not look at the outcome (whether people reached the target BMI) during steps 1 to 3.** If you keep changing how you match while watching the outcome, you will end up, without meaning to, picking the method that gives the answer you wanted. It is the same reason a clinical trial never redoes the randomization after seeing the results.

Applying this to the 20-person example gives seven pairs, as in the figure below. In this example only starting BMI decides who signs up, so people with the same starting BMI have the same propensity score.

![](fig2_en.png)

Each line joining the two rows is a pair. A non-trainee can be a partner only once, so some non-trainees are also left without a partner (25.0, 25.3, and one of the two at 26.2). Our question is "did training help the people who signed up?", so it is fine for some non-trainees to go unused as comparisons.

In the seven pairs, the average starting BMI is now 26.3 in both groups. Comparing the matched people, 5 of the 7 trainees (71%) and 3 of the 7 non-trainees (43%) reached the target BMI. The difference is 2 people out of 7, about +29 percentage points. Compared with the −10 points from the simple comparison, the conclusion has flipped.

Before we draw a conclusion, though, look at the figure again. Some circles are hollow: these people found no partner. Why were they left out, and how does leaving them out affect the result?

## 4. How close is close enough: the caliper

In the figure, the three trainees who started at 27.1, 27.4 and 27.7 have no partner, because nobody in the no-training group started above 26.8. Forcing them into pairs with people at 26.8 would bring back a comparison with different starting points.

So we decide in advance how far apart two people can be and still count as a pair. This limit is called a caliper. Put simply, the rule is "if the propensity scores are within this range, they are a pair; if not, they are not." The most common choice is "0.2 times the standard deviation of the propensity score on the logit scale" (Austin, 2011).

$$
\left| \operatorname{logit}(e_i) - \operatorname{logit}(e_j) \right| \le 0.2 \times SD_{pooled}\big(\operatorname{logit}(e)\big)
$$

Here $e_i$ and $e_j$ are the propensity scores of the two people $i$ and $j$ to be paired, and $SD_{pooled}$ is the standard deviation of the logit values of both groups combined.

:::{dropdown} Learn more: why measure distance on the logit scale instead of in probabilities?
The logit turns a probability into log(probability ÷ (1 − probability)). Probabilities are squeezed between 0 and 1, so differences near either end look smaller than they are. The same difference in probability can mean very different things.

- Propensity scores 0.48 and 0.52: both are close to 50/50, so these two people are very much alike.
- Propensity scores 0.01 and 0.05: one person signs up about 1 time in 100, the other about 5 times in 100. Their chance of signing up differs fivefold, so they are quite different people.

Measured as plain probabilities, both cases are "0.04 apart", so the people at 0.01 and 0.05 could be paired as if they were alike. The logit fixes this in two steps.

1. **Convert to odds.** Odds = probability of signing up ÷ probability of not signing up. A probability of 0.2 is odds of 0.25: for every one person who signs up, four do not. Odds can run from 0 to infinity.
2. **Take the log.** The log turns "how many times larger" into "how far apart". So anywhere on the scale, "the same ratio of chances" becomes "the same distance".

| Propensity score (probability) | Odds | Logit |
| --- | --- | --- |
| 0.01 | 0.010 | -4.60 |
| 0.05 | 0.053 | -2.94 |
| 0.48 | 0.923 | -0.08 |
| 0.52 | 1.083 | +0.08 |
| 0.95 | 19 | +2.94 |
| 0.99 | 99 | +4.60 |

On the logit scale, 0.48 and 0.52 are 0.16 apart, while 0.01 and 0.05 are 1.65 apart, about ten times as far. Two differences that looked identical as probabilities are now told apart. As the table shows, the logit is also symmetric around 0.5 (logit 0) and open at both ends.

Using the logit therefore makes the distance between partners fair. People with very low or very high propensity scores (those who almost never or almost always sign up) are matched more strictly. Good partners are hard to find for them, and a poor match easily creates a gap in starting points.
:::

### The price of a caliper: the question changes

People without a partner drop out of the analysis. So the +29 points we found is an answer about "the seven people who were matched", not about "everyone who signed up for personal training".

| Term | Meaning | In this example |
| --- | --- | --- |
| ATT (Average Treatment effect on the Treated) | The average effect of training on everyone who signed up | The effect on all 10 trainees. Usually what we wanted to know. |
| ATM (Average Treatment effect on the Matched) | The average effect of training on the people who were matched | The effect on the 7 matched trainees. What we actually answer once a caliper is used. |

These data cannot tell us how much training helps the three people with the highest BMI (27.1, 27.4 and 27.7), because there is nobody to compare them with. This example was generated from a known rule, "everyone's BMI falls by 1.3 over three months, and personal training lowers it by another 0.3", so we can check the answer: even with training, these three did not get below 25. That is why the effect over all 10 trainees (+20 points) is smaller than the effect over the 7 matched ones (+29 points). Extending the result for the 7 to all 10 would be wrong. A report should therefore state how many people were matched, what share that is, and who was left out.

```{quiz} psm-caliper-estimand
:single:
:bank: PSM/quizzes.json
:lang: en
```

## 5. Checking balance after matching

Matching is not the end. Before estimating the effect, we need to check, one by one, whether characteristics such as starting BMI and age really are similar in the two groups. The usual measure is the standardized mean difference (SMD).

The SMD tells us "how many standard deviations apart are the two group means?" Because we divide by a standard deviation, the units cancel out, so BMI and age can be judged on the same scale.

$$
SMD = \frac{\bar{x}_T - \bar{x}_C}{\sqrt{\left(s_T^2 + s_C^2\right)/2}}
$$

Here $\bar{x}_T$ and $\bar{x}_C$ are the means of the training group (T) and the no-training group (C), and $s_T$ and $s_C$ are their standard deviations.

In our example, the SMD for starting BMI is about 0.90 before matching, which means the two groups started from very different lines. After matching, the two people in each pair have the same starting BMI, so the SMD drops to 0.

An SMD below 0.1 is usually taken as similar enough. If some characteristic still has an SMD above 0.1, try the following, still without looking at the outcome.

- Improve the propensity score model. For example, add a squared term for starting BMI so the model captures a pattern such as "sign-ups rise sharply when BMI is very high".
- Match exactly on that characteristic (for example, only pair people of the same sex).
- Include that characteristic in a regression when estimating the effect, to adjust for the remaining difference.

Only once balance is confirmed do we move on to the last step, estimating the effect. The +29 points from Section 3 is a number we can trust only after this check.

```{quiz} psm-balance-smd
:single:
:bank: PSM/quizzes.json
:lang: en
```

## 6. Wrapping up

### The story so far

In the simple comparison, the training group's success rate was 10 percentage points lower, so training seemed not to work. But people with a higher BMI were more likely to sign up, so the two groups started from different lines. When we paired people with similar propensity scores and compared again, the trainees did about 29 points better. The same data can lead to opposite conclusions depending on who we compare with whom.

| Step | Question it asks | In this example |
| --- | --- | --- |
| Simple comparison | Do the two groups' outcomes differ? | −10 points. Hard to trust, because the starting points differ. |
| Propensity score | How likely is each person to sign up? | Higher for a higher starting BMI. |
| Matching (caliper) | Can we pair up similar people? | 7 pairs. The 3 trainees with the highest BMI have no partner. |
| Balance check | Are the matched groups now similar? | The SMD for starting BMI fell from 0.90 to 0. |
| Effect | Do matched people's outcomes differ? | +29 points, an answer about the 7 matched trainees. |

### Three things to remember

1. **When starting points differ, a simple comparison can mislead.** The propensity score rolls many characteristics into one number, so we can compare people who started from a similar line.
2. **Do not look at the outcome until matching and the balance check are done.** This keeps us from choosing a method to fit the conclusion we hoped for.
3. **Say whom the answer is about.** People without a partner drop out, so report how many were matched and who was left out.

### What PSM cannot fix

Recall the condition from Section 2. PSM can only line up characteristics that were recorded. If something missing from the records, such as "how determined someone is to lose weight", affects both signing up and losing weight, the two groups can still start from different lines even with the same propensity score. So whenever we read a PSM result, we should also ask: "Were all the important characteristics that affect the outcome recorded?" PSM cannot fully replace a randomized experiment, but when an experiment is not possible, it is a good starting point for a fair comparison.

### What comes next

PSM leaves out anyone who finds no partner. Could we line up the starting points while keeping everyone in the analysis? The next chapter, [inverse probability weighting (IPW)](/basics-en), answers this by using the propensity score as a "weight" instead of for matching.
