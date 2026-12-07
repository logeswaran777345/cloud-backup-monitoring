# Cloud-Based Server Backup & Monitoring System

A practical Python + Streamlit demonstration with local ZIP backup, restore, activity logs, host CPU/RAM/disk monitoring, and optional AWS S3 upload.

## Requirements
- Python 3.10 or newer
- Windows 10/11, Linux, or macOS
- Internet access to install Python packages
- Optional: AWS account, an existing S3 bucket, AWS CLI credentials, and permission to upload objects

## Run on Windows (PowerShell)
1. Extract this project ZIP.
2. Open the extracted folder in VS Code.
3. Open Terminal > New Terminal.
4. Run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

If PowerShell blocks activation, run this in the same terminal:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
Then activate the environment again.

The browser opens at `http://localhost:8501`.

## Demo steps
1. Open **Create Backup**.
2. Upload two small sample files (for example, a `.txt` file and a `.pdf`).
3. Click **Create Backup**. The ZIP is stored under `data/backups/`.
4. Open **Restore**, select that ZIP, and click **Restore Selected Backup**.
5. Open **Monitoring** to view CPU, memory and disk usage of the computer running the app.
6. Open **Activity Logs** to show backup and restore events.

## Optional AWS S3 upload
This is optional. Local backup and restore do not require AWS.

1. Create an S3 bucket in your AWS account. Bucket names must be globally unique.
2. Configure AWS CLI using an IAM identity with least-privilege permission to upload objects to that bucket. Prefer IAM roles when running on AWS.
3. Verify credentials with `aws sts get-caller-identity`.
4. Start the app, enter the existing bucket name and region in the sidebar.
5. Create a backup. Use the **Upload this backup to AWS S3** button to upload it.

The app uses the AWS SDK default credential chain. Do not put access keys or secret keys in source code, screenshots, GitHub, or chat. S3 upload requires permission such as `s3:PutObject` for the target bucket. AWS charges may apply; check current pricing and delete resources you no longer need.

## Docker
Build and run:
```powershell
docker compose up --build
```
Open `http://localhost:8501`. Backup data persists in the local `data` folder via the compose volume.

## Scope and honest demo notes
- Local backup, restore, activity logging and local host metrics are implemented in this demo.
- S3 upload is real only after AWS credentials, bucket, region and IAM permissions are configured.
- This version does not automatically deploy to EC2 or read EC2 CloudWatch metrics. Those require separate AWS setup and configuration.
- Do not describe local CPU/RAM readings as EC2 metrics.
