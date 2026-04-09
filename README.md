# AWS Cloud Cost Optimization — Automated EBS Snapshot Cleanup

## Problem Statement

Organizations waste money on forgotten AWS resources. A very common scenario:

1. A developer creates an **EC2 instance** — a storage volume gets attached automatically
2. The developer takes daily **EBS snapshots** (backups) of that volume
3. The developer deletes the EC2 instance but **forgets to delete the snapshots**
4. AWS keeps charging for those orphaned snapshots **indefinitely**

> A single 8 GiB snapshot costs ~$0.40/month. At scale — 1000 forgotten snapshots = **hundreds of dollars wasted every month** with zero business value.

This project solves that by **automatically detecting and deleting stale EBS snapshots** using AWS Lambda, triggered daily by Amazon EventBridge.

---

## Architecture

```
Amazon EventBridge (daily cron trigger)
            ↓
    AWS Lambda Function (Python + boto3)
            ↓
        AWS EC2 API
            ↓
  ┌─────────────────────────────────────┐
  │  For each snapshot:                 │
  │  → Does its volume exist?           │
  │  → Is that volume attached to EC2?  │
  └─────────────────────────────────────┘
            ↓
    Delete stale snapshots ✅
```

---

## Tech Stack

| Service | Purpose |
|---|---|
| **AWS Lambda** | Runs the cleanup logic serverlessly |
| **AWS EC2 / EBS** | The snapshots and volumes being managed |
| **AWS IAM** | Grants Lambda least-privilege permissions |
| **Amazon EventBridge** | Triggers Lambda on a daily cron schedule |
| **Python 3.x + boto3** | Language and AWS SDK used inside Lambda |

---

## Logic — When Is a Snapshot Deleted?

| Scenario | Action |
|---|---|
| Snapshot has **no volume ID** |  Deleted |
| Snapshot's volume **no longer exists** |  Deleted |
| Snapshot's volume exists but **not attached to any EC2** |  Deleted |
| Snapshot's volume is **attached to a running EC2 instance** |  Kept safely |

---

## Project Demo 

### Step 1 — Lambda Function Code

The function is written in Python using `boto3` to interact with AWS EC2 APIs.
It fetches all snapshots, cross-checks them against active volumes and instances, and deletes the stale ones.

![Lambda Function Code](screenshots/lamdaFunction.png)

---

### Step 2 — IAM Permissions (Least Privilege)

Only the exact 4 permissions needed are granted to the Lambda execution role.

![IAM Permissions Policy](screenshots/IAM_Permissions_Policy.png)


---

### Step 3 — Test Scenario Setup: EC2 Running with Snapshot

A test EC2 instance (`test-ec2`) is launched and a snapshot (`test-snapshot`) is taken of its volume — simulating a real developer workflow.

![EC2 Instance Running](screenshots/EC2_Instance_Running.png)
![Snapshot of EC2](screenshots/Snapshot_of_EC2.png)

---

### Step 4 — Test Execution (EC2 Still Running — Snapshot Should NOT Be Deleted)

Lambda is triggered while the EC2 is still running. The snapshot is correctly preserved because its volume is still attached to an active instance.

![Test Execution When EC2 is Running](screenshots/Test_Execution_When_EC2_is_Running.png)



---

### Step 5 — EC2 Instance Terminated

The EC2 instance is terminated (simulating a developer who cleaned up their instance but forgot the snapshot).

![EC2 Instance Terminated](screenshots/EC2_Instance_Terminated.png)

---

### Step 6 — Test Execution (EC2 Terminated — Snapshot Gets Deleted)

Lambda is triggered again. This time it detects the snapshot's source volume no longer exists and automatically deletes the stale snapshot.

![Test Execution When EC2 is Terminated](screenshots/Test_Execution_When_EC2_is_Terminated.png)


---

### Step 7 — Snapshots Page After Cleanup

The snapshots page confirms the stale snapshot has been successfully removed.

![Snapshot After EC2 Deletion](screenshots/Snapshot_After_Ec2_Deletion.png)

---

### Step 8 — Automated Daily Trigger via EventBridge

The Lambda function is scheduled to run automatically every day using Amazon EventBridge, so no manual intervention is needed.

![EventBridge Rule Daily Trigger](screenshots/EventBridge_Rule-_Daily_Trigger_Cron.png)

> Cron expression: `0 9 * * ? *` — triggers every day at 9:00 AM UTC

---



## Repository Structure

```
aws-cost-optimization-ebs-snapshots/
│
├── README.md
├── lambda_function.py
├── iam_policy.json
└── screenshots/
    ├── lamdaFunction.png
    ├── IAM_Permissions_Policy.png
    ├── EC2_Instance_Running.png
    ├── Snapshot_of_EC2.png
    ├── Test_Execution_When_EC2_is_Running.png
    ├── EC2_Instance_Terminated.png
    ├── Test_Execution_When_EC2_is_Terminated.png
    ├── Snapshot_After_Ec2_Deletion.png
    └── EventBridge_Rule-_Daily_Trigger_Cron.png
```

