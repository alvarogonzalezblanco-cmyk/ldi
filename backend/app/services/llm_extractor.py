import json
from pathlib import Path
from app.rules.risk_rules import apply_rules
from app.schemas.finding import Finding 
import os
from openai import OpenAI
from pydantic import ValidationError

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "deadline_extraction_v1.txt"

def extract_deadlines(text: str):
    system_prompt = PROMPT_PATH.read_text()

    response = client.chat.completions.create(
        model="gpt-4.1-mini",
        temperature=0.0,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text}
        ],
    )

    raw = response.choices[0].message.content

    try:
        data = json.loads(raw)
        findings = []
        
        for item in data:
            finding = Finding(**item)
            
            rule_risk = apply_rules(finding)
            final_risk = max (finding.risk_level, rule_risk,
                              key=lambda r: {"low": 1, "medium": 2, "high": 3}[r]
                              )
            findings.append({
                **finding.dict(),
                "llm_risk": finding.risk_level,
                "rule_risk": rule_risk,
                "final_risk": final_risk
            })
        return findings
            
    
    except (json.JSONDecodeError, ValidationError, TypeError):
        return [
            {
                "action_typw": "unknown",
                "deadline_type": "unknown",
                "deadline_value": None,
                "risk_level": "high",
                "requires_human_validation": True
            }
        ]
        
