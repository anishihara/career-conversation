---
title: career_conversation
app_file: app.py
sdk: gradio
sdk_version: 5.34.2
---

# Chat with me

## Starting the project

1. Change the following line on `app.py`:
```
MY_NAME="Anderson Nishihara"
```
2. Add your own `linkedin.pdf` and replace existing one on `me/`
3. Change the `summary.txt`
4. Run the below:
```
$ uv sync
```

## Deploy on HuggingFace

1. Create a new account on https://huggingface.co and setup an account;
2. Create a new token;
3. Run on terminal:
```
$ uv tool install 'huggingface_hub[cli]'
$ hf auth login
```
4. On `.env` file add the new token as `HF_TOKEN=something`
5. Run the below:
```
$ uv run gradio deploy
```
6. For the secrets, add the following:
```
OPENAI_API_KEY=xxxxxxxx
GOOGLE_CLIENT_ID=yyyyyyyy
GOOGLE_CLIENT_SECRET=zzzzzzzzz
SECRET_KEY=nnnnnnnnn
```
7. Go to your space: https://nishihara-career-conversation.hf.space/

## Resource
- [The Complete Agentic AI Engineering Course](https://www.udemy.com/course/the-complete-agentic-ai-engineering-course/)