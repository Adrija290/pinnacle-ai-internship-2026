#!/bin/bash
# ============================================================
#  Pinnacle Labs AI Internship 2026 — Git Setup & Push Script
#  Run this in your VS Code terminal
# ============================================================

echo "🌿 Pinnacle Labs — Git Push Script"
echo "===================================="

# --- STEP 1: Go to your project folder ---
# Change this path to wherever you saved the project on your PC:
# cd ~/Desktop/pinnacle_ai_projects
# (or wherever you extracted the folder)

# --- STEP 2: Initialize git (only first time) ---
git init

# --- STEP 3: Configure your identity (if not set globally) ---
# git config --global user.email "your@email.com"
# git config --global user.name "Adrija290"

# --- STEP 4: Add remote (replace URL with your actual GitHub repo) ---
# git remote add origin https://github.com/Adrija290/pinnacle-ai-internship-2026.git

# --- STEP 5: Stage all files ---
git add .

# --- STEP 6: Commit ---
git commit -m "feat: Add all 4 Pinnacle Labs AI Internship 2026 projects

- Resume Parser: AI system to extract name, email, skills, education from resumes
- Translator App: Real-time translation across 35+ languages (MyMemory API)
- Teachable Machine: Custom Naive Bayes text classifier with live training
- Autocorrect Tool: Spelling correction using Peter Norvig's algorithm

Tech: Python, Streamlit
Intern: Adrija | Batch: 2026"

# --- STEP 7: Push ---
git branch -M main
git push -u origin main

echo ""
echo "✅ All 4 projects pushed to GitHub!"
echo "📌 Don't forget to create a LinkedIn post with a screen recording and tag @PinnacleLabs"
