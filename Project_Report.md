# Adaptive Battle Arena: AI-Driven Combat Simulator
## Bachelor of Computer Applications (BCA) - Project Report

### 1. Project Synopsis
The **Adaptive Battle Arena** is a premium 2D top-down combat game built to continually analyze a player's behavior, decision-making speed, and accuracy using real-time machine learning telemetry. The core innovation of this project lies in its **Dynamic Difficulty Adjustment (DDA)** and **Coach Mode** features, wherein the game calculates your "Skill Label" (Weak, Average, Strong) and adapts the enemy swarm's intelligence, speed, and spawn rate dynamically.

### 2. Objectives
- Develop a robust engine from scratch using `pygame`.
- Implement a Machine Learning / Heuristic pipeline tracking:
  - **Decision Speed** (Reaction times to enemy spawns)
  - **Accuracy** (Hits vs. Total Shots fired)
  - **Strategy** (Aggression/Movement tracking and Defend events)
- Provide actionable, direct feedback to the player via an automated "AI Coach."
- Record persistent telemetry to `player_telemetry.csv` for backend data analysis.

### 3. System Architecture
The repository adheres to a modular, object-oriented architecture to allow for seamless transition to 3D engines in Version 2.
1. **`engine/game.py`**: The orchestrator. Handles the 60FPS Game Loop, premium Glassmorphism UI, screen shake, and rendering.
2. **`entities/`**: Contains modular classes for the `Player`, `Enemy`, `Projectile`, and `Particle` effects.
3. **`ai_ml/`**: The intelligence center.
   - `telemetry.py`: Quietly aggregates player inputs and records timestamps into immutable logs.
   - `model.py`: Interprets telemetry data through an explicit Rule-Based AI to evaluate the player's performance bucket and formulate proper Coach Advice.

### 4. The Adaptive AI Model
To ensure 100% reliable feedback, the AI model uses a strict Multi-Variate Heuristic Matrix rather than an opaque black-box deep learning model. 
* **Evaluation Matrix:** Calculates an internal performance weight based on whether Accuracy > 40%, Average Reaction < 1.2s, and strategic balance.
* **Teaching Loop (Weak)**: If the player rushes without utilizing the Defend (`SHIFT`) mechanic, the AI drastically slows enemies down by 40% and prompts the player: *"You're rushing. Try defending first!"*
* **Challenging Loop (Strong)**: If the player performs optimally, enemy velocities increase by 60% and spawn limits are uncapped, creating a brutal bullet-hell experience.

### 5. Conclusion & Future Scope
The Adaptive Battle Arena successfully demonstrates real-time human-computer behavioral feedback inside a highly polished game engine. 
**Future Enhancements (Version 2):**
- Translating the 2D logic engine into a 3D environment (Unity/Unreal).
- Replacing the heuristic model with an Unsupervised Clustering Algorithm (e.g., K-Means) trained on hundreds of thousands of live player sessions to mathematically group playstyles into "Archetypes" (e.g., The Sniper, The Berserker).
