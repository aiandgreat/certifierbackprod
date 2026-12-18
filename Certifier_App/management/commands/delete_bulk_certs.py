import csv
from django.core.management.base import BaseCommand
from Certifier_App.models import BulkUpload, Certificate
from Certifier_App.views import (
    _decode_csv_bytes,
    _normalize_csv_row,
    _parse_date_issued,
)


class Command(BaseCommand):
    help = (
        "Interactively select a BulkUpload CSV file and delete all matching "
        "Certificates from the database and their PDF copies from S3/Supabase storage."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview matching certificates without deleting anything.",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]

        uploads = list(
            BulkUpload.objects.select_related("template", "uploaded_by").order_by("-created_at")
        )
        if not uploads:
            self.stdout.write(self.style.WARNING("No BulkUpload records found in the database."))
            return

        self.stdout.write("\n=== Available Bulk Upload CSV Files ===")
        for idx, u in enumerate(uploads, start=1):
            created_str = u.created_at.strftime("%Y-%m-%d %H:%M") if u.created_at else "N/A"
            template_name = u.template.name if u.template else "N/A"
            csv_name = u.csv_file.name if u.csv_file else "(no file)"
            self.stdout.write(
                f"  [{idx}] {csv_name}\n"
                f"      Template: {template_name} | Status: {u.status} | "
                f"Processed: {u.processed_records}/{u.total_records} | Created: {created_str}"
            )

        self.stdout.write("")
        selection = input("Enter the number of the BulkUpload CSV to target (or 'q' to quit): ").strip()
        if selection.lower() in ("q", "quit", "exit", ""):
            self.stdout.write("Cancelled.")
            return

        try:
            choice_idx = int(selection) - 1
            if choice_idx < 0 or choice_idx >= len(uploads):
                raise ValueError()
        except ValueError:
            self.stderr.write(self.style.ERROR("Invalid selection."))
            return

        upload = uploads[choice_idx]
        self.stdout.write(f"\nReading CSV: {upload.csv_file.name} ...")

        try:
            with upload.csv_file.open("rb") as f:
                raw_bytes = f.read()
        except Exception as e:
            self.stderr.write(self.style.ERROR(f"Failed to read CSV file from storage: {e}"))
            return

        decoded_text = _decode_csv_bytes(raw_bytes)
        reader = csv.DictReader(decoded_text.splitlines())
        rows = [
            row for row in (_normalize_csv_row(r) for r in reader)
            if any(row.values())
        ]

        if not rows:
            self.stdout.write(self.style.WARNING("The selected CSV file contains 0 data rows."))
            return

        matched_certs_by_id = {}
        skipped_rows = 0

        for row_num, row in enumerate(rows, start=1):
            try:
                parsed_date = _parse_date_issued(row.get("date_issued", ""))
            except ValueError:
                skipped_rows += 1
                continue

            filters = {
                "template": upload.template,
                "title": row.get("title", ""),
                "full_name": row.get("full_name", ""),
                "course": row.get("course", ""),
                "issued_by": row.get("issued_by", ""),
                "date_issued": parsed_date,
            }

            email_val = (row.get("email") or row.get("recipient_email") or "").strip()
            if email_val:
                filters["recipient_email__iexact"] = email_val

            for cert in Certificate.objects.filter(**filters):
                matched_certs_by_id[cert.pk] = cert

        matched_certs = list(matched_certs_by_id.values())
        pdfs_count = sum(1 for c in matched_certs if c.file and c.file.name)

        self.stdout.write("\n=== Match Summary ===")
        self.stdout.write(f"  BulkUpload ID      : {upload.id}")
        self.stdout.write(f"  CSV File           : {upload.csv_file.name}")
        self.stdout.write(f"  Template           : {upload.template.name if upload.template else 'N/A'}")
        self.stdout.write(f"  CSV Rows Parsed    : {len(rows)} (skipped invalid date rows: {skipped_rows})")
        self.stdout.write(f"  Matched Certs (DB) : {len(matched_certs)}")
        self.stdout.write(f"  PDFs in Storage    : {pdfs_count}")

        if not matched_certs:
            self.stdout.write(self.style.WARNING("\nNo matching certificates found in the database."))
            return

        preview_limit = 10
        self.stdout.write(f"\nPreview (first {min(len(matched_certs), preview_limit)} matched certificates):")
        for cert in matched_certs[:preview_limit]:
            file_str = cert.file.name if (cert.file and cert.file.name) else "(no file)"
            self.stdout.write(
                f"  - {cert.certificate_id} | {cert.full_name} | {cert.date_issued} | {file_str}"
            )
        if len(matched_certs) > preview_limit:
            self.stdout.write(f"  ... and {len(matched_certs) - preview_limit} more.")

        if dry_run:
            self.stdout.write(self.style.SUCCESS("\n[DRY RUN] No certificates or files were deleted."))
            return

        self.stdout.write("")
        confirm = input(
            f"Type 'DELETE' to permanently delete {len(matched_certs)} certificate(s) "
            f"and {pdfs_count} S3 PDF file(s): "
        ).strip()

        if confirm != "DELETE":
            self.stdout.write(self.style.WARNING("Deletion cancelled."))
            return

        self.stdout.write("\nDeleting certificates and S3 PDF files...")
        db_deleted = 0
        s3_deleted = 0
        s3_failed = 0
        total = len(matched_certs)

        for idx, cert in enumerate(matched_certs, start=1):
            if cert.file and cert.file.name:
                file_name = cert.file.name
                storage = cert.file.storage
                try:
                    storage.delete(file_name)
                    s3_deleted += 1
                except Exception as e:
                    s3_failed += 1
                    self.stderr.write(
                        self.style.ERROR(f"  [S3 ERROR] {cert.certificate_id} ({file_name}): {e}")
                    )
                # Clear in-memory reference so post_delete signal skips redundant S3 delete
                cert.file = None

            cert.delete()
            db_deleted += 1

            if idx % 10 == 0 or idx == total:
                self.stdout.write(f"  Progress: {idx}/{total} processed...")

        self.stdout.write(
            self.style.SUCCESS(
                f"\nDone! Deleted {db_deleted} certificate(s) from DB, "
                f"{s3_deleted} PDF(s) from S3 storage (S3 errors: {s3_failed})."
            )
        )

        del_upload = input(
            "\nAlso delete this BulkUpload record and its CSV file from S3? (y/N): "
        ).strip().lower()
        if del_upload in ("y", "yes"):
            if upload.csv_file and upload.csv_file.name:
                csv_name = upload.csv_file.name
                csv_storage = upload.csv_file.storage
                try:
                    csv_storage.delete(csv_name)
                    self.stdout.write(f"Deleted CSV from S3: {csv_name}")
                except Exception as e:
                    self.stderr.write(self.style.ERROR(f"Failed to delete CSV from S3: {e}"))
                upload.csv_file = None
            upload.delete()
            self.stdout.write(self.style.SUCCESS("BulkUpload record deleted."))
