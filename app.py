import os, io, zipfile, json, shutil, tempfile, hashlib
from pathlib import Path
from datetime import datetime
import streamlit as st
import psutil

APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR / "data"
BACKUP_DIR = DATA_DIR / "backups"
RESTORE_DIR = DATA_DIR / "restored"
LOG_FILE = DATA_DIR / "activity.log"
for p in (BACKUP_DIR, RESTORE_DIR): p.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

st.set_page_config(page_title="Cloud Backup & Monitoring", page_icon="☁️", layout="wide")

def log(message):
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | {message}\n")

def backup_files(uploaded_files):
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archive = BACKUP_DIR / f"backup_{stamp}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for item in uploaded_files:
            safe_name = Path(item.name).name
            z.writestr(safe_name, item.getvalue())
    log(f"BACKUP_CREATED | {archive.name} | {len(uploaded_files)} file(s)")
    return archive

def restore_archive(archive_path):
    target = RESTORE_DIR / archive_path.stem
    target.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive_path, "r") as z:
        for member in z.namelist():
            # Prevent path traversal when extracting ZIP files
            safe = Path(member)
            if safe.is_absolute() or ".." in safe.parts:
                continue
            destination = (target / safe).resolve()
            if target.resolve() not in destination.parents and destination != target.resolve():
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(z.read(member))
    log(f"RESTORE_COMPLETED | {archive_path.name} | {target.name}")
    return target

def s3_upload(archive_path, bucket, region):
    import boto3
    client = boto3.client("s3", region_name=region or None)
    key = f"cloud-backups/{archive_path.name}"
    client.upload_file(str(archive_path), bucket, key)
    log(f"S3_UPLOAD_SUCCESS | s3://{bucket}/{key}")
    return key

st.title("☁️ Cloud-Based Server Backup & Monitoring")
st.caption("A practical backup, restore and system-health demonstration")
with st.sidebar:
    st.header("Project controls")
    st.info("Local backup works without AWS. S3 upload requires valid AWS credentials and an existing bucket.")
    st.subheader("Optional AWS S3")
    bucket = st.text_input("S3 bucket name", placeholder="my-backup-bucket")
    region = st.text_input("AWS region", value="ap-south-1")
    st.caption("Credentials are read securely from the AWS CLI/default credential chain. Do not paste secret keys here.")

cpu = psutil.cpu_percent(interval=0.5)
ram = psutil.virtual_memory()
disk = psutil.disk_usage(str(APP_DIR))
c1,c2,c3,c4 = st.columns(4)
c1.metric("CPU Usage", f"{cpu:.1f}%")
c2.metric("RAM Usage", f"{ram.percent:.1f}%")
c3.metric("Disk Usage", f"{disk.percent:.1f}%")
c4.metric("Available RAM", f"{ram.available/(1024**3):.2f} GB")

tab1, tab2, tab3, tab4 = st.tabs(["📦 Create Backup", "♻️ Restore", "📊 Monitoring", "📜 Activity Logs"])

with tab1:
    st.subheader("Create a file backup")
    uploads = st.file_uploader("Choose files to back up", accept_multiple_files=True)
    if st.button("Create Backup", type="primary", disabled=not uploads):
        archive = backup_files(uploads)
        st.success(f"Backup created successfully: {archive.name}")
        st.write(f"Archive size: {archive.stat().st_size:,} bytes")
        st.download_button("Download backup ZIP", archive.read_bytes(), file_name=archive.name, mime="application/zip")
        if bucket:
            if st.button("Upload this backup to AWS S3"):
                try:
                    key = s3_upload(archive, bucket.strip(), region.strip())
                    st.success(f"Uploaded to s3://{bucket}/{key}")
                except Exception as e:
                    st.error(f"S3 upload failed: {e}. Check bucket, region, IAM permissions and AWS CLI credentials.")
    st.caption("Demo tip: upload two small sample files, create a backup, then open the Restore tab.")

with tab2:
    st.subheader("Restore from an existing backup")
    archives = sorted(BACKUP_DIR.glob("*.zip"), key=lambda p:p.stat().st_mtime, reverse=True)
    if not archives:
        st.warning("No local backups yet. Create a backup first.")
    else:
        selected = st.selectbox("Select backup archive", archives, format_func=lambda p:p.name)
        if st.button("Restore Selected Backup", type="primary"):
            try:
                target = restore_archive(selected)
                st.success(f"Files restored to: {target.relative_to(APP_DIR)}")
                restored = [p for p in target.rglob("*") if p.is_file()]
                for p in restored:
                    st.write(f"✓ {p.relative_to(target)} ({p.stat().st_size:,} bytes)")
            except Exception as e:
                st.error(f"Restore failed: {e}")

with tab3:
    st.subheader("System health")
    st.write("Live readings from the computer running this application.")
    st.progress(min(int(cpu),100), text=f"CPU: {cpu:.1f}%")
    st.progress(min(int(ram.percent),100), text=f"Memory: {ram.percent:.1f}%")
    st.progress(min(int(disk.percent),100), text=f"Disk: {disk.percent:.1f}%")
    st.caption("These are local host metrics, not AWS EC2 metrics. EC2 monitoring requires deployment and CloudWatch configuration.")

with tab4:
    st.subheader("Recent project activity")
    if LOG_FILE.exists():
        lines = LOG_FILE.read_text(encoding="utf-8").splitlines()
        st.code("\n".join(lines[-100:]) if lines else "No activity yet.")
    else:
        st.info("No activity recorded yet.")
    if st.button("Refresh logs"):
        st.rerun()

st.divider()
st.caption("Academic demonstration build | Local backup + restore + host monitoring | Optional S3 integration")
