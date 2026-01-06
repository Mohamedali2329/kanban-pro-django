"""
Services IA pour le projet Kanban.
Utilise Google Gemini (gratuit) ou OpenAI.
"""
import os
import json
import re
from django.conf import settings


class AIService:
    """Service d'intelligence artificielle pour les tâches."""
    
    def __init__(self):
        self.provider = getattr(settings, 'AI_PROVIDER', 'gemini')
        self.api_key = getattr(settings, 'AI_API_KEY', os.getenv('AI_API_KEY', ''))
        
    def _call_gemini(self, prompt: str) -> str:
        """Appel à l'API Google Gemini."""
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"Erreur Gemini: {str(e)}"
    
    def _call_openai(self, prompt: str) -> str:
        """Appel à l'API OpenAI."""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=self.api_key)
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Erreur OpenAI: {str(e)}"
    
    def _call_ollama(self, prompt: str) -> str:
        """Appel à Ollama (IA locale gratuite)."""
        try:
            import requests
            response = requests.post(
                'http://localhost:11434/api/generate',
                json={
                    'model': 'llama2',
                    'prompt': prompt,
                    'stream': False
                },
                timeout=60
            )
            return response.json().get('response', '')
        except Exception as e:
            return f"Erreur Ollama: {str(e)}"
    
    def generate(self, prompt: str) -> str:
        """Génère une réponse selon le provider configuré."""
        if self.provider == 'gemini':
            return self._call_gemini(prompt)
        elif self.provider == 'openai':
            return self._call_openai(prompt)
        elif self.provider == 'ollama':
            return self._call_ollama(prompt)
        else:
            return "Provider IA non configuré"
    
    def suggest_priority(self, title: str, description: str = "") -> dict:
        """Suggère une priorité pour une tâche."""
        prompt = f"""
        Analyse cette tâche et suggère une priorité (low, medium, high, urgent).
        
        Titre: {title}
        Description: {description}
        
        Réponds en JSON avec ce format:
        {{"priority": "medium", "reason": "explication courte"}}
        """
        
        try:
            response = self.generate(prompt)
            # Extraire le JSON de la réponse
            json_match = re.search(r'\{[^}]+\}', response)
            if json_match:
                return json.loads(json_match.group())
            return {"priority": "medium", "reason": "Priorité par défaut"}
        except:
            return {"priority": "medium", "reason": "Erreur lors de l'analyse"}
    
    def generate_description(self, title: str) -> str:
        """Génère une description pour une tâche."""
        prompt = f"""
        Génère une description courte et professionnelle (2-3 phrases) pour cette tâche:
        
        Titre: {title}
        
        La description doit être claire et actionnable.
        Réponds uniquement avec la description, sans introduction.
        """
        return self.generate(prompt).strip()
    
    def estimate_time(self, title: str, description: str = "") -> dict:
        """Estime le temps nécessaire pour une tâche."""
        prompt = f"""
        Estime le temps nécessaire pour cette tâche de développement.
        
        Titre: {title}
        Description: {description}
        
        Réponds en JSON:
        {{"hours": 2, "confidence": "medium", "breakdown": "explication"}}
        """
        
        try:
            response = self.generate(prompt)
            json_match = re.search(r'\{[^}]+\}', response)
            if json_match:
                return json.loads(json_match.group())
            return {"hours": 1, "confidence": "low", "breakdown": "Estimation par défaut"}
        except:
            return {"hours": 1, "confidence": "low", "breakdown": "Erreur lors de l'estimation"}
    
    def suggest_subtasks(self, title: str, description: str = "") -> list:
        """Suggère des sous-tâches pour une tâche complexe."""
        prompt = f"""
        Divise cette tâche en sous-tâches plus petites et gérables.
        
        Titre: {title}
        Description: {description}
        
        Réponds en JSON:
        {{"subtasks": ["sous-tâche 1", "sous-tâche 2", "sous-tâche 3"]}}
        """
        
        try:
            response = self.generate(prompt)
            json_match = re.search(r'\{[^}]+\}', response, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                return data.get('subtasks', [])
            return []
        except:
            return []
    
    def chat(self, message: str, context: str = "") -> str:
        """Chat avec l'assistant IA du projet."""
        prompt = f"""
        Tu es un assistant IA pour un gestionnaire de projet Kanban.
        Tu aides les utilisateurs à organiser leurs tâches et projets.
        
        Contexte du projet: {context}
        
        Question de l'utilisateur: {message}
        
        Réponds de manière concise et utile en français.
        """
        return self.generate(prompt)
    
    def analyze_project(self, project_data: dict) -> dict:
        """Analyse un projet et donne des recommandations."""
        prompt = f"""
        Analyse ce projet Kanban et donne des recommandations.
        
        Données du projet:
        {json.dumps(project_data, ensure_ascii=False, indent=2)}
        
        Réponds en JSON:
        {{
            "health_score": 75,
            "recommendations": ["rec1", "rec2"],
            "risks": ["risque1"],
            "summary": "résumé court"
        }}
        """
        
        try:
            response = self.generate(prompt)
            json_match = re.search(r'\{[^}]+\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return {"health_score": 50, "recommendations": [], "risks": [], "summary": "Analyse non disponible"}
        except:
            return {"health_score": 50, "recommendations": [], "risks": [], "summary": "Erreur lors de l'analyse"}


# Instance globale
ai_service = AIService()
