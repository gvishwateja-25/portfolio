#!/usr/bin/env python3
"""Apply exact Azure/Kubernetes wording changes; leave Lambda unchanged."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
EDITS = {
    "src/app/page.tsx": [
        ('value: "Python, Bash, Docker, Kubernetes, Terraform, Git",',
         'value: "Python, Bash, Docker, Terraform, Git · Kubernetes (working knowledge)",'),
        ('tools: ["AWS", "Azure", "EC2", "S3", "VPC", "IAM", "Lambda"]',
         'tools: ["AWS", "EC2", "S3", "VPC", "IAM", "Lambda"]'),
        ('tools: ["Docker", "Kubernetes", "ECS"]', 'tools: ["Docker", "ECS"]'),
        ('title: "AWS & Azure cloud infrastructure",', 'title: "AWS cloud infrastructure",'),
        ('description: "Cloud infrastructure support for AWS and Azure, with scope agreed around your environment. My AWS work includes',
         'description: "Cloud infrastructure support on AWS, with scope agreed around your environment. Familiar with Azure; scope agreed per engagement. My AWS work includes'),
        ('tags: ["Docker", "Jenkins", "GitHub Actions", "Kubernetes"],',
         'tags: ["Docker", "Jenkins", "GitHub Actions", "Amazon ECS"],'),
    ],
    "src/app/components/terminal-journey.tsx": [
        ('"-> CI/CD: GitHub Actions, Jenkins, Docker, Kubernetes",',
         '"-> CI/CD: GitHub Actions, Jenkins, Docker",\n        "-> Working knowledge: Kubernetes, Azure",'),
        ('Docker, Kubernetes, Zero-Trust WAFv2', 'Docker, Zero-Trust WAFv2'),
    ],
}

missing = 0
for rel, pairs in EDITS.items():
    path = ROOT / rel
    if not path.exists():
        print(f"MISSING FILE: {rel}")
        missing += 1
        continue
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old in text:
            text = text.replace(old, new, 1)
            print(f"applied   {rel}: {old[:60]}...")
        elif new in text:
            print(f"already   {rel}: {new[:60]}...")
        else:
            print(f"NOT FOUND {rel}: {old[:60]}...")
            missing += 1
    if text != path.read_text(encoding="utf-8"):
        path.write_text(text, encoding="utf-8")
sys.exit(1 if missing else 0)
