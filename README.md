<div align="center">

<img src="extension/icons/icon128.png" alt="SpamFinder logo" width="84" />

# SpamFinder

**Is this message a scam? Find out in seconds, and see why.**

Paste a text, an email or a screenshot. SpamFinder checks the words, the links and the sender,<br/>
sorts the message into a category, and tells you what to do next.

[![Live demo](https://img.shields.io/badge/Live_demo-e76624?style=for-the-badge)](https://spamfinder-jeko.onrender.com)
[![Open the scanner](https://img.shields.io/badge/Open_the_scanner-17171b?style=for-the-badge)](https://spamfinder-jeko.onrender.com/app/)
[![API docs](https://img.shields.io/badge/API_docs-17171b?style=for-the-badge)](https://spamfinder-jeko.onrender.com/docs)

![Accuracy](https://img.shields.io/badge/accuracy-97.5%25-00a888)
![Tests](https://img.shields.io/badge/tests-431_passing-00a888)
![Languages](https://img.shields.io/badge/languages-7-00a888)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.10-F7931E?logo=scikitlearn&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-ready-2496ED?logo=docker&logoColor=white)

<a href="https://spamfinder-jeko.onrender.com"><img src="docs/screenshots/landing-hero.jpg" alt="SpamFinder home page: Catch spam before it catches you" width="920" /></a>

</div>

> [!NOTE]
> The live demo runs on a free server that sleeps when nobody uses it. The first visit can take up to a minute.

**Contents:** [Why SpamFinder](#why-spamfinder) · [See it in action](#see-it-in-action) · [Features](#features) · [How it works](#how-it-works) ·
[Accuracy](#accuracy) · [Quick start](#quick-start) · [API and command line](#api-and-command-line) ·
[Browser extension and mail add-ons](#browser-extension-and-mail-add-ons) · [Deployment](#deployment) · [Project structure](#project-structure) ·
[Testing](#testing) · [Limitations](#limitations) · [Roadmap](#roadmap) · [Contributing](#contributing)

---

## Why SpamFinder

Fake parcel fees, bogus bank alerts, "Hi Mum, this is my new number": scam messages arrive every day and look more real every year.
Most spam filters only say *spam* or *not spam*. SpamFinder gives you a second opinion you can act on.

| Your question | What SpamFinder tells you |
|---|---|
| **Is it dangerous?** | One of four risk levels, with a 0–100% risk score |
| **What kind of message is it?** | A category for every message: scam, promotional, order & delivery, tickets & travel, bank, official notice and more |
| **Why?** | Each red flag with its evidence: the fake link, the forged sender, the exact words |
| **What should I do?** | Steps for that type of scam, and where to report it in India, the US and the UK |

It is also careful with genuine mail. A ticket, delivery update, receipt or offer sent from a real company's own address, with links to its own
or its partners' websites, is shown as **safe** and sorted into the right category.

---

## See it in action

### A genuine ticket and a phishing email

| Safe, with its category | Scam, with the reason |
|---|---|
| <img src="docs/screenshots/scanner-safe.jpg" alt="A train ticket email shown as Looks safe, category Tickets and travel" /> | <img src="docs/screenshots/scanner-scam.jpg" alt="A fake PayPal email shown as Likely a scam, 100 percent risk" /> |

### The proof, one red flag at a time

<img src="docs/screenshots/scanner-evidence.jpg" alt="Red flags found in a fake PayPal email: dangerous link, imitated sender address, risky attachment, failed security checks" />

### Inside your mailbox

The browser extension checks each email you open in Gmail or Outlook. Here is its report for a ticket, a shop's offer and a fake parcel fee.

<img src="docs/screenshots/extension.jpg" alt="Three extension reports side by side: Tickets and travel, Promotional, and Scam" />

### Many messages at once, and on your phone

| Check a whole CSV or text file | See how accurate it is |
|---|---|
| <img src="docs/screenshots/scanner-batch.jpg" alt="Eight messages checked at once, five look like spam" /> | <img src="docs/screenshots/scanner-accuracy.jpg" alt="The accuracy page of the scanner" /> |

<div align="center">
<img src="docs/screenshots/mobile.jpg" alt="SpamFinder on a phone: home page, a safe result and a scam result" width="760" />
</div>

<sub>All names, bookings and messages in the screenshots are made up.</sub>

---

## Features

| For everyone | What it does |
|---|---|
| **Link inspector** | Finds look-alike addresses (`paypa1.com`, `arnazon.in`), hidden destinations, raw IP addresses, shorteners and risky downloads. It never opens a link |
| **Sender check** | Reads the full email (`.eml` file or pasted with headers) for forged names, imitation addresses, a different reply address, failed SPF/DKIM/DMARC checks and dangerous attachments |
| **Known senders** | Recognizes more than 140 companies, and government addresses, by the web addresses only they control |
| **17 categories** | Scam, spam, suspicious, account & security, order & delivery, tickets & travel, payments & bills, banking, jobs, social, government, learning & events, newsletter, promotional, official notice, personal and general |
| **14 scam types** | Parcel fee, bank/KYC, phishing, job, crypto, tech support, "Hi Mum", gift card, romance, sextortion and more, each with its own advice |
| **Disguise detection** | Reads through `FR33`, `𝐅𝐑𝐄𝐄`, `F R E E`, hidden characters and look-alike letters, and counts the trick as a red flag |
| **7 languages** | English, Hindi, Hinglish, Spanish, French, German and Portuguese |
| **Screenshots** | Reads the text in a picture on your own device, so the image is never uploaded |
| **Live link check** | Optional. Looks links up in phishing lists (OpenPhish; Google Safe Browsing and PhishTank with a key). Off by default |
| **Share a warning** | One tap makes a warning for family, with the links made unclickable (`hxxp://evil[.]top`) |
| **Private** | Messages are checked and forgotten. Nothing is stored unless you choose to send feedback |

**For developers:** a [REST API](#api-and-command-line) with interactive docs, a command-line tool, a Streamlit app, a small Docker image,
repeatable training scripts and 431 tests.

---

## How it works

<img src="docs/figures/pipeline.svg" alt="Diagram: your message is cleaned up, scored by three AI models and by rule checks, combined into one risk score, and explained in a report" />

1. **Input.** A full email is split into its headers, text, links and attachments. A screenshot is turned into text in your browser.
2. **Clean up.** Disguised words are put back to normal, but only when the result is a known spam word, so `4pm` and `mp3` stay as they are.
3. **Two independent opinions.**
   - **Three AI models** compare the message with thousands of examples: a *logistic regression* on word and letter patterns, a small
     *multilingual transformer* (DistilBERT, 72.8 MB, runs on a plain CPU) that understands meaning across languages, and an *Extra Trees*
     model that catches different mistakes.
   - **Rule checks** look at facts: where each link really goes, who sent the email, what is attached, and known tactics such as threats,
     time pressure or asking for a code.
4. **Weigh.** A small trained *combiner* turns both opinions into one risk score. Then comes the sender: if the address and the links belong
   to a known company or government office, the risk is lowered. Asking for codes, card details or money cancels that trust.
5. **Explain.** The score becomes a risk level, a category, a list of reasons and next steps.

<img src="docs/figures/risk-scale.svg" alt="Risk scale: 0 to 30 percent looks safe, 30 to 50 be careful, 50 to 75 looks like spam, 75 to 100 likely a scam" />

### One engine, many places to use it

```mermaid
flowchart LR
    subgraph people["Where you use it"]
        web["Website and scanner"]
        ext["Browser extension<br/>Chrome, Edge, Brave"]
        mail["Gmail and Outlook<br/>add-ons"]
        code["Your own code"]
    end
    api["FastAPI server"]
    engine["Analyzer<br/>models + checks + categories"]
    lists["Phishing lists"]
    cli["Command line"]
    st["Streamlit app"]
    web --> api
    ext --> api
    mail --> api
    code --> api
    api --> engine
    cli --> engine
    st --> engine
    engine -. "only if you turn it on" .-> lists
```

### What happens to your message

```mermaid
sequenceDiagram
    actor You
    participant App as Website or extension
    participant API as SpamFinder server
    participant Lists as Phishing lists
    You->>App: Paste a message or open an email
    App->>API: Send the text over HTTPS
    opt You turned on the live link check
        API->>Lists: Look up the links only, never the message
        Lists-->>API: Listed or not listed
    end
    API-->>App: Risk, category, reasons, advice
    Note over API: The message is not stored
    App-->>You: The report
```

---

## Accuracy

<img src="docs/figures/results.svg" alt="Accuracy 97.5 percent, precision 94.3, recall 96.6, F1 95.4. Of 1,090 genuine messages 24 were false alarms; of 411 spam messages 14 were missed" />

**How to read this:** out of 100 messages, SpamFinder judges about 97 correctly. When it flags something, it is right about 94 times in 100, and
it catches about 97 of every 100 spam messages in this test. The test messages were never used for training, and the modern ones come from
message styles the models had not seen.

| Test set | Messages | Accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|---:|
| **All** | 1,501 | **97.5%** | **94.3%** | **96.6%** | **95.4%** |
| Classic SMS spam | 1,034 | 99.3% | 98.4% | 96.2% | 97.3% |
| Modern scams, unseen styles | 467 | 93.4% | 92.5% | 96.8% | 94.6% |

### On scams reported by real people

This is the harder and more honest test. On a random sample of 2,400 scam texts reported by real users, SpamFinder catches **87.1%**, up from 71.0%
before it was trained on real reports. It wrongly flags 6 of 1,709 real genuine texts.

<img src="docs/figures/real-world.svg" alt="Real scam reports caught by type, before and after real-world training. Fake bank 76 to 93 percent, government 70 to 90, telecom 70 to 87, delivery 62 to 84, Hi Mum 61 to 84, wrong number 9 to 25" />

"Wrong number" openers ("Hi, is this Anna?") are mostly missed, because the first message looks just like a real one.

> [!IMPORTANT]
> About 1 in 8 real scam reports still gets past it. Treat the result as a second opinion, not a guarantee.

### The data

<img src="docs/figures/dataset.svg" alt="15,017 messages: 5,169 classic SMS, 3,369 modern messages and 6,479 real-world texts, split into genuine and spam" />

<details>
<summary><b>Results by language</b></summary>
<br/>

Share of real scam reports caught:

| Language | Before | Now | | Language | Before | Now |
|---|---:|---:|---|---|---:|---:|
| English | 73.0% | 84.6% | | French | 68.7% | 86.7% |
| Spanish | 78.4% | 96.0% | | German | 56.1% | 88.2% |
| Dutch | 51.1% | 92.5% | | Portuguese | 74.7% | 86.0% |
| Italian | 42.6% | 87.1% | | Hindi | 47.3% | 78.0% |

</details>

<details>
<summary><b>How each step changed the scores</b></summary>
<br/>

Full system, same 1,501 test messages:

| Version | Accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| Classic model + hand-made formula | 96.0% | 95.1% | 90.0% | 92.5% |
| + transformer | 96.3% | 94.7% | 91.7% | 93.2% |
| + Extra Trees, learned combiner, 451 more training messages | 96.7% | 95.0% | 92.7% | 93.8% |
| + 584 more training messages for the scam styles it missed | 98.0% | 95.5% | 97.3% | 96.4% |
| + real scam reports and real genuine texts | 97.7% | 94.5% | 97.1% | 95.8% |
| + Hindi and "Hi Mum / Dad" rules, 372 more training messages | 97.5% | 94.3% | 96.6% | 95.4% |

The last two steps score slightly lower here, but they were made for real scams: together they raised the share of real reports caught from 71% to 87%.

</details>

<details>
<summary><b>Models compared</b></summary>
<br/>

Each model alone, without the link, sender and rule checks:

| Model | Accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| Multilingual transformer | **96.8%** | 90.2% | **99.0%** | **94.4%** |
| Linear SVM, balanced | 96.0% | 90.3% | 95.6% | 92.9% |
| Linear SVM, unweighted | 96.0% | 90.3% | 95.6% | 92.9% |
| **Logistic Regression, balanced** (the classic model in use) | 95.9% | 90.1% | 95.4% | 92.7% |
| Logistic Regression, unweighted | 95.7% | **90.4%** | 94.4% | 92.4% |
| Extra Trees (used inside the combiner) | 94.9% | 87.8% | 94.4% | 91.0% |
| Random Forest | 94.4% | 86.3% | 94.6% | 90.3% |
| Complement Naive Bayes | 93.5% | 84.7% | 92.9% | 88.6% |

The classic model was chosen on separate validation data, not on these test scores.

</details>

<details>
<summary><b>How the test was kept fair</b></summary>
<br/>

- **Split by template.** All versions of a modern message are on the same side, so the test contains styles the models never saw.
- **Decisions made elsewhere.** The model choice, the combiner and its decision point were set on validation data. The decision point may flag at most
  8% of the genuine notices there.
- **No near copies.** `data/check_overlap.py` fails if a training template resembles a test message. Same-story rewrites were removed by hand.
- **A deliberately hard test.** It includes scams with no link, and genuine messages that sound alarming: real fraud alerts, fines, refunds and receipts.
  Those cause most of the false alarms.

**Know the limits.** The modern messages were written for this project, so they score higher than real scams do. The real reports were measured several times
during development, so those figures may be slightly optimistic, and small groups (about 150 messages) can move a few points by chance. The reports are not
checked by hand and some are ordinary messages, so 100% is not possible. The researchers removed the real links, so a neutral one was put in their place.

</details>

<details>
<summary><b>Where the data comes from</b></summary>
<br/>

| Data | Source | In this repository |
|---|---|---|
| 5,169 SMS messages | [SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) | Yes, `spam.csv` |
| 3,369 modern messages from 806 templates | Written for this project (`data/make_modern_dataset.py`) | Yes |
| 3,000 reported scam texts | [Smishing-Dataset-IMC25](https://github.com/reportsmishing/Smishing-Dataset-IMC25), CC BY 4.0. Agarwal, Papasavva, Suarez-Tangil and Vasek, *Fishing for Smishing*, ACM IMC 2025 | No: `final_dataset_output.csv` |
| Real personal texts | [NUS SMS Corpus](https://github.com/kite1988/nus-sms-corpus). Chen and Kan, 2013 | No: `nus/en.zip` |
| Everyday sentences in 7 languages | [Tatoeba](https://tatoeba.org), CC BY 2.0 FR | No: `tatoeba/<lang>.tsv.bz2` |

To retrain with the last three, download them into `artifacts/real_world/`. Without them the training scripts still run on the other data.
`data/real_reports.py` keeps one message per scam campaign and drops anything that resembles a locked test message.

</details>

---

## Quick start

You need Python 3.10 or newer (3.12 recommended) and Git.

```bash
git clone https://github.com/himanshugithub360/Email_spam_detector.git
cd Email_spam_detector

python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
uvicorn api:app --reload
```

Then open:

| Page | Address |
|---|---|
| Home page | http://localhost:8000 |
| Scanner | http://localhost:8000/app/ |
| API docs | http://localhost:8000/docs |

The trained models are included, so there is nothing to train first. The language data it needs downloads by itself the first time.

> [!TIP]
> To check who really sent an email, save it as an `.eml` file (*Download message* in Gmail) and open it with **Email file** in the scanner.

<details>
<summary><b>Retrain the models</b></summary>
<br/>

```bash
python data/make_modern_dataset.py   # rebuild the modern messages
python data/real_reports.py          # optional: prepare the downloaded real-world data
python train.py                      # compare 7 classic models and save the best
python train_transformer.py          # transformer (needs torch and transformers)
python train_combiner.py             # Extra Trees + combiner
python evaluate_system.py            # measure the full system, update metrics.json
python evaluate_real.py              # measure it on real-world messages
python docs/make_figures.py          # redraw the charts on this page
```

This takes about an hour on a laptop. To learn from user feedback, review `feedback/feedback.jsonl` and run
`python train.py --feedback feedback/feedback.jsonl`.

</details>

<details>
<summary><b>Use the Streamlit app instead</b></summary>
<br/>

```bash
streamlit run app.py
```

Open http://localhost:8501 for single checks, file upload, a model dashboard and session history.

</details>

---

## API and command line

```bash
curl -X POST https://spamfinder-jeko.onrender.com/api/analyze \
     -H "Content-Type: application/json" \
     -d '{"text": "Your PayPal account is limited. Restore access at https://paypa1-secure.com/login"}'
```

```jsonc
// shortened
{
  "level": "danger",
  "level_label": "Likely a scam",
  "risk_score": 0.9987,
  "category":  {"id": "scam", "label": "Scam", "about": "..."},
  "scam_type": {"id": "phishing", "label": "Account phishing", "about": "..."},
  "signals": [{"title": "Contains a dangerous link", "detail": "Looks like PayPal's website but isn't (paypa1-secure.com)",
               "severity": "high", "evidence": ["hxxps://paypa1-secure[.]com/login"]}],
  "links":   [{"display": "hxxps://paypa1-secure[.]com/login", "domain": "paypa1-secure.com", "level": "danger"}],
  "advice":  {"summary": "This has the hallmarks of a scam. Don't reply, click, call or pay.", "steps": ["..."], "report": ["..."]}
}
```

`text` can also be a complete raw email, headers included, up to 2 MB. The report then has an `email` section with the sender checks.

| Method | Endpoint | What you send | What you get |
|---|---|---|---|
| `POST` | `/api/analyze` | `text`, optional `threshold` (0.5) and `online_check` (false) | The full report |
| `POST` | `/api/batch` | `texts` (up to 5,000), optional `threshold` | A short result for each message |
| `POST` | `/api/feedback` | `text`, `predicted_level`, `correct_label` (`spam` or `ham`), `note` | Saves a correction |
| `POST` | `/api/predict` | `text`, optional `threshold` | The model's opinion only, without the checks |
| `GET` | `/api/metrics` | – | All scores and top spam words |
| `GET` | `/api/reputation` | – | Which live link lists are on |
| `GET` | `/api/health` | – | `{"status": "ok"}` |

Empty messages, invalid thresholds and plain texts over 20,000 characters return `422`.

<details>
<summary><b>Python example</b></summary>
<br/>

```python
import requests

report = requests.post(
    "https://spamfinder-jeko.onrender.com/api/analyze",
    json={"text": "Hi Mum, this is my new number. Can you send me £250 today?"},
    timeout=90,  # the free server may need to wake up
).json()

print(report["level_label"], "·", report["scam_type"]["label"])
# Likely a scam · Family-emergency ('Hi Mum') scam
```

</details>

**Command line**

```bash
python predict.py "Hi Mum, this is my new number. Send me £300 urgently please" "see you at 5"
python predict.py --email suspicious.eml        # a saved email
python predict.py --file messages.txt --json    # one message per line, full reports
echo "see you at 5" | python predict.py -       # read from another program
```

```text
⛔ Likely a scam   100.0%  Hi Mum, this is my new number. Send me £300 urgently please
   type: Family-emergency ('Hi Mum') scam
   - Follows the 'Hi Mum / Hi Dad' scam script
   - Claims to be family or a friend on a new number
   - Asks you to pay a fee or send money
   - Pressure to act fast
✅ Looks safe        0.3%  see you at 5
```

---

## Browser extension and mail add-ons

| | Works in | How to install |
|---|---|---|
| **Browser extension**<br/>[Guide](extension/README.md) | Chrome, Edge and Brave on a computer | Open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and pick the `extension/` folder |
| **Gmail add-on**<br/>[Guide](addons/README.md#gmail-add-on-google-apps-script) | Gmail on the web, Android and iOS | Paste it into a new Apps Script project, then **Deploy → Test deployments → Install** |
| **Outlook add-in**<br/>[Guide](addons/README.md#outlook-add-in) | Outlook on the web, desktop and mobile | Open [aka.ms/olksideload](https://aka.ms/olksideload), choose **Add from file** and pick `addons/outlook/manifest.xml` |

**The extension checks each email you open in Gmail or Outlook on the web by itself**, which means that email is sent to the SpamFinder server. Turn off
*Check emails automatically* to check only when you click. You can also select text on any page and right-click it. The two add-ons read an email only when you
press **Check**. All three ask for as few permissions as possible; the guides list each one.

---

## Deployment

The live site updates itself on every push to `main`. To run your own copy:

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/himanshugithub360/Email_spam_detector)

Or use Docker on any host:

```bash
docker build -t spamfinder .
docker run -p 7860:7860 spamfinder      # then open http://localhost:7860
```

The app listens on `$PORT` (7860 if not set) and runs as a non-root user.

<details>
<summary><b>Optional settings (environment variables)</b></summary>
<br/>

| Variable | Default | What it does |
|---|---|---|
| `GOOGLE_SAFE_BROWSING_KEY` | not set | Adds Google Safe Browsing to the live link check ([get a key](https://developers.google.com/safe-browsing/v4/get-started)) |
| `PHISHTANK_APP_KEY` | not set | Adds PhishTank to the live link check |
| `SPAMFINDER_OPENPHISH` | `1` | `0` turns off the OpenPhish list, which needs no key |
| `SPAMFINDER_TRANSFORMER` | `1` | `0` turns off the transformer |
| `SPAMFINDER_TRANSFORMER_THREADS` | `2` (`1` in Docker) | CPU threads for the transformer |
| `SPAMFINDER_EXTRA_MODEL` | `1` | `0` skips the Extra Trees model and saves about 50 MB of memory |
| `SPAMFINDER_FEEDBACK` | `feedback/feedback.jsonl` | Where feedback is saved |

With no keys set, links are compared with OpenPhish's list on the server and nothing is sent to anyone else. If a model can't load, the app carries on without it.

</details>

---

## Project structure

```text
Email_spam_detector/
├── api.py                   REST API, also serves the website
├── analyzer.py              Runs every check and builds the report
├── web/                     Home page, scanner (app/) and Outlook panel (outlook/)
├── extension/               Browser extension
├── addons/                  Gmail and Outlook add-ons
├── models/                  Transformer, Extra Trees and combiner
├── data/                    Modern messages and the scripts that make them
├── tests/                   431 tests
└── docs/                    Screenshots, charts and the script that draws them
```

<details>
<summary><b>Every Python module</b></summary>
<br/>

| File | What it does |
|---|---|
| `text_normalize.py` | Undoes disguises: `FR33`, fancy letters, spacing, hidden characters |
| `scam_signals.py` | Link inspector, look-alike brands, language detection, red-flag rules, scam types |
| `email_tools.py` | Reads raw emails: headers, links, attachments, SPF/DKIM/DMARC |
| `sender_trust.py` | Recognizes genuine mail from known companies and government offices |
| `known_companies.py` | Those companies and the web addresses only they control |
| `categories.py` | Sorts every message into a category |
| `url_reputation.py` | Optional live link check |
| `spam_utils.py`, `transformer_model.py` | Run the classic model and the transformer |
| `combiner.py` | Weighs the models against the checks |
| `feedback.py` | Stores feedback that people choose to send |
| `train.py`, `train_transformer.py`, `train_combiner.py` | Training |
| `evaluate_system.py`, `evaluate_real.py` | Measuring |
| `predict.py`, `app.py` | Command line and Streamlit app |

</details>

**Built with** scikit-learn, ONNX Runtime, NLTK, FastAPI, plain JavaScript, Three.js, Tesseract.js, Streamlit, pytest and Docker.

---

## Testing

```bash
pytest
```

The 431 tests check the text clean-up, links, languages, email reading, scam types, categories, the API, the extension and the add-ons. Many of them guard
against false alarms: genuine tickets, receipts, deliveries, one-time codes and bank notices must stay safe, while fakes of the same messages must be flagged.

---

## Limitations

- **It can be wrong both ways.** New scams appear every week, and a genuine notice from a company it doesn't know can still be flagged. If a message asks for
  money, passwords or codes, be careful whatever the result says.
- **A sender's address can be forged.** An official address lowers the risk, but never excuses a request for codes, card details or money.
- **Polite fakes are hard.** A calm "your order has shipped" from an unknown sender may score low.
- **Links are judged, not opened.** A brand-new scam on an innocent-looking address that no list knows yet can pass.
- **Sender checks need the full email.** A pasted message without its headers can't be checked for forgery.
- **Other languages** (Tamil, Arabic, Chinese and so on) are covered only by the link and number checks, and the result says so. Screenshots are read in English.
- **Gmail and Outlook change their pages.** If the extension can't find the open email, select the text and right-click it.

---

## Roadmap

- [x] Link, sender and attachment checks
- [x] Seven languages, screenshots and email files
- [x] Multilingual transformer and learned combiner
- [x] Training on real reported scams
- [x] Browser extension, Gmail and Outlook add-ons
- [x] A category for every message
- [ ] More languages (Tamil, Bengali, Arabic), also in screenshots
- [ ] Better detection of "wrong number" openers

---

## Contributing

Ideas, bug reports and pull requests are welcome.

1. Fork the repository and create a branch: `git checkout -b feature/my-feature`
2. Make your change and run `pytest`
3. Open a pull request. For bigger changes, please open an issue first

Found a genuine message that was flagged, or a scam that got through? Open an issue, but remove personal details first.

<div align="center">
<br/>

Made by ❤️ [himanshugithub360](https://github.com/himanshugithub360). If SpamFinder helped you, a star is appreciated.

</div>
