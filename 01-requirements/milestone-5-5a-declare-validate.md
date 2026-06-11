# Milestone 5 — 5A. Declare & Validate (5A. Declare & Validate)

> **Duration:** 4 weeks  
> **Epic:** 0 — 5A. Declare & Validate  
> **Scope:** 5A. Declare & Validate

---

## 5.1 Declare Flow

### 5.1.1 Request SVA (Supervisors Validate & Assign)

**User Story:** As a user, I want 1. Build the "Submit for Validation" action button on the Appraisal Period workspace for periods in "Draft" state, so that Performed inside the "Declare & Validate" tab by individual users to formally request SVA verification from their man

**Business Rules & Logic:**

- - Performed inside the "Declare & Validate" tab by individual users to formally request SVA verification from their manager.

**📱 Mobile:** N

---

###  

**User Story:** As a user, I want 2. Create input text fields for Supervisor Name and Supervisor Email, so that Business Rule (Supervisor Proof): The Email and Name added to this form must be strictly accompanied by an uploaded "

**Business Rules & Logic:**

- - Business Rule (Supervisor Proof): The Email and Name added to this form must be strictly accompanied by an uploaded "Standard Supervisor Proof" file.

---

###  

**User Story:** As a user, I want 3. Implement a mandatory document attachment control for uploading "Standard Supervisor Proof.", so that Timeline Validation Rules: Validation requests are only permitted for appraisal periods that ended no more than 3 mon

**Business Rules & Logic:**

- - Timeline Validation Rules: Validation requests are only permitted for appraisal periods that ended no more than 3 months ago. Assignment requests are strictly restricted to the Current Appraisal Period.

---

###  

**User Story:** As a user, I want 4. Apply date-filtering logic to restrict validation actions based on historical boundaries, so that 5A. Declare & Validate functionality is supported

---

### 5.1.2 Submission & Data Lock Logic

**User Story:** As a user, I want 1. Write a database transaction query to update the appraisal period status from "Draft" to "Pending Validation" upon submission, so that Status Transition: Submitting a draft period instantly transitions the workspace record status from "Draft" to "Pendi

**Business Rules & Logic:**

- - Status Transition: Submitting a draft period instantly transitions the workspace record status from "Draft" to "Pending Validation."

**📱 Mobile:** N

---

###  

**User Story:** As a user, I want 2. Build a backend data-freezing routine to automatically apply an editing lock to the submitted Task Ledger, so that Data Lock Functionality: The system automatically freezes editing permissions on the Task Ledger for that period to g

**Business Rules & Logic:**

- - Data Lock Functionality: The system automatically freezes editing permissions on the Task Ledger for that period to guarantee data integrity during the manager's review.

---

###  

**User Story:** As a user, I want 3. Integrate an automated email/notification service to dispatch a secure, tokenized URL link directly to the Supervisor's email address, so that Token Generation: The backend generates a secure, tokenized link and dispatches it immediately to the supervisor's in

**Business Rules & Logic:**

- - Token Generation: The backend generates a secure, tokenized link and dispatches it immediately to the supervisor's inbox to grant access.

---

## 5.2 Sharing (View Right Only)

### 5.2.1 Add User to Share

**User Story:** As a user, I want 1. Build independent input text fields for Recipient Name and Recipient Email inside the Sharing module, so that Users input the specific Name and Email of an external recipient to share data

**Business Rules & Logic:**

- - Users input the specific Name and Email of an external recipient to share data.

**📱 Mobile:** Y

---

###  

**User Story:** As a user, I want 2. Implement client-side rule validation to block any system prompts for supervisor proof attachments under this mode, so that Classification Rule: Because this permission path is strictly for "View" right only, users input recipient details di

**Business Rules & Logic:**

- - Classification Rule: Because this permission path is strictly for "View" right only, users input recipient details directly without needing to upload any "Standard Supervisor Proof."

---

### 5.2.2 Assign View Right Scope

