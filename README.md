# CertifierBackEnd — Certificate Generation & Verification

## 📝 Project Overview & Significance

The development of CertiFier provides significant benefits to the University of the Assumption by modernizing its administrative infrastructure and promoting environmental sustainability. By replacing traditional, resource-heavy paper processes with an automated web-based system, the institution can drastically reduce its carbon footprint and mitigate the greenhouse gas emissions associated with large-scale printing. This shift not only aligns the university with eco-friendly practices but also optimizes operational efficiency, allowing university secretaries and faculty to bypass manual mailing and repetitive data entry through streamlined bulk generation and secure digital storage.

Through the integration of the EdDSA digital signature algorithm, the system establishes a robust security framework that ensures certificates are tamper-proof and easily verifiable, protecting the reputation of both the student and the university. Students gain the convenience of a centralized dashboard for instant access and verification of their credentials, while the institution benefits from a scalable, layered architecture that ensures data integrity. Ultimately, this system serves as a technological blueprint for academic departments to transition into a more secure, efficient, and sustainable digital future.

---

## 🏢 Department System & Role-Based Access Control (RBAC)

The backend implements a department-scoped permissions architecture to secure and organize academic certificate templates and issuances.

### 1. Database Seeding (8 College Departments)
Upon running the database migrations (`0006` and `0007`), the following default departments are seeded:
- **CIT** (College of Information Technology)
- **SAS** (School of Arts and Sciences)
- **COA** (College of Accountancy)
- **SBPA** (School of Business and Public Administration)
- **CEA** (College of Engineering and Architecture)
- **CONP** (College of Nursing and Pharmacy)
- **SEd** (School of Education)
- **CHTM** (College of Hospitality and Tourism Management)

### 2. User Roles & Permission Boundaries
- **Administrator (`admin`)**:
  - Global system visibility.
  - Can create and manage departments, register and manage users, assign user departments, and upload/edit global templates.
- **Sub-Administrator (`sub_admin`)**:
  - Assigned to a **single specific department** (e.g., CIT Secretary).
  - Can only create, view, and edit certificate templates for their department.
  - Can only upload CSVs and generate certificates for their department.
  - Restricted from accessing data or executing endpoints of other departments (enforced via DRF queryset overrides).
- **Student (`student`)**:
  - Can only access and verify their own signed certificates.

---

## 🚀 Tech Stack

- **Backend:** [Django 5.2](https://www.djangoproject.com/) (Python)
- **API Framework:** [Django REST Framework](https://www.django-rest-framework.org/)
- **Database:** [PostgreSQL](https://www.postgresql.org/) (with local or cloud deployment support)
- **File Storage:** [Supabase Storage](https://supabase.com/storage) (S3-Compatible) — Provides persistent remote storage for templates, signatures, event logos, and certificates.
- **Deployment:** [Render](https://render.com/) or VPS Linux (e.g. Namecheap VPS Magnetar Plan)
- **PDF Generation:** [ReportLab](https://www.reportlab.com/)
- **Security:** Ed25519 (EdDSA) Digital Signatures via [PyNaCl](https://pynacl.readthedocs.io/)
- **Authentication:** Google OAuth 2.0 & JWT (SimpleJWT)

---

## 🛠️ Key Backend Features

- **Dynamic PDF Rendering:** Position text and QR codes on certificate templates via JSON-based markers. Supports custom event/competition logo overlays.
- **S3-Compatible Persistence:** Integrated with Supabase Storage. File cleanup is automated via `post_delete` model signals; when a template, certificate, or CSV upload is deleted from the DB, the corresponding files are deleted from Supabase.
- **QR Code Verification:** Automatically generates white, scannable QR codes for validation.
- **Digital Signatures & Tamper Checking:** Every certificate is cryptographically signed. If database fields are edited post-signing, the certificate's status is automatically marked as `INVALID`.

---

## 📦 Deployment Instructions

### 1. Build & Start Commands (Render / VPS)
- **Build Command:**
  ```bash
  pip install -r requirements.txt
  python manage.py migrate
  python manage.py collectstatic --noinput
  ```
- **Start Command:**
  ```bash
  gunicorn Certifier_Project.wsgi:application --bind 0.0.0.0:$PORT
  ```

### 2. Environment Variables (Required)
See [.env.example](file:///C:/Users/AJ/IAS/CertiFierBackEnd-main/.env.example) for a complete template:
* `SECRET_KEY`: Django secret key.
* `DATABASE_URL`: PostgreSQL connection URL.
* `SUPABASE_STORAGE_ACCESS_KEY_ID`: Supabase S3 Access Key.
* `SUPABASE_STORAGE_SECRET_ACCESS_KEY`: Supabase S3 Secret Key.
* `SUPABASE_STORAGE_BUCKET_NAME`: Supabase bucket (e.g., `media`).
* `SUPABASE_STORAGE_ENDPOINT_URL`: Supabase S3 Endpoint URL.
* `GOOGLE_OAUTH_CLIENT_ID` & `GOOGLE_OAUTH_CLIENT_SECRET`: Cloud Console keys for Google Login.
* `CERT_EDDSA_SIGNING_KEY`: Private key used for digital signatures.

---

## 💻 Local Development

```bash
# 1. Setup Virtual Environment
python -m venv .venv
.venv\Scripts\activate  # Windows

# 2. Install Dependencies
pip install -r requirements.txt

# 3. Setup Environment
# Copy .env.example to .env and fill in values.
# If SUPABASE keys are missing, it defaults to local FileSystemStorage.

# 4. Run Server
python manage.py migrate
python manage.py runserver
```

## 📜 Digital Signatures
To generate a persistent signing key for your production environment:
```bash
python manage.py generate_signing_key
```
Copy the printed hex key into your `CERT_EDDSA_SIGNING_KEY` environment variable.
