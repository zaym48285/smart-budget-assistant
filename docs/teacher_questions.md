# Ten questions your teacher may ask

Practise answering in your own words. These answers are starting points.

**1. Why did you use AI-generated training sentences instead of real ones?**
Collecting enough real sentences was not possible in the time. AI-generated sentences gave a quick, balanced
start, 124 per category. To keep the test honest, the final test used 100 sentences written by friends, which
the models never saw.

**2. Why not a big language model or deep learning?**
The task is small and the data is small. TF-IDF with Logistic Regression trains in seconds on a normal CPU, is
easy to explain, runs offline and keeps data private. A large model would need far more data or an internet
service.

**3. Why character n-grams instead of whole words?**
Roman Urdu has no fixed spelling: "kiraya", "kraya" and "kiraaya" are the same word. Character groups such as
"kir" and "ray" still match, so the model copes with spellings it has not seen.

**4. Why do you replace the amount with one word before choosing the category?**
The amount says little about the category, and every amount is different. Replacing it stops the model
learning that, for example, "15000" means rent, and makes the same function work in training and in the app.

**5. What does macro F1 mean, and why use it?**
It is the F1-score worked out for each category and then averaged, so every category counts equally. A model
that does well only on common categories cannot hide its weak ones.

**6. Your macro F1 is 0.836, but the interval is 0.754 to 0.899. What does that mean?**
With other friends writing the sentences, the score could reasonably be anywhere in that range. I planned to
resample whole writers, because one person's sentences are similar, but every test sentence had its own writer
ID, so it resampled sentences. The interval is wide because the test has only about 12 sentences per category.

**7. Why not just use the average daily spending to predict the month-end?**
Rent is paid once, on the 1st. A plain average spreads it over the month as if it were paid every day and badly
overestimates. My method adds fixed costs once and only predicts everyday spending.

**8. How did you make sure the test was fair?**
The test sentences and test months were never used for training or for choosing settings. Settings were chosen
on validation data, and the final test was run once at the end, without changing the models afterwards.

**9. How do you protect users' privacy?**
Real expenses are saved only in a file on the user's own computer, and data files are never put on GitHub. The
public demo keeps sample data in memory for each visitor and writes nothing. The test sentences were never
printed or shared, and mistakes were listed by row number only.

**Extra: Naive Bayes scored 0.866 on the test, higher than your model. Why not use it?**
I chose the model on the validation sentences before the test, as is fair. Changing it after seeing the test
would make the test score too hopeful. The four models are within each other's confidence intervals anyway.

**10. What would you improve with more time?**
Collect real sentences from more people, use the corrections users make (the app already saves them) to retrain
the category model, and test the month-end prediction on real months rather than simulated ones.
