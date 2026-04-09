import pandas as pd
import time
import os

class TelemetryManager:
    def __init__(self):
        self.session_data = {
            "total_shots": 0,
            "total_hits": 0,
            "enemies_killed": 0,
            "defend_events": 0,
            "aggression_ticks": 0,
            "evasion_ticks": 0,
            "reaction_times": []
        }
        self.enemy_spawn_time = None
        self.last_defend_time = 0
        
    def record_shot_fired(self):
        self.session_data["total_shots"] += 1
        if self.enemy_spawn_time is not None:
            reaction = time.time() - self.enemy_spawn_time
            self.session_data["reaction_times"].append(reaction)
            self.enemy_spawn_time = None
            
    def record_defend(self):
        # Prevent spamming defend events per tick, only count once per 0.5s
        if time.time() - self.last_defend_time > 0.5:
            self.session_data["defend_events"] += 1
            self.last_defend_time = time.time()
            
    def record_hit(self):
        self.session_data["total_hits"] += 1
        
    def record_kill(self):
        self.session_data["enemies_killed"] += 1
        
    def record_enemy_spawn(self):
        if self.enemy_spawn_time is None:
            self.enemy_spawn_time = time.time()
            
    def record_movement(self, is_towards_enemy):
        if is_towards_enemy:
            self.session_data["aggression_ticks"] += 1
        else:
            self.session_data["evasion_ticks"] += 1
            
    def export_data(self):
        df = pd.DataFrame([{
            "timestamp": time.time(),
            "shots": self.session_data["total_shots"],
            "hits": self.session_data["total_hits"],
            "defends": self.session_data["defend_events"],
            "kills": self.session_data["enemies_killed"]
        }])
        
        file_path = "player_telemetry.csv"
        if os.path.exists(file_path):
            df.to_csv(file_path, mode='a', header=False, index=False)
        else:
            df.to_csv(file_path, mode='w', header=True, index=False)
