# Working with data and AI: our method

David De Roure, December 2026

## Why this guide

In this course you may use generative AI to write code, provided you can show that the code does what you think it does. This guide sets out how we do that, as we practised it in class with notebooks 01 to 05. The notebooks teach the method through examples and **Critical check** boxes; this guide puts it in one place.

The idea in one sentence: **work in small steps, test each step on a case you can check by hand, look at what the code missed, and write down every decision.** Code that runs without an error message can still be wrong, and an AI will give you such code confidently.

## The cycle in brief

Every analysis in the course followed the same loop, one small step at a time.

```mermaid
flowchart LR
    Q["Question<br/>one small step in plain words"] --> W["Write or ask<br/>code it, or ask an AI"]
    W --> T["Test by hand<br/>compare with your hand count"]
    T -- "no match: fix, test again" --> W
    T --> M["Check misses<br/>count rows in and out"]
    M --> R["Record<br/>decisions and your reasons"]
    R -- "then the next step" --> Q
```

The step that matters most is testing against a case you worked out yourself. If the code and your hand count disagree, fix it and test again before moving on.

## Using AI to write code

Treat AI code as a draft from a fluent colleague who has never seen your data. It is often right, sometimes subtly wrong, and never says which.

**When you ask:**

- Say what your data looks like: the DataFrame's name, its columns, and the columns you have already cleaned (for example `family` and `maker` in the Bate notebook).
- Paste a few real values, such as three `Dimension` strings, so it sees the actual format rather than guessing.
- Say the language of the text. Unless told, an AI assumes English.
- Ask for one small step at a time, not the whole analysis.
- Ask it to explain its code, then check the explanation by experimenting, for example on regex101.com for a regular expression.

**Before you trust it**, work through these questions:

| Question | Why it matters |
| --- | --- |
| Does it run? | The lowest bar, not the highest. No error message does not mean correct. |
| What does it give on a case you checked by hand? | The only proof it does what you think. |
| What hidden definitions has it chosen? | What counts as a sentence, a word, a date, an instrument. These are interpretive decisions. |
| What does it do with awkward cases? | "Mr.", curly apostrophes, accents, "c.1800", empty cells. |
| Did it use your cleaned columns, or the messy originals? | The same question can get a different answer. |
| What did it silently drop or skip? | Count the rows before and after. |
| Does it agree with another method, or another AI? | In class, one prompt gave many different answers for Austen's average sentence length. |
| Are its sources, numbers and links real? | AI invents plausible catalogue numbers and references. Use only what you have opened yourself. |

If the AI's answer differs from yours, don't assume either is right. Find the decision that explains the difference: that is usually the most interesting finding.

## Which AI, and how to ask it

