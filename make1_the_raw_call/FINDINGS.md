# MAKE 1 — Findings

*Not a lab report. Write in your own voice. The point is the sentence you'll still remember in a year.*

**Name:**
**Date:**
**Total calls:**
**Total cost:** $

---

## 1. The model tax

Same prompt. Same temperature. Same everything except the model.

- Mean cost, haiku: $
- Mean cost, sonnet: $
- **Ratio: ___×**

Was the sonnet answer better? By how much — and would you pay that multiple for it in production?

>

---

## 2. Temperature

Does the model get chattier as it heats up?

- Mean output tokens @ 0.0:
- Mean output tokens @ 0.7:
- Mean output tokens @ 1.0:

You were probably told temperature controls "creativity." What does your data say it controls?

>

---

## 3. The context tax

The padded and unpadded runs produce **the same answer**. The padding is irrelevant text.

- Mean cost, unpadded: $
- Mean cost, padded: $
- **Ratio: ___×**

Now imagine that padding is a retrieved document, or a chat history, or a system prompt someone kept adding to for six months. Multiply by ten thousand users a day.

>

---

## 4. What surprised you?

The most valuable question here. Write down the thing you got wrong — especially if it makes you look naive.

>

---

## 5. Method notes

- Did any calls fail? What did you do about it, and why?
- How did you count `context_padding_tokens`? Defend the choice.
- Where did you use an AI assistant? Did it hand you anything that was subtly wrong?

>