**User Story:** As a user, I want 1. Build modular granular scope configuration checkboxes for: Dashboard, Filing, Trend, and Task Ledger, so that Scope Selection: Users can selectively configure access to specific sub-modules: Dashboard, Filing, Trend, or Task Le

**Business Rules & Logic:**

- - Scope Selection: Users can selectively configure access to specific sub-modules: Dashboard, Filing, Trend, or Task Ledger.

**📱 Mobile:** Y

---

###  

**User Story:** As a user, I want 2. Code a permission matrix array structure into the token payload generation script to enforce selective module visibility on the API layer, so that Access Enforcement Logic: The API Gateway scans the permission array whenever the shared link is used; any attempt to

**Business Rules & Logic:**

- - Access Enforcement Logic: The API Gateway scans the permission array whenever the shared link is used; any attempt to request data for an unchecked sub-module will automatically return a 403 Forbidden error.

---

### 5.2.3 Period Selection & Link Expiry

**User Story:** As a user, I want 1. Create a multi-select dropdown interface listing historical appraisal periods available for sharing, so that Period Selection Rules: The user selects specific appraisal blocks to share. Logic dictates that only records fall wi

**Business Rules & Logic:**

- - Period Selection Rules: The user selects specific appraisal blocks to share. Logic dictates that only records fall within these chosen periods are accessible to the viewer; other timelines remain completely masked.

**📱 Mobile:** Y

---

###  

**User Story:** As a user, I want 2. Build a user-facing date-picker component to input a manual link expiration date, so that Expiry Date Control: The user manually inputs the link expiration date. The access token automatically turns invalid 

**Business Rules & Logic:**

- - Expiry Date Control: The user manually inputs the link expiration date. The access token automatically turns invalid at 00:00:00 on that specified calendar date.

---

###  

**User Story:** As a user, I want 3. Implement a data-masking routine that filters out all transaction blocks outside selected dates, so that 5B. Sharing functionality is supported

---

### 5.2.4 Compliance Gate

**User Story:** As a user, I want 1. Build two mandatory legal validation checkboxes into the sharing confirmation footer, so that Compliance & Consent Requirements: The user must explicitly tick two statements: (1) Declare compliance with all conf

**Business Rules & Logic:**

- - Compliance & Consent Requirements: The user must explicitly tick two statements: (1) Declare compliance with all confidentiality agreements, and (2) Consent to provide copies of the data to all employers.

**📱 Mobile:** Y

---

###  

**User Story:** As a user, I want 2. Program state-dependent conditional checks that bind the boolean status of both checkboxes directly to the activation button wrapper, so that Interlock Logic: The "Activate" button remains completely disabled until both validation checkboxes are set to TRUE

**Business Rules & Logic:**

- - Interlock Logic: The "Activate" button remains completely disabled until both validation checkboxes are set to TRUE

---

### 5.2.5 Link Activation & Revocation

**User Story:** As a user, I want 1. Build a unique tokenized URL generation engine that triggers upon successful compliance validation, so that Link Activation: Clicking "Activate" causes the backend to immediately output a unique, secure tokenized URL for shar

**Business Rules & Logic:**

- - Link Activation: Clicking "Activate" causes the backend to immediately output a unique, secure tokenized URL for sharing.

**📱 Mobile:** Y

---

###  

**User Story:** As a user, I want 2. Code a real-time toggle interface widget to control live token authorization state, so that Real-time Revocation: The sharing log panel provides an active "Activate/Deactivate" toggle switch. Flipping the swit

**Business Rules & Logic:**

- - Real-time Revocation: The sharing log panel provides an active "Activate/Deactivate" toggle switch. Flipping the switch to "Deactivate" immediately invalidates the security token, blocking the viewer's access in real time.

---

## 5 3 Dashboard Access

### 5.3.1 Personnel Directory

**User Story:** As a user, I want 1. Design a dedicated "Company representative" supervisor workspace dashboard, so that Supervisor Workspace: Provides a secure directory view listing the Names and Emails of all subordinate personnel who 