**Use ChatGPT Edu, the University's own account, for your coursework.** Sign in with your full University SSO username, in the form abcd1234@ox.ac.uk. The University's [GenAI access page](https://www.ox.ac.uk/students/life/it/genai-tools/your-university-genai-access) says that your chats cannot be seen by the University and will not be used to train AI models, but they are subject to Freedom of Information and data protection law.

Only the University-supported tools are approved for use with University data. Read the University's [guidance on safe and responsible use of GenAI](https://www.ox.ac.uk/students/life/it/genai-tools/guidance-on-safe-and-responsible-use-of-genai) too. In class we used some other tools, which you may meet:

| Tool | Approved by the University? | How we used it |
| --- | --- | --- |
| ChatGPT Edu | Yes, with your SSO account: **the recommended choice** | Writing and explaining code; generating passages for notebook 03 |
| Google Gemini and Gemini Notebook | Yes, with your SSO account | Not used in class for code |
| Microsoft Copilot Chat | Yes, with your SSO account. A limited alternative to ChatGPT | Not used in class |
| Gemini in Colab | No: Colab runs on your personal Google account, not your University one, so it isn't covered by the University's Gemini arrangement. Use it only with public data | Quick help inside a notebook, such as fixing an error in a cell |
| Claude Code | Not listed. Personal licences this year; a University licence is expected next year | Larger pieces of work across several files |

Whichever you use, every check in this guide applies. Different tools, and the same tool on different days, give different answers to the same prompt: when a result matters, try a second tool and compare.

### How to write a prompt

- **Set the level.** Ask for introductory Python: variables, lists, `for` loops, `if` statements, simple functions and basic pandas. Ask it to explain anything more advanced, or to avoid it. Code you can read is code you can check.
- **Say where it will run.** Google Colab, Python 3, and the libraries already imported. Ask it not to add new libraries unless it needs to, and to say so if it does.
- **Describe your data.** The DataFrame's name, its columns, and a few real values pasted in.
- **Ask for one step at a time.** "Extract the length in mm from this column", not "analyse the catalogue".
- **Ask for a test.** A small example input and the output it should give, so you can run it and compare with your own hand count.
- **Ask it to state its decisions.** What it counts as a sentence, a word, a date or a match, and what it does with values it can't read.
- **Ask what would break it.** Which inputs would give a wrong answer or an error?

An example, from the Bate notebook:

```markdown
I'm a beginner in Python, working in Google Colab. Use introductory
constructs only (for loops, if statements, simple functions, basic pandas),
with a comment on each line. Don't add new libraries.

I have a pandas DataFrame called bate. Its "Date" column holds text such as
"c.1800", "mid-19th century", "1831" and "pre 1815".

Write a function that turns one of these into an earliest and a latest year.
Tell me what decision you made for each kind of date, show what it returns
for my four examples, and list any kinds of date it can't handle.
```

**When it goes wrong**, paste the whole error message back, and the cell that caused it. If the answer differs from your hand count, give it your example and the answer you expected, and ask it to explain the difference line by line.

**Keep a record** of every prompt that produced code or text you use: the tool, the version if shown, the date and the exact prompt.

## Stepwise testing

Test each step before building the next one on it. A mistake found at step 2 costs a minute; found at step 9, it costs the afternoon, or goes unnoticed.

1. **Make a small test case you can check by hand.** In notebook 01 we counted the sentences and words in a short `sample` paragraph by eye before running any code. Write your answer down first, so the code can't persuade you.
2. **Run the step on the test case and compare.** Where it disagrees, find out why before moving on.
3. **Try the awkward cases on purpose.** Abbreviations, `...`, curly quotes, accents, another language, an empty cell, a value written a new way.
4. **Look at what it missed.** After a regular expression or a filter, print the rows it did *not* match. In notebook 04 the length pattern matched 3,292 dimensions and missed 70; the misses ("L \[approx\]", several arrowheads in one record) were where the real questions were. A regex doesn't complain when it fails: it just finds nothing.
5. **Check the counts.** How many rows went in, how many came out, how many were dropped, and why? In notebook 05, 1,479 of 1,481 dates were read; the two that weren't ('u/k', 'Offsite store - E1') tell you something.
6. **Look at the data itself, not only the numbers.** Read the longest and shortest sentences, hover over the outliers, open the record. The longest "sentences" in notebook 01 were partly not by Austen at all, and the longest "arrowheads" were whole arrows.
7. **Change one setting and see what moves.** Sliders, thresholds and cut-offs are decisions. If the conclusion flips when a threshold moves a little, it was the threshold talking.
8. **Run it again.** The same prompt to the same AI can give a different answer; in notebook 03 we compared repeat runs, and word counts, before comparing styles.
9. **Then build the next step**, and test that one the same way.

## Critical thinking about the data

Correct code on the wrong question still gives a wrong answer. These are the questions we kept returning to.

- **What does this number actually measure?** "Length" in the Bate catalogue is the object, not the tube that makes the sound: a serpent is 800 mm tall but has about 2.4 m of tube. "Burstiness" means different things to different people. Always ask: *of what, measured how, compared with what?*
- **Is all the data what you think it is?** A Gutenberg download includes a licence and a preface; a museum export includes tools, parts and handling copies alongside instruments.
- **Cleaning is a set of decisions, not a fix.** Merging "Africa?" into Africa, choosing a 200 mm cut-off for arrowheads, deciding whether a bow is an instrument: each changes the result. Write each one down, and say why. Perfect cleaning is often impossible; what matters is that you know what's left in and say so.
- **Keep uncertainty visible.** "Mid-19th century" is a range, not a year. Drawing it as a midpoint or as a spread tells different stories. A question mark in a catalogue is information, not noise.
- **When two columns disagree, which do you trust?** A Bate record's `Name` can say *Serpent* while its `Description` says *Upright serpent*. A catalogue's `Class` can put a wooden instrument under Brass.
- **What did cleaning throw away?** The links between Bate instruments and Zoffany's painting were in a `Labels` column we dropped from the class data.
- **Compare fairly.** A single short passage varies a lot even from the same author. In notebook 03 we compared each AI passage with 1,000 random passages of the same length from the real novel, not with the novel's overall average.
- **How many is it based on?** A box built from five objects can look as solid as one built from five hundred. Show the count (n=) beside every group.
- **Whose data, and whose categories?** A catalogue records who collected what, where, and under what conditions. Gaps and peaks often say more about collecting than about the objects.
- **Is it about the objects, or about the collection?** Before explaining a difference, ask whether it comes from the thing studied or from how it was gathered and catalogued.

## Worked examples from the notebooks

Each notebook applies the same method to a different question. If you missed a class, run the notebook and stop at every **Critical check**.

| Notebook | Question | Where the method mattered |
| --- | --- | --- |
| 01 Sentence length | How long is Austen's average sentence? | A hand count of a short sample exposed what each splitter did with "Mr.", "..." and curly apostrophes. Three defensible methods gave three answers; the class's AIs gave more. |
| 02 Burstiness | How varied are sentence lengths? | Measures were tested on three made-up writers with known answers before being used on novels. Random passages showed how unstable a score from a short text is. |
| 03 AI imitations | Can an AI write like Austen, by the numbers? | Every passage was recorded with its AI, version, date and prompt. Word counts were checked first. Each passage was compared with 1,000 random runs of the real novel, and checked for copied text. |
| 04 Pitt Rivers arrowheads | How long is an arrowhead? | A regex pulled lengths out of text, then the 70 misses were read. A slider showed how much the answer depends on where "arrowhead" ends and "arrow" begins. |
| 05 Bate Collection | What can a catalogue tell us? | A category written 49 ways was tidied by explicit rules and decisions. Dates written as words became ranges. The serpent showed that a catalogue's "length" is not the instrument's sounding length. |

## Ethics, copyright and sources

- **Only paste what you're entitled to share.** Public-domain texts, open data, or your own writing that you'd be happy to make public. Nothing unpublished, restricted or personal goes into an AI tool or Colab.
- **Share numbers, not texts.** When the class pooled results, we shared statistics only. *L'Étranger* is still in copyright, so its measurements were made on a local copy and only the numbers were shown.
- **Text and data mining needs lawful access.** The UK exception for non-commercial research applies only to works you have lawful access to.
- **Record how every AI output was made.** The tool, the model and version, the date and the exact prompt. Models change without notice: in notebook 03 one changed partway through the experiment.
- **Cite what you actually opened.** A search snippet or an AI's summary is not a source. Check every link, number and catalogue reference yourself before you use it.
- **Respect the data's origins.** Museum records describe objects collected under particular conditions, sometimes colonial ones. Note what the data cannot tell you as well as what it can.

## Imports, libraries and reproducible runs

Most of the work in our notebooks was done by code other people wrote, brought in with `import`. Machine learning relies on this even more, so it helps to know what an import is and what it brings with it.

**What an import does.** `import pandas as pd` loads a library (a package of someone else's code) and gives it a short name. After that, `pd.read_csv(...)` means "the `read_csv` function from pandas". `from nltk.tokenize import sent_tokenize` brings in one function by name. If you see a name in code and don't know where it came from, look at the imports at the top.

**The libraries we used:**

| Library | What it's for | Where we used it |
| --- | --- | --- |
| `re`, `regex` | Regular expressions: finding patterns in text | Sentence splitting (01); lengths and dates from catalogue text (04, 05) |
| `pandas` | Tables of data (DataFrames) | Every notebook; the museum catalogues (04, 05) |
| `matplotlib`, `plotly` | Charts; plotly's are interactive | Histograms (01 to 03); hover charts (04, 05) |
| `nltk` | Natural language processing | The sentence splitter (01 to 03) |
| `statistics`, `random` | Averages, medians; random sampling | Fair comparisons with random passages (02, 03) |
| `urllib.request`, `csv`, `unicodedata` | Downloading files, reading CSV, handling accents | Gutenberg downloads (01 to 03); the damaged spreadsheet (04); French text (01) |

**Where libraries come from.** The standard library (`re`, `csv`, `random`, `statistics`) comes with Python. Others (`pandas`, `nltk`, `plotly`) are installed separately; Colab has most of them already. A missing one gives `ModuleNotFoundError`, and `!pip install <name>` in a cell installs it for that session.

**What a library brings with it.** An import carries decisions you didn't make:

- **Defaults.** NLTK's sentence splitter decided what counts as the end of a sentence, and was trained on particular languages. A machine learning library will choose settings for you in the same way. Find out what the defaults are.
- **Extra downloads.** `nltk.download('punkt')` fetched a trained model, not just code. Machine learning libraries often download models or datasets: ask what they were trained on, and by whom.
- **Versions.** Libraries change. Code an AI wrote for an older version may fail, or quietly behave differently. `pd.__version__` shows which version you have; record it with your results.

**Questions to ask about any import, especially one an AI adds:** What is it, and is it well known? Do I need it, or can I do this step with what I already have? Does it download anything? What will it decide for me?

**Make runs repeatable.** Use **Runtime → Restart session and run all** before trusting a result, so it doesn't depend on cells run out of order. When code uses randomness, set a seed, as notebooks 02 and 03 do with `random.seed(...)`: then anyone who reruns it gets the same random passages, and the same numbers.

## Checklist

Copy this into your own notebook and tick it off for each piece of analysis.

- [ ] I can say in one sentence what question this step answers.
- [ ] I worked out the answer for a small example by hand before running the code.
- [ ] The code gives that answer on my example.
- [ ] I tried awkward cases: abbreviations, accents, other languages, empty or odd values.
- [ ] I looked at what the code missed or dropped, and counted rows in and out.
- [ ] I looked at the extreme values themselves, not just the summary.
- [ ] I changed each threshold or setting, and know whether my conclusion depends on it.
- [ ] I know what each number measures, and what it doesn't.
- [ ] I have written down every cleaning decision and why I made it.
- [ ] I compared fairly: like with like, with the counts shown.
- [ ] For AI-written code: I recorded the tool, version, date and prompt, and I can explain every line.
- [ ] Every source, number and link was checked by me, not taken on trust.
- [ ] I shared only what I'm entitled to share.
