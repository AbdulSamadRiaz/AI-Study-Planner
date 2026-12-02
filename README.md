# GraphLearn — AI Study Planner (Data Structures)

An adaptive **AI Study Planner** for **Data Structures** that models course topics and prerequisite dependencies as a **Directed Acyclic Graph (DAG)**, uses **Topological Sort (Kahn's Algorithm)** to enforce valid learning order, estimates student mastery from quiz results and review recency, and uses a **Priority Queue (`heapq`)** to recommend the next best topic to study.

---

## Key Features

* **Knowledge Graph (DAG) & Topological Ordering:** Models 5 core Data Structures topics (`DS1`–`DS5`) with prerequisite edges so foundational concepts are tackled before dependent topics.
* **60% Topic Eligibility Gate:** Each topic includes a **5-question multiple-choice quiz**. Scoring **60% or higher (3/5)** marks the topic eligible to unlock downstream topics; scoring below 60% raises its priority for review and retry.
* **AI Mastery & Priority Queue Recommender:** Computes recency-weighted quiz mastery (with difficulty calibration and forgetting-curve decay) and ranks unlocked, unmastered topics in a min-heap priority queue.
* **80% Overall Threshold $\rightarrow$ 10-MCQ Final Paper:** Once a student attempts all 5 topics and achieves an **overall average of 80% or higher**, a **10-question final paper** (2 MCQs per topic) is scheduled.
* **Above 65% Final Pass Celebration:** Scoring **above 65%** (at least 7/10) on the final paper triggers a celebration banner and balloons.
* **Student Registration, Login & Interactive UI:** Includes a registration flow (`Name`, `Email`, `Password` with SHA-256 hashing), login screen, personalized welcome dashboard, post-submission green/red answer review, and both CLI and Streamlit interfaces.

---

## Project Structure

```text
AI_Study_Planner/
├── backend/
│   ├── auth.py              # User registration & login (SHA-256 + JSON persistence)
│   ├── graph_engine.py      # DAG validation, topological sort, priority queue & final paper logic
│   └── models.py            # QuizQuestion, Topic, and PrerequisiteEdge dataclasses
├── recommender/
│   ├── app.py               # Engine builder & CLI demo runner
│   └── mastery_model.py     # Quiz-based mastery & forgetting-curve estimator
├── topic_plan/
│   └── frontend.py          # Streamlit web app (Register -> Login -> Dashboard & Quizzes)
├── quizzes and vview queue/
│   └── sample_course.json   # Data Structures DAG, prerequisites, and 5 MCQs per topic
└── README.md