**Business Rules & Logic:**

- - Supervisor Workspace: Provides a secure directory view listing the Names and Emails of all subordinate personnel who have explicitly granted SVA or View rights to this manager.

**📱 Mobile:** Y

---

###  

**User Story:** As a user, I want 2. Construct a database query routing routine to filter and display all personnel records linked to the supervisor's authenticated email, so that 5C. Company representative functionality is supported

---

### 5.3.2 Right Classification Display

**User Story:** As a user, I want 1. Create structural UI badges to clearly distinguish rows marked with "View Right" from rows marked with "SVA Right.", so that Classification Badges: The system parses the shared permission data and appends explicit badges to each row. Managers

**Business Rules & Logic:**

- - Classification Badges: The system parses the shared permission data and appends explicit badges to each row. Managers click "View Dashboard and view Filing" to drill down into a subordinate's profile.

**📱 Mobile:** Y

---

###  

**User Story:** As a user, I want 2. Program routing protections to disable validation/assignment tools when loading profiles from a "View Right" line item, so that Role Constraints: If a subordinate assigned a "View" right only, the management toolbar is hidden, limiting the manag

**Business Rules & Logic:**

- - Role Constraints: If a subordinate assigned a "View" right only, the management toolbar is hidden, limiting the manager to read-only views.

---

### 5.3.3 Identity Verification Gateway

**User Story:** As a user, I want 1. Build a backend interceptor middleware to check the administrative verification state of the supervisor's credentials, so that Permission Validation Gate: Exercising SVA (Supervisors Validate & Assign) management rights is strictly restricted t

**Business Rules & Logic:**

- - Permission Validation Gate: Exercising SVA (Supervisors Validate & Assign) management rights is strictly restricted to accounts whose uploaded "Standard Supervisor Proof" has been reviewed and verified by platform administrators. Access is blocked if proof is missing or rejected.

**📱 Mobile:** N

---

###  

**User Story:** As a user, I want 2. Create system alert panels to lock workspace access if supervisor proof validation fails, so that 5C. Company representative functionality is supported

---

### 5.5.1 Validate Last Appraisal Period

**User Story:** As a user, I want 1. Write an auto-load subroutine to fetch structural log entries from the subordinate's "Last appraisal period.", so that Forced-Review Validation Logic: To ensure compliance, the [Validate], [Reject], and [Exception] choices are hard-disa

**Business Rules & Logic:**

- - Forced-Review Validation Logic: To ensure compliance, the [Validate], [Reject], and [Exception] choices are hard-disabled until the viewport tracker confirms the supervisor has scrolled through 100% of the ledger details.

**📱 Mobile:** N

---

###  

**User Story:** As a user, I want 2. Code a viewport listener that monitors scroll events to detect a 100% vertical traversal of the ledger component, so that Validation Result Options:

**Business Rules & Logic:**

- - Validation Result Options:

---

###  

**User Story:** As a user, I want 3. Implement activation hooks for the [Validate], [Reject], and [Exception] button group, so that Clean: Moves period status to Validated, , freezing all data rows permanently

**Business Rules & Logic:**

- - Clean: Moves period status to Validated, , freezing all data rows permanently.
- - Exception: Prompts a mandatory text entry box for issue details. Submitting pushes a flag directly to the back-office Admin Panel queue.
- - Reject: Requires feedback text input; changes status back to Draft to return editing rights to the employee.

---

###  

**User Story:** As a user, I want 4. Design a mandatory comment pop-up text entry modal for rejected and exception states, so that 5C. Company representative functionality is supported

---

### 5.5.2 Assign Current Appraisal Period

**User Story:** As a user, I want 1. Build an automated prior-period task parser to populate the carry-forward list container, so that Current Period Controls: The supervisor utilizes the "Assign" module exclusively within the Current Appraisal Period 

