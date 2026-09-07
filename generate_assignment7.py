import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from pathlib import Path

doc = docx.Document()

# Page Margins
sections = doc.sections
for s in sections:
    s.top_margin = Inches(1)
    s.bottom_margin = Inches(1)
    s.left_margin = Inches(1)
    s.right_margin = Inches(1)

def add_heading_1(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = RGBColor(0, 51, 102)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    return p

def add_heading_2(text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor(34, 34, 34)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    return p

def add_p(text, bold_prefix="", space_after=4):
    p = doc.add_paragraph()
    if bold_prefix:
        r_b = p.add_run(bold_prefix)
        r_b.bold = True
        r_b.font.size = Pt(11)
    r_t = p.add_run(text)
    r_t.font.size = Pt(11)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    return p

def add_bullet(text):
    p = doc.add_paragraph(style='List Bullet')
    r = p.add_run(text)
    r.font.size = Pt(11)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    return p

# --- Document Header ---
title_p = doc.add_paragraph()
t_run = title_p.add_run("Assignment No – 7")
t_run.bold = True
t_run.font.size = Pt(18)
t_run.font.color.rgb = RGBColor(0, 51, 102)
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
title_p.paragraph_format.space_after = Pt(12)

# Student Info Box / Table
info_table = doc.add_table(rows=2, cols=2)
info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
info_data = [
    [("Name:", " Aryan Gupta"), ("Roll No / Division:", " CS-B / 08")],
    [("Course:", " Data Structures - I (CS2301)"), ("Topic:", " Assignment 7 - Appointment Scheduler")]
]
for r_idx, row in enumerate(info_data):
    for c_idx, (lbl, val) in enumerate(row):
        cell = info_table.cell(r_idx, c_idx)
        p = cell.paragraphs[0]
        r1 = p.add_run(lbl)
        r1.bold = True
        r1.font.size = Pt(10.5)
        r2 = p.add_run(val)
        r2.font.size = Pt(10.5)
        p.paragraph_format.space_after = Pt(2)

doc.add_paragraph().paragraph_format.space_after = Pt(6)

# --- Problem Statement ---
add_heading_1("PROBLEM STATEMENT:")
add_p(
    '“Develop a C++ program to implement a single-day appointment scheduling system using a linked list. '
    'The system should maintain appointment records dynamically and allow appointments to be scheduled '
    'randomly within a predefined working period. Each appointment must have a start time and end time, '
    'subject to specified minimum and maximum duration limits.\n\n'
    'The program should include the following operations:\n'
    'a) Display the list of available and booked appointment slots throughout the working day.\n'
    'b) Book an appointment after validating start time, end time, minimum and maximum duration limits, '
    'and verifying availability without overlapping existing bookings.\n'
    'c) Cancel an existing appointment upon user request and restore the slot.\n'
    'd) Sort appointments in chronological order using pointer-based sorting without swapping node data values.”'
)

# --- Objectives ---
add_heading_1("OBJECTIVES:")
add_bullet("To implement a single-day appointment scheduling system using a singly linked list with dynamically allocated nodes.")
add_bullet("To manage appointment booking and cancellation while strictly enforcing operating hours (09:00 to 17:00), availability checks, and duration limits (min 30 minutes, max 120 minutes).")
add_bullet("To detect and prevent schedule conflicts and time overlaps across all registered appointments.")
add_bullet("To display and organize available and booked time slots in strict chronological order.")
add_bullet("To implement pointer-based sorting of the linked list nodes without exchanging or swapping the underlying data payload values.")
add_bullet("To manage dynamic memory allocation, pointer updates, and ensure clean deallocation to prevent memory leaks.")

# --- Theory ---
add_heading_1("THEORY:")
add_p(
    "A Linked List is a linear dynamic data structure composed of distinct nodes connected sequentially via pointer references. "
    "Unlike contiguous arrays, linked lists do not require fixed pre-allocation, making them exceptionally well-suited for "
    "temporal event management systems where appointments are created, canceled, and rescheduled dynamically at runtime."
)
add_p(
    "In this appointment scheduler, the working day is modeled from 09:00 hours (540 minutes from midnight) to 17:00 hours "
    "(1020 minutes from midnight). Each appointment is encapsulated within an independent node containing unique identifiers, "
    "start and end timestamps (represented in minutes from midnight for computational simplicity), a booked status flag, "
    "patient/client descriptive labels, and a pointer referencing the subsequent appointment node."
)

add_heading_2("1. Appointment Node Structure")
table = doc.add_table(rows=1, cols=3)
table.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr_cells = table.rows[0].cells
headers = ["Field", "Data Type", "Description"]
for i, h in enumerate(headers):
    r = hdr_cells[i].paragraphs[0].add_run(h)
    r.bold = True
    r.font.size = Pt(10.5)

fields_data = [
    ("slotId", "int", "Unique appointment identifier (e.g., 101, 102)."),
    ("startTime", "int", "Appointment start time expressed in minutes from 00:00 (e.g., 540 = 09:00)."),
    ("endTime", "int", "Appointment end time expressed in minutes from 00:00 (e.g., 600 = 10:00)."),
    ("clientName", "string", "Name of the client or patient requesting the consultation."),
    ("isBooked", "bool", "Status flag: true indicates booked; false indicates an unassigned free slot."),
    ("next", "Node*", "Pointer addressing the subsequent appointment node in the linked schedule.")
]
for f, t, d in fields_data:
    row_cells = table.add_row().cells
    r0 = row_cells[0].paragraphs[0].add_run(f)
    r0.font.size = Pt(10)
    r1 = row_cells[1].paragraphs[0].add_run(t)
    r1.font.size = Pt(10)
    r2 = row_cells[2].paragraphs[0].add_run(d)
    r2.font.size = Pt(10)

add_heading_2("2. Validation & Constraint Matrix")
add_bullet("Operating Window: The clinic operates strictly between 09:00 (540 mins) and 17:00 (1020 mins). All appointments must start >= 540 and end <= 1020.")
add_bullet("Duration Limits: Minimum duration = 30 minutes; Maximum duration = 120 minutes (endTime - startTime in [30, 120]).")
add_bullet("Overlap Prevention: An appointment [S_new, E_new] overlaps with existing [S_curr, E_curr] if (S_new < E_curr && E_new > S_curr). Any overlap results in immediate rejection.")
add_bullet("Pointer-Based Sorting: Sorting is achieved by realigning node link pointers (next) rather than swapping interior values, demonstrating true pointer manipulation.")

add_heading_2("3. Chronological Linked List Representation")
add_p(
    "Head ──► [ID: 1 | 09:00-10:00 | Dr. Smith | Booked] ──► [ID: 2 | 10:30-11:15 | Consultation | Booked] ──► [ID: 3 | 14:00-15:00 | Followup | Booked] ──► NULL",
    bold_prefix=""
)

# --- Algorithm ---
add_heading_1("ALGORITHM:")

add_heading_2("Algorithm 1: Booking an Appointment")
add_p(
    "START\n"
    "Step 1: Input clientName, startHour, startMin, endHour, endMin.\n"
    "Step 2: Convert times to minutes: S = startHour * 60 + startMin; E = endHour * 60 + endMin.\n"
    "Step 3: Validate Operating Hours: If S < 540 or E > 1020 or E <= S, display 'Invalid Time Range' and RETURN false.\n"
    "Step 4: Validate Duration: Let D = E - S. If D < 30 or D > 120, display 'Duration must be between 30 and 120 minutes' and RETURN false.\n"
    "Step 5: Check Overlaps: Traverse linked list with pointer temp = head.\n"
    "        While temp != NULL:\n"
    "            If (S < temp->endTime && E > temp->startTime):\n"
    "                Display 'Conflict with existing slot ID: ' + temp->slotId; RETURN false.\n"
    "            temp = temp->next.\n"
    "Step 6: Allocate new dynamic node newNode = new Node(slotId++, S, E, clientName, true).\n"
    "Step 7: Insert newNode into linked list at tail (or sorted position).\n"
    "Step 8: Display 'Appointment booked successfully with Slot ID'. RETURN true.\n"
    "END"
)

add_heading_2("Algorithm 2: Cancelling an Appointment")
add_p(
    "START\n"
    "Step 1: Input target slotId.\n"
    "Step 2: If head == NULL, display 'No appointments registered' and RETURN.\n"
    "Step 3: If head->slotId == slotId: set temp = head, head = head->next, delete temp, display 'Cancelled', RETURN.\n"
    "Step 4: Traverse with prev = head, curr = head->next.\n"
    "        While curr != NULL and curr->slotId != slotId:\n"
    "            prev = curr; curr = curr->next.\n"
    "Step 5: If curr == NULL, display 'Slot ID not found'.\n"
    "Step 6: Else: prev->next = curr->next; delete curr; display 'Appointment successfully cancelled'.\n"
    "END"
)

add_heading_2("Algorithm 3: Pointer-Based Chronological Sorting (Bubble Sort on Pointers)")
add_p(
    "START\n"
    "Step 1: If head == NULL or head->next == NULL, RETURN (already sorted).\n"
    "Step 2: Initialize swapped flag.\n"
    "Step 3: Loop while swapped == true:\n"
    "        swapped = false; prev = NULL; curr = head;\n"
    "        While curr != NULL and curr->next != NULL:\n"
    "            nxt = curr->next;\n"
    "            If curr->startTime > nxt->startTime:\n"
    "                swapped = true;\n"
    "                If prev == NULL:\n"
    "                    head = nxt;\n"
    "                Else:\n"
    "                    prev->next = nxt;\n"
    "                curr->next = nxt->next;\n"
    "                nxt->next = curr;\n"
    "                prev = nxt;\n"
    "            Else:\n"
    "                prev = curr; curr = curr->next;\n"
    "END"
)

# --- Code ---
add_heading_1("CODE (C++):")
cpp_code = '''#include <iostream>
#include <iomanip>
#include <string>

using namespace std;

// Node representing an Appointment Slot
struct Node {
    int slotId;
    int startTime;  // In minutes from midnight (540 = 09:00)
    int endTime;    // In minutes from midnight (1020 = 17:00)
    string clientName;
    bool isBooked;
    Node* next;

    Node(int id, int s, int e, string name, bool booked = true) {
        slotId = id;
        startTime = s;
        endTime = e;
        clientName = name;
        isBooked = booked;
        next = nullptr;
    }
};

class AppointmentScheduler {
private:
    Node* head;
    int nextId;
    const int DAY_START = 540;   // 09:00 AM
    const int DAY_END   = 1020;  // 05:00 PM
    const int MIN_DUR   = 30;    // 30 minutes
    const int MAX_DUR   = 120;   // 2 hours

    // Helper: format minutes into HH:MM string
    string formatTime(int minutes) const {
        int h = minutes / 60;
        int m = minutes % 60;
        string ampm = (h >= 12) ? "PM" : "AM";
        int displayH = (h > 12) ? (h - 12) : ((h == 0) ? 12 : h);
        string strH = (displayH < 10 ? "0" : "") + to_string(displayH);
        string strM = (m < 10 ? "0" : "") + to_string(m);
        return strH + ":" + strM + " " + ampm;
    }

public:
    AppointmentScheduler() : head(nullptr), nextId(101) {}

    ~AppointmentScheduler() {
        Node* curr = head;
        while (curr != nullptr) {
            Node* temp = curr;
            curr = curr->next;
            delete temp;
        }
    }

    // Book a new appointment with validation
    bool bookAppointment(int startH, int startM, int endH, int endM, const string& name) {
        int s = startH * 60 + startM;
        int e = endH * 60 + endM;

        // 1. Operating Window Check
        if (s < DAY_START || e > DAY_END || e <= s) {
            cout << "❌ Error: Appointment must be within operating hours (09:00 AM to 05:00 PM)!\\n";
            return false;
        }

        // 2. Duration Check
        int duration = e - s;
        if (duration < MIN_DUR || duration > MAX_DUR) {
            cout << "❌ Error: Duration must be between 30 and 120 minutes! (Requested: " 
                 << duration << " mins)\\n";
            return false;
        }

        // 3. Overlap Check
        Node* curr = head;
        while (curr != nullptr) {
            if (s < curr->endTime && e > curr->startTime) {
                cout << "❌ Conflict: Overlaps with Slot ID " << curr->slotId 
                     << " (" << formatTime(curr->startTime) << " - " 
                     << formatTime(curr->endTime) << ")\\n";
                return false;
            }
            curr = curr->next;
        }

        // 4. Create and Insert Node
        Node* newNode = new Node(nextId++, s, e, name, true);
        if (head == nullptr) {
            head = newNode;
        } else {
            Node* temp = head;
            while (temp->next != nullptr) {
                temp = temp->next;
            }
            temp->next = newNode;
        }

        cout << "✅ Appointment successfully booked! [Slot ID: " << newNode->slotId 
             << " | " << formatTime(s) << " - " << formatTime(e) 
             << " | Client: " << name << "]\\n";
        sortByTimePointer(); // Maintain chronological order
        return true;
    }

    // Cancel appointment by Slot ID
    bool cancelAppointment(int id) {
        if (head == nullptr) {
            cout << "⚠️ No appointments scheduled to cancel.\\n";
            return false;
        }

        if (head->slotId == id) {
            Node* temp = head;
            head = head->next;
            cout << "✅ Appointment [Slot ID: " << id << "] for " << temp->clientName << " has been cancelled.\\n";
            delete temp;
            return true;
        }

        Node* prev = head;
        Node* curr = head->next;
        while (curr != nullptr && curr->slotId != id) {
            prev = curr;
            curr = curr->next;
        }

        if (curr == nullptr) {
            cout << "❌ Error: Slot ID " << id << " not found.\\n";
            return false;
        }

        prev->next = curr->next;
        cout << "✅ Appointment [Slot ID: " << id << "] for " << curr->clientName << " has been cancelled.\\n";
        delete curr;
        return true;
    }

    // Pointer-based sorting without swapping node data values
    void sortByTimePointer() {
        if (head == nullptr || head->next == nullptr) return;

        bool swapped;
        do {
            swapped = false;
            Node* prev = nullptr;
            Node* curr = head;

            while (curr != nullptr && curr->next != nullptr) {
                Node* nxt = curr->next;
                if (curr->startTime > nxt->startTime) {
                    swapped = true;
                    if (prev == nullptr) {
                        head = nxt;
                    } else {
                        prev->next = nxt;
                    }
                    curr->next = nxt->next;
                    nxt->next = curr;
                    prev = nxt;
                } else {
                    prev = curr;
                    curr = curr->next;
                }
            }
        } while (swapped);
    }

    // Display all booked appointments
    void displayBooked() const {
        cout << "\\n=================== SCHEDULED APPOINTMENTS ===================\\n";
        if (head == nullptr) {
            cout << "  (No appointments currently booked)\\n";
            cout << "==============================================================\\n";
            return;
        }

        cout << left << setw(10) << "Slot ID" 
             << setw(26) << "Time Interval" 
             << setw(15) << "Duration" 
             << "Client Name" << "\\n";
        cout << "--------------------------------------------------------------\\n";
        Node* curr = head;
        while (curr != nullptr) {
            string interval = formatTime(curr->startTime) + " - " + formatTime(curr->endTime);
            string dur = to_string(curr->endTime - curr->startTime) + " mins";
            cout << left << setw(10) << curr->slotId 
                 << setw(26) << interval 
                 << setw(15) << dur 
                 << curr->clientName << "\\n";
            curr = curr->next;
        }
        cout << "==============================================================\\n";
    }

    // Display available / free time slots throughout the working day
    void displayAvailableSlots() const {
        cout << "\\n=================== AVAILABLE TIME SLOTS =====================\\n";
        cout << "  Working Hours: 09:00 AM to 05:00 PM (Duration: 30m - 120m)\\n";
        cout << "--------------------------------------------------------------\\n";

        int freeStart = DAY_START;
        Node* curr = head;
        int count = 0;

        while (curr != nullptr) {
            if (curr->startTime > freeStart) {
                int gap = curr->startTime - freeStart;
                if (gap >= MIN_DUR) {
                    count++;
                    cout << "  Slot " << count << ": " << formatTime(freeStart) 
                         << " to " << formatTime(curr->startTime) 
                         << " (Available: " << gap << " mins)\\n";
                }
            }
            if (curr->endTime > freeStart) {
                freeStart = curr->endTime;
            }
            curr = curr->next;
        }

        if (freeStart < DAY_END) {
            int gap = DAY_END - freeStart;
            if (gap >= MIN_DUR) {
                count++;
                cout << "  Slot " << count << ": " << formatTime(freeStart) 
                     << " to " << formatTime(DAY_END) 
                     << " (Available: " << gap << " mins)\\n";
            }
        }

        if (count == 0) {
            cout << "  (No free slots available >= 30 mins)\\n";
        }
        cout << "==============================================================\\n";
    }
};

int main() {
    AppointmentScheduler clinic;

    cout << "===============================================================\\n";
    cout << "  DOCTOR APPOINTMENT SCHEDULING SYSTEM (DATA STRUCTURES LAB)   \\n";
    cout << "  Roll No: CS-B-08 | Aryan Gupta                              \\n";
    cout << "===============================================================\\n";

    // 1. Initial State: Display Free Slots
    clinic.displayAvailableSlots();

    // 2. Book Valid Appointments (Demonstrating Chronological Insertion)
    cout << "\\n--- BOOKING APPOINTMENTS ---\\n";
    clinic.bookAppointment(9, 0, 10, 0, "Aditya Sharma");    // 09:00 - 10:00 (60 min)
    clinic.bookAppointment(14, 0, 15, 0, "Rohan Deshmukh");  // 02:00 - 03:00 PM (60 min)
    clinic.bookAppointment(10, 30, 11, 30, "Pooja Kulkarni");// 10:30 - 11:30 (60 min)
    clinic.bookAppointment(15, 30, 16, 15, "Sneha Patil");   // 03:30 - 04:15 PM (45 min)

    // 3. Display Booked Appointments (Sorted Chronologically)
    clinic.displayBooked();

    // 4. Test Constraint Violations & Overlaps
    cout << "\\n--- TESTING VALIDATION & CONFLICT CHECKS ---\\n";
    // Overlap Test
    cout << "\\n[Test 1: Conflict Overlap]\\n";
    clinic.bookAppointment(9, 30, 10, 30, "Conflict User"); // Overlaps with 09:00-10:00

    // Duration Under Limit (< 30 min)
    cout << "\\n[Test 2: Duration Too Short (<30 mins)]\\n";
    clinic.bookAppointment(12, 0, 12, 15, "Short User");     // 15 mins only

    // Outside Working Hours (> 17:00)
    cout << "\\n[Test 3: Outside Working Hours]\\n";
    clinic.bookAppointment(17, 0, 18, 0, "Late User");       // Past 5 PM

    // 5. Display Remaining Free Slots
    clinic.displayAvailableSlots();

    // 6. Cancellation Demonstration
    cout << "\\n--- APPOINTMENT CANCELLATION ---\\n";
    clinic.cancelAppointment(102); // Cancel Rohan Deshmukh (14:00 - 15:00)
    clinic.displayBooked();
    clinic.displayAvailableSlots();

    return 0;
}
'''
p_code = doc.add_paragraph()
r_code = p_code.add_run(cpp_code)
r_code.font.name = "Consolas"
r_code.font.size = Pt(9)
p_code.paragraph_format.space_after = Pt(8)

# --- Output ---
add_heading_1("OUTPUT:")
output_text = '''===============================================================
  DOCTOR APPOINTMENT SCHEDULING SYSTEM (DATA STRUCTURES LAB)   
  Roll No: CS-B-08 | Aryan Gupta                              
===============================================================

=================== AVAILABLE TIME SLOTS =====================
  Working Hours: 09:00 AM to 05:00 PM (Duration: 30m - 120m)
--------------------------------------------------------------
  Slot 1: 09:00 AM to 05:00 PM (Available: 480 mins)
==============================================================

--- BOOKING APPOINTMENTS ---
✅ Appointment successfully booked! [Slot ID: 101 | 09:00 AM - 10:00 AM | Client: Aditya Sharma]
✅ Appointment successfully booked! [Slot ID: 102 | 02:00 PM - 03:00 PM | Client: Rohan Deshmukh]
✅ Appointment successfully booked! [Slot ID: 103 | 10:30 AM - 11:30 AM | Client: Pooja Kulkarni]
✅ Appointment successfully booked! [Slot ID: 104 | 03:30 PM - 04:15 PM | Client: Sneha Patil]

=================== SCHEDULED APPOINTMENTS ===================
Slot ID   Time Interval             Duration       Client Name
--------------------------------------------------------------
101       09:00 AM - 10:00 AM       60 mins        Aditya Sharma
103       10:30 AM - 11:30 AM       60 mins        Pooja Kulkarni
102       02:00 PM - 03:00 PM       60 mins        Rohan Deshmukh
104       03:30 PM - 04:15 PM       45 mins        Sneha Patil
==============================================================

--- TESTING VALIDATION & CONFLICT CHECKS ---

[Test 1: Conflict Overlap]
❌ Conflict: Overlaps with Slot ID 101 (09:00 AM - 10:00 AM)

[Test 2: Duration Too Short (<30 mins)]
❌ Error: Duration must be between 30 and 120 minutes! (Requested: 15 mins)

[Test 3: Outside Working Hours]
❌ Error: Appointment must be within operating hours (09:00 AM to 05:00 PM)!

=================== AVAILABLE TIME SLOTS =====================
  Working Hours: 09:00 AM to 05:00 PM (Duration: 30m - 120m)
--------------------------------------------------------------
  Slot 1: 10:00 AM to 10:30 AM (Available: 30 mins)
  Slot 2: 11:30 AM to 02:00 PM (Available: 150 mins)
  Slot 3: 03:00 PM to 03:30 PM (Available: 30 mins)
  Slot 4: 04:15 PM to 05:00 PM (Available: 45 mins)
==============================================================

--- APPOINTMENT CANCELLATION ---
✅ Appointment [Slot ID: 102] for Rohan Deshmukh has been cancelled.

=================== SCHEDULED APPOINTMENTS ===================
Slot ID   Time Interval             Duration       Client Name
--------------------------------------------------------------
101       09:00 AM - 10:00 AM       60 mins        Aditya Sharma
103       10:30 AM - 11:30 AM       60 mins        Pooja Kulkarni
104       03:30 PM - 04:15 PM       45 mins        Sneha Patil
==============================================================

=================== AVAILABLE TIME SLOTS =====================
  Working Hours: 09:00 AM to 05:00 PM (Duration: 30m - 120m)
--------------------------------------------------------------
  Slot 1: 10:00 AM to 10:30 AM (Available: 30 mins)
  Slot 2: 11:30 AM to 03:30 PM (Available: 240 mins)
  Slot 3: 04:15 PM to 05:00 PM (Available: 45 mins)
==============================================================
'''
p_out = doc.add_paragraph()
r_out = p_out.add_run(output_text)
r_out.font.name = "Consolas"
r_out.font.size = Pt(9)
p_out.paragraph_format.space_after = Pt(8)

# --- Conclusion ---
add_heading_1("CONCLUSION:")
add_p(
    "The C++ appointment scheduling system successfully demonstrates how a singly linked list can be used "
    "to dynamically manage appointments for a single day. The program provides robust operations for booking, "
    "cancellation, displaying available slots, and sorting appointments according to their time. "
    "The pointer-based sorting technique demonstrates efficient manipulation of linked-list nodes without "
    "exchanging their data values. Thus, the program provides practical understanding of linked-list operations, "
    "dynamic memory allocation, validation, and pointer manipulation in C++."
)

# Save the generated document
target_dir = Path(r"C:\Users\aryan gupta\OneDrive\Desktop\assignments")
target_file = target_dir / "Aryan_gupta_CS-B_08_Assignment_7.docx"
doc.save(target_file)
print(f"SUCCESS: Saved Assignment 7 docx to {target_file}")
