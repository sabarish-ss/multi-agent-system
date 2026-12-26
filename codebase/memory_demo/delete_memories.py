"""Deletes memories from your Memory Bank.

Set USER_ID to delete one user's memories, or None to delete everything.
"""
import os
import agentplatform

PROJECT = os.environ["GOOGLE_CLOUD_PROJECT"]
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
MEMORY_BANK_ID = os.environ["MEMORY_BANK_ID"]

USER_ID = None          # e.g. "user" or "user"; None = every user

client = agentplatform.Client(project=PROJECT, location=LOCATION)
bank = f"projects/{PROJECT}/locations/{LOCATION}/reasoningEngines/{MEMORY_BANK_ID}"

deleted = 0
for memory in client.memory_banks.memories.list(name=bank):
    scope = memory.scope or {}
    if USER_ID is not None and scope.get("user_id") != USER_ID:
        continue
    client.memory_banks.memories.delete(name=memory.name)
    print(f"deleted [{scope.get('app_name')} / {scope.get('user_id')}]  {memory.fact}")
    deleted += 1

print(f"\n{deleted} memories deleted.")