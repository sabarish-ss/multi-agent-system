"""Prints every fact stored in your Memory Bank, grouped by user."""
import os
import agentplatform

PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
MEMORY_BANK_ID = os.environ["MEMORY_BANK_ID"]

client = agentplatform.Client(project=PROJECT, location=LOCATION)
memories = client.memory_banks.memories.list(
    name=f"projects/{PROJECT}/locations/{LOCATION}/reasoningEngines/{MEMORY_BANK_ID}"
)

found = False
for memory in memories:
    found = True
    scope = memory.scope or {}
    print(f"[{scope.get('app_name')} / {scope.get('user_id')}]  {memory.fact}")
if not found:
    print("(no memories yet)")