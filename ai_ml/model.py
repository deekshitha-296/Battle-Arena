class AdaptiveAI:
    def __init__(self):
        # We moved to an explicit heuristic ruleset to guarantee 100% accurate
        # feedback relative to the specific definitions of "Weak" and "Strong".
        pass
        
    def classify_player(self, accuracy, reaction, aggression, defends):
        # Score-based classification mapping directly to performance logic
        score = 0
        if accuracy >= 0.4: score += 1
        if reaction <= 1.2: score += 1
        
        # Strategy evaluation
        if aggression > 0.6 and defends < 2:
            pass # Rushing is penalized
        else:
            score += 1
            
        if score <= 1: return 0 # Weak
        elif score == 2: return 1 # Average
        else: return 2 # Strong

    def get_coach_advice(self, accuracy, reaction, aggression, classification, defends):
        if classification == 0: 
            # Weak -> Agent slows down and teaches
            if aggression > 0.6 and defends < 2:
                return "COACH: You're rushing. Try defending first!"
            elif accuracy < 0.35:
                return "COACH: Accuracy low: take your time aiming."
            elif reaction > 1.5:
                return "COACH: Decision speed slow: React faster to spawns!"
            else:
                return "COACH: Weak performance detected. Slowing enemies down."
        elif classification == 1: 
            return "COACH: Balanced performance. Keep practicing."
        elif classification == 2: 
            # Strong -> Agent becomes smarter
            return "COACH: You're strong! Enemies are becoming smarter & faster."

    def get_difficulty_modifiers(self, classification):
        # (enemy_speed_multiplier, enemy_health_multiplier, spawn_rate_multiplier)
        if classification == 0:
            return 0.6, 0.5, 1.8 # Weak -> Slower, easier, spawns rarely
        elif classification == 1:
            return 1.0, 1.0, 1.0 # Baseline
        else:
            return 1.6, 1.6, 0.6 # Strong -> Super fast, tanky, fast spawns
