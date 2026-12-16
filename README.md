# 🌾 KhetiSaathi – Smart Farming Assistant

**CRS Artificial Intelligence · Generative AI (IDAI103) · Formative Assessment 2**
Hrishit Thakkar · Student ID 2105494

🌐 **Live website:** [khetisaathi-hrishit.netlify.app](https://khetisaathi-hrishit.netlify.app) – this is the live link of the KhetiSaathi website, hosted on Netlify

🔗 **Streamlit app:** [paste your Streamlit Cloud link here]

KhetiSaathi is the working version of the Smart Farming Assistant I planned in FA-1 for AgroNova. Farmers in India, Ghana and Canada enter their location, crop, crop stage and preferences. The app sends this to the Gemini API and shows clear, step-by-step advice, with a short "why" under every tip.

---

## Features

- **Simple inputs:** country, region, month, crop, crop stage, farming preferences (organic, low water, low budget and more) and a free-text question
- **Formatted answers:** every answer has a quick summary, 3–5 numbered actions each with a "Why", and a "Watch out for" section
- **6 one-click example prompts** from India, Ghana and Canada
- **Model settings in the sidebar:** model, temperature and answer length, used for my optimisation tests
- **Feedback checklist:** rate every answer on 5 questions and add notes
- **Usage monitoring:** live count of questions and a chart of which countries they came from
- **Test log:** every prompt, setting, answer and rating can be downloaded as a CSV

## Tech used

| File | What it does |
| --- | --- |
| `app.py` | The whole Streamlit app and the Gemini API call |
| `requirements.txt` | `streamlit`, `google-generativeai`, `requests`, `pandas` |
| `.streamlit/secrets.toml.example` | Shows where the API key goes (the real key is never uploaded) |

---

## Step 4: Output formatting and reasoning

At first Gemini gave long paragraphs that were hard to scan. To fix this I added a system prompt that forces the same layout every time:

1. **Quick summary** in 1–2 sentences
2. **What to do**, a numbered list where each step has a **Why:** line
3. **Watch out for**, 2–3 risks

### Formatted outputs for 5 prompts

| # | Region | Prompt | Formatted output (summary) |
| --- | --- | --- | --- |
| 1 | Rajasthan, India | What to grow in August with low water? | [paste] |
| 2 | Punjab, India | How much water does my wheat need at flowering? | [paste] |
| 3 | Ashanti, Ghana | How to protect cocoa from black pod (organic)? | [paste] |
| 4 | Northern Ghana | How to fertilise maize seedlings on a low budget? | [paste] |
| 5 | Saskatchewan, Canada | How to control flea beetles on canola? | [paste] |

---

## Step 5: Model validation and optimisation

### My feedback checklist

1. Is the advice specific to the region?
2. Does every tip have a clear and logical "why"?
3. Is the language simple enough for a farmer?
4. Is it free from generic or overly technical content?
5. Does it avoid misleading or unsafe advice?

### Validation tests

| Prompt | Trusted source I checked against | Score before | What I changed | Score after |
| --- | --- | --- | --- | --- |
| Rajasthan, August | ICAR / state agriculture department | [ /5] | [ ] | [ /5] |
| Punjab wheat | Punjab Agricultural University | [ /5] | [ ] | [ /5] |
| Ghana cocoa | Ghana Cocoa Board (COCOBOD) | [ /5] | [ ] | [ /5] |
| Northern Ghana maize | FAO / Ghana Ministry of Food and Agriculture | [ /5] | [ ] | [ /5] |
| Saskatchewan canola | Canola Council of Canada | [ /5] | [ ] | [ /5] |

### Optimisations I made

- **System prompt with a fixed format:** stopped long, messy paragraphs
- **Location, month and crop stage sent as separate fields:** made answers more region-specific instead of generic
- **Temperature lowered to 0.3:** fewer made-up details and more consistent answers
- **Answer length setting:** "Medium" was the best balance; "Detailed" was too long for farmers
- **Safety rules in the prompt:** only legal chemicals, follow label instructions, and say "check with your local agriculture office" when unsure, to reduce hallucinations

---

## Step 6: Deployment

1. Pushed `app.py` and `requirements.txt` to this public GitHub repo
2. Deployed on Streamlit Cloud and added `GEMINI_API_KEY` under **App settings → Secrets**
3. Tested on:

| Device | Browser | Works? |
| --- | --- | --- |
| Laptop | Chrome | [ ] |
| Phone | Safari / Chrome | [ ] |
| Tablet or second device | [ ] | [ ] |

### Screenshots

[Add screenshots of: the home screen, an answer, the feedback checklist, and the app on a phone]

---

## Live website (Netlify)

The live website is at **https://khetisaathi-hrishit.netlify.app**. It has the same features as the Streamlit app: the inputs, example prompts, model settings, formatted Gemini answers, feedback checklist, usage counter and CSV test log.

| File | What it does |
| --- | --- |
| `web/index.html` | The website people see |
| `netlify/functions/advice.mjs` | Calls the Gemini API on the server, so the API key stays hidden |
| `netlify.toml` | Tells Netlify where the website and function are |

The site redeploys by itself every time new code is pushed to `main`.

## Run it locally

```bash
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then paste your key
streamlit run app.py
```

*KhetiSaathi gives general guidance only. Farmers should always check with their local agriculture office before using chemicals.*