**Business Rules & Logic:**

- - Current Period Controls: The supervisor utilizes the "Assign" module exclusively within the Current Appraisal Period boundary.

**📱 Mobile:** N

---

###  

**User Story:** As a user, I want 2. Create a functional trigger to execute "Remove carried forward task" items from the layout, so that Carry-Forward Management: Displays tasks brought forward from prior periods. Supervisors can review entries and click

**Business Rules & Logic:**

- - Carry-Forward Management: Displays tasks brought forward from prior periods. Supervisors can review entries and click "Remove carried forward task" if it is evaluated as redundant.

---

###  

**User Story:** As a user, I want 3. Integrate a multi-tier selector panel hooked to the global Master Task Library directory tree (Business Function -> Management/Execution), so that Library Injection: Managers assign new target workflows directly from the centralized hierarchical framework: Busines

**Business Rules & Logic:**

- - Library Injection: Managers assign new target workflows directly from the centralized hierarchical framework: Business function -> Management/Execution.

---

###  

**User Story:** As a user, I want 4. Implement a backend task-flagging rule that injects non-deletable, read-only badges onto supervisor-assigned tasks on the client side, so that Downstream User Lock: All manager-assigned tasks lock immediately within the user's portal with an unalterable badge

**Business Rules & Logic:**

- - Downstream User Lock: All manager-assigned tasks lock immediately within the user's portal with an unalterable badge. End-users cannot delete or modify these structural task definitions; they can only input their operational metrics.

---

## 5.4 Exercise View Right

### 5.4.1 Scoped Profile Viewer & Scope Enforcement

**User Story:** As a user, I want 1. Construct a unified, non-editable profile viewer panel containing the Dashboard, Filing, and Trend components, so that Read-Only Ledger Dashboard: Displays a read-only view of the subordinate's chronological Task Ledger (Task Names, Hou

**Business Rules & Logic:**

- - Read-Only Ledger Dashboard: Displays a read-only view of the subordinate's chronological Task Ledger (Task Names, Hours, Metrics, Proof Attachments).

**📱 Mobile:** Y

---

###  

**User Story:** As a user, I want 2. Apply data-masking scripts on incoming data payloads to strip modules excluded by the user's sharing settings, so that Strict Scope Enforcement: The system runs a data-masking routine on the backend. The supervisor CANNOT add, overwrite

**Business Rules & Logic:**

- - Strict Scope Enforcement: The system runs a data-masking routine on the backend. The supervisor CANNOT add, overwrite, edit, or delete any values within this workspace.

---

##  Analytics

###  Account Sales Engine

**User Story:** As a admin, I want Track revenue aggregates split across Daily, MTD, and YTD timelines to monitor income, so that Logic & Rules: Real-time visual reporting aggregates across three timelines collected from a shared transaction log:

**Business Rules & Logic:**

- - Logic & Rules: Real-time visual reporting aggregates across three timelines collected from a shared transaction log:
- - Daily Sales: Captures successful charges from midnight (00:00:00 UTC) to current timestamp.
- - Month-To-Date (MTD): Aggregates running cash value since day 1 of the active calendar month.
- - Year-To-Date (YTD): Aggregates cumulative cash values since January 1st.
- - Rows support account-level breakdowns by unique Membership_ID and track payment gateways (Credit Card vs. local HK rails like FPS and Octopus).

**📱 Mobile:** N

---

## 8 2 Master Data

###  Assign Task & New Task Added

**User Story:** As a admin, I want Inject system-defined or newly requested corporate tasks directly into an individual user's ledger, so that Logic & Rules: Allows admin staff to insert custom tasks into a user's current timeline workspace. Manually added cor

**Business Rules & Logic:**

- - Logic & Rules: Allows admin staff to insert custom tasks into a user's current timeline workspace. Manually added corporate custom tasks dynamically append a "Supervisor Verification Required" flag onto the user form, bypassing standard entry paths.

**📱 Mobile:** N
