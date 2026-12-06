# Mini Project 1: AI Text Summarizer

A Python/Google Colab notebook that summarizes long text using the Hugging Face `sshleifer/distilbart-cnn-12-6` text-generation/summarization model.

## Required features

- Accepts text entered by the user
- Supports short, medium, and custom summary lengths
- Handles empty input with a clear validation message
- Rejects input longer than 10,000 characters
- Includes five factual examples and evaluation results
- Documents the model, prompts, and limitations

## How to run

### Google Colab

1. Open `AI_Text_Summarizer.ipynb` in Google Colab.
2. Run all cells from top to bottom.
3. Install dependencies when prompted.
4. Enter source text in the input cell.
5. Choose a summary length and generate the summary.

### Local Jupyter

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
jupyter notebook
```

Open `AI_Text_Summarizer.ipynb` and run all cells.

## Model

The notebook uses `sshleifer/distilbart-cnn-12-6`, a Hugging Face summarization model based on DistilBART. No API key or paid API account is required.

## Evaluation

The notebook evaluates five sample texts and records the source, generated summary, and factual-accuracy result. Accuracy is reviewed by checking whether generated statements are supported by the source text.

## Project files

- `AI_Text_Summarizer.ipynb` — complete implementation and evaluation
- `requirements.txt` — Python dependencies
- `.gitignore` — local environment and cache exclusions
